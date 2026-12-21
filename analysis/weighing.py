"""Counting drops against weighing the bag: how well does each reading follow the true infused volume?

Monitors that watch the same run of a gravity line with a roller clamp (reset every hour):
    drops     drops counted x nominal drop volume (rate from the drop intervals of the last 60 s)
    weight    weight lost / assumed density, no drops (rate from the slope of the last 300 s)
    fused     drops x drop volume calibrated by the weight (rate from the drop intervals of the last 60 s)
and two more for the rate comparison on equal windows: drops_300s and weight_60s.
Two controllers are compared on the delivered volume:
    drop_rate_controller            holds drops/min
    weight_calibrated_controller    holds mL/h (drop volume calibrated by the weight)

Part 1: undisturbed, at 5, 25 and 100 mL/h. Reading error of the volume; scatter of the rate reading.
Part 2: a blocked line. Time until each rate reading has fallen to half.
Part 3: each disturbance that moves the weight (and a bad day), at 25 mL/h. Change of the reading error.
Part 4: Monte Carlo over the parameter distributions (drop volume, load cell, line, practice) and the carrier
        fluid, 25 mL/h.
Part 5: the two controllers.
Part 6: what the first five parts leave out: free flow, and the end of the bag.

Run:  python analysis/weighing.py [--quick]
Writes docs/results/weighing.md, docs/results/weighing.json, docs/figures/weighing.png
"""
from __future__ import annotations

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from infusionsim.patient import load_disturbances, make_event
from infusionsim.scenario import make_params
from infusionsim.sim import run

ROOT = Path(__file__).resolve().parents[1]
MONITORS = [{"type": "monitor", "name": "drops"},
            {"type": "load_cell_monitor", "name": "weight", "rate_window_s": 300.0},
            {"type": "fused_monitor", "name": "fused"},
            {"type": "monitor", "name": "drops_300s", "rate_window_s": 300.0},
            {"type": "load_cell_monitor", "name": "weight_60s", "rate_window_s": 60.0}]
WINDOW = {"drops": 60.0, "weight": 300.0, "fused": 60.0, "drops_300s": 300.0, "weight_60s": 60.0}
MAIN = ("drops", "weight", "fused")
LABEL = {"drops": "drop count", "weight": "weight only", "fused": "drops and weight",
         "drops_300s": "drop count, 300 s window", "weight_60s": "weight only, 60 s window"}
WEIGHT_EVENTS = ["arm_raised", "arm_lowered", "patient_sits_up", "bed_raised", "bag_lowered", "tube_pulled",
                 "tube_laid_on_bed", "bag_swings", "bag_handled", "room_warms"]
BAD_DAY = [("crying", 30), ("arm_raised", 50), ("tube_pulled", 60), ("elbow_flexed", 70), ("bag_swings", 85),
           ("patient_sits_up", 110), ("tube_laid_on_bed", 130), ("bag_handled", 150), ("room_warms", 20)]
T_EVENT = 75 * 60.0
# carrier fluid of a sample. The shares are an estimate; no source was looked for.
FLUIDS = (("saline_0_9", 0.5), ("dextrose_5", 0.35), ("dextrose_10", 0.15))
FLUID_LABEL = {"saline_0_9": "saline 0.9 %", "dextrose_5": "dextrose 5 %", "dextrose_10": "dextrose 10 %"}


def _fluid(k, seed):
    u = np.random.default_rng(100003 * seed + k).random()
    for name, share in FLUIDS:
        if u < share:
            return name
        u -= share
    return FLUIDS[-1][0]


def _errors(r, t_end):
    """Reading minus truth for each monitor: volume at t_end, and scatter of the rate reading against the true
    mean flow over the monitor's own window, between minute 20 and t_end."""
    out = {}
    sel = (r.t >= 1200.0) & (r.t <= t_end)
    for name, e in r.est.items():
        v_true = r.at(t_end, "v_del")
        dv = float(np.interp(t_end, r.t, e["v"])) - v_true
        w = WINDOW.get(name, 60.0)
        q_true = (r.v_del[sel] - np.interp(r.t[sel] - w, r.t, r.v_del)) * 3600.0 / w
        dq = e["q"][sel] - q_true
        ok = np.isfinite(dq)
        out[name] = {"dv_mL": dv, "dv_pct": 100 * dv / v_true, "v_true_mL": v_true,
                     "dq_sd_pct": float(100 * np.sqrt(np.mean(dq[ok] ** 2)) / r.info["rate_mLh"]) if ok.any() else np.nan}
    return out


