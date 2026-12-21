"""Component library: describe a line by naming a set, a cannula, a bag, a fluid and extension elements.

    from infusionsim.scenario import make_params
    ps = make_params(line={"set": "bd_42000_20gtt", "cannula": "bd_insyte_24g", "bag": "viaflex_250",
                           "fluid": "dextrose_5", "extension": ["pe_line_100cm"]})

A component is a group of parameter entries from data/components.yaml that is laid over the parameter files.
Each entry keeps its own value, unit, label, source and distribution, so `ParamSet.table()` still shows where
every number comes from; the column "From" names the component.

Extension elements (an extension line, a filter, a connector) are different: they are not single parameters but
volumes in series between the tube and the cannula hub. They end up in the parameter `line_elements`, a list of
{name, vol_mL, r_ref, mixing}. An element can be taken from the library by name or written out in the scenario:

    line:
      extension:
        - pe_line_100cm
        - {name: my_filter, vol_mL: 0.6, r_ref: 2.0e10, mixing: mixed, label: estimate, source: "my bench"}

Research tool. Nothing here is fit for clinical dosing decisions.
"""
from __future__ import annotations

import difflib
from functools import lru_cache
from importlib import resources
from typing import Any

import yaml

from .params import LABELS, Param, ParamSet, _num

KINDS = ("set", "cannula", "bag", "fluid", "extension")
MIXING = ("plug", "mixed")
ELEMENT_KEYS = ("name", "vol_mL", "r_ref", "mixing", "label", "source", "note")


class ComponentError(ValueError):
    """A component name or an element description is not usable; the message names the key and what is allowed."""


@lru_cache(maxsize=1)
def load_components() -> dict:
    """The library as read from data/components.yaml: {kind: {name: description}}."""
    with resources.files("infusionsim").joinpath("data/components.yaml").open("r", encoding="utf-8") as f:
        raw = yaml.safe_load(f)
    for kind in KINDS:
        raw.setdefault(kind, {})
    return raw


def _suggest(name: str, allowed) -> str:
    near = difflib.get_close_matches(str(name), [str(a) for a in allowed], n=3, cutoff=0.5)
    hint = f" Did you mean {', '.join(repr(n) for n in near)}?" if near else ""
    return f"{hint} Allowed: {', '.join(sorted(str(a) for a in allowed))}."


def _entries(kind: str, name: str) -> list[Param]:
    """Parameter entries of one component of kind set, cannula, bag or fluid."""
    lib = load_components()[kind]
    if name not in lib:
        raise ComponentError(f"line: {kind}: unknown component {name!r}." + _suggest(name, lib))
    comp = lib[name]
    origin = f"component {kind}:{name}"
    out: dict[str, Param] = {}
    inc = comp.get("include")
    if inc:
        src = ParamSet.from_package(inc["file"])
        for key in inc["keys"]:
            p = src[key]
            out[key] = Param(p.name, p.value, p.unit, p.label, p.source, p.note, dict(p.dist),
                             origin=f"{origin} (from {inc['file']}.yaml)")
    for key, spec in (comp.get("params") or {}).items():
        dist = {k: _num(v) for k, v in dict(spec.get("dist", {"type": "fixed"})).items()}
        out[key] = Param(name=key, value=_num(spec["value"]), unit=str(spec.get("unit", "")),
                         label=spec.get("label", "estimate"), source=str(spec.get("source", "")),
                         note=str(spec.get("note", "")), dist=dist, origin=origin)
    return list(out.values())


