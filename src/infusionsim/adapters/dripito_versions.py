"""Drop sensing of the earlier Dripito versions as devices on the simulated line.

    import infusionsim.adapters.dripito_versions        # registers the device types dripito_v1 and dripito_v2
    monitors: [{type: dripito_v2, name: v2}]            # in a scenario file

Both are monitors: they watch the drip chamber and command nothing, the rate is set by the roller clamp.
What makes them differ from the ideal drop counter (device type "monitor") is taken from the bench data of
each version; every number with its source and label is in src/infusionsim/data/dripito_versions.yaml.

    dripito_v1  Rev-A (2025). Counts drops. Volume = count / drop factor of the set. Misses 1 drop in 1584.
    dripito_v2  Rev-B (2026). Counts drops and estimates the volume of each one optically. The mean ratio of
                estimated to true drop volume differs from run to run (four measured runs, one is drawn per
                simulated run). Misses single drops (2 in 494) and has stretches of 22 to 47 s without a
                counted drop (5.5 per hour).

Dripito v3 is the device drop_rate_controller (or the firmware itself, adapters/dripito_v3.py).

The drops these devices are offered have already passed the sensor model of the simulator (tilt limit and
sensor_miss_prob of the parameter set); the misses here come on top.

Research tool. Nothing here is fit for clinical dosing decisions.
"""
from __future__ import annotations

import random
from dataclasses import replace
from pathlib import Path

import yaml

from .. import devices
from ..devices import Command, Device, Observation

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "dripito_versions.yaml"


def load_values(path: str | Path = DATA_FILE) -> dict:
    with open(path, encoding="utf-8") as f:
        return {k: v["value"] for k, v in yaml.safe_load(f).items()}


class _SensingMonitor(Device):
    """A drop counter with its own missed drops and stretches without detection."""

    def __init__(self, miss_prob: float = 0.0, gap_rate_per_h: float = 0.0, gap_durations_s=(),
                 seed: int = 0, rate_window_s: float = 60.0, period_s: float = 0.1):
        super().__init__(rate_window_s=rate_window_s, period_s=period_s)
        self.miss_prob = float(miss_prob)
        self.gap_rate = float(gap_rate_per_h) / 3600.0
        self.gap_durations = [float(d) for d in gap_durations_s]
        self.rng = random.Random(seed)
        self.gap_until = -1.0
        self.t_prev = None
        self.n_missed = 0
        self.n_gaps = 0
        self.volumes_uL: list = []         # true volumes of the drops counted, where the simulator supplies them

    def seen(self, obs: Observation) -> Observation:
        """The observation with the drops this sensor did not detect taken out."""
        dt = 0.0 if self.t_prev is None else max(obs.t - self.t_prev, 0.0)
        self.t_prev = obs.t
        if self.gap_rate > 0.0 and self.gap_durations and obs.t >= self.gap_until \
                and self.rng.random() < self.gap_rate * dt:
            self.gap_until = obs.t + self.rng.choice(self.gap_durations)
            self.n_gaps += 1
        vols = getattr(obs, "drop_volumes_uL", None)
        keep, keep_v = [], []
        for i, td in enumerate(obs.drop_times):
            if td < self.gap_until or (self.miss_prob > 0.0 and self.rng.random() < self.miss_prob):
                self.n_missed += 1
                continue
            keep.append(td)
            if vols is not None and i < len(vols):
                keep_v.append(vols[i])
        self.volumes_uL = keep_v
        return replace(obs, drop_times=keep)

    def step(self, obs: Observation) -> Command:
        self.count(self.seen(obs))
        return Command()


class DripitoV1(_SensingMonitor):
    name = "dripito_v1"

    def __init__(self, miss_prob: float | None = None, gap_rate_per_h: float | None = None, seed: int = 0,
                 rate_window_s: float = 60.0, period_s: float = 0.1):
        v = load_values()
        super().__init__(miss_prob=v["v1_miss_prob"] if miss_prob is None else miss_prob,
                         gap_rate_per_h=v["v1_gap_rate_per_h"] if gap_rate_per_h is None else gap_rate_per_h,
                         gap_durations_s=v["v2_gap_durations_s"], seed=seed,
                         rate_window_s=rate_window_s, period_s=period_s)


class DripitoV2(_SensingMonitor):
    """Volume = sum over the counted drops of (true drop volume times the ratio of this run).

    Where the simulator does not hand the true drop volumes to the device, the nominal drop volume of the set
    stands in for the true one, so the reading then also carries the drop factor error of the set.
    """
    name = "dripito_v2"

    def __init__(self, volume_ratio: float | None = None, miss_prob: float | None = None,
                 gap_rate_per_h: float | None = None, seed: int = 0, rate_window_s: float = 60.0,
                 period_s: float = 0.1):
        v = load_values()
        super().__init__(miss_prob=v["v2_miss_prob"] if miss_prob is None else miss_prob,
                         gap_rate_per_h=v["v2_gap_rate_per_h"] if gap_rate_per_h is None else gap_rate_per_h,
                         gap_durations_s=v["v2_gap_durations_s"], seed=seed,
                         rate_window_s=rate_window_s, period_s=period_s)
        self.volume_ratio = float(self.rng.choice(v["v2_volume_ratio"]) if volume_ratio is None else volume_ratio)
        self.v_est_mL = 0.0
        self.n_with_volume = 0

    def step(self, obs: Observation) -> Command:
        n0 = self.n_counted
        self.count(self.seen(obs))
        n_new = self.n_counted - n0
        if len(self.volumes_uL) == n_new and n_new > 0:
            self.v_est_mL += self.volume_ratio * sum(self.volumes_uL) * 1e-3
            self.n_with_volume += n_new
        else:
            self.v_est_mL += self.volume_ratio * n_new / self.drop_factor
        return Command()

    @property
    def mean_drop_mL(self) -> float:
        """Mean volume the device assigns to a drop so far."""
        return self.v_est_mL / self.n_counted if self.n_counted else self.volume_ratio / self.drop_factor

    @property
    def volume_mL(self) -> float:
        return self.v_est_mL

    @property
    def rate_mLh(self) -> float:
        return self.drops_per_h() * self.mean_drop_mL


devices.DEVICES.setdefault("dripito_v1", DripitoV1)
devices.DEVICES.setdefault("dripito_v2", DripitoV2)