def job_monitor(args):
    rate, name, variant, seed = args
    over = {"rate_mLh": float(rate), "bag_nominal_mL": float(rate * 4.0) if rate >= 25 else 100.0, "end_action": "clamp",
            "check_interval_min": 60.0}
    if rate >= 100:
        over["bag_overfill_mL"] = 30.0
    p = make_params(overrides=over, monitors=MONITORS).nominal()
    lib = load_disturbances()
    kw = {}
    if name == "none":
        ev = []
    elif name == "bad_day":
        ev = [make_event(n, t * 60.0, lib) for n, t in BAD_DAY]
    else:
        if variant in ("low", "high") and "range" in lib[name]:
            kw["magnitude"] = lib[name]["range"][0 if variant == "low" else 1]
        if variant == "stop":
            kw["hold"] = 1800.0
        ev = [make_event(name, T_EVENT, lib, **kw)]
    t_end = 3.0 * 3600.0 if rate >= 25 else 5.0 * 3600.0
    r = run(p, events=ev, seed=seed, monitors=MONITORS, dt_out=1.0 if variant == "stop" else 5.0,
            t_max_s=(T_EVENT + 2000.0) if variant == "stop" else t_end + 600.0)
    out = {"rate": rate, "disturbance": name, "variant": variant, "seed": seed}
    if variant == "stop":
        # time from the block until the rate reading is below half the reading just before it
        out["t_half_s"] = {}
        i0 = int(np.searchsorted(r.t, T_EVENT))
        for mon, e in r.est.items():
            q0 = float(np.nanmean(e["q"][i0 - 30:i0]))
            below = np.where((r.t > T_EVENT) & (e["q"] < 0.5 * q0))[0]
            out["t_half_s"][mon] = float(r.t[below[0]] - T_EVENT) if len(below) else float("nan")
        return out, None
    out["err"] = _errors(r, t_end)
    curve = None
    if variant == "nominal" and name in ("none", "bad_day") and rate == 25 and seed == 4:
        k = 6
        curve = {"t": r.t[::k].tolist(), "v": r.v_del[::k].tolist(), "hook": r.hook_g[::k].tolist(),
                 **{m: e["v"][::k].tolist() for m, e in r.est.items()},
                 **{"q_" + m: e["q"][::k].tolist() for m, e in r.est.items()},
                 "q": ((r.v_del - np.interp(r.t - 60.0, r.t, r.v_del)) * 60.0)[::k].tolist()}
    return out, curve


def job_controller(args):
    kind, name, seed, sample = args
    dev = {"type": kind}
    ps = make_params(overrides={"end_action": "clamp"}, device=dev)
    p = ps.nominal() if sample is None else ps.sample(sample[0], seed=sample[1])[sample[2]]
    p["end_action"] = "clamp"
    if sample is not None:
        p["fluid"] = _fluid(sample[2], sample[1])
    lib = load_disturbances()
    ev = [] if name == "none" else [make_event(n, t * 60.0, lib) for n, t in BAD_DAY]
    r = run(p, events=ev, device=dev, seed=seed, dt_out=10.0, t_max_s=2.2 * 3600.0)
    t2 = 2 * 3600.0
    return {"kind": kind, "disturbance": name, "seed": seed, "v_2h_mL": r.at(t2, "v_del"),
            "ratio_2h": r.at(t2, "v_del") / (r.info["rate_mLh"] * 2.0), "alarms": len(r.alarms),
            "reading_err_pct": 100 * (float(np.interp(t2, r.t, r.est[kind]["v"])) / r.at(t2, "v_del") - 1.0)}


