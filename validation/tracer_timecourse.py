"""Tracer time course at the outlet of a gravity line: own bench data against the transport model.   VALIDATION.

Research tool. Nothing here is fit for clinical dosing decisions.

State on 21.12.2026: NO measurement exists yet. This script, the bench protocol (docs/bench_protocol_tracer.md) and
the templates (research/data/tracer_bench_template/) were written first, so that the data can be dropped in later.
No model parameter is fitted here.

Use (from the repository root):

    .venv/Scripts/python validation/tracer_timecourse.py SETUP.yaml RUN.csv --plot out/tracer/run.png --json out/tracer/run.json
    .venv/Scripts/python validation/tracer_timecourse.py --demo
    .venv/Scripts/python validation/tracer_timecourse.py SETUP.yaml --demo --demo-truth laminar
    .venv/Scripts/python validation/tracer_timecourse.py --combine out/tracer/A_010_1.json out/tracer/A_100_1.json

What it does with one run
-------------------------
1. Reads the setup file (format: research/data/tracer_bench_template/setup_template.yaml) and the run file (format:
   run_template.csv; lines that start with # are skipped).
2. Builds the model line for that setup with infusionsim.scenario.make_params. Every model input is printed with
   its origin: the setup file, or the model default when the setup file leaves the field empty. The outlet is open
   to the air (venous pressure 0). Experiment kinds:
   - step_in: the line is primed with plain carrier (prime_with_drug = 0) and the bag holds the tracer.
   - washout: the line is filled with tracer and the bag holds plain carrier. The model line is filled through the
     two-layer bag option: the whole tracer mass sits in a bottom layer whose volume equals the liquid volume of
     the line, so priming takes the tracer and what stays in the bag is plain carrier.
3. Flow. With --rate measured (default) the model runs at the mean flow of the run (outlet mass over time, taken
   over the first 1.5 line volumes), with regulator creep switched off and the drop volume set to 1 / drop factor,
   because the measured flow already contains both. With --rate nominal the model is set to the target rate by
   drop count and keeps its own drop volume and creep. sim.run cannot follow a measured flow history, and resets
   of the regulator during the run are not modelled.
4. Runs infusionsim.sim.run twice: transport_mode laminar and transport_mode plug.
5. Outlet concentration of the model. sim.run does not record it. It is derived from the two cumulative series of
   the Result: delivered tracer mass m_del and delivered volume v_del, as d(m_del) / d(v_del), divided by the
   reference concentration (step_in: tracer mass over the liquid volume of the bag; washout: tracer mass over the
   liquid volume of the line). The model curve is sampled the way the data were taken (measurement.method):
   inline = value at the outlet volume of each row, after a well-mixed detector volume measurement.detector_holdup_mL;
   fractions = mean between the outlet volume of the previous row and that of the row.
6. Reports, for the data and for each mode, the outlet volume and the time at which the relative concentration
   reaches 5, 50 and 95 percent (washout: falls to 95, 50 and 5 percent), the root mean square (RMS) difference of
   the concentration curves, and a verdict. The level crossings of the data are read from a monotone fit (isotonic
   regression, weights 1 / u^2), so that noise on a flat part does not trigger a crossing. The model curve goes
   through the same routine at the same sample points. Volumes are compared at equal outlet volume, which keeps a
   flow error out of the transport test; times are reported as well and contain the flow error.

Criterion (fixed on 21.12.2026, before any measurement was made)
----------------------------------------------------------------
This criterion is a proposal that was written down before any data existed. If it is changed later, the change and
its date must be stated here and in docs/validation.md, and both versions must be reported.

Per run and per mode. The outlet volumes at the three levels are compared, dev = V_model / V_data - 1. The first
level is the one the curve reaches first (5 percent for step_in, 95 percent for washout), the last level the one
it reaches last (95 percent for step_in, 5 percent for washout). RMS_T is the RMS difference of the relative
concentration between data and model over the transition window: all rows from the start up to 1.5 times the
outlet volume at which the data reach the last level; the whole run if that level is not reached.

    agrees   |dev| <= 0.10 at the first level and at 50 percent, <= 0.20 at the last level,   and RMS_T <= 0.05
    partly   |dev| <= 0.10 at 50 percent, <= 0.25 at the first and at the last level,   and RMS_T <= 0.10
    fails    anything else, also when the data reach a level and the model does not
    no verdict   the data do not reach 50 percent

The last level has the wider limit because the curve is flat there: in the model it is the tail of the well-mixed
chamber pool, a small error of the concentration scale moves it far, and it differs little between the two modes.
A level the data do not reach is left out and named in the output. The verdict of a mode over several runs is the
worst of its runs, stated per rate.

Check of the criterion on SYNTHETIC runs (21.12.2026, no measurement involved; model plus noise of 0.02 on c_rel,
the built-in demo setup with an unsourced diffusivity of 1.5e-9 m2/s, 40 noise seeds per case; repeat it with
--demo and other --seed values). At 100 mL/h the generating mode got "agrees" in 238 of 240 runs (step_in and
washout, inline and fractions) and the other mode in none. At 25 mL/h the generating mode got "agrees" in 80 of
80 runs, the other mode in 11 of 80 and "partly" in the rest, and all 80 runs were flagged as not discriminating.
So with an uncertainty of 0.02 on c_rel the verdicts separate the two modes at 100 mL/h and not at 25 mL/h. This
says what the criterion does on model output. It says nothing about a real line.

Whether a run can tell the two modes apart is a separate question. The run counts as discriminating only if the RMS
difference between the two model curves over the transition window is at least 2 times the mean stated uncertainty
of c_rel in that window. If it is not, the output says so, and the two verdicts must not be read as a choice
between the modes.

Rate dependence (--combine, needs runs at two or more rates): r = V5 at the highest rate / V5 at the lowest rate,
from the means of the repeats (washout: the first level, 95 percent). A mode agrees if |r_model - r_data| <= 0.05,
partly if <= 0.10, fails otherwise. In plug mode r is 1 by construction.

Why not simply "V50 within 10 percent and RMS over the run below 0.10": for the default line the two model curves
themselves differ by less than that at 10, 25 and 100 mL/h (V50 is set by the liquid volume of the line in both
modes, and the long flat part of the run dilutes the RMS), so such a criterion would pass both modes on any data.

What limits the comparison (known before the data): V50 tests the liquid volume between bag and outlet as much as
the transport; the chamber pool is a well-mixed volume in both modes and spreads the front by itself; V95 depends on
the calibration of the upper end of the concentration scale; the diffusivity of the tracer must come from a source.

Demo
----
--demo needs no measurement. It runs the model once (--demo-truth plug or laminar), adds Gaussian noise, writes the
result as if it were a run file, and runs the comparison on it. Everything it writes goes under out/tracer_demo/
(ignored by git) and carries the label "SYNTHETIC DATA, NOT A MEASUREMENT". The script refuses any other target for
synthetic output. With a setup file, the demo uses that setup, which shows before the bench day how far apart the two
model curves are for the planned run.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from pathlib import Path

import numpy as np
import yaml
from common import C_ALT, C_DATA, C_GREY, C_MODEL, ROOT, plt, print_table

from infusionsim.fluids import FLUIDS, density
from infusionsim.line import ML, GravityLine
from infusionsim.patient import Patient
from infusionsim.scenario import make_params
from infusionsim.sim import run

SYNTH = "SYNTHETIC DATA, NOT A MEASUREMENT"
NOTE = "Research tool. Nothing here is fit for clinical dosing decisions."
DEMO_ROOT = ROOT / "out" / "tracer_demo"
LEVELS = (0.05, 0.50, 0.95)
MODES = ("laminar", "plug")
CRITERION_DATE = "21.12.2026"
CRITERION = ("agrees: |V_model / V_data - 1| <= 0.10 at the first level and at 50 percent, <= 0.20 at the last "
             "level, and RMS over the transition window <= 0.05; partly: <= 0.10 at 50 percent, <= 0.25 at the "
             "other two, RMS <= 0.10; fails otherwise (first level: 5 percent for step_in, 95 percent for washout). "
             "Discriminating run: RMS between the two model curves >= 2 x mean u(c_rel) in the window.")
COLUMNS = ("t_s", "outlet_mass_g", "c_rel", "u_c_rel")

# model parameter <- key in the setup file
MAP = (
    ("tube_len_m", "tube.length_m"), ("tube_id_mm", "tube.inner_diameter_mm"),
    ("reg_pos_m", "tube.regulator_position_m"), ("chamber_vol_mL", "chamber.volume_mL"),
    ("chamber_len_m", "chamber.length_m"), ("pool_vol_mL", "chamber.pool_volume_mL"),
    ("spike_len_m", "spike.length_m"), ("spike_vol_mL", "spike.volume_mL"),
    ("bag_fluid_height_m", "bag.liquid_height_m"), ("z_bag_m", "heights.bag_outlet_m"),
    ("z_site_m", "heights.outlet_m"), ("hub_vol_mL", "cannula.hub_and_extension_volume_mL"),
    ("drop_factor_nominal", "set.drop_factor_per_mL"), ("drug_diffusivity_m2s", "tracer.diffusivity_m2s"),
    ("fluid", "fluid.carrier"),
)
REQUIRED = ("experiment.kind", "experiment.rate_target_mLh", "tube.length_m", "tube.inner_diameter_mm",
            "bag.liquid_volume_mL", "heights.bag_outlet_m", "heights.outlet_m", "room.temperature_C_start")


# ---------------------------------------------------------------------------------------------- files
def nested(d: dict, key: str, default=None):
    cur = d
    for part in key.split("."):
        if not isinstance(cur, dict) or cur.get(part) is None:
            return default
        cur = cur[part]
    return cur


def load_setup(path) -> dict:
    with open(path, encoding="utf-8") as f:
        setup = yaml.safe_load(f) or {}
    if setup.get("is_template"):
        raise SystemExit(f"{path}: this is the template (is_template: true). Copy it, fill it in for one run and "
                         "set is_template: false. The template holds no measurement.")
    missing = [k for k in REQUIRED if nested(setup, k) is None]
    if missing:
        raise SystemExit(f"{path}: these fields are needed to build the model and are empty: {', '.join(missing)}")
    if setup["experiment"]["kind"] not in ("step_in", "washout"):
        raise SystemExit(f"{path}: experiment.kind must be step_in or washout")
    if nested(setup, "measurement.method", "inline") not in ("inline", "fractions"):
        raise SystemExit(f"{path}: measurement.method must be inline or fractions")
    return setup


def load_run(path) -> dict:
    """Run file: comment lines (#) skipped, then a header and one row per reading or per fraction."""
    with open(path, encoding="utf-8", newline="") as f:
        lines = f.read().splitlines()
    synthetic = any(SYNTH in ln for ln in lines if ln.lstrip().startswith("#"))
    body = [ln for ln in lines if ln.strip() and not ln.lstrip().startswith("#")]
    rows = list(csv.DictReader(body))
    if not rows:
        raise SystemExit(f"{path}: no data rows. The template holds placeholders only (comment lines).")
    lacking = [c for c in COLUMNS if c not in rows[0]]
    if lacking:
        raise SystemExit(f"{path}: columns missing: {', '.join(lacking)}")
    try:
        d = {c: np.array([float(r[c]) for r in rows]) for c in COLUMNS}
    except (TypeError, ValueError) as e:
        raise SystemExit(f"{path}: every row needs a number in {', '.join(COLUMNS)} ({e})") from None
    if len(rows) < 5:
        raise SystemExit(f"{path}: {len(rows)} rows; at least 5 are needed for a comparison")
    if np.any(np.diff(d["t_s"]) <= 0.0) or np.any(np.diff(d["outlet_mass_g"]) < 0.0) or d["t_s"][0] < 0.0:
        raise SystemExit(f"{path}: t_s must rise from row to row and outlet_mass_g must not fall")
    if np.any(~(d["u_c_rel"] > 0.0)):
        raise SystemExit(f"{path}: u_c_rel must be a positive number in every row (see the uncertainty section of "
                         "docs/bench_protocol_tracer.md)")
    d["synthetic"] = synthetic
    return d


def inside(path: Path, parent: Path) -> bool:
    try:
        Path(path).resolve().relative_to(parent.resolve())
        return True
    except ValueError:
        return False


def clean(o):
    if isinstance(o, dict):
        return {str(k): clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple, np.ndarray)):
        return [clean(v) for v in o]
    if isinstance(o, (bool, np.bool_)):
        return bool(o)
    if isinstance(o, (float, np.floating)):
        return None if not math.isfinite(float(o)) else float(o)
    if isinstance(o, np.integer):
        return int(o)
    return o


