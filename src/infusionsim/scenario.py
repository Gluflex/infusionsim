"""Scenario files: which parameter files, which components, which overrides, which disturbances, which device.

A scenario is a YAML file such as

    name: dripito_case_crying
    params: [params_base]                 # files shipped in infusionsim/data, or paths
    line:                                 # optional: components by name (data/components.yaml)
      set: bd_42000_20gtt
      cannula: bd_insyte_24g
      bag: viaflex_250
      fluid: dextrose_5
      extension: [pe_line_100cm]
    set: {rate_mLh: 25, end_action: clamp}   # overrides, held fixed
    # an override can also be a full entry, so that your own value carries its own label and source:
    # set: {tube_id_mm: {value: 2.70, label: measured, source: "pin gauge, 21.12.2026"}}
    events:
      - {name: crying, t_min: 30}         # from the disturbance library, starting at minute 30
      - {name: arm_raised, t_min: 60, magnitude: 0.4}
    device: {type: drop_rate_controller}  # or omitted for the roller clamp alone
    monitors:                             # optional: devices that only watch (any number)
      - {type: load_cell_monitor}

Order of precedence, lowest first: parameter files named without a path in the order given, then the overlay a
device needs (see below), then parameter files given as a path, then components of `line`, then overrides of `set`.
A pump instead of the roller clamp: params: [params_base, overlay_pump]. A device or monitor that weighs the bag
loads overlay_load_cell by itself, a device that moves the pinch valve loads overlay_pinch_valve.

A file is checked when it is loaded. A wrong key, parameter, component, device or disturbance name raises
ScenarioError with the key, the nearest allowed names and the full list.
"""
from __future__ import annotations

import difflib
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from .components import ComponentError, apply_components
from .params import ParamSet
from .patient import Event, load_disturbances, make_event

PINCH_OVERLAY = "overlay_pinch_valve"
LOAD_CELL_OVERLAY = "overlay_load_cell"
LOAD_CELL_TYPES = ("load_cell_monitor", "fused_monitor", "weight_calibrated_controller")
TOP_KEYS = ("name", "params", "line", "set", "events", "device", "monitors")
EVENT_KEYS = ("name", "t_min", "t_s", "kind", "magnitude", "rise", "hold", "fall", "repeats", "period", "range",
              "label", "source")


class ScenarioError(ValueError):
    """A scenario file names something that does not exist. The message says which key and what is allowed."""


def _allowed(name, allowed) -> str:
    names = sorted(str(a) for a in allowed)
    near = difflib.get_close_matches(str(name), names, n=3, cutoff=0.5)
    hint = f" Did you mean {', '.join(repr(n) for n in near)}?" if near else ""
    return f"{hint} Allowed: {', '.join(names)}."


@dataclass
class Scenario:
    name: str
    params: ParamSet
    events: list = field(default_factory=list)       # entries as in the YAML file
    device: dict | None = None
    monitors: list = field(default_factory=list)     # device entries that only watch
    line: dict | None = None                         # components by name, as in the YAML file

    def build_events(self) -> list[Event]:
        lib = load_disturbances()
        out = []
        for e in self.events:
            e = dict(e)
            name = e.pop("name")
            t0 = e.pop("t_min") * 60.0 if "t_min" in e else e.pop("t_s")
            e.pop("range", None)
            out.append(make_event(name, t0, lib, **e))
        return out

    def run(self, seed: int = 0, **kw):
        """One run of this scenario at the nominal parameter values. Keyword arguments go to infusionsim.run."""
        from .sim import run
        return run(self.params.nominal(), events=self.build_events(), device=self.device, seed=seed,
                   monitors=self.monitors, **kw)


def make_params(files=("params_base",), overrides: dict | None = None, device: dict | None = None,
                monitors=(), line: dict | None = None) -> ParamSet:
    """Parameter set from package files or paths, with the pinch valve overlay when a device drives a valve and
    the load cell overlay when a device or monitor weighs the bag. `line` names components (a set, a cannula, a
    bag, a fluid, extension elements) that are laid over the files; `overrides` come last and are held fixed."""
    files = list(files)
    if device and not _is_passive(device) and PINCH_OVERLAY not in files:
        files.append(PINCH_OVERLAY)
    types = [d.get("type") for d in ([device] if device else []) + list(monitors or [])]
    if any(t in LOAD_CELL_TYPES for t in types) and LOAD_CELL_OVERLAY not in files:
        files.append(LOAD_CELL_OVERLAY)
    pkg = [f for f in files if not (str(f).endswith(".yaml") and Path(f).exists())]
    ps = ParamSet.from_package(*pkg) if pkg else ParamSet()
    for f in files:
        if f not in pkg:
            for p in ParamSet.from_yaml(f):
                ps.add(p, replace=True)
    apply_components(ps, line)
    for k, v in (overrides or {}).items():
        if isinstance(v, dict) and "value" in v:
            _replace_entry(ps, k, v)
        else:
            ps.set_value(k, v)
    return ps


