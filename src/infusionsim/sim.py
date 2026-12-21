"""Run one infusion from preparation to the end: line, patient, handling steps, optional device.

    result = run(params, events=[...], device={...}, seed=0)

params is a dictionary of parameter values (see data/params_*.yaml, loaded with scenario.load_scenario or
params.ParamSet). All handling practice (priming, setting error, checks, what happens when the bag is empty)
is part of params, so it can be sampled like any other input.
"""
from __future__ import annotations

import math
from collections.abc import Iterable
from dataclasses import dataclass, field

import numpy as np

from .devices import Command, Device, Observation, make_device
from .line import ML, MLH, Env, GravityLine
from .patient import Event, Patient
from .pump import VolumetricPump
from .sensors import HookLoad, LoadCell


@dataclass
class Result:
    t: np.ndarray                 # s
    v_del: np.ndarray             # mL, net volume through the cannula tip
    m_del: np.ndarray             # dose units, drug mass through the cannula tip
    v_dripped: np.ndarray         # mL, volume that left the drip tip
    n_drops: np.ndarray           # drops fallen so far
    n_detected: np.ndarray        # drops the sensor reported so far
    q_can: np.ndarray             # mL/h, flow at the cannula (instantaneous)
    q_drip: np.ndarray            # mL/h, flow into the pendant drop
    p_ven: np.ndarray             # mmHg, venous pressure at the site
    valve_mm: np.ndarray          # pincher position (device runs), else nan
    gap_um: np.ndarray            # regulator gap
    drop_times: np.ndarray        # s
    drop_vols: np.ndarray         # mL
    balance: dict                 # where the drug is at the end
    info: dict                    # scalars: dose, intended duration, flags, times
    alarms: list = field(default_factory=list)
    est: dict = field(default_factory=dict)    # device name -> {"v": mL, "q": mL/h}: what each device believes
    hook_g: np.ndarray | None = None           # g, true load on the bag hook (runs with a load cell)

    def intended_m(self) -> np.ndarray:
        return self.info["dose"] * np.clip(self.t / self.info["t_intended_s"], 0.0, 1.0)

    def intended_v(self) -> np.ndarray:
        return self.info["rate_mLh"] * self.t / 3600.0

    def at(self, t_s: float, what: str = "m_del") -> float:
        return float(np.interp(t_s, self.t, getattr(self, what)))

    def time_to_fraction(self, frac: float) -> float:
        """Time (s) at which the delivered drug mass reaches frac of the dose, nan if never."""
        y = self.m_del / self.info["dose"]
        if y[-1] < frac:
            return math.nan
        return float(np.interp(frac, y, self.t))

    def summary(self) -> dict:
        d = self.info["dose"]
        ti = self.info["t_intended_s"]
        out = {
            "delivered_fraction_end": float(self.m_del[-1] / d),
            "delivered_fraction_at_intended_end": self.at(ti) / d,
            "volume_at_intended_end_mL": self.at(ti, "v_del"),
            "volume_ratio_at_intended_end": self.at(ti, "v_del") / (self.info["rate_mLh"] * ti / 3600.0),
            "t50_ratio": self.time_to_fraction(0.5) / (0.5 * ti),
            "t_bag_empty_h": (self.info["t_bag_empty_s"] or math.nan) / 3600.0,
            "t_end_h": float(self.t[-1] / 3600.0),
            "still_running": float(bool(self.info.get("still_running", False))),
        }
        for k, v in self.balance.items():
            if k != "sum":
                out["frac_" + k] = v / d
        return out


def _set_rate(line: GravityLine, env: Env, drops_per_min: float, reset_creep: float,
              only_if_reachable: bool = False) -> bool:
    """Set the regulator so that the drop rate is drops_per_min (flow = rate x present mean drop volume)."""
    q = drops_per_min / 60.0 * line.v_drop_ref
    for _ in range(3):
        q = drops_per_min / 60.0 * line.mean_drop_volume(q)
    return line.set_flow(q, env, reset_creep, only_if_reachable)


