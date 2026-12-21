"""Virtual patient and surroundings: time courses of what disturbs the line.

A disturbance is an Event: one input of the line, a magnitude and a time course (ramp up, hold, ramp down,
optionally repeated). The named disturbances with their magnitudes, sources and labels are in
data/disturbances.yaml. Rows labelled estimate have no measured magnitude behind them.

Venous pressure at the cannula tip:

    p_site = max(p_collapse, p_ven_heart + rho_blood g (z_heart - z_site) + sum of venous events)

then raised to the floor that a cuff or tourniquet proximal to the site imposes.
"""
from __future__ import annotations

import math
from collections.abc import Iterable
from dataclasses import dataclass
from importlib import resources

import yaml

from .fluids import MMHG, RHO_BLOOD, G
from .line import Env

KINDS = ("site_height", "patient_height", "bag_height", "venous_pressure", "venous_floor", "site_occlusion",
         "kink", "temperature", "tilt", "infiltration", "kink_upstream", "hook_force", "bag_swing", "tube_off_hook")


@dataclass
class Event:
    kind: str
    t0: float                 # s, start of the ramp up
    magnitude: float          # unit depends on kind: m, mmHg, factor, Pa s/m3, K, degrees, N
    rise: float = 0.0         # s
    hold: float = 0.0         # s
    fall: float = 0.0         # s
    repeats: int = 1
    period: float = 0.0       # s, start to start, when repeats > 1
    name: str = ""
    label: str = "estimate"
    source: str = ""

    def __post_init__(self) -> None:
        if self.kind not in KINDS:
            raise ValueError(f"unknown disturbance kind '{self.kind}', expected one of {KINDS}")
        self._len = self.rise + self.hold + self.fall
        self.t_end = self.t0 + (self.repeats - 1) * self.period + self._len

    def level(self, t: float) -> float:
        """Fraction of the magnitude that acts at time t (0 to 1)."""
        if t < self.t0 or t > self.t_end:
            return 0.0
        x = t - self.t0
        if self.repeats > 1 and self.period > 0.0:
            x -= min(int(x // self.period), self.repeats - 1) * self.period
        if x < self.rise:
            return x / self.rise
        x -= self.rise
        if x <= self.hold:
            return 1.0
        x -= self.hold
        return max(1.0 - x / self.fall, 0.0) if self.fall > 0.0 else 0.0


def load_disturbances() -> dict:
    """The library of named disturbances (magnitudes, time courses, sources, labels)."""
    with resources.files("infusionsim").joinpath("data/disturbances.yaml").open("r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def make_event(name: str, t0: float, library: dict | None = None, **override) -> Event:
    """An Event from the library, starting at t0. Keyword arguments replace library values."""
    lib = library if library is not None else load_disturbances()
    spec = dict(lib[name])
    spec.update(override)
    keys = ("kind", "magnitude", "rise", "hold", "fall", "repeats", "period", "label", "source")
    return Event(t0=t0, name=name, **{k: spec[k] for k in keys if k in spec})


class Patient:
    """Produces the Env for each instant from a resting state and a list of events."""

    def __init__(self, z_bag: float, z_site: float, z_heart: float, pvp_heart_mmHg: float,
                 p_collapse_mmHg: float = 0.0, temp_c: float = 25.0, events: Iterable[Event] = ()):
        self.z_bag0, self.z_site0, self.z_heart0 = z_bag, z_site, z_heart
        self.pvp = pvp_heart_mmHg * MMHG
        self.p_coll = p_collapse_mmHg * MMHG
        self.temp0 = temp_c
        self.events = sorted(events, key=lambda e: e.t0)
        self._env = Env()
        self._quiet_until = -1.0
        self._set(0.0, [])

    @classmethod
    def from_params(cls, p: dict, events: Iterable[Event] = ()) -> Patient:
        return cls(p["z_bag_m"], p["z_site_m"], p["z_heart_m"], p["pvp_mmHg"], p.get("p_collapse_mmHg", 0.0),
                   p["temp_c"], events)

    def _set(self, t: float, active: list[Event]) -> None:
        e = self._env
        z_bag, z_site, z_heart = self.z_bag0, self.z_site0, self.z_heart0
        dp = floor = 0.0
        occl, kink, temp, tilt = 1.0, 0.0, self.temp0, 0.0
        tissue, tissue_p = False, 0.0
        kink_up = force = swing = off_hook = 0.0
        for ev in active:
            a = ev.level(t)
            if a <= 0.0:
                continue
            k = ev.kind
            if k == "site_height":
                z_site += a * ev.magnitude
            elif k == "patient_height":
                z_site += a * ev.magnitude
                z_heart += a * ev.magnitude
            elif k == "bag_height":
                z_bag += a * ev.magnitude
            elif k == "venous_pressure":
                dp += a * ev.magnitude * MMHG
            elif k == "venous_floor":
                floor = max(floor, a * ev.magnitude * MMHG)
            elif k == "site_occlusion":
                occl = math.inf if (math.isinf(ev.magnitude) and a > 0.5) else max(occl, 1.0 + a * (min(ev.magnitude, 1e12) - 1.0))
            elif k == "kink":
                kink = math.inf if (math.isinf(ev.magnitude) and a > 0.5) else max(kink, a * min(ev.magnitude, 1e30))
            elif k == "temperature":
                temp += a * ev.magnitude
            elif k == "infiltration":
                # the cannula is outside the vein: outflow goes into the tissue against its counter-pressure
                if a > 0.5:
                    tissue = True
                    tissue_p = ev.magnitude * MMHG
            elif k == "tilt":
                tilt = max(tilt, a * ev.magnitude)
            elif k == "kink_upstream":
                kink_up = math.inf if (math.isinf(ev.magnitude) and a > 0.5) else max(kink_up, a * min(ev.magnitude, 1e30))
            elif k == "hook_force":
                force += a * ev.magnitude
            elif k == "bag_swing":
                swing = max(swing, a * ev.magnitude)
            elif k == "tube_off_hook":
                off_hook += a * ev.magnitude
        e.z_bag, e.z_site = z_bag, z_site
        e.p_ven = max(max(self.p_coll, self.pvp + RHO_BLOOD * G * (z_heart - z_site) + dp), floor)
        if tissue:
            e.p_ven = tissue_p
        e.to_tissue = tissue
        e.occl_can, e.kink, e.temp_c, e.tilt_deg = occl, kink, temp, tilt
        e.kink_up, e.hook_force, e.swing_deg, e.tube_off_hook = kink_up, force, swing, off_hook

    def env(self, t: float) -> Env:
        """The Env at time t. The same object is returned each call (it is updated in place)."""
        if t < self._quiet_until:
            return self._env
        active = [ev for ev in self.events if ev.t0 <= t <= ev.t_end]
        self._set(t, active)
        if not active:
            nxt = [ev.t0 for ev in self.events if ev.t0 > t]
            self._quiet_until = min(nxt) if nxt else math.inf
        return self._env
