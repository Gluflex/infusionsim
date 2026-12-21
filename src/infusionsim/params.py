"""Parameter registry: every model input carries a value, a unit, a distribution, a source and a label.

Labels (the same four as in the Dripito v3 research notes):
    measured   a published or own measurement
    standard   text of a standard or a manufacturer specification
    derived    arithmetic on sourced inputs, method stated in the note
    estimate   placeholder that is not verified; must carry a distribution (a wide one)
A fifth label, choice, marks what a scenario defines (dose, rate, bag size, set type). It is not a physical
input and is never sampled.

Distributions (key ``dist`` in the YAML file):
    {type: fixed}
    {type: uniform, low: a, high: b}
    {type: normal, mean: m, sd: s, low: optional clip, high: optional clip}
    {type: lognormal, median: m, gsd: geometric standard deviation}
    {type: triangular, low: a, mode: c, high: b}
    {type: discrete, values: [...], weights: optional [...]}

Sampling uses a Latin hypercube over all uncertain parameters, so a small sample covers each input range evenly.
"""
from __future__ import annotations

import math
from collections.abc import Iterable
from dataclasses import dataclass, field
from importlib import resources
from pathlib import Path
from typing import Any

import numpy as np
import yaml
from scipy import stats
from scipy.stats import qmc

LABELS = ("measured", "standard", "derived", "estimate", "choice")


def _num(v):
    """YAML reads 2.7e9 (no sign in the exponent) as text: turn such strings into numbers."""
    if isinstance(v, str):
        try:
            return float(v)
        except ValueError:
            return v
    return v


@dataclass
class Param:
    name: str
    value: Any
    unit: str = ""
    label: str = "estimate"
    source: str = ""
    note: str = ""
    dist: dict = field(default_factory=lambda: {"type": "fixed"})
    origin: str = ""        # where the entry comes from: a parameter file, a component, or a scenario override

    def __post_init__(self) -> None:
        if self.label not in LABELS:
            raise ValueError(f"parameter {self.name}: label '{self.label}' is not one of {LABELS}")
        if not self.source and self.label not in ("estimate", "choice"):
            raise ValueError(f"parameter {self.name}: label '{self.label}' needs a source")
        kind = self.dist.get("type", "fixed")
        if kind not in ("fixed", "uniform", "normal", "lognormal", "triangular", "discrete"):
            raise ValueError(f"parameter {self.name}: unknown distribution '{kind}'")

    @property
    def uncertain(self) -> bool:
        return self.dist.get("type", "fixed") != "fixed"

    def ppf(self, u: float) -> Any:
        """Value at cumulative probability u (0 to 1) of the parameter's distribution."""
        d = self.dist
        kind = d.get("type", "fixed")
        if kind == "fixed":
            return self.value
        if kind == "uniform":
            return d["low"] + u * (d["high"] - d["low"])
        if kind == "normal":
            lo, hi = d.get("low", -math.inf), d.get("high", math.inf)
            a, b = (lo - d["mean"]) / d["sd"], (hi - d["mean"]) / d["sd"]
            return float(stats.truncnorm.ppf(u, a, b, loc=d["mean"], scale=d["sd"]))
        if kind == "lognormal":
            return float(d["median"] * math.exp(math.log(d["gsd"]) * stats.norm.ppf(u)))
        if kind == "triangular":
            lo, mode, hi = d["low"], d["mode"], d["high"]
            c = (mode - lo) / (hi - lo)
            return float(stats.triang.ppf(u, c, loc=lo, scale=hi - lo))
        if kind == "discrete":
            vals = d["values"]
            w = np.asarray(d.get("weights", [1.0] * len(vals)), dtype=float)
            cdf = np.cumsum(w / w.sum())
            return vals[int(min(np.searchsorted(cdf, u, side="right"), len(vals) - 1))]
        raise ValueError(kind)