def job_mc(args):
    k, n, seed = args
    ps = make_params(overrides={"end_action": "clamp"}, monitors=MONITORS)
    p = ps.sample(n, seed=seed)[k]
    p["end_action"] = "clamp"
    p["fluid"] = _fluid(k, seed)
    t_end = 3 * 3600.0
    r = run(p, seed=seed * 1000 + k, monitors=MONITORS, dt_out=10.0, t_max_s=t_end + 600.0)
    e = _errors(r, t_end)
    return {"fluid": p["fluid"], **{name: e[name]["dv_pct"] for name in MAIN}}


def job_extra(case):
    """Free flow (the clamp is fully open from the start) and a run to the end of the bag."""
    if case == "free_flow":
        p = make_params(overrides={"rate_mLh": 25.0, "bag_nominal_mL": 500.0, "end_action": "clamp",
                                   "check_interval_min": 0.0}, monitors=MONITORS).nominal()
        p["set_error"] = 40.0              # the clamp is set 40 times too far open: the line gives what it can
        r = run(p, seed=4, monitors=MONITORS, dt_out=1.0, t_max_s=1200.0)
        times = {"after 5 min": 300.0, "after 20 min": 1200.0}
        extra = {"true_rate_mLh": r.at(1200.0, "v_del") * 3.0,
                 "rate_reading": {m: float(r.est[m]["q"][-1]) for m in ("drops", "weight")}}
    else:
        p = make_params(overrides={"rate_mLh": 25.0, "end_action": "leave", "check_interval_min": 60.0},
                        monitors=MONITORS).nominal()
        r = run(p, seed=4, monitors=MONITORS, dt_out=5.0)
        te = r.info["t_bag_empty_s"]
        times = {"when the bag is empty": te, "when the flow has stopped": float(r.t[-1])}
        extra = {"t_bag_empty_min": te / 60.0, "t_end_min": float(r.t[-1]) / 60.0}
    rows = {}
    for label, t in times.items():
        e = _errors(r, t)
        rows[label] = {"v_true_mL": e["drops"]["v_true_mL"], **{m: e[m]["dv_mL"] for m in MAIN}}
    return {"case": case, "rows": rows, **extra}


