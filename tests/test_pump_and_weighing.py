"""Checks of the pump as a flow source, the hook load, the load cell and the devices that weigh the bag."""
import math

import numpy as np
import pytest

from infusionsim.devices import DropWeightCalibrator, LoadCellMonitor, Observation, make_device
from infusionsim.line import ML, Env, GravityLine
from infusionsim.patient import Event
from infusionsim.pump import VolumetricPump, _overlap
from infusionsim.scenario import make_params
from infusionsim.sensors import HookLoad, LoadCell
from infusionsim.sim import run

PUMP_FILES = ("params_base", "overlay_pump")
FAST = {"bag_nominal_mL": 20.0, "bag_overfill_mL": 4.0, "additive_mL": 0.0, "rate_mLh": 60.0, "tube_len_m": 1.2,
        "end_action": "clamp"}
IDEAL_PUMP = {"pump_bias": 0.0, "pump_wear_per_h": 0.0, "pump_inlet_coeff_per_kPa": 0.0, "pump_outlet_coeff_per_kPa": 0.0}


def pump_params(**over):
    return make_params(PUMP_FILES, overrides={**FAST, **over}).nominal()


def test_pump_cycle_delivers_the_mean_flow():
    assert _overlap(0.0, 1.0, 0.25) == pytest.approx(0.75)
    assert _overlap(0.1, 0.2, 0.25) == pytest.approx(0.0)
    assert _overlap(0.9, 2.1, 0.25) == pytest.approx(0.1 + 0.75)
    p = pump_params(**IDEAL_PUMP)
    pump = VolumetricPump(p)
    pump.start(None)
    v = sum(pump.flow(0.1, p["pump_inlet_ref_kPa"] * 1e3, 0.0) * 0.1 for _ in range(36000))
    assert v / ML == pytest.approx(60.0, rel=2e-3)          # 60 mL/h for one hour
    assert pump.v_counted / ML == pytest.approx(60.0, rel=1e-9)


def test_pump_holds_the_rate_and_the_drug_adds_up():
    p = pump_params(**IDEAL_PUMP, pump_vtbi_rule="until_empty")
    r = run(p, seed=1)
    assert r.info["source"] == "pump"
    assert r.at(600.0, "v_del") == pytest.approx(10.0, rel=0.01)        # 60 mL/h for 10 min
    assert r.est["pump_display"]["v"][-1] == pytest.approx(r.v_del[-1], rel=0.01)
    assert r.balance["sum"] == pytest.approx(p["dose"], rel=1e-9)
    assert any(a == "pump_air_in_line" for _, a in r.alarms)            # the bag ran empty


def test_pump_bias_and_arm_height_do_what_they_should():
    r0 = run(pump_params(**IDEAL_PUMP), seed=1, t_max_s=900.0)
    r1 = run(pump_params(**{**IDEAL_PUMP, "pump_bias": -0.05}), seed=1, t_max_s=900.0)
    assert r1.at(800.0, "v_del") / r0.at(800.0, "v_del") == pytest.approx(0.95, abs=0.003)
    ev = [Event("site_height", 120.0, 0.4, rise=2.0, hold=2000.0, fall=2.0)]
    r2 = run(pump_params(**IDEAL_PUMP), events=ev, seed=1, t_max_s=900.0)
    assert r2.at(800.0, "v_del") / r0.at(800.0, "v_del") == pytest.approx(1.0, abs=0.005)   # a gravity line would slow down


def test_pump_stops_at_the_programmed_volume_and_goes_to_kvo():
    p = pump_params(**IDEAL_PUMP, pump_vtbi_rule="nominal", bag_nominal_mL=10.0, bag_overfill_mL=30.0, end_action="leave",
                    pump_kvo_mLh=3.0)
    r = run(p, seed=1, t_max_s=1500.0, dt_out=5.0)
    t_done = [t for t, a in r.alarms if a == "pump_infusion_complete"]
    assert len(t_done) == 1 and t_done[0] == pytest.approx(600.0, abs=2.0)
    q_after = (r.at(1400.0, "v_del") - r.at(900.0, "v_del")) * 3600.0 / 500.0
    assert q_after == pytest.approx(3.0, rel=0.05)           # 500 s holds eight pump cycles and a part of one
    assert r.balance["bag"] > 0.3 * p["dose"]                # the rest of the dose is still in the bag