def run(p: dict, events: Iterable[Event] = (), device: Device | dict | None = None, seed: int = 0,
        dt: float | None = None, dt_out: float = 10.0, t_max_s: float | None = None,
        on_output=None, monitors: Iterable[Device | dict] = ()) -> Result:
    """Run one infusion. on_output(t, line, env, state), if given, is called at every output time (every dt_out
    seconds) with the line model, the surroundings and a dict of runner state; it must not change them.

    device is the one device that may move the pinch valve. monitors are devices that only watch (their commands
    are ignored); any number can watch the same run, so their readings can be compared on identical conditions.
    With p["source"] == "pump" a volumetric pump drives the line (pump.py) and only monitors can be attached."""
    rng = np.random.default_rng(seed + 7919)
    dt = dt if dt is not None else p.get("dt_s", 0.1)
    patient = Patient.from_params(p, events)
    env = patient.env(0.0)
    line = GravityLine(p, seed=seed)

    # ---- preparation
    dose = p["dose"]
    v_bag = (p["bag_nominal_mL"] + p["bag_overfill_mL"] + p["additive_mL"]) * ML
    line.prepare(env, v_bag, dose, prime_with_drug=bool(p["prime_with_drug"]), prime_waste=p["prime_waste_mL"] * ML,
                 mix_fraction=p["bag_mix_fraction"], layer_volume=p["bag_layer_mL"] * ML)
    rate = p["rate_mLh"]
    target_dpm = rate * p["drop_factor_nominal"] / 60.0
    t_intended = p["bag_nominal_mL"] / rate * 3600.0
    if t_max_s is None:
        t_max_s = p.get("t_max_factor", 4.0) * t_intended

    # ---- start: the regulator is set to the target drop rate, with a setting error; or the pump is started
    if isinstance(device, dict) or device is None:
        device = make_device(device)
    watchers = [make_device(m) if isinstance(m, dict) else m for m in monitors]
    pump = None
    if p.get("source", "gravity") == "pump":
        if device is not None and device.passive:
            watchers.insert(0, device)          # a device that never moves a valve is a monitor
            device = None
        if device is not None:
            raise ValueError("a line with a pump takes monitors only, not a valve controller")
        pump = VolumetricPump(p)
        line.pump = pump
        line.reg.set_gap(0.5 * line.tube_a)                 # the roller clamp of the set is fully open
        pump.start(p["bag_nominal_mL"] if p.get("pump_vtbi_rule", "nominal") == "nominal" else None)
        reachable = True
    else:
        reachable = _set_rate(line, env, target_dpm * (1.0 + p["set_error"]), reset_creep=True)
    x_occ = p.get("valve_x_occ_mm", 1.1)
    valve_x = valve_target = math.nan
    if device is not None:
        valve_x = valve_target = x_occ + line.reg.h_el / (line.pinch_c * 1e-3)
        device.drop_factor = p["drop_factor_nominal"]
        device.start(0.0, target_dpm, valve_x)
    for w in watchers:
        w.drop_factor = p["drop_factor_nominal"]
        w.start(0.0, target_dpm, math.nan)
    reporters = ([device] if device is not None else []) + watchers
    hook = cell = None
    if any(d.uses_load_cell for d in reporters):
        hook, cell = HookLoad(p, line), LoadCell(p, seed)
    valve_speed = p.get("valve_speed_mm_s", 0.9)
    valve_res = p.get("valve_res_um", 0.5) * 1e-3
    miss_prob = p.get("sensor_miss_prob", 0.0)
    tilt_limit = p.get("sensor_tilt_limit_deg", 15.0)
    check_s = p.get("check_interval_min", 0.0) * 60.0
    check_sd = p.get("check_error_sd", 0.0)
    next_check = check_s if check_s > 0.0 else math.inf
    end_action = p["end_action"]
    end_delay = p["end_delay_min"] * 60.0
    alarm_delay = p.get("alarm_response_min", 5.0) * 60.0
    t_nurse = math.inf          # time at which a person answers a device alarm
    alarm_closed = False        # the device has stopped the infusion and waits for a person
    x_last_open = valve_x       # last valve position at which the lumen was open

    def restart_valve() -> float:
        """A person restarts the device: the valve is set for the target drop rate, as at the start."""
        if _set_rate(line, env, target_dpm, reset_creep=0.0, only_if_reachable=True):
            return x_occ + line.reg.h_el / (line.pinch_c * 1e-3)
        line.set_valve_position(x_last_open, x_occ)       # line occluded: back to the last open position
        return x_last_open

    flushed = False
    t_act = math.inf
    alarms: list = []
    info = {"dose": dose, "rate_mLh": rate, "t_intended_s": t_intended, "target_drops_per_min": target_dpm,
            "rate_reachable": reachable, "end_action": end_action, "flush_done": False, "flush_too_late": False,
            "t_clamped_s": None, "t_bag_empty_s": None, "t_first_bag_empty_s": None}

    rec: list[tuple] = []
    rec_est: list[list] = []
    n_seen = 0          # drops passed to the sensor so far
    n_det = 0
    pending: list[float] = []
    pending_v: list[float] = []        # uL, true volumes of the drops in pending (for sensor models)
    dev_period = min([d.period_s for d in reporters], default=math.inf)
    w_read = None
    next_dev = dev_period
    next_out = 0.0
    done_at = math.inf
    n_steps = int(math.ceil(t_max_s / dt))
    for i in range(n_steps + 1):
        t = line.t
        if t >= next_out - 1e-9:
            line.flush_transport()
            rec.append((t, line.v_del, line.m_del, line.v_dripped, len(line.drop_times), n_det, line.q_can,
                        line.q_in, env.p_ven, valve_x, line.reg.gap()))
            row = [x for d in reporters for x in (d.volume_mL, d.rate_mLh)]
            if pump is not None:
                row += [pump.v_counted / ML, (pump.rate_set if pump.state == "run" else pump.kvo if pump.state == "kvo" else 0.0) / MLH]
            row.append(hook.value(t, env) if hook is not None else math.nan)
            rec_est.append(row)
            if on_output is not None:
                on_output(t, line, env, {"valve_x": valve_x, "n_detected": n_det, "alarm_closed": alarm_closed,
                                         "pump": pump.state if pump is not None else None, "hook_g": w_read,
                                         "est": {d.name: (d.volume_mL, d.rate_mLh) for d in reporters}})
            next_out += dt_out
        if t >= done_at:
            break
        if i == n_steps:
            # the simulated time is over while liquid is still flowing: the final values are a lower bound
            info["still_running"] = bool(line.q_can > 1e-3 * MLH)
            break
        env = patient.env(t)
        # sensor
        nd = len(line.drop_times)
        if nd > n_seen:
            for k in range(n_seen, nd):
                td = line.drop_times[k]
                if env.tilt_deg < tilt_limit and (miss_prob <= 0.0 or rng.random() >= miss_prob):
                    pending.append(td)
                    pending_v.append(line.drop_vols[k] * 1e9)
                    n_det += 1
            n_seen = nd
        # device
        if t >= next_dev - 1e-9:
            next_dev += dev_period
            w_read = cell.read(t, hook.value(t, env), env.temp_c) if cell is not None else None
            obs = Observation(t, pending, valve_x, w_read, pending_v)
            for w in watchers:
                w.step(obs)
            cmd = device.step(obs) if device is not None else Command()
            pending, pending_v = [], []
            if cmd.valve_target_mm is not None:
                valve_target = round(cmd.valve_target_mm / valve_res) * valve_res
            if cmd.alarm:
                alarms.append((t, cmd.alarm))
            if cmd.close and not alarm_closed:
                # the device has stopped the infusion: the valve stays shut until a person answers
                alarm_closed = True
                line.close()
                t_nurse = t + alarm_delay
                t_act = math.inf
        # pump: pressure and air monitoring, alarms
        if pump is not None:
            pump.sense(t, line.p_pump_in, line.p_b)
            for a in pump.poll():
                alarms.append((t, "pump_" + a))
                if a == "infusion_complete":
                    if end_action != "leave" or flushed:
                        t_act = t + end_delay
                else:
                    if a == "occlusion_downstream" and pump.relief > 0.0:
                        line.relieve(pump.relief, env)
                    t_nurse = min(t_nurse, t + alarm_delay)
        # a person answers the alarm of a pump that has stopped
        if t >= t_nurse and pump is not None:
            t_nurse = math.inf
            if not pump.air and line.v_bag > 0.0:
                pump.resume()
                info["restarts"] = info.get("restarts", 0) + 1
            elif end_action == "flush" and not flushed and not pump.air and line.mode == "run":
                line.new_bag(p["flush_mL"] * ML, 0.0)
                flushed = True
                info["flush_done"] = True
                pump.air = False
                pump.start(p["flush_mL"])
            else:
                # air has reached the pump (or the bag is empty and nothing follows): the person stops here.
                # Removing the air from the set and going on is not modelled, so a flush is too late.
                if end_action == "flush" and not flushed:
                    info["flush_too_late"] = True
                if pump.air:
                    info["ended_on_air_alarm"] = True
                pump.stop()
                line.close()
                info["t_clamped_s"] = t
                done_at = t + 30.0
        # a person answers the alarm of a device that has closed its valve
        if t >= t_nurse:
            t_nurse = math.inf
            alarm_closed = False
            if line.v_bag > 0.0:
                # not the end of the bag: the person restarts the device
                valve_x = valve_target = restart_valve()
                device.start(t, target_dpm, valve_x)
                info["restarts"] = info.get("restarts", 0) + 1
            elif end_action == "flush" and not flushed and line.mode in ("run", "vented"):
                line.new_bag(p["flush_mL"] * ML, 0.0)
                flushed = True
                info["flush_done"] = True
                valve_x = valve_target = restart_valve()
                device.start(t, target_dpm, valve_x)
            else:
                line.close()
                info["t_clamped_s"] = t
                done_at = t + 30.0
        if device is not None and valve_x != valve_target and not alarm_closed:
            step = valve_speed * dt
            valve_x = valve_target if abs(valve_target - valve_x) <= step else valve_x + math.copysign(step, valve_target - valve_x)
            line.set_valve_position(valve_x, x_occ)
        if valve_x > x_occ and not alarm_closed:
            x_last_open = valve_x
        # nurse check of a line without a controller
        if t >= next_check:
            next_check += check_s
            if device is None and pump is None and not line.reg.closed and line.mode == "run" and line.v_bag > 0.0:
                _set_rate(line, env, target_dpm * (1.0 + check_sd * rng.standard_normal()),
                          reset_creep=float(p.get("reset_creep_on_check", 1.0)), only_if_reachable=True)
        # end of the bag
        if line.t_bag_empty is not None and t_act == math.inf and info["t_clamped_s"] is None:
            info["t_bag_empty_s"] = line.t_bag_empty
            if info["t_first_bag_empty_s"] is None:
                info["t_first_bag_empty_s"] = line.t_bag_empty
            if (end_action != "leave" or flushed) and t_nurse == math.inf and not alarm_closed and pump is None:
                t_act = line.t_bag_empty + end_delay
        if t >= t_act and t_nurse < math.inf:
            t_act = math.inf            # the device has alarmed and closed in the meantime: handled above
        if t >= t_act:
            t_act = math.inf
            if end_action == "flush" and not flushed and line.mode in ("run", "vented"):
                line.new_bag(p["flush_mL"] * ML, 0.0)
                flushed = True
                info["flush_done"] = True
                if pump is not None:
                    pump.start(p["flush_mL"])
            else:
                if end_action == "flush" and not flushed:
                    info["flush_too_late"] = True
                line.close()
                if pump is not None:
                    pump.stop()
                info["t_clamped_s"] = t
                done_at = t + 30.0
        if line.mode == "held" and done_at == math.inf and (pump is None or t_nurse == math.inf):
            done_at = t + 30.0
        line.step(dt, env)

    a = np.array(rec, dtype=float)
    e = np.array(rec_est, dtype=float)
    est, k = {}, 0
    for d in reporters:
        name = d.name
        while name in est:
            name += "_2"
        est[name] = {"v": e[:, k], "q": e[:, k + 1]}
        k += 2
    if pump is not None:
        est["pump_display"] = {"v": e[:, k], "q": e[:, k + 1]}
        info["pump_counted_mL"] = pump.v_counted / ML
        if pump.air and end_action == "flush" and not flushed:
            info["flush_too_late"] = True
    info["source"] = "pump" if pump is not None else "gravity"
    info["set_liquid_end_mL"] = {k: v / ML for k, v in line.set_liquid().items()}
    info.update({"mode_end": line.mode, "front_m": line.s_front, "v_reflux_end_mL": line.v_reflux / ML,
                 "v_reflux_max_mL": line.v_reflux_max / ML,
                 "flooded": line.flooded, "steps_not_converged": line.n_not_converged})
    return Result(t=a[:, 0], v_del=a[:, 1] / ML, m_del=a[:, 2], v_dripped=a[:, 3] / ML, n_drops=a[:, 4],
                  n_detected=a[:, 5], q_can=a[:, 6] / MLH, q_drip=a[:, 7] / MLH, p_ven=a[:, 8] / 133.322,
                  valve_mm=a[:, 9], gap_um=a[:, 10] * 1e6, drop_times=np.array(line.drop_times),
                  drop_vols=np.array(line.drop_vols) / ML, balance=line.balance(), info=info, alarms=alarms,
                  est=est, hook_g=e[:, -1] if hook is not None else None)