# ---------------------------------------------------------------------------------------------- model
def model_inputs(setup: dict) -> tuple[dict, list]:
    """Overrides for make_params from the setup file, and a list of [parameter, value, origin] for the printout."""
    over, origin = {}, []
    for name, key in MAP:
        v = nested(setup, key)
        if v is None:
            origin.append([name, None, "model default (setup field " + key + " is empty)"])
        else:
            over[name] = v
            origin.append([name, v, "setup: " + key])
    if over.get("fluid", "saline_0_9") not in FLUIDS:
        raise SystemExit(f"fluid.carrier must be one of {', '.join(FLUIDS)}")
    if "pool_vol_mL" not in over:
        lvl, vol, length = (nested(setup, k) for k in ("chamber.fill_level_mm", "chamber.volume_mL", "chamber.length_m"))
        if None not in (lvl, vol, length):
            over["pool_vol_mL"] = vol * lvl * 1e-3 / length
            origin = [o for o in origin if o[0] != "pool_vol_mL"]
            origin.append(["pool_vol_mL", over["pool_vol_mL"], "derived: chamber volume x fill level / chamber length"])
    t0 = nested(setup, "room.temperature_C_start")
    over["temp_c"] = 0.5 * (t0 + nested(setup, "room.temperature_C_end", t0))
    origin.append(["temp_c", over["temp_c"], "setup: mean of room.temperature_C_start and _end"])
    if nested(setup, "cannula.present", True):
        for name, key in (("can_id_mm", "cannula.inner_diameter_mm"), ("can_len_mm", "cannula.length_mm")):
            v = nested(setup, key)
            if v is None:
                origin.append([name, None, "model default (setup field " + key + " is empty)"])
            else:
                over[name] = v
                origin.append([name, v, "setup: " + key])
    else:
        # no cannula: a 1 mm piece of the tube bore without a quadratic loss, as in validation/common.py
        over.update(can_id_mm=nested(setup, "tube.inner_diameter_mm"), can_len_mm=1.0, can_k_quad=0.0)
        over.setdefault("hub_vol_mL", 0.0)
        origin.append(["can_id_mm, can_len_mm, can_k_quad", "tube bore, 1 mm, 0", "setup: cannula.present is false"])
    has_air = nested(setup, "bag.has_air")
    if has_air is not None:
        over["bag_has_air"] = int(bool(has_air))
        origin.append(["bag_has_air", over["bag_has_air"], "setup: bag.has_air"])
    # bench conditions: free outlet, nobody resets the regulator, nothing wasted or added, tracer mass 1
    over.update(pvp_mmHg=0.0, p_collapse_mmHg=0.0, z_heart_m=over["z_site_m"], set_error=0.0,
                check_interval_min=0.0, prime_waste_mL=0.0, bag_overfill_mL=0.0, additive_mL=0.0, dose=1.0,
                f_mix=1.0, wall_k_m_s=0.0, end_delay_min=0.0,
                end_action="leave" if nested(setup, "experiment.end", "drained") == "drained" else "clamp")
    return over, origin