def test_downstream_occlusion_alarm_and_bolus():
    over = {**IDEAL_PUMP, "rate_mLh": 25.0, "bag_nominal_mL": 100.0, "bag_overfill_mL": 10.0, "pump_occl_relief_frac": 0.0,
            "pump_occl_alarm_kPa": 30.1, "alarm_response_min": 60.0, "tube_len_m": 2.7}
    ev = [Event("kink", 300.0, math.inf, rise=0.05, hold=300.0, fall=0.05)]
    r = run(pump_params(**over), events=ev, seed=1, t_max_s=800.0, dt_out=1.0)
    t_al = [t for t, a in r.alarms if a == "pump_occlusion_downstream"]
    assert len(t_al) == 1 and 27.0 < t_al[0] - 300.0 < 40.0          # the manual states 33 s at 226 mmHg
    bolus = r.at(700.0, "v_del") - r.at(590.0, "v_del")
    assert 0.1 < bolus < 0.4                                         # the stored volume comes out when the kink opens
    r2 = run(pump_params(**{**over, "pump_occl_relief_frac": 0.8}), events=ev, seed=1, t_max_s=800.0, dt_out=1.0)
    bolus2 = r2.at(700.0, "v_del") - r2.at(590.0, "v_del")
    assert bolus2 == pytest.approx(0.2 * bolus, rel=0.25)


def test_upstream_occlusion_alarm_and_restart():
    over = {**IDEAL_PUMP, "rate_mLh": 100.0, "bag_nominal_mL": 100.0, "bag_overfill_mL": 10.0, "alarm_response_min": 2.0}
    ev = [Event("kink_upstream", 120.0, math.inf, rise=0.05, hold=60.0, fall=0.05)]
    r = run(pump_params(**over), events=ev, seed=1, t_max_s=900.0)
    names = [a for _, a in r.alarms]
    assert names.count("pump_occlusion_upstream") == 1
    assert r.info.get("restarts", 0) == 1
    assert r.at(880.0, "v_del") > r.at(400.0, "v_del") + 10.0        # it runs again after the restart


def test_pump_takes_monitors_only():
    with pytest.raises(ValueError):
        run(pump_params(), device={"type": "drop_rate_controller"}, t_max_s=10.0)


def test_hook_load_follows_the_liquid_and_the_tube():
    mons = [{"type": "load_cell_monitor"}]
    p = make_params(overrides=FAST, monitors=mons).nominal()
    line = GravityLine(p, seed=1)
    env = Env(z_bag=p["z_bag_m"], z_site=p["z_site_m"])
    line.prepare(env, 24.0 * ML, 1.0)
    hook = HookLoad(p, line)
    w0 = hook.value(0.0, env)
    line.v_bag -= 1.0 * ML
    assert w0 - hook.value(0.0, env) == pytest.approx(line.rho * 1e-3, rel=1e-9)     # 1 mL of fluid in grams
    line.v_bag += 1.0 * ML
    # raising the cannula site by 0.2 m takes 0.1 m of tube off the hook
    env2 = Env(z_bag=p["z_bag_m"], z_site=p["z_site_m"] + 0.2)
    line._geometry(env2)
    assert w0 - hook.value(0.0, env2) == pytest.approx(0.1 * hook.tube_kg_m() * 1e3, rel=1e-6)
    line._geometry(env)
    env.hook_force = 1.0
    assert hook.value(0.0, env) - w0 == pytest.approx(1000.0 / 9.80665, rel=1e-9)
    env.hook_force, env.swing_deg = 0.0, 10.0
    th = math.radians(10.0)
    vals = [hook.value(t, env) for t in np.linspace(0.0, 2.0, 2001)]
    assert max(vals) == pytest.approx(w0 * (1 + th * th), rel=1e-4)
    assert np.mean(vals) == pytest.approx(w0, rel=2e-3)              # the swing does not change the mean


def test_load_cell_is_exact_without_its_errors():
    p = make_params(monitors=[{"type": "load_cell_monitor"}]).nominal()
    for k in ("lc_noise_g", "lc_creep_frac", "lc_zero_tc_g_K", "lc_span_tc_per_K", "lc_gain_error", "lc_drift_g_sqrt_h"):
        p[k] = 0.0
    cell = LoadCell(p, seed=1)
    assert cell.read(0.0, 150.0, 25.0) == pytest.approx(150.0, abs=1e-3)
    assert cell.read(10.0, 149.0, 30.0) == pytest.approx(149.0, abs=1e-3)
    p["lc_zero_tc_g_K"] = 0.1
    cell = LoadCell(p, seed=1)
    cell.read(0.0, 150.0, 25.0)
    assert cell.read(10.0, 150.0, 30.0) == pytest.approx(150.5, abs=1e-3)


def test_weight_monitor_removes_a_jump_but_not_a_slow_change():
    def feed(mon, w_of_t, t_end):
        t = 0.0
        while t < t_end:
            mon.step(Observation(t, [], math.nan, w_of_t(t)))
            t += 0.1
    rate = 25.0 / 3600.0                       # g/s at density 1
    jump = LoadCellMonitor()
    feed(jump, lambda t: 150.0 - rate * t - (2.0 if t > 300.0 else 0.0), 600.0)
    assert jump.volume_mL == pytest.approx(rate * 600.0, abs=0.1)       # the 2 g jump is taken out
    slow = LoadCellMonitor()
    feed(slow, lambda t: 150.0 - rate * t - 2.0 * min(max((t - 300.0) / 120.0, 0.0), 1.0), 600.0)
    assert slow.volume_mL == pytest.approx(rate * 600.0 + 2.0, abs=0.1)  # 2 g over 2 min looks like infusion


