"""Drop volume of the Rev-B bench set from the project's own gravimetric runs, and what it does to the count.

Data: research/data/revb_bench/run_summary.csv (five 3 to 10 min runs of 13.05.2026, morning) and
pm_run_summary.csv (60 to 180 s runs of 13.05.2026 afternoon and 14.05.2026). Derived by research stream L from
the raw files in dripito-revb/data/raw/ (read only). Each run gives the scale mass per
drop counted at the chamber, at one flow rate. One 20 drops/mL set, free drip onto a balance, density 0.9977 g/mL
(22 degC assumed, the room temperature was not recorded).

Fit (weighted least squares): V(Q) = V50 * (1 + b * (Q - 50) / 100), the drop volume law of the line model.
This is a CALIBRATION of drop_vol_uL and drop_rate_slope for that one set. It is not a validation.

Run:  python analysis/revb_set.py
Writes docs/results/revb_set.md, docs/results/revb_set.json, docs/figures/revb_set_drop_volume.png
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from infusionsim.scenario import make_params

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "research" / "data" / "revb_bench"
# relative 1-sigma of one run beyond the one-drop quantisation: scale, density, clock offset
SYS = {"long, no gaps": 0.010, "long, gaps filled": 0.030, "60 s run": 0.010, "14.05, clocks not shared": 0.050}


def load():
    pts = []
    with open(DATA / "run_summary.csv", newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    head, rows = rows[0], rows[1:]
    # the file has more columns than names: flow, drops and gaps by name, volume per drop (gaps filled) is last
    i_run, i_q, i_n, i_gaps = head.index("run"), head.index("scale_flow_mlh"), head.index("n_drops"), head.index("n_gaps")
    for r in rows:
        n, gaps = int(r[i_n]), int(r[i_gaps])
        kind = "long, no gaps" if gaps == 0 else "long, gaps filled"
        pts.append({"run": r[i_run], "q": float(r[i_q]), "v": float(r[-1]), "n": n, "kind": kind,
                    "use": gaps <= 2, "why": "" if gaps <= 2 else f"{gaps} gaps in the drop record"})
    with open(DATA / "pm_run_summary.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if not r["ul_per_counted_drop"]:
                continue
            kind = "60 s run" if r["host_clock_shared"] == "1" else "14.05, clocks not shared"
            use = r["run"] != "iter5b_top_low_highpos"
            pts.append({"run": r["run"], "q": float(r["scale_flow_mlh"]), "v": float(r["ul_per_counted_drop"]),
                        "n": int(r["n_drops"]), "kind": kind, "use": use,
                        "why": "" if use else "the device missed drops (marked so in the Rev-B notes)"})
    for p in pts:
        p["sd"] = p["v"] * float(np.hypot(1.0 / p["n"], SYS[p["kind"]]))
    return pts


def fit(pts):
    q = np.array([p["q"] for p in pts])
    v = np.array([p["v"] for p in pts])
    s = np.array([p["sd"] for p in pts])
    a = np.column_stack([np.ones_like(q), q - 50.0]) / s[:, None]
    cov = np.linalg.inv(a.T @ a)
    beta = cov @ a.T @ (v / s)
    chi2 = float(np.sum(((v - beta[0] - beta[1] * (q - 50.0)) / s) ** 2))
    dof = len(q) - 2
    cov = cov * max(chi2 / dof, 1.0)
    v50, slope = float(beta[0]), float(beta[1])
    b = 100.0 * slope / v50
    return {"n": len(q), "v50": v50, "v50_sd": float(np.sqrt(cov[0, 0])), "b": b,
            "b_sd": float(100.0 * np.sqrt(cov[1, 1]) / v50), "chi2": chi2, "dof": dof,
            "corr": float(cov[0, 1] / np.sqrt(cov[0, 0] * cov[1, 1])), "cov": cov.tolist(), "slope_uL_per_mLh": slope}


def ratio_samples(kind, f, n=20000, seed=5, rate=25.0):
    """True volume over counted volume (counted = drops x 50 uL) at the given rate."""
    rng = np.random.default_rng(seed)
    base = make_params().nominal()
    ps = make_params()
    tcoef = rng.uniform(-0.003, -0.001, n)
    if kind == "literature":
        v50 = np.clip(rng.normal(51.5, 2.3, n), 45.0, 58.0)
        b = rng.normal(0.003, 0.02, n)
    else:
        z = rng.multivariate_normal([f["v50"], f["slope_uL_per_mLh"]], np.array(f["cov"]), n)
        v50, b = z[:, 0], 100.0 * z[:, 1] / z[:, 0]
    if kind == "own set, bench":
        temp, sig = rng.uniform(20.0, 24.0, n), np.ones(n)
    else:
        temp, sig = rng.uniform(20.0, 34.0, n), rng.uniform(0.93, 1.0, n)     # ranges of params_base.yaml
    v = v50 * (1.0 + b * (rate - 50.0) / 100.0) * (1.0 + tcoef * (temp - 22.0)) * sig
    del base, ps
    return v / 50.0


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    pts = load()
    used = [p for p in pts if p["use"]]
    f_all = fit(used)
    f_13 = fit([p for p in used if p["kind"] != "14.05, clocks not shared"])
    res = {"points": pts, "fit_all": f_all, "fit_13_05_only": f_13, "ratio": {}}
    md = ["# Drop volume of the Rev-B bench set, from the project's own data", "",
          "Produced by `analysis/revb_set.py`. The points are measurements (scale mass per drop counted at the "
          "chamber, Rev-B bench, 13.05.2026 and 14.05.2026). The fit is a calibration for that one set with water. "
          "Research tool, not for clinical dosing decisions.", "",
          "| Run | Flow (mL/h) | Drops | Volume per counted drop (uL) | 1 SD used (uL) | Kind | Used |", "|---|---|---|---|---|---|---|"]
    for p in sorted(pts, key=lambda p: p["q"]):
        md.append(f"| {p['run']} | {p['q']:.1f} | {p['n']} | {p['v']:.1f} | {p['sd']:.1f} | {p['kind']} | {'yes' if p['use'] else 'no: ' + p['why']} |")
    md += ["", "Fit of V(Q) = V50 (1 + b (Q - 50) / 100):", "",
           "| Points | V50 (uL) | b (per 100 mL/h) | chi2 / degrees of freedom |", "|---|---|---|---|"]
    for name, f in (("all used runs", f_all), ("13.05.2026 only (shared clock)", f_13)):
        md.append(f"| {name} ({f['n']}) | {f['v50']:.2f} +- {f['v50_sd']:.2f} | {f['b']:+.3f} +- {f['b_sd']:.3f} | {f['chi2']:.1f} / {f['dof']} |")
    md += ["", "Literature values in `params_base.yaml` for any 20 drops/mL set: V50 51.5 +- 2.3 uL, b +0.003 +- 0.020.", ""]
    md += ["## What it does to the count", "",
           "True volume over counted volume at 25 mL/h (counted = drops x 50 uL), 20000 samples:", "",
           "| Drop volume from | Conditions | Mean | SD | 2.5 to 97.5 % |", "|---|---|---|---|---|"]
    for kind, cond in (("literature", "any 20 drops/mL set, ward temperature 20 to 34 degC, solution surface tension 0.93 to 1.0 of water"),
                       ("own set, bench", "the Rev-B set, water, 20 to 24 degC"),
                       ("own set, ward", "the Rev-B set, ward temperature 20 to 34 degC, solution surface tension 0.93 to 1.0 of water")):
        r = ratio_samples(kind, f_all)
        res["ratio"][kind] = {"mean": float(r.mean()), "sd": float(r.std()), "p2_5": float(np.percentile(r, 2.5)), "p97_5": float(np.percentile(r, 97.5))}
        md.append(f"| {kind} | {cond} | {r.mean():.3f} | {r.std():.3f} | {np.percentile(r, 2.5):.3f} to {np.percentile(r, 97.5):.3f} |")
    md += ["", "Limits: one set, one day and a half, water, free drip onto a balance, room temperature not recorded, "
           "no run below 22 mL/h, and the three runs near 23 mL/h have no shared clock. The value at 25 mL/h rests on "
           "those three runs and on the slope from 39 to 120 mL/h.", ""]

    fig, ax = plt.subplots(figsize=(7.6, 4.6))
    style = {"long, no gaps": ("o", "C0"), "long, gaps filled": ("s", "C0"), "60 s run": ("^", "C1"), "14.05, clocks not shared": ("D", "C2")}
    for kind, (mk, col) in style.items():
        sel = [p for p in used if p["kind"] == kind]
        ax.errorbar([p["q"] for p in sel], [p["v"] for p in sel], yerr=[p["sd"] for p in sel], fmt=mk, color=col, ms=5, lw=1, capsize=2, label=kind)
    out = [p for p in pts if not p["use"] and p["v"] < 70]
    ax.plot([p["q"] for p in out], [p["v"] for p in out], "x", color="0.5", label="not used")
    qq = np.linspace(15, 125, 50)
    for f, ls, lab in ((f_all, "-", "fit, all used runs"), (f_13, "--", "fit, 13.05.2026 only")):
        ax.plot(qq, f["v50"] * (1 + f["b"] * (qq - 50) / 100), "k" + ls, lw=1.2, label=lab)
    ax.axhline(50.0, color="0.6", ls=":", lw=1)
    ax.text(16, 50.15, "nominal 50 uL (20 drops/mL)", fontsize=8, color="0.4")
    ax.fill_between(qq, 51.5 - 2.3, 51.5 + 2.3, color="0.85", zorder=0, label="literature, 1 SD")
    ax.set_xlabel("flow by the scale (mL/h)")
    ax.set_ylabel("volume per counted drop (uL)")
    ax.set_title("Rev-B bench: drop volume of the set, 13.05.2026 and 14.05.2026", fontsize=10)
    ax.grid(alpha=0.3)
    ax.legend(fontsize=7.5, ncol=2)
    fig.tight_layout()
    (ROOT / "docs" / "figures").mkdir(parents=True, exist_ok=True)
    fig.savefig(ROOT / "docs" / "figures" / "revb_set_drop_volume.png", dpi=130)
    (ROOT / "docs" / "results" / "revb_set.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    (ROOT / "docs" / "results" / "revb_set.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