def line_volume_mL(p: dict) -> float:
    """Liquid volume the model line holds after priming (spike, pool, tube, wall store, hub, cannula)."""
    line = GravityLine(p)
    big = 1.0e-3
    line.prepare(Patient.from_params(p).env(0.0), big, 1.0, prime_with_drug=False, prime_waste=0.0)
    return (big - line.v_bag) / ML


def build_params(setup: dict, mode: str, rate_mLh: float, rate_source: str) -> tuple[dict, float, float]:
    """Model parameters for one run. Returns (parameters, line volume in mL, reference concentration per mL)."""
    over, _ = model_inputs(setup)
    over["rate_mLh"] = float(rate_mLh)
    if rate_source == "measured":
        factor = over.get("drop_factor_nominal") or make_params().nominal()["drop_factor_nominal"]
        over.update(creep_scale=0.0, drop_vol_uL=1000.0 / factor, drop_rate_slope=0.0, drop_temp_coeff=0.0,
                    sigma_rel=1.0)
    v_line = line_volume_mL(make_params(overrides=over).nominal())
    v_bag = float(nested(setup, "bag.liquid_volume_mL"))
    if setup["experiment"]["kind"] == "step_in":
        over.update(prime_with_drug=0, bag_mix_fraction=1.0, bag_nominal_mL=v_bag + v_line)
        c_ref = 1.0 / v_bag
    else:
        over.update(prime_with_drug=1, bag_mix_fraction=0.0, bag_layer_mL=v_line, bag_nominal_mL=v_bag + v_line)
        c_ref = 1.0 / v_line
    over["transport_mode"] = mode
    return make_params(overrides=over).nominal(), v_line, c_ref