def main(quick=False):
    sys.stdout.reconfigure(encoding="utf-8")
    lib = load_disturbances()
    seeds = (4, 5) if quick else (4, 5, 6, 7, 8, 9)
    jobs = [(rate, "none", "nominal", s) for rate in (5, 25, 100) for s in seeds]
    jobs += [(rate, "tube_kinked", "stop", 4) for rate in (5, 25, 100)]
    ev_seeds = seeds[:3]
    for n in WEIGHT_EVENTS + ["bad_day"]:
        for s in ev_seeds:
            jobs.append((25, n, "nominal", s))
            if not quick and n in lib and "range" in lib[n]:
                jobs.append((25, n, "low", s))
                jobs.append((25, n, "high", s))
    n_mc = 32 if quick else 300
    kinds = ("drop_rate_controller", "weight_calibrated_controller")
    with ProcessPoolExecutor(max_workers=12) as ex:
        res = list(ex.map(job_monitor, jobs))
        ctrl_jobs = [(k, d, 4, None) for k in kinds for d in ("none", "bad_day")]
        ctrl_jobs += [(k, "none", 100 + i, (n_mc, 31, i)) for k in kinds for i in range(n_mc)]
        ctrl = list(ex.map(job_controller, ctrl_jobs))
        mc = list(ex.map(job_mc, [(k, n_mc, 21) for k in range(n_mc)]))
        extra = {e["case"]: e for e in ex.map(job_extra, ["free_flow", "to_the_end"])}
    rows = [r[0] for r in res]
    curves = {r[0]["disturbance"]: r[1] for r in res if r[1] is not None}

    md = ["# Counting drops against weighing the bag", "",
          "Produced by `analysis/weighing.py`. Gravity line with a roller clamp that is reset every hour, and "
          "monitors that watch the same run: drop count (drops x nominal drop volume), weight only (weight lost / "
          "assumed density 1.000 g/mL), drops and weight (drops x drop volume calibrated by the weight). Reading "
          "error = reading minus true volume through the cannula tip. Model results, not measurements. The load "
          "cell is a 1 kg strain gauge cell with a 24-bit converter; its parameters and the disturbances, with "
          "sources and labels, are in `src/infusionsim/data/overlay_load_cell.yaml` and "
          "`src/infusionsim/data/disturbances.yaml`. Every disturbance magnitude that acts on the weight is an "
          "estimate: no source gives the pull on a line or the swing of a bag. Research tool, not for clinical "
          "dosing decisions.", "",
          "## 1. Undisturbed", "",
          f"Nominal parameters, mean over {len(seeds)} runs (SD in brackets). Volume error at 3 h (5 h at 5 mL/h).", "",
          "| Rate (mL/h) | Monitor | Volume error (mL) | Volume error (%) |", "|---|---|---|---|"]
    table1 = {}
    for rate in (5, 25, 100):
        sel = [r for r in rows if r["rate"] == rate and r["disturbance"] == "none"]
        for name in MAIN:
            a = {k: np.array([r["err"][name][k] for r in sel], dtype=float) for k in ("dv_mL", "dv_pct")}
            table1[f"{rate}_{name}"] = {k: [float(v.mean()), float(v.std())] for k, v in a.items()}
            md.append(f"| {rate} | {LABEL[name]} | {a['dv_mL'].mean():+.2f} ({a['dv_mL'].std():.2f}) | {a['dv_pct'].mean():+.2f} ({a['dv_pct'].std():.2f}) |")
    md += ["", "Scatter of the rate reading: root mean square of (reading minus true mean flow over the same window), "
           "in percent of the set rate, from minute 20. The hourly resets of the clamp are included.", "",
           "| Rate (mL/h) | Drop count, 60 s | Weight only, 60 s | Drop count, 300 s | Weight only, 300 s |", "|---|---|---|---|---|"]
    table1q = {}
    for rate in (5, 25, 100):
        sel = [r for r in rows if r["rate"] == rate and r["disturbance"] == "none"]
        vals = [float(np.nanmean([r["err"][m]["dq_sd_pct"] for r in sel])) for m in ("drops", "weight_60s", "drops_300s", "weight")]
        table1q[str(rate)] = vals
        md.append(f"| {rate} | " + " | ".join(f"{v:.1f}" for v in vals) + " |")
    md += ["", "## 2. A blocked line", "",
           "The tube is shut completely at minute 75. Seconds until the rate reading has fallen to half.", "",
           "| Rate (mL/h) | Drop count, 60 s | Weight only, 60 s | Drop count, 300 s | Weight only, 300 s |", "|---|---|---|---|---|"]
    table2 = {}
    for rate in (5, 25, 100):
        s = next(r for r in rows if r["rate"] == rate and r["variant"] == "stop")["t_half_s"]
        table2[str(rate)] = s
        md.append(f"| {rate} | " + " | ".join(f"{s[m]:.0f}" for m in ("drops", "weight_60s", "drops_300s", "weight")) + " |")
    md += ["", "## 3. Disturbances that move the weight", "",
           f"25 mL/h, the disturbance starts at minute 75 (bad_day: nine between minute 20 and 150). Change of the "
           f"volume reading error at 3 h against the undisturbed run, in mL, mean of {len(ev_seeds)} runs. In brackets "
           "the range over the magnitude range of the disturbance library. Two undisturbed runs differ by about "
           "the SD in section 1, so changes below that are not caused by the disturbance. The weight monitor "
           "removes a change of the hook load that is complete within about 4 s and keeps one that takes longer, "
           "so its column depends on how fast each disturbance is assumed to happen, which is an estimate for all "
           "of them. Disturbances that hurt only the drop count (a tilted chamber, missed drops) are not in this "
           "table; they are in `docs/results/count_accuracy.md`.", "",
           "| Disturbance | Label | Drop count | Weight only | Drops and weight |", "|---|---|---|---|---|"]
    base = {r["seed"]: r for r in rows if r["rate"] == 25 and r["disturbance"] == "none"}
    table3 = {}
    for n in WEIGHT_EVENTS + ["bad_day"]:
        cells = []
        for name in MAIN:
            def d(variant):
                # d is called inside this same iteration only, so n and name are the ones of this iteration
                x = [r for r in rows if r["rate"] == 25 and r["disturbance"] == n and r["variant"] == variant]  # noqa: B023
                return float(np.mean([r["err"][name]["dv_mL"] - base[r["seed"]]["err"][name]["dv_mL"] for r in x])) if x else None  # noqa: B023
            nom, lo, hi = d("nominal"), d("low"), d("high")
            table3[f"{n}_{name}"] = [nom, lo, hi]
            rng = f" ({min(lo, hi):+.2f} to {max(lo, hi):+.2f})" if lo is not None and hi is not None else ""
            cells.append(f"{nom:+.2f}{rng}")
        md.append(f"| {n} | {lib[n]['label'] if n in lib else 'n/a'} | " + " | ".join(cells) + " |")
    md += ["", "## 4. Over the parameter distributions", "",
           f"{n_mc} samples of all uncertain inputs (drop volume of the set, temperature, load cell, line, "
           "practice), 25 mL/h, undisturbed. The carrier fluid of each sample is drawn from "
           + ", ".join(f"{FLUID_LABEL[n]} ({100 * s:.0f} %)" for n, s in FLUIDS)
           + "; these shares are an estimate. The devices that weigh assume 1.000 g/mL for every fluid. "
           "Volume reading error at 3 h in percent of the true volume.", "",
           "| Monitor | Median | 2.5 % | 97.5 % | SD |", "|---|---|---|---|---|"]
    table4 = {}
    for name in MAIN:
        x = np.array([m[name] for m in mc])
        table4[name] = {"median": float(np.median(x)), "p2_5": float(np.percentile(x, 2.5)), "p97_5": float(np.percentile(x, 97.5)), "sd": float(x.std())}
        md.append(f"| {LABEL[name]} | {np.median(x):+.2f} | {np.percentile(x, 2.5):+.2f} | {np.percentile(x, 97.5):+.2f} | {x.std():.2f} |")
    md += ["", "Median error by carrier fluid (the density at 20 degC is 1.0045, 1.0172 and 1.0375 g/mL):", "",
           "| Carrier | Samples | " + " | ".join(LABEL[n] for n in MAIN) + " |", "|---|---|---|---|---|"]
    for fl, _ in FLUIDS:
        sub = [m for m in mc if m["fluid"] == fl]
        table4["by_fluid_" + fl] = {"n": len(sub), **{n: float(np.median([m[n] for m in sub])) if sub else None for n in MAIN}}
        md.append(f"| {FLUID_LABEL[fl]} | {len(sub)} | " + " | ".join(f"{np.median([m[n] for m in sub]):+.2f}" if sub else "n/a" for n in MAIN) + " |")
    md += ["", "## 5. Controllers: holding drops/min against holding mL/h", "",
           "Pinch valve controllers at 25 mL/h. Volume delivered by 2 h over the intended 50 mL.", "",
           "| Controller | Case | Volume by 2 h / intended | Reading error of the device at 2 h (%) | Alarms |", "|---|---|---|---|---|"]
    table5 = {}
    for kind in kinds:
        for dname in ("none", "bad_day"):
            c = next(x for x in ctrl if x["kind"] == kind and x["disturbance"] == dname and x["seed"] == 4)
            md.append(f"| {kind} | nominal parameters, {'undisturbed' if dname == 'none' else 'bad day'} | {c['ratio_2h']:.3f} | {c['reading_err_pct']:+.2f} | {c['alarms']} |")
            table5[f"{kind}_{dname}"] = c
        x = np.array([c["ratio_2h"] for c in ctrl if c["kind"] == kind and c["seed"] >= 100])
        e = np.array([c["reading_err_pct"] for c in ctrl if c["kind"] == kind and c["seed"] >= 100])
        table5[f"{kind}_mc"] = {"median": float(np.median(x)), "p2_5": float(np.percentile(x, 2.5)), "p97_5": float(np.percentile(x, 97.5)),
                                "reading_err_pct": [float(np.percentile(e, q)) for q in (2.5, 50, 97.5)]}
        md.append(f"| {kind} | {n_mc} samples of the parameter distributions, undisturbed | {np.median(x):.3f} ({np.percentile(x, 2.5):.3f} to {np.percentile(x, 97.5):.3f}) | "
                  f"{np.median(e):+.2f} ({np.percentile(e, 2.5):+.2f} to {np.percentile(e, 97.5):+.2f}) | |")
    ff, te = extra["free_flow"], extra["to_the_end"]
    md += ["", "## 6. Free flow, and the end of the bag", "",
           "One run each, nominal parameters. Reading error in mL (reading minus true volume through the cannula).", "",
           f"Free flow: a 500 mL bag with the clamp fully open from the start. The line gives {ff['true_rate_mLh']:.0f} mL/h. "
           f"Rate reading after 20 min: drop count {ff['rate_reading']['drops']:.0f} mL/h, weight only {ff['rate_reading']['weight']:.0f} mL/h. "
           "At this rate the drops follow each other within about 0.2 s; whether a real drop sensor still separates "
           "them is not modelled (the model detects every drop).", "",
           f"End of the bag: 25 mL/h, nobody closes the clamp. The bag is empty at minute {te['t_bag_empty_min']:.0f}; the drip chamber "
           f"and the tube then drain until the flow stops at minute {te['t_end_min']:.0f}. No drop falls while they drain.", "",
           "| Case | Moment | True volume (mL) | " + " | ".join(LABEL[n] for n in MAIN) + " |", "|---|---|---|---|---|---|"]
    for case, e in (("free flow", ff), ("end of the bag", te)):
        for label, row in e["rows"].items():
            md.append(f"| {case} | {label} | {row['v_true_mL']:.1f} | " + " | ".join(f"{row[n]:+.2f}" for n in MAIN) + " |")
    out_dir = ROOT / "docs" / "results"
    (out_dir / "weighing.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    (out_dir / "weighing.json").write_text(json.dumps({"n_mc": n_mc, "undisturbed_volume": table1, "undisturbed_rate": table1q,
                                                       "blocked": table2, "disturbances": table3, "mc": table4, "controllers": table5, "extra": extra},
                                                      indent=1, default=float), encoding="utf-8")
    print("\n".join(md))

    fig, ax = plt.subplots(3, 1, figsize=(10, 9.5), sharex=True)
    c = curves.get("bad_day")
    if c:
        t = np.array(c["t"]) / 60.0
        ax[0].plot(t, c["hook"], "k", lw=0.8)
        ax[0].set_ylabel("true load on the hook (g)")
        top = max(c["hook"])
        for n, tm in BAD_DAY:
            ax[0].axvline(tm, color="0.75", lw=0.6)
            ax[0].text(tm, top, n.replace("_", " "), rotation=90, fontsize=7, va="top", ha="right")
        cols = {"drops": "C2", "weight": "C1", "fused": "C0"}
        for name in MAIN:
            ax[1].plot(t, np.array(c[name]) - np.array(c["v"]), color=cols[name], lw=1.2, label=LABEL[name])
        ax[1].axhline(0, color="k", lw=0.6)
        ax[1].set_ylabel("volume reading minus truth (mL)")
        ax[1].legend(fontsize=8, ncol=3)
        ax[2].plot(t, c["q_drops"], color="C2", lw=0.8, label="drop count, 60 s")
        ax[2].plot(t, c["q_weight_60s"], color="C1", lw=0.8, label="weight only, 60 s")
        ax[2].plot(t, c["q"], "k", lw=1.0, label="true flow, 60 s mean")
        ax[2].set_ylim(0, 50)
        ax[2].set_ylabel("flow rate reading (mL/h)")
        ax[2].set_xlabel("time (min)")
        ax[2].legend(fontsize=8, ncol=3)
        ax[0].set_title("Bad day at 25 mL/h: what each monitor reads (model result)", fontsize=10)
    fig.tight_layout()
    fig.savefig(ROOT / "docs" / "figures" / "weighing.png", dpi=130)


if __name__ == "__main__":
    main(quick="--quick" in sys.argv)
