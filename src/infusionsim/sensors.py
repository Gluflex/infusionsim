"""Weighing sensor: the load on the hook that carries the bag, and a load cell that reads it.

True load on the hook (all in grams, 1 g = the weight of 1 g):

    load = [ bag (empty) + spike and drip chamber + clip-on device
             + liquid in the bag, the spike, the chamber pool and the pendant drop
             + tube that hangs from the chamber: (mass per metre, filled) x supported length ]
           x (1 - theta0^2 cos(2 w t))          pendulum motion of the bag, amplitude theta0, w = sqrt(g / L)
           + pull on the line / g

Supported length of tube: the tube path of the line model is two vertical legs, down from the chamber to the lowest
point and up to the cannula site. The hook carries the down leg, the arm carries the up leg. So raising the arm,
moving the patient or the bag changes the load without any liquid being infused. With a pump the tube is clamped
in the pump, and the hook carries the piece between the chamber and the pump only. Tube taken off the hook (lying
on the bed, disturbance kind tube_off_hook) is subtracted.

Pendulum term: for a point mass on a string swinging with a small amplitude theta0 the vertical force on the
support is m g (1 - theta0^2 cos(2 w t)): it oscillates at twice the pendulum frequency and its mean is unchanged.

Load cell reading:

    reading = (load + creep) x (1 + gain_error + span_tc (T - T0)) + zero_tc (T - T0) + drift + noise

creep relaxes towards creep_frac x load with the time constant creep_tau, drift is a random walk, noise is white
per reading, and the result is rounded to the resolution. Parameter values, sources and labels:
data/overlay_load_cell.yaml.
"""
from __future__ import annotations

import math

import numpy as np

from .fluids import G


class HookLoad:
    """True load on the hook for a line model and its surroundings."""

    def __init__(self, p: dict, line):
        self.line = line
        r_i = 0.5 * p["tube_id_mm"] * 1e-3
        r_o = 0.5 * p["tube_od_mm"] * 1e-3
        self.wall_kg_m = p["tube_wall_density_kg_m3"] * math.pi * (r_o ** 2 - r_i ** 2)
        self.area = math.pi * r_i ** 2
        self.hardware_g = p["bag_empty_g"] + p["set_upper_g"] + p.get("clip_device_g", 0.0)
        self.omega = math.sqrt(G / p["bag_pendulum_len_m"])

    def tube_kg_m(self) -> float:
        return self.wall_kg_m + self.line.rho * self.area

    def supported_tube_m(self, env) -> float:
        line = self.line
        length = line.l1 if line.pump is not None else line.l_down
        return max(length - env.tube_off_hook, 0.0)

    def value(self, t: float, env) -> float:
        line = self.line
        # line.v_liq is all liquid between the spike and the chamber outlet, the pendant drop included
        liquid = line.rho * (line.v_bag + max(line.v_spike - line.supply_air, 0.0) + line.v_liq)
        l_sup = self.supported_tube_m(env)
        l_air = min(line.s_front, l_sup) if line.mode in ("drain", "held") else 0.0
        tube = self.wall_kg_m * l_sup + line.rho * self.area * (l_sup - l_air)
        static = self.hardware_g + 1e3 * (liquid + tube)
        if env.swing_deg > 0.0:
            th = math.radians(env.swing_deg)
            static *= 1.0 - th * th * math.cos(2.0 * self.omega * t)
        return static + 1e3 * env.hook_force / G


class LoadCell:
    """Strain gauge load cell with its amplifier, read once per call."""

    def __init__(self, p: dict, seed: int = 0):
        self.rng = np.random.default_rng(seed + 104729)
        self.noise = p["lc_noise_g"]
        self.creep_frac = p["lc_creep_frac"]
        self.creep_tau = p["lc_creep_tau_min"] * 60.0
        self.zero_tc = p["lc_zero_tc_g_K"]
        self.span_tc = p["lc_span_tc_per_K"]
        self.gain_err = p["lc_gain_error"]
        self.drift = p["lc_drift_g_sqrt_h"]
        self.res = p["lc_resolution_g"]
        self.hang_s = p["lc_hang_before_start_min"] * 60.0
        self.t0 = None
        self.temp0 = None
        self._creep = None
        self._walk = 0.0
        self._t = None

    def read(self, t: float, load_g: float, temp_c: float) -> float:
        if self._t is None:
            # the bag has been hanging for hang_s when the infusion starts: part of the creep has happened
            self._t, self.temp0 = t, temp_c
            self._creep = self.creep_frac * load_g * (1.0 - math.exp(-self.hang_s / self.creep_tau))
        dt = t - self._t
        self._t = t
        if dt > 0.0:
            self._creep += (self.creep_frac * load_g - self._creep) * (1.0 - math.exp(-dt / self.creep_tau))
            self._walk += self.drift * math.sqrt(dt / 3600.0) * self.rng.standard_normal()
        d_temp = temp_c - self.temp0
        x = ((load_g + self._creep) * (1.0 + self.gain_err + self.span_tc * d_temp) + self.zero_tc * d_temp
             + self._walk + self.noise * self.rng.standard_normal())
        return round(x / self.res) * self.res if self.res > 0.0 else x