def model_curve(setup: dict, mode: str, rate_mLh: float, rate_source: str) -> dict:
    """Run the model and derive the relative outlet concentration from delivered mass and delivered volume."""
    p, v_line, c_ref = build_params(setup, mode, rate_mLh, rate_source)
    r = run(p, seed=0, dt_out=5.0)
    v_all = np.maximum.accumulate(r.v_del)
    keep = np.concatenate([[True], np.diff(v_all) > 1e-9])
    V, M, T = v_all[keep], r.m_del[keep], r.t[keep]
    step = max(0.02, 1.5 * float(np.median(np.diff(V))))
    edges = np.arange(0.0, V[-1], step)
    if len(edges) < 3:
        raise SystemExit("the model delivered almost nothing: check heights, bag volume and rate in the setup file")
    c = np.diff(np.interp(edges, V, M)) / np.diff(edges) / c_ref
    vg = 0.5 * (edges[1:] + edges[:-1])
    hold = float(nested(setup, "measurement.detector_holdup_mL", 0.0) or 0.0)
    c_det = c.copy()
    if hold > 0.0:
        # well-mixed detector volume, first filled with what the line held at the start
        f = 1.0 - math.exp(-step / hold)
        y = 0.0 if setup["experiment"]["kind"] == "step_in" else 1.0
        for k in range(len(c)):
            y += (c[k] - y) * f
            c_det[k] = y
    warn = []
    if not r.info.get("rate_reachable", True):
        warn.append(f"{mode}: the model line cannot reach {rate_mLh:.1f} mL/h with the regulator fully open")
    if r.info.get("still_running"):
        warn.append(f"{mode}: the model run was still flowing when the simulated time ended")
    if r.info.get("steps_not_converged"):
        warn.append(f"{mode}: {r.info['steps_not_converged']} time steps did not converge")
    return {"V": V, "M": M, "T": T, "vg": vg, "c": c, "c_det": c_det, "c_ref": c_ref, "v_line": v_line,
            "rate_mean_mLh": float(V[-1] / T[-1] * 3600.0) if T[-1] > 0 else math.nan, "warn": warn, "params": p}


def sample_model(curve: dict, v_end: np.ndarray, method: str) -> np.ndarray:
    """Relative concentration of the model as the detector reports it at the outlet volumes v_end (mL)."""
    V, M = curve["V"], curve["M"]
    if method == "fractions":
        v0 = np.concatenate([[0.0], v_end[:-1]])
        width = v_end - v0
        with np.errstate(divide="ignore", invalid="ignore"):
            c = (np.interp(v_end, V, M) - np.interp(v0, V, M)) / width / curve["c_ref"]
        c[width <= 1e-9] = np.nan
    else:
        c = np.interp(v_end, curve["vg"], curve["c_det"])
    c[v_end > V[-1] + 1e-6] = np.nan          # beyond what the model delivered
    return c


# ---------------------------------------------------------------------------------------------- comparison
def isotonic(y: np.ndarray, w: np.ndarray, rising: bool) -> np.ndarray:
    """Weighted least-squares monotone fit (pool adjacent violators)."""
    if not rising:
        return -isotonic(-y, w, True)
    val, wt, cnt = [], [], []
    for yi, wi in zip(y, w):
        val.append(float(yi))
        wt.append(float(wi))
        cnt.append(1)
        while len(val) > 1 and val[-2] > val[-1]:
            w2 = wt[-2] + wt[-1]
            v2 = (val[-2] * wt[-2] + val[-1] * wt[-1]) / w2
            n2 = cnt[-2] + cnt[-1]
            val[-2:], wt[-2:], cnt[-2:] = [v2], [w2], [n2]
    return np.repeat(val, cnt)


def crossings(v: np.ndarray, t: np.ndarray, c: np.ndarray, u: np.ndarray, rising: bool) -> dict:
    """Outlet volume and time at which the curve first reaches each level, from the monotone fit. nan: not reached
    inside the sampled range (also when the first sample is already beyond the level)."""
    ok = np.isfinite(c)
    v, t, c, u = v[ok], t[ok], c[ok], u[ok]
    out = {}
    fit = isotonic(c, 1.0 / u ** 2, rising) if len(c) else c
    for lv in (LEVELS if rising else LEVELS[::-1]):
        hit = np.nonzero(fit >= lv if rising else fit <= lv)[0]
        if len(hit) == 0 or hit[0] == 0:
            out[lv] = (math.nan, math.nan)
            continue
        i = int(hit[0])
        f = (lv - fit[i - 1]) / (fit[i] - fit[i - 1])
        out[lv] = (float(v[i - 1] + f * (v[i] - v[i - 1])), float(t[i - 1] + f * (t[i] - t[i - 1])))
    return out


def rms(a: np.ndarray, b: np.ndarray, mask: np.ndarray) -> float:
    m = mask & np.isfinite(a) & np.isfinite(b)
    return float(np.sqrt(np.mean((a[m] - b[m]) ** 2))) if m.any() else math.nan