class ParamSet:
    """An ordered set of parameters, loaded from one or more YAML files."""

    def __init__(self, params: Iterable[Param] = ()):
        self._p: dict[str, Param] = {}
        for p in params:
            self.add(p)

    # ------------------------------------------------------------------ construction
    @classmethod
    def from_yaml(cls, *paths: str | Path) -> ParamSet:
        ps = cls()
        for path in paths:
            with open(path, encoding="utf-8") as f:
                raw = yaml.safe_load(f) or {}
            for name, spec in raw.items():
                if not isinstance(spec, dict) or "value" not in spec:
                    raise ValueError(f"{path}: parameter '{name}' needs at least a 'value' key")
                dist = {k: _num(v) for k, v in dict(spec.get("dist", {"type": "fixed"})).items()}
                ps.add(Param(name=name, value=_num(spec["value"]), unit=str(spec.get("unit", "")),
                             label=spec.get("label", "estimate"), source=str(spec.get("source", "")),
                             note=str(spec.get("note", "")), dist=dist, origin=Path(str(path)).name),
                       replace=True)
        return ps

    @classmethod
    def from_package(cls, *names: str) -> ParamSet:
        """Load parameter files shipped with the package, for example from_package("params_base")."""
        base = resources.files("infusionsim").joinpath("data")
        return cls.from_yaml(*[base.joinpath(n if n.endswith(".yaml") else n + ".yaml") for n in names])

    def add(self, p: Param, replace: bool = False) -> None:
        if p.name in self._p and not replace:
            raise KeyError(f"duplicate parameter {p.name}")
        self._p[p.name] = p

    def copy(self) -> ParamSet:
        return ParamSet(Param(p.name, p.value, p.unit, p.label, p.source, p.note, dict(p.dist), p.origin)
                        for p in self._p.values())

    # ------------------------------------------------------------------ access
    def __getitem__(self, name: str) -> Param:
        return self._p[name]

    def __contains__(self, name: str) -> bool:
        return name in self._p

    def __iter__(self):
        return iter(self._p.values())

    def __len__(self) -> int:
        return len(self._p)

    def names(self) -> list[str]:
        return list(self._p)

    def nominal(self) -> dict[str, Any]:
        return {p.name: p.value for p in self._p.values()}

    def uncertain_names(self) -> list[str]:
        return [p.name for p in self._p.values() if p.uncertain]

    def set_value(self, name: str, value: Any, fixed: bool = True) -> None:
        """Override a value (for example from a scenario file). By default the parameter is then held fixed."""
        if name not in self._p:
            import difflib
            near = difflib.get_close_matches(str(name), list(self._p), n=3, cutoff=0.6)
            hint = f" Did you mean {', '.join(repr(n) for n in near)}?" if near else ""
            raise KeyError(f"unknown parameter {name!r}.{hint} `infusionsim params` lists all parameters.")
        p = self._p[name]
        p.value = value
        if fixed:
            p.dist = {"type": "fixed"}
            p.origin = (p.origin + ", value set by the scenario") if p.origin else "set by the scenario"

    # ------------------------------------------------------------------ sampling
    def sample(self, n: int, seed: int = 0) -> list[dict[str, Any]]:
        """n parameter dictionaries from a Latin hypercube over the uncertain parameters."""
        names = self.uncertain_names()
        out = []
        if names:
            u = qmc.LatinHypercube(d=len(names), seed=seed).random(n)
        for k in range(n):
            vals = self.nominal()
            for j, name in enumerate(names):
                vals[name] = self._p[name].ppf(float(u[k, j]))
            out.append(vals)
        return out

    def table(self) -> str:
        """Markdown table of all parameters (for the documentation)."""
        rows = ["| Parameter | Value | Unit | Distribution | Label | Source or note | From |",
                "|---|---|---|---|---|---|---|"]
        for p in self._p.values():
            d = p.dist
            kind = d.get("type", "fixed")
            dist = "fixed" if kind == "fixed" else kind + " " + ", ".join(
                f"{k}={v}" for k, v in d.items() if k != "type")
            rows.append(f"| `{p.name}` | {p.value} | {p.unit} | {dist} | {p.label} | {p.source or p.note} | {p.origin} |")
        return "\n".join(rows)

    def label_counts(self) -> dict[str, int]:
        """How many entries carry each label (measured, standard, derived, estimate, choice)."""
        out = {k: 0 for k in LABELS}
        for p in self._p.values():
            out[p.label] += 1
        return out