def test_calibrator_finds_the_drop_volume_and_absorbs_missed_drops():
    def feed(cal, drop_mL, miss_every=0):
        w, t, k = 150.0, 0.0, 0
        t_drop = drop_mL / (25.0 / 3600.0)
        nxt = t_drop
        while t < 3600.0:
            drops = []
            if t >= nxt:
                nxt += t_drop
                k += 1
                if not (miss_every and k % miss_every == 0):
                    drops = [t]
            cal.step(Observation(t, drops, math.nan, w))
            w -= 25.0 / 3600.0 * 0.1
            t += 0.1
        return k
    cal = DropWeightCalibrator(0.050)
    feed(cal, 0.055)
    assert cal.v_hat == pytest.approx(0.055, rel=0.01)
    assert cal.volume_mL == pytest.approx(25.0, rel=0.01)
    cal = DropWeightCalibrator(0.050)
    feed(cal, 0.055, miss_every=10)                    # every tenth drop is not seen
    assert cal.v_hat == pytest.approx(0.055 / 0.9, rel=0.02)
    assert cal.volume_mL == pytest.approx(25.0, rel=0.015)


def test_monitors_watch_the_same_run_and_the_fused_one_corrects_the_drop_volume():
    mons = [{"type": "monitor", "name": "drops"}, {"type": "load_cell_monitor", "name": "weight"},
            {"type": "fused_monitor", "name": "fused"}]
    over = {"bag_nominal_mL": 200.0, "bag_overfill_mL": 10.0, "additive_mL": 0.0, "rate_mLh": 60.0, "check_interval_min": 0.0,
            "end_action": "clamp", "drop_vol_uL": 56.0, "drop_rate_slope": 0.0}
    p = make_params(overrides=over, monitors=mons).nominal()
    assert "lc_noise_g" in p                                 # the load cell overlay was loaded
    r = run(p, seed=2, monitors=mons, t_max_s=2400.0)
    v = r.at(2400.0, "v_del")
    err = {k: float(np.interp(2400.0, r.t, e["v"])) / v - 1.0 for k, e in r.est.items()}
    assert err["drops"] == pytest.approx(50.0 / 56.0 - 1.0, abs=0.01)      # the count reads 11 % low
    assert abs(err["weight"]) < 0.008                         # density the device does not know, creep of the cell
    assert abs(err["fused"]) < 0.02
    assert r.hook_g[0] - r.hook_g[-1] == pytest.approx(v * 1.0046, rel=0.02)


def test_weight_calibrated_controller_holds_the_volume_rate():
    over = {"bag_nominal_mL": 200.0, "bag_overfill_mL": 10.0, "additive_mL": 0.0, "rate_mLh": 60.0, "end_action": "clamp",
            "drop_vol_uL": 56.0, "drop_rate_slope": 0.0}
    out = {}
    for kind in ("drop_rate_controller", "weight_calibrated_controller"):
        dev = {"type": kind}
        p = make_params(overrides=over, device=dev).nominal()
        r = run(p, device=dev, seed=2, t_max_s=2400.0)
        out[kind] = (r.at(2400.0, "v_del") - r.at(1200.0, "v_del")) * 3.0        # mL/h over the second 20 min
    assert out["drop_rate_controller"] == pytest.approx(60.0 * 56.0 / 50.0, rel=0.04)   # about 12 % too much
    assert out["weight_calibrated_controller"] == pytest.approx(60.0, rel=0.02)


def test_named_devices_keep_their_names():
    d = make_device({"type": "load_cell_monitor", "name": "scale", "rate_window_s": 60.0})
    assert d.name == "scale" and d.rate_window_s == 60.0 and d.passive and d.uses_load_cell


# ---- added after the independent review of 21.12.2026 (docs/review_findings.md, review R2)
def _feed(mon, w_of_t, t_end, noise=0.0, seed=0):
    rng = np.random.default_rng(seed)
    t = 0.0
    while t < t_end:
        mon.step(Observation(t, [], math.nan, w_of_t(t) + noise * rng.standard_normal()))
        t += 0.1


@pytest.mark.parametrize("rate_mLh", [25.0, 600.0, 1000.0, 3000.0])
def test_weight_monitor_sees_every_flow_rate(rate_mLh):
    g_s = rate_mLh / 3600.0
    mon = LoadCellMonitor()
    _feed(mon, lambda t: 900.0 - g_s * t, 600.0, noise=0.03)
    assert mon.volume_mL == pytest.approx(g_s * (600.0 - 2.5), rel=0.005, abs=0.05)
    assert mon.rate_mLh == pytest.approx(rate_mLh, rel=0.02)