def _element(item: Any, index: int) -> dict:
    """One extension element as a plain dictionary {name, vol_mL, r_ref, mixing, label, source}."""
    lib = load_components()["extension"]
    where = f"line: extension[{index}]"
    if isinstance(item, str):
        if item not in lib:
            raise ComponentError(f"{where}: unknown component {item!r}." + _suggest(item, lib))
        e = lib[item]["element"]
        return {"name": item, "vol_mL": float(_num(e["vol_mL"]["value"])), "r_ref": float(_num(e["r_ref"]["value"])),
                "mixing": e["mixing"]["value"],
                "label": "; ".join(f"{k}: {e[k].get('label', 'estimate')}" for k in ("vol_mL", "r_ref", "mixing")),
                "source": " | ".join(f"{k}: {e[k].get('source') or e[k].get('note', '')}"
                                     for k in ("vol_mL", "r_ref", "mixing"))}
    if not isinstance(item, dict):
        raise ComponentError(f"{where}: give a component name or a mapping with the keys {', '.join(ELEMENT_KEYS)}.")
    unknown = [k for k in item if k not in ELEMENT_KEYS]
    if unknown:
        raise ComponentError(f"{where}: unknown key {unknown[0]!r}." + _suggest(unknown[0], ELEMENT_KEYS))
    for need in ("name", "vol_mL"):
        if need not in item:
            raise ComponentError(f"{where}: key {need!r} is missing. Needed: name, vol_mL. Optional: r_ref "
                                 f"(Pa s/m3 at 1 mPa s, default 0), mixing ({' or '.join(MIXING)}, default plug), "
                                 f"label, source, note.")
    mixing = item.get("mixing", "plug")
    if mixing not in MIXING:
        raise ComponentError(f"{where}: mixing is {mixing!r}." + _suggest(mixing, MIXING))
    label = item.get("label", "estimate")
    if label not in LABELS:
        raise ComponentError(f"{where}: label is {label!r}." + _suggest(label, LABELS))
    try:
        vol, r_ref = float(_num(item["vol_mL"])), float(_num(item.get("r_ref", 0.0)))
    except (TypeError, ValueError):
        raise ComponentError(f"{where}: vol_mL and r_ref must be numbers.") from None
    if vol < 0.0 or r_ref < 0.0:
        raise ComponentError(f"{where}: vol_mL and r_ref must not be negative.")
    return {"name": str(item["name"]), "vol_mL": vol, "r_ref": r_ref, "mixing": mixing, "label": label,
            "source": str(item.get("source", "") or item.get("note", "") or "given in the scenario, no source stated")}


def apply_components(ps: ParamSet, line: dict | None) -> None:
    """Lay the named components over the parameter set (in the order set, cannula, bag, fluid, extension)."""
    if not line:
        return
    if not isinstance(line, dict):
        raise ComponentError("line: must be a mapping, for example {set: bd_42000_20gtt, cannula: bd_insyte_24g}.")
    unknown = [k for k in line if k not in KINDS]
    if unknown:
        raise ComponentError(f"line: unknown key {unknown[0]!r}." + _suggest(unknown[0], KINDS))
    for kind in ("set", "cannula", "bag", "fluid"):
        if line.get(kind) is not None:
            for p in _entries(kind, line[kind]):
                ps.add(p, replace=True)
    ext = line.get("extension")
    if ext is not None:
        items = ext if isinstance(ext, list) else [ext]
        elements = [_element(item, i) for i, item in enumerate(items)]
        ps.add(Param(name="line_elements", value=elements, unit="list of {name, vol_mL, r_ref, mixing}",
                     label="choice", origin="line: extension",
                     source="Elements in series between the tube and the cannula hub: "
                            + "; ".join(f"{e['name']} ({e['label']}; {e['source']})" for e in elements)),
               replace=True)


def table(kind: str | None = None) -> str:
    """Markdown listing of the library (all kinds, or one)."""
    lib = load_components()
    rows = []
    for k in KINDS if kind is None else (kind,):
        if k not in lib:
            raise ComponentError(f"unknown kind {k!r}." + _suggest(k, KINDS))
        rows += [f"## {k}", "", "| Name | What it is | Range of use | Parameter | Value | Unit | Label | Source or note |",
                 "|---|---|---|---|---|---|---|---|"]
        for name, comp in lib[k].items():
            head = (f"`{name}`", comp.get("title", "") + (" " + comp["about"] if comp.get("about") else ""),
                    comp.get("use", ""))
            if k == "extension":
                items = [(key, e.get("value"), e.get("unit", ""), e.get("label", "estimate"),
                          e.get("source") or e.get("note", "")) for key, e in comp["element"].items()]
            else:
                items = [(p.name, p.value, p.unit, p.label, p.source or p.note) for p in _entries(k, name)]
            for i, (pn, val, unit, label, src) in enumerate(items):
                a, b, c = head if i == 0 else ("", "", "")
                rows.append(f"| {a} | {b} | {c} | `{pn}` | {val} | {unit} | {label} | {src} |")
        rows.append("")
    return "\n".join(rows)
