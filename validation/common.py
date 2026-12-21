"""Shared helpers for the validation scripts (paths, data readers, bench set-ups, small simulation loops).

Research tool. Nothing here is fit for clinical dosing decisions. Paths are relative to the repository root.
"""
from __future__ import annotations

import csv
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from infusionsim.line import ML, MLH, Env, GravityLine  # noqa: E402
from infusionsim.scenario import make_params  # noqa: E402

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:  # pragma: no cover
    pass

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "research" / "data"
FIGDIR = ROOT / "docs" / "figures"
RESDIR = ROOT / "validation" / "results"
FIGDIR.mkdir(parents=True, exist_ok=True)
RESDIR.mkdir(parents=True, exist_ok=True)

# one colour per kind of series (data black, model blue, second model variant orange)
C_DATA, C_MODEL, C_ALT, C_GREY = "#222222", "#1f6fb4", "#d9701e", "#888888"


# ---------------------------------------------------------------------------------------------- files
class DataFileMissing(SystemExit):
    """A data file is not in this copy of the repository. Exit code 3, so that run_all.py can tell it from an error."""

    def __init__(self, path):
        print(f"\nData file not in this copy of the repository: {path}\n"
              "Some datasets are copied from publications and cannot be passed on with every copy. "
              "research/README.md says where each one comes from and how it was read. "
              "This case is skipped; its last stored result is in validation/results/.", file=sys.stderr)
        super().__init__(3)


def read_csv(path) -> list[dict]:
    if not Path(path).is_file():
        raise DataFileMissing(path)
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def num(x, default=math.nan) -> float:
    try:
        return float(x)
    except (TypeError, ValueError):
        return default


def _clean(o):
    if isinstance(o, dict):
        return {str(k): _clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_clean(v) for v in o]
    if isinstance(o, np.ndarray):
        return _clean(o.tolist())
    if isinstance(o, (np.floating, float)):
        v = float(o)
        return None if (math.isnan(v) or math.isinf(v)) else v
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.bool_,)):
        return bool(o)
    return o


def save_json(name: str, obj: dict) -> Path:
    path = RESDIR / f"{name}.json"
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(_clean(obj), f, indent=2, ensure_ascii=False)
        f.write("\n")
    return path


def save_fig(fig, name: str) -> Path:
    path = FIGDIR / f"{name}.png"
    fig.savefig(path, dpi=130, bbox_inches="tight")
    plt.close(fig)
    return path


def print_table(title: str, header: list[str], rows: list[list]) -> None:
    print(f"\n{title}")
    cells = [[str(c) for c in header]] + [[(f"{c:.4g}" if isinstance(c, float) else str(c)) for c in r] for r in rows]
    w = [max(len(r[i]) for r in cells) for i in range(len(header))]
    for k, r in enumerate(cells):
        print("  " + "  ".join(c.ljust(w[i]) for i, c in enumerate(r)))
        if k == 0:
            print("  " + "  ".join("-" * w[i] for i in range(len(header))))


# ---------------------------------------------------------------------------------------------- creep data
def creep_groups() -> dict:
    """(figure, device, run) -> array of (time_min, flow_mlh), from the DropAdjust extraction."""
    rows = read_csv(DATA / "dropadjust_thesis" / "creep_timecourses.csv")
    g = defaultdict(list)
    for r in rows:
        g[(r["figure"], r["device"], r["run"])].append((float(r["time_min"]), float(r["flow_mlh"])))
    return {k: np.array(v) for k, v in g.items()}


# ---------------------------------------------------------------------------------------------- bench set-ups
def bench_params(overlay: bool = False, **over) -> dict:
    """Parameters for a bench line with no cannula, free outlet at atmospheric pressure, constant reservoir level.

    Thesis bench of Donders (2021): water at 21 degC, reservoir surface 1.87 m above the free tube end, 1.5 m of
    3.0 mm tube. The reservoir is represented by a bag of 7 L with bag_fluid_height_m = 0, so the head does not
    change while the bag empties. The cannula is replaced by a 1 mm piece of the same bore, with no quadratic loss.
    """
    base = dict(
        fluid="water", temp_c=21.0, tube_id_mm=3.0, tube_len_m=1.5,
        can_id_mm=3.0, can_len_mm=1.0, can_k_quad=0.0, hub_vol_mL=0.0,
        bag_fluid_height_m=0.0, bag_has_air=1, r_set_extra_ref=0.0,
    )
    base.update(over)
    files = ("params_base", "overlay_pinch_valve") if overlay else ("params_base",)
    p = make_params(files=files, overrides=base).nominal()
    p["dt_transport_s"] = 60.0          # not a registry parameter: read with p.get in GravityLine
    return p


def bench_env(head_m: float = 1.87, temp_c: float = 21.0) -> Env:
    return Env(z_bag=head_m, z_site=0.0, p_ven=0.0, temp_c=temp_c)


def make_bench_line(p: dict, env: Env, seed: int = 0, bag_mL: float = 7000.0) -> GravityLine:
    line = GravityLine(p, seed=seed)
    line.prepare(env, bag_mL * ML, dose=1.0, prime_with_drug=True, prime_waste=0.0)
    return line


def run_line(line: GravityLine, env: Env, t_end: float, dt: float, rec_dt: float, events=(), fine: bool = False):
    """Step a line and record. events: (t_s, q_mlh, reset_creep) calls of set_flow, applied before the step at t.

    Returns dict with t (s, at the end of each record interval), v_del (mL), q_bin (mL/h, mean over the interval),
    q_inst (mL/h at the record time). With fine=True the cumulative delivered volume is returned at every step.
    """
    ev = sorted(events, key=lambda e: e[0])
    n = int(round(t_end / dt))
    every = max(1, int(round(rec_dt / dt)))
    # first record: before any step, so use the quasi-steady flow of the state as it is set
    t_rec, v_rec, q_rec = [line.t], [line.v_del / ML], [line.steady_flow(env) / MLH]
    v_step = [line.v_del / ML] if fine else None
    ok = True
    for i in range(n):
        while ev and line.t >= ev[0][0] - 1e-9:
            _, q, reset = ev.pop(0)
            ok = line.set_flow(q * MLH, env, reset) and ok
        line.step(dt, env)
        if fine:
            v_step.append(line.v_del / ML)
        if (i + 1) % every == 0:
            t_rec.append(line.t)
            v_rec.append(line.v_del / ML)
            q_rec.append(line.q_can / MLH)
    t_rec, v_rec = np.array(t_rec), np.array(v_rec)
    out = {"t": t_rec, "v_del": v_rec, "q_inst": np.array(q_rec), "ok": ok,
           "q_bin": np.diff(v_rec) / np.diff(t_rec) * 3600.0, "t_bin": 0.5 * (t_rec[1:] + t_rec[:-1])}
    if fine:
        out["v_step"] = np.array(v_step)
    return out


def interp_q(t_s_query, run: dict) -> np.ndarray:
    """Mean flow (mL/h) of a run at query times in seconds, from the binned flow."""
    return np.interp(t_s_query, run["t_bin"], run["q_bin"])


def verdict_word(ok_strict: bool, ok_loose: bool) -> str:
    return "agrees" if ok_strict else ("partly" if ok_loose else "fails")