def test_weight_monitor_sees_free_flow_that_starts_during_the_run():
    slow, fast = 25.0 / 3600.0, 900.0 / 3600.0
    mon = LoadCellMonitor()
    _feed(mon, lambda t: 500.0 - slow * min(t, 300.0) - fast * max(t - 300.0, 0.0), 900.0, noise=0.03)
    # the reading is about 1.5 s behind: one median per second, and the open second is not counted yet
    assert mon.volume_mL == pytest.approx(slow * 300.0 + fast * (600.0 - 1.5), abs=0.2)


def test_weight_monitor_is_not_biased_by_noise():
    g_s = 5.0 / 3600.0
    err = []
    for seed in range(4):
        mon = LoadCellMonitor()
        _feed(mon, lambda t: 150.0 - g_s * t, 3600.0, noise=0.10, seed=seed)
        err.append(mon.volume_mL - g_s * 3600.0)
    assert abs(np.mean(err)) < 0.1 and max(abs(e) for e in err) < 0.2       # mL, at 5 mL of true volume


def test_weight_monitor_removes_a_tug_and_a_jump_with_noise():
    g_s = 25.0 / 3600.0
    mon = LoadCellMonitor()
    _feed(mon, lambda t: 150.0 - g_s * t + (100.0 if 200.0 < t < 203.0 else 0.0) - (2.0 if t > 400.0 else 0.0),
          600.0, noise=0.03)
    assert mon.volume_mL == pytest.approx(g_s * 600.0, abs=0.15)
    assert mon.n_rejected >= 3


def test_true_hook_load_does_not_react_to_a_falling_drop():
    p = make_params(overrides={"rate_mLh": 25.0}, monitors=[{"type": "load_cell_monitor"}]).nominal()
    rec, hook = [], {}

    def out(t, line, env, state):
        h = hook.setdefault("h", HookLoad(p, line))
        rec.append((t, h.value(t, env), len(line.drop_times), line.v_del, line.rho))

    run(p, seed=1, t_max_s=900.0, dt_out=0.1, on_output=out)
    a = np.array([r for r in rec if r[0] > 300.0])
    d, drop = np.diff(a[:, 1]), np.diff(a[:, 2]) > 0
    assert drop.sum() > 20
    assert abs(np.mean(d[drop]) - np.mean(d[~drop])) < 0.002         # g; one drop weighs about 0.05 g
    # what leaves the hook is what passes the cannula (grams from m3)
    assert a[0, 1] - a[-1, 1] == pytest.approx((a[-1, 3] - a[0, 3]) * a[0, 4] * 1e3, rel=0.01)


def test_pump_conserves_the_liquid():
    over = {**IDEAL_PUMP, "rate_mLh": 100.0, "bag_nominal_mL": 100.0, "bag_overfill_mL": 10.0, "alarm_response_min": 1.0}
    ev = [Event("kink", 100.0, math.inf, rise=0.05, hold=120.0, fall=0.05),
          Event("kink_upstream", 400.0, 1e12, rise=1.0, hold=60.0, fall=1.0)]
    tot = []
    r = run(pump_params(**over), events=ev, seed=1, t_max_s=700.0, dt_out=1.0,
            on_output=lambda t, line, env, st: tot.append(line.liquid_volume()) if line.mode in ("run", "vented") else None)
    assert "pump_occlusion_downstream" in [a for _, a in r.alarms]
    assert len(tot) > 600 and max(tot) - min(tot) < 1e-11            # m3, that is 0.01 microlitre


def test_partly_blocked_inlet_gives_a_steady_pressure_and_the_alarm():
    over = {**IDEAL_PUMP, "rate_mLh": 100.0, "bag_nominal_mL": 100.0, "bag_overfill_mL": 10.0, "alarm_response_min": 60.0}
    ev = [Event("kink_upstream", 120.0, 1e12, rise=1.0, hold=600.0, fall=1.0)]
    r = run(pump_params(**over), events=ev, seed=1, t_max_s=400.0, dt_out=1.0)
    assert [a for _, a in r.alarms].count("pump_occlusion_upstream") == 1
    # a restriction the pump can still draw through: full rate, no alarm
    ev = [Event("kink_upstream", 120.0, 2e11, rise=1.0, hold=600.0, fall=1.0)]
    r = run(pump_params(**over), events=ev, seed=1, t_max_s=600.0, dt_out=1.0)
    assert not r.alarms
    assert (r.at(580.0, "v_del") - r.at(220.0, "v_del")) * 10.0 == pytest.approx(100.0, rel=0.03)
