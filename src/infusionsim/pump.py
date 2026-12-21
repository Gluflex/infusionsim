"""Volumetric (peristaltic) infusion pump as the flow source of the line.

The pump sits on the tube where the regulator of a gravity line would be (parameter reg_pos_m). Upstream of it
are the bag, the drip chamber and tube segment 1, downstream the elastic tube segment 2, the cannula and the vein.
While it runs, the mechanism moves liquid at

    q = rate_set * (1 + bias) * (1 + k_in min(p_in - p_in_ref, 0)) * (1 - k_out (p_out - p_out_ref))
        * (1 + wear_per_h * hours run) * waveform(phase) * fill(p_in)

(the manuals state a loss of rate when the container hangs lower than the reference height and none when it hangs
higher, so the inlet term acts only below the reference)

and when it is stopped the tube is squeezed shut (no free flow). The waveform is one pump cycle of volume
cycle_uL: no forward flow for the fraction pause_frac of the cycle, constant flow for the rest. fill(p_in) falls
from 1 to 0 as the inlet pressure falls below the upstream alarm pressure (the tube no longer refills).

What the pump senses: the pressure at its outlet (downstream occlusion alarm), the pressure at its inlet (upstream
occlusion alarm), air arriving at its air detector, and its own count of the volume moved (rate_set x running
time, which is what the display shows). When the volume to be infused is reached it changes to the keep-vein-open
rate and raises "infusion_complete". Every other alarm stops the pump until a person restarts it.

All parameter values, sources and labels are in data/overlay_pump.yaml. Equations in docs/model.md.
"""
from __future__ import annotations

import math

ML = 1e-6
MLH = 1e-6 / 3600.0
STOP_ALARMS = ("occlusion_downstream", "occlusion_upstream", "air_in_line")