def verdict(dev: dict, rms_t: float, data_cross: dict, rising: bool) -> str:
    """The criterion of the docstring (fixed on 21.12.2026 before any measurement)."""
    if not math.isfinite(data_cross[0.50][0]):
        return "no verdict"
    used = [lv for lv in LEVELS if math.isfinite(data_cross[lv][0])]
    if any(not math.isfinite(dev[lv]) for lv in used) or not math.isfinite(rms_t):
        return "fails"
    first, last = (0.05, 0.95) if rising else (0.95, 0.05)
    d_first, d_mid, d_last = (abs(dev[lv]) if lv in used else 0.0 for lv in (first, 0.50, last))
    if d_first <= 0.10 and d_mid <= 0.10 and d_last <= 0.20 and rms_t <= 0.05:
        return "agrees"
    if d_first <= 0.25 and d_mid <= 0.10 and d_last <= 0.25 and rms_t <= 0.10:
        return "partly"
    return "fails"


def compare(setup: dict, data: dict, rate_source: str, synthetic: bool) -> dict:
    kind = setup["experiment"]["kind"]
    rising = kind == "step_in"
    method = nested(setup, "measurement.method", "inline")
    over, origin = model_inputs(setup)
    temp = over["temp_c"]
    fluid = over.get("fluid", "saline_0_9")
    rho = nested(setup, "fluid.carrier_density_g_mL")
    rho_src = "setup: fluid.carrier_density_g_mL"
    if rho is None:
        rho, rho_src = density(fluid, temp) / 1000.0, "model table for " + fluid
    warn = []
    if not 20.0 <= temp <= 40.0:
        warn.append(f"room temperature {temp:.1f} degC is outside the 20 to 40 degC range of the fluid table; the "
                    "model uses the nearest end")
    if nested(setup, "tracer.diffusivity_m2s") is None:
        warn.append("tracer.diffusivity_m2s is empty: the laminar mode runs with the model default, which is a "
                    "value for glucose. Look the tracer up and cite the source before reading the laminar result")
    if len([s for s in (nested(setup, "regulator.settings", []) or []) if (s or {}).get("t_s", 0) > 0]):
        warn.append("the regulator was reset during the run: the model does not follow that")

    t, v = data["t_s"], data["outlet_mass_g"] / rho
    c, u = data["c_rel"], data["u_c_rel"]
    target = float(nested(setup, "experiment.rate_target_mLh"))
    v_line0 = line_volume_mL(make_params(overrides=dict(over, rate_mLh=target)).nominal())
    if rate_source == "measured":
        k = int(np.nonzero(v <= 1.5 * v_line0)[0][-1]) if np.any(v <= 1.5 * v_line0) else 0
        k = max(k, min(2, len(v) - 1))
        if not (t[k] > 0.0 and v[k] > 0.0):
            raise SystemExit("cannot take a mean flow from the run file: time and outlet mass must start at zero "
                             "when the run starts and rise")
        rate = v[k] / t[k] * 3600.0
    else:
        rate = target

    if method == "fractions":
        v_pos = 0.5 * (v + np.concatenate([[0.0], v[:-1]]))
        t_pos = 0.5 * (t + np.concatenate([[0.0], t[:-1]]))
    else:
        v_pos, t_pos = v, t
    d_cross = crossings(v_pos, t_pos, c, u, rising)
    v_done = d_cross[0.95 if rising else 0.05][0]
    window = v <= 1.5 * v_done if math.isfinite(v_done) else np.ones(len(v), dtype=bool)
    tail = slice(max(len(c) - max(len(c) // 5, 3), 0), None)
    plateau = float(np.average(c[tail], weights=1.0 / u[tail] ** 2))
    expected = 1.0 if rising else 0.0
    if abs(plateau - expected) > max(2.0 * float(np.mean(u[tail])), 0.03):
        warn.append(f"the last fifth of the data has a mean c_rel of {plateau:.3f}, expected {expected:.0f}: the run "
                    "is too short, or the calibration of that end of the scale is off. The 5 and 95 percent "
                    "levels depend on it")

    res = {"label": SYNTH if synthetic else "bench data", "synthetic": synthetic, "note": NOTE,
           "run_id": setup.get("run_id", ""), "kind": kind, "method": method, "rate_target_mLh": target,
           "rate_model_mLh": rate, "rate_source": rate_source, "density_g_mL": rho, "density_source": rho_src,
           "n_rows": len(c), "n_rows_window": int(window.sum()), "data_plateau": plateau,
           "data": {"V_mL": {str(lv): d_cross[lv][0] for lv in LEVELS}, "t_s": {str(lv): d_cross[lv][1] for lv in LEVELS}},
           "modes": {}, "criterion": CRITERION, "criterion_fixed_on": CRITERION_DATE + ", before any measurement",
           "inputs": origin}
    curves, sampled = {}, {}
    for mode in MODES:
        cv = model_curve(setup, mode, rate, rate_source)
        warn += cv["warn"]
        cm = sample_model(cv, v, method)
        m_cross = crossings(v_pos, np.interp(v_pos, cv["V"], cv["T"]), cm, u, rising)
        # the same curve sampled at the times of the rows (contains the flow error of the model)
        cm_time = sample_model(cv, np.interp(t, cv["T"], cv["V"]), method)
        dev_v = {lv: (m_cross[lv][0] / d_cross[lv][0] - 1.0) if math.isfinite(d_cross[lv][0]) else math.nan for lv in LEVELS}
        dev_t = {lv: (m_cross[lv][1] / d_cross[lv][1] - 1.0) if math.isfinite(d_cross[lv][1]) else math.nan for lv in LEVELS}
        everything = np.ones(len(c), dtype=bool)
        rms_t = rms(c, cm, window)
        res["modes"][mode] = {
            "V_mL": {str(lv): m_cross[lv][0] for lv in LEVELS}, "t_s": {str(lv): m_cross[lv][1] for lv in LEVELS},
            "dev_V": {str(lv): dev_v[lv] for lv in LEVELS}, "dev_t": {str(lv): dev_t[lv] for lv in LEVELS},
            "rms_run": rms(c, cm, everything), "rms_transition": rms_t, "rms_run_at_equal_time": rms(c, cm_time, everything),
            "rms_over_u": rms(c / u, cm / u, window), "rows_beyond_model": int(np.sum(~np.isfinite(cm))),
            "model_rate_mean_mLh": cv["rate_mean_mLh"], "model_outlet_volume_end_mL": float(cv["V"][-1]),
            "verdict": verdict(dev_v, rms_t, d_cross, rising)}
        curves[mode], sampled[mode] = cv, cm
    res["line_volume_model_mL"] = curves["laminar"]["v_line"]
    res["diffusivity_m2s"] = curves["laminar"]["params"]["drug_diffusivity_m2s"]
    primed = nested(setup, "set.priming_volume_mL")
    res["priming_volume_measured_mL"] = primed
    if primed is not None and abs(res["line_volume_model_mL"] / primed - 1.0) > 0.10:
        warn.append(f"the model line holds {res['line_volume_model_mL']:.2f} mL, the measured priming volume is "
                    f"{primed:.2f} mL: the 50 percent level will differ for that reason alone. Check the geometry "
                    "fields that were left to the model defaults")
    sep = rms(sampled["laminar"], sampled["plug"], window)
    mean_u = float(np.mean(u[window])) if window.any() else math.nan
    res["separation"] = {"rms_between_modes": sep, "mean_u_c_rel": mean_u,
                         "discriminating": bool(math.isfinite(sep) and sep >= 2.0 * mean_u)}
    res["warnings"] = warn
    res["_plot"] = {"v": v, "t": t, "c": c, "u": u, "v_pos": v_pos, "t_pos": t_pos, "curves": curves,
                    "sampled": sampled, "window_end": 1.5 * v_done if math.isfinite(v_done) else math.nan}
    return res


# ---------------------------------------------------------------------------------------------- output
def fmt(x, digits=2, scale=1.0, sign=False):
    if x is None or not math.isfinite(x):
        return "not reached"
    return f"{x * scale:+.{digits}f}" if sign else f"{x * scale:.{digits}f}"


def report(res: dict) -> None:
    syn = res["synthetic"]
    if syn:
        print("=" * 78 + f"\n{SYNTH}\n" + "=" * 78)
    print(f"Tracer time course, run '{res['run_id']}', {res['kind']}, sampling: {res['method']}, {res['n_rows']} rows"
          + (f"   [{SYNTH}]" if syn else ""))
    print(f"Criterion fixed on {res['criterion_fixed_on']}: {res['criterion']}")
    print_table("Model inputs and where they come from", ["parameter", "value", "origin"],
                [[n, "" if v is None else v, o] for n, v, o in res["inputs"]])
    print(f"\nflow of the model: {res['rate_model_mLh']:.2f} mL/h ({res['rate_source']}; target {res['rate_target_mLh']:.1f} mL/h)")
    primed = res.get("priming_volume_measured_mL")
    print("measured priming volume of the set: " + ("not given (set.priming_volume_mL)" if primed is None else f"{primed:.2f} mL"))
    print(f"liquid volume of the model line: {res['line_volume_model_mL']:.2f} mL;  diffusivity in laminar mode: "
          f"{res['diffusivity_m2s']:.2e} m2/s;  density for mass to volume: {res['density_g_mL']:.4f} g/mL ({res['density_source']})")
    rows = []
    for lv in (LEVELS if res["kind"] == "step_in" else LEVELS[::-1]):
        k = str(lv)
        row = [f"{100 * lv:.0f} %", fmt(res["data"]["V_mL"][k]), fmt(res["data"]["t_s"][k], 1, 1 / 60.0)]
        for mode in MODES:
            m = res["modes"][mode]
            row += [fmt(m["V_mL"][k]), fmt(m["dev_V"][k], 1, 100.0, True), fmt(m["t_s"][k], 1, 1 / 60.0),
                    fmt(m["dev_t"][k], 1, 100.0, True)]
        rows.append(row)
    head = ["level", "data V mL", "data t min"]
    for mode in MODES:
        head += [f"{mode} V mL", "dev %", f"{mode} t min", "dev %"]
    print_table("Outlet volume and time at which the relative outlet concentration reaches each level"
                + (f"   [{SYNTH}]" if syn else ""), head, rows)
    print_table("Difference of the concentration curves (relative concentration, 0 to 1)",
                ["mode", "RMS over the run", "RMS transition window", "RMS over the run at equal time",
                 "RMS / u in window", "rows beyond the model run", "verdict"],
                [[mode, fmt(m["rms_run"], 3), fmt(m["rms_transition"], 3), fmt(m["rms_run_at_equal_time"], 3),
                  fmt(m["rms_over_u"], 2), m["rows_beyond_model"], m["verdict"]] for mode, m in res["modes"].items()])
    s = res["separation"]
    print(f"\nRMS between the two model curves in the transition window: {fmt(s['rms_between_modes'], 3)}; mean stated "
          f"uncertainty of c_rel there: {fmt(s['mean_u_c_rel'], 3)}")
    if s["discriminating"]:
        print("This run can tell the two modes apart (difference at least 2 x uncertainty).")
    else:
        print("This run CANNOT tell the two modes apart (difference below 2 x uncertainty). Do not read the two "
              "verdicts as a choice between the modes.")
    for w in res["warnings"]:
        print("WARNING: " + w)
    print(NOTE)
    if syn:
        print(SYNTH)


def plot(res: dict, path: Path) -> None:
    pl, syn = res["_plot"], res["synthetic"]
    fig, axes = plt.subplots(1, 2, figsize=(13.0, 5.2))
    style = {"laminar": (C_MODEL, "-"), "plug": (C_ALT, "--")}
    for ax, xkey, xlabel in ((axes[0], "v", "outlet volume (mL)"), (axes[1], "t", "time since start (min)")):
        xs = 1.0 if xkey == "v" else 1.0 / 60.0
        for mode in MODES:
            cv, (col, ls) = pl["curves"][mode], style[mode]
            if res["method"] == "fractions":
                x = pl["v_pos"] if xkey == "v" else np.interp(pl["v_pos"], cv["V"], cv["T"])
                y = pl["sampled"][mode]
            else:
                x = cv["vg"] if xkey == "v" else np.interp(cv["vg"], cv["V"], cv["T"])
                y = cv["c_det"]
            ax.plot(x * xs, y, color=col, ls=ls, lw=2.0,
                    label=f"model, {mode}: {res['modes'][mode]['verdict']} (RMS {fmt(res['modes'][mode]['rms_transition'], 3)})")
        xd = pl["v_pos"] if xkey == "v" else pl["t_pos"]
        ax.errorbar(xd * xs, pl["c"], yerr=pl["u"], fmt="o", color=C_DATA, ms=3.5, lw=0.8, capsize=2, zorder=3,
                    label=("synthetic data" if syn else "bench data") + " with stated uncertainty")
        for lv in LEVELS:
            ax.axhline(lv, color=C_GREY, lw=0.7, ls=":")
        ax.set_ylim(-0.08, 1.12)
        ax.set_xlabel(xlabel)
        ax.set_ylabel("outlet concentration / reference concentration")
        ax.grid(alpha=0.25)
        if syn:
            ax.text(0.5, 0.5, SYNTH, transform=ax.transAxes, ha="center", va="center", rotation=20, fontsize=15,
                    color=C_GREY, alpha=0.45, weight="bold", zorder=0)
    axes[0].set_title("Against outlet volume (the transport test)")
    axes[1].set_title("Against time (contains the flow error of the model)")
    axes[0].legend(fontsize=8, loc="lower right" if res["kind"] == "step_in" else "upper right")
    head = f"{SYNTH}\n" if syn else ""
    fig.suptitle(f"{head}Tracer {res['kind']}, run '{res['run_id']}', model at {res['rate_model_mLh']:.1f} mL/h. "
                 f"Dotted: 5, 50, 95 percent.\n{NOTE}", fontsize=10, weight="bold" if syn else "normal")
    fig.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=130, bbox_inches="tight")
    plt.close(fig)


def save_json(res: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(clean({k: v for k, v in res.items() if not k.startswith("_")}), f, indent=2, ensure_ascii=False)
        f.write("\n")


# ---------------------------------------------------------------------------------------------- demo
def demo_setup(kind: str, rate: float) -> dict:
    """A small made-up run. Geometry fields are left empty, so the model defaults are used."""
    return {
        "is_template": False, "synthetic": True, "run_id": f"demo_{kind}_{rate:.0f}",
        "experiment": {"kind": kind, "rate_target_mLh": rate, "end": "drained"},
        "set": {"type": "none: " + SYNTH, "drop_factor_per_mL": 20},
        "tube": {"length_m": 2.2, "inner_diameter_mm": 2.85},
        "bag": {"liquid_volume_mL": 40.0, "has_air": True},
        "heights": {"bag_outlet_m": 1.7, "outlet_m": 0.8},
        "cannula": {"present": True},
        "room": {"temperature_C_start": 22.0, "temperature_C_end": 22.0},
        "fluid": {"carrier": "water"},
        "tracer": {"kind": "made up", "diffusivity_m2s": 1.5e-9,
                   "diffusivity_source": "demo value, not sourced; do not copy into a real setup file"},
        "measurement": {"method": "inline", "detector_holdup_mL": 0.0},
    }


def make_demo(args, setup: dict | None) -> tuple[Path, Path]:
    """Write a synthetic run (model plus noise) under out/tracer_demo/ and return (setup file, run file)."""
    out = Path(args.demo_dir) if args.demo_dir else DEMO_ROOT
    if not inside(out, DEMO_ROOT):
        raise SystemExit(f"synthetic output goes under {DEMO_ROOT} only, not to {out}")
    out.mkdir(parents=True, exist_ok=True)
    setup = dict(setup) if setup is not None else demo_setup(args.demo_kind, args.demo_rate)
    setup["synthetic"] = True
    setup["run_id"] = str(setup.get("run_id", "demo")) + f" (truth: {args.demo_truth})"
    method = nested(setup, "measurement.method", "inline")
    cv = model_curve(setup, args.demo_truth, float(nested(setup, "experiment.rate_target_mLh")), "nominal")
    v = np.arange(args.demo_step, cv["V"][-1], args.demo_step)
    rng = np.random.default_rng(args.seed)
    c = sample_model(cv, v, method) + args.noise * rng.standard_normal(len(v))
    t = np.interp(v, cv["V"], cv["T"])
    over, _ = model_inputs(setup)
    rho = nested(setup, "fluid.carrier_density_g_mL") or density(over.get("fluid", "saline_0_9"), over["temp_c"]) / 1000.0
    f_setup, f_run = out / "demo_setup.yaml", out / "demo_run.csv"
    with open(f_setup, "w", encoding="utf-8", newline="\n") as f:
        f.write(f"# {SYNTH}\n# written by validation/tracer_timecourse.py --demo\n")
        yaml.safe_dump(setup, f, sort_keys=False, allow_unicode=True)
    with open(f_run, "w", encoding="utf-8", newline="\n") as f:
        f.write(f"# {SYNTH}\n# model run in {args.demo_truth} mode plus Gaussian noise (sd {args.noise}, seed {args.seed}), "
                f"written by validation/tracer_timecourse.py --demo\n")
        f.write("t_s,outlet_mass_g,tracer_reading,c_rel,u_c_rel\n")
        for ti, vi, ci in zip(t, v, c):
            f.write(f"{ti:.1f},{vi * rho:.3f},{ci:.4f},{ci:.4f},{args.noise:.4f}\n")
    return f_setup, f_run


# ---------------------------------------------------------------------------------------------- several runs
def combine(paths: list[str]) -> None:
    """Rate dependence of the first level over several result files (criterion in the docstring)."""
    runs = []
    for p in paths:
        with open(p, encoding="utf-8") as f:
            runs.append(json.load(f))
    if any(r.get("synthetic") for r in runs):
        print("=" * 78 + f"\n{SYNTH} (at least one of the result files)\n" + "=" * 78)
    for kind in ("step_in", "washout"):
        sel = [r for r in runs if r["kind"] == kind]
        rates = sorted({r["rate_target_mLh"] for r in sel})
        if len(rates) < 2:
            continue
        lv = "0.05" if kind == "step_in" else "0.95"

        def mean_v(rate, who):
            # mean_v is called inside this same iteration only, so lv and sel are the ones of this iteration
            vals = [(r["data"] if who == "data" else r["modes"][who])["V_mL"][lv] for r in sel if r["rate_target_mLh"] == rate]  # noqa: B023
            vals = [x for x in vals if x is not None]
            return float(np.mean(vals)) if vals else math.nan

        rows = [[f"{rate:.0f}", sum(r["rate_target_mLh"] == rate for r in sel)] + [fmt(mean_v(rate, w)) for w in ("data",) + MODES]
                for rate in rates]
        print_table(f"{kind}: outlet volume at the {100 * float(lv):.0f} percent level (mL), mean of the repeats",
                    ["target mL/h", "runs", "data"] + list(MODES), rows)
        r_data = mean_v(rates[-1], "data") / mean_v(rates[0], "data")
        print(f"ratio highest rate / lowest rate: data {fmt(r_data, 3)}")
        for mode in MODES:
            r_m = mean_v(rates[-1], mode) / mean_v(rates[0], mode)
            d = abs(r_m - r_data)
            word = "no verdict" if not math.isfinite(d) else ("agrees" if d <= 0.05 else ("partly" if d <= 0.10 else "fails"))
            print(f"  {mode}: {fmt(r_m, 3)}, difference {fmt(d, 3)}: {word}")
    print(NOTE)


# ---------------------------------------------------------------------------------------------- main
def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Tracer time course at the outlet of a gravity line: bench data against the model. " + NOTE)
    ap.add_argument("setup", nargs="?", help="setup file (YAML, format of setup_template.yaml)")
    ap.add_argument("run", nargs="?", help="run file (CSV, format of run_template.csv)")
    ap.add_argument("--plot", help="write the figure to this path")
    ap.add_argument("--json", help="write the numbers to this path")
    ap.add_argument("--rate", choices=("measured", "nominal"), default="measured",
                    help="flow of the model: mean flow of the run file (default) or the target rate by drop count")
    ap.add_argument("--demo", action="store_true", help="no measurement needed: synthetic run from the model plus noise")
    ap.add_argument("--demo-truth", choices=MODES, default="plug", help="mode that generates the synthetic run")
    ap.add_argument("--demo-kind", choices=("step_in", "washout"), default="step_in")
    ap.add_argument("--demo-rate", type=float, default=100.0, help="mL/h of the built-in demo setup")
    ap.add_argument("--demo-step", type=float, default=0.5, help="mL of outlet volume between synthetic readings")
    ap.add_argument("--demo-dir", help="folder for the synthetic files, must lie under out/tracer_demo/")
    ap.add_argument("--noise", type=float, default=0.02, help="standard deviation of the synthetic noise on c_rel")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--combine", nargs="+", metavar="JSON", help="rate dependence over several result files")
    args = ap.parse_args(argv)

    if args.combine:
        combine(args.combine)
        return 0
    if args.demo:
        if args.run:
            raise SystemExit("--demo takes no run file (it writes its own)")
        f_setup, f_run = make_demo(args, load_setup(args.setup) if args.setup else None)
        args.setup, args.run = str(f_setup), str(f_run)
        args.plot = args.plot or str(f_run.with_name("demo_plot.png"))
        args.json = args.json or str(f_run.with_name("demo_result.json"))
    if not args.setup or not args.run:
        ap.error("give a setup file and a run file, or --demo, or --combine")
    setup, data = load_setup(args.setup), load_run(args.run)
    synthetic = bool(args.demo or data["synthetic"] or setup.get("synthetic"))
    if synthetic:
        for target in (args.plot, args.json):
            if target and not inside(Path(target), DEMO_ROOT):
                raise SystemExit(f"synthetic output goes under {DEMO_ROOT} only, not to {target}")
    res = compare(setup, data, args.rate, synthetic)
    report(res)
    if args.plot:
        plot(res, Path(args.plot))
        print(f"figure: {args.plot}")
    if args.json:
        save_json(res, Path(args.json))
        print(f"numbers: {args.json}")
    if args.demo:
        print(f"synthetic run file: {args.run}\nsynthetic setup file: {args.setup}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