def _is_passive(spec: dict) -> bool:
    """True if the device of this scenario entry never moves a valve: by its class attribute `passive` when the
    type is registered in infusionsim.devices.DEVICES, else by the list of built-in monitor names."""
    from .devices import DEVICES, PASSIVE
    kind = spec.get("type", "none")
    if kind in PASSIVE:
        return True
    cls = DEVICES.get(kind)
    return bool(getattr(cls, "passive", False)) if cls is not None else False


def _replace_entry(ps: ParamSet, name: str, spec: dict) -> None:
    """An override written as a full entry: {value: ..., label: ..., source: ...} replaces value, label and source
    of the parameter, so that a value you measured yourself does not keep the label and the text of an estimate."""
    from .params import LABELS, Param, _num
    if name not in ps:
        ps.set_value(name, spec["value"])        # raises KeyError with the nearest names
    allowed = ("value", "unit", "label", "source", "note", "dist")
    for key in spec:
        if key not in allowed:
            raise KeyError(f"{name}: unknown key {key!r} in the entry." + _allowed(key, allowed))
    if spec.get("label") not in LABELS:
        raise KeyError(f"{name}: an entry needs a label." + _allowed(spec.get("label", ""), LABELS))
    if not (spec.get("source") or spec.get("note")):
        raise KeyError(f"{name}: an entry needs a source or a note that says where the value comes from.")
    old = ps[name]
    dist = {k: _num(v) for k, v in dict(spec.get("dist", {"type": "fixed"})).items()}
    ps.add(Param(name=name, value=_num(spec["value"]), unit=str(spec.get("unit", old.unit)), label=spec["label"],
                 source=str(spec.get("source", "")), note=str(spec.get("note", "")), dist=dist,
                 origin="set by the scenario, with its own label"),
           replace=True)


def validate_scenario(raw: dict, where: str = "scenario") -> None:
    """Check the names in a scenario mapping before anything is built. Raises ScenarioError."""
    from .adapters import dripito_versions  # noqa: F401  (registers the device types dripito_v1 and dripito_v2)
    from .devices import DEVICES
    if not isinstance(raw, dict):
        raise ScenarioError(f"{where}: the file must hold a mapping with the keys {', '.join(TOP_KEYS)}.")
    for k in raw:
        if k not in TOP_KEYS:
            raise ScenarioError(f"{where}: unknown key {k!r}." + _allowed(k, TOP_KEYS))
    if raw.get("set") is not None and not isinstance(raw["set"], dict):
        raise ScenarioError(f"{where}: set: must be a mapping of parameter names to values, "
                            f"for example {{rate_mLh: 50}}.")
    for what in ("device",):
        d = raw.get(what)
        if d is not None and (not isinstance(d, dict) or "type" not in d):
            raise ScenarioError(f"{where}: {what}: must be a mapping with the key 'type'." + _allowed("", DEVICES))
    devices = ([raw["device"]] if raw.get("device") else []) + list(raw.get("monitors") or [])
    for d in devices:
        if not isinstance(d, dict) or "type" not in d:
            raise ScenarioError(f"{where}: monitors: every entry must be a mapping with the key 'type'."
                                + _allowed("", DEVICES))
        if d["type"] not in DEVICES and d["type"] != "none":
            raise ScenarioError(f"{where}: unknown device type {d['type']!r}." + _allowed(d["type"], DEVICES))
    lib = load_disturbances()
    for i, e in enumerate(raw.get("events") or []):
        if not isinstance(e, dict) or "name" not in e:
            raise ScenarioError(f"{where}: events[{i}]: must be a mapping with the key 'name'." + _allowed("", lib))
        if e["name"] not in lib:
            raise ScenarioError(f"{where}: events[{i}]: unknown disturbance {e['name']!r}." + _allowed(e["name"], lib))
        if "t_min" not in e and "t_s" not in e:
            raise ScenarioError(f"{where}: events[{i}] ({e['name']}): give the start as t_min or t_s.")
        for k in e:
            if k not in EVENT_KEYS:
                raise ScenarioError(f"{where}: events[{i}] ({e['name']}): unknown key {k!r}." + _allowed(k, EVENT_KEYS))


def load_scenario(path: str | Path) -> Scenario:
    with open(path, encoding="utf-8") as f:
        raw = yaml.safe_load(f)
    where = Path(path).name
    validate_scenario(raw, where)
    device = raw.get("device")
    monitors = raw.get("monitors") or []
    try:
        ps = make_params(raw.get("params", ["params_base"]), raw.get("set"), device, monitors, raw.get("line"))
    except FileNotFoundError as e:
        raise ScenarioError(f"{where}: params: parameter file not found ({e.filename}). Give a file name from "
                            f"src/infusionsim/data without '.yaml', or a path to a YAML file.") from None
    except ComponentError as e:
        raise ScenarioError(f"{where}: {e}") from None
    except KeyError as e:
        raise ScenarioError(f"{where}: set: {e.args[0]}") from None
    return Scenario(name=raw.get("name", Path(path).stem), params=ps, events=raw.get("events", []), device=device,
                    monitors=monitors, line=raw.get("line"))