class VolumetricPump:
    def __init__(self, p: dict):
        self.rate_set = p["rate_mLh"] * MLH
        self.bias = p["pump_bias"]
        self.k_in = p["pump_inlet_coeff_per_kPa"] * 1e-3
        self.p_in_ref = p["pump_inlet_ref_kPa"] * 1e3
        self.k_out = p["pump_outlet_coeff_per_kPa"] * 1e-3
        self.p_out_ref = p["pump_outlet_ref_kPa"] * 1e3
        self.wear = p["pump_wear_per_h"]
        self.v_cycle = p["pump_cycle_uL"] * 1e-9
        self.pause = min(max(p["pump_cycle_pause_frac"], 0.0), 0.9)
        self.p_occ = p["pump_occl_alarm_kPa"] * 1e3
        self.t_occ = p["pump_occl_confirm_s"]
        self.p_up = p["pump_upstream_alarm_kPa"] * 1e3
        self.dp_fill = p["pump_fill_range_kPa"] * 1e3
        self.kvo = min(p["pump_kvo_mLh"] * MLH, self.rate_set)
        self.relief = p["pump_occl_relief_frac"]
        # A pump without a pressure sensor on that side never raises that alarm and keeps turning.
        self.has_p_down = bool(p.get("pump_downstream_sensor", 1))
        self.has_p_up = bool(p.get("pump_upstream_sensor", 1))
        self.state = "stopped"          # run | kvo | stopped
        self.vtbi = math.inf
        self.v_counted = 0.0            # m3, what the display shows as infused (all programs so far)
        self.v_program = 0.0            # m3, counted in the present program
        self.t_run = 0.0                # s of running in total (wear)
        self.phase = 0.0
        self.air = False                # air has reached the air detector
        self._t_over = None
        self._t_under = None
        self.q_mean = 0.0               # m3/s, mean flow of the mechanism now (without the waveform)
        self.new_alarms: list[str] = []
        self.last_alarm: str | None = None
        self._fresh = False             # the pressures seen by sense() belong to the present run of the pump

    # ------------------------------------------------------------------ handling
    def start(self, vtbi_mL: float | None = None) -> None:
        """Start a program: the set rate until vtbi_mL has been counted (None or inf: until an alarm)."""
        self.vtbi = math.inf if vtbi_mL is None else vtbi_mL * ML
        self.v_program = 0.0
        self.state = "run"
        self._t_over = self._t_under = None
        self._fresh = False

    def resume(self) -> None:
        """A person restarts the pump after an alarm. The program continues."""
        if self.air:
            return
        self.state = "kvo" if self.v_program >= self.vtbi else "run"
        self._t_over = self._t_under = None
        self._fresh = False

    def stop(self) -> None:
        self.state = "stopped"
        self.q_mean = 0.0

    @property
    def running(self) -> bool:
        return self.state != "stopped"

    # ------------------------------------------------------------------ one time step
    def rate(self, p_in: float, p_out: float) -> float:
        """Mean flow over a pump cycle at these pressures (m3/s). Changes nothing; it never falls when p_in rises."""
        if self.state == "stopped":
            return 0.0
        q_nom = self.rate_set if self.state == "run" else self.kvo
        fill = min(max((p_in - (self.p_up - self.dp_fill)) / self.dp_fill, 0.0), 1.0)
        q = (q_nom * (1.0 + self.bias) * (1.0 + self.k_in * min(p_in - self.p_in_ref, 0.0))
             * (1.0 - self.k_out * (p_out - self.p_out_ref)) * (1.0 + self.wear * self.t_run / 3600.0) * fill)
        return max(q, 0.0)

    def flow(self, dt: float, p_in: float, p_out: float) -> float:
        """Flow of the mechanism over the next dt (m3/s). Advances the cycle and the volume count."""
        if self.state == "stopped":
            self.q_mean = 0.0
            return 0.0
        self._fresh = True
        q_nom = self.rate_set if self.state == "run" else self.kvo
        q = self.rate(p_in, p_out)
        self.q_mean = q
        self.t_run += dt
        self.v_counted += q_nom * dt
        self.v_program += q_nom * dt
        if self.state == "run" and self.v_program >= self.vtbi:
            self.state = "kvo"
            self._alarm("infusion_complete")
        if self.pause <= 0.0 or self.v_cycle <= 0.0:
            return q
        # share of this step that falls into the delivering part of the cycle
        d_phase = q * dt / self.v_cycle
        a, b = self.phase, self.phase + d_phase
        self.phase = b % 1.0
        on = _overlap(a, b, self.pause)
        return q * on / d_phase / (1.0 - self.pause) if d_phase > 0.0 else 0.0

    def sense(self, t: float, p_in: float, p_out: float) -> None:
        """Pressure and air monitoring. Raises alarms into new_alarms and stops the pump."""
        if self.state == "stopped" or not self._fresh:
            return
        if self.air:
            self._stop_with("air_in_line")
            return
        if self.has_p_down and p_out > self.p_occ:
            if self._t_over is None:
                self._t_over = t
            if t - self._t_over >= self.t_occ:
                self._stop_with("occlusion_downstream")
                return
        else:
            self._t_over = None
        if self.has_p_up and p_in < self.p_up:
            if self._t_under is None:
                self._t_under = t
            if t - self._t_under >= self.t_occ:
                self._stop_with("occlusion_upstream")
        else:
            self._t_under = None

    def _alarm(self, name: str) -> None:
        self.new_alarms.append(name)
        self.last_alarm = name

    def _stop_with(self, name: str) -> None:
        self._alarm(name)
        self.stop()

    def poll(self) -> list[str]:
        out, self.new_alarms = self.new_alarms, []
        return out


def _overlap(a: float, b: float, pause: float) -> float:
    """Length of [a, b] (in cycles, b >= a) that lies in the delivering part [pause, 1) of each cycle."""
    def cum(x: float) -> float:
        n = math.floor(x)
        return n * (1.0 - pause) + max(x - n - pause, 0.0)
    return cum(b) - cum(a)
