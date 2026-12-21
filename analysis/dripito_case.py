"""The Dripito case with uncertainty: how much of the dose reaches the vein, when, and where the rest is.

100 mL bag with a drug, 20 drops/mL gravity set, 24G cannula, 25 mL/h, child. Two arms:
    roller clamp   set by a nurse, checked at the interval sampled from the practice distribution
    controller     simple closed-loop drop-rate controller on a pinch valve
All uncertain parameters of src/infusionsim/data/params_base.yaml (and the pinch valve overlay) are sampled.

Run:  python analysis/dripito_case.py [n] [config]     (default n = 1000 per arm, about 15 min on 12 processes)
config: dripito_case (default) or microdrip_60 (60 drops/mL set, 50 mL bag, 10 mL/h; the second configuration).
Writes docs/results/<config>.json, docs/results/<config>.md, docs/figures/<config>.png,
docs/figures/<config>_ranking.png
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from infusionsim.scenario import make_params
from infusionsim.uq import format_ranking, monte_carlo, rank_inputs

ROOT = Path(__file__).resolve().parents[1]
ARMS = {"roller clamp": None, "controller": {"type": "drop_rate_controller"}}
ARMS_OF = {"pump_case": {"volumetric pump": None}}      # configurations with other arms than the two above
CONFIGS = {"dripito_case": ("params_base",), "microdrip_60": ("params_base", "overlay_microdrip_60"),
           "pump_case": ("params_base", "overlay_pump")}
OUTPUTS = {
    "delivered_fraction_at_intended_end": "Dose delivered by the intended end, fraction",
    "delivered_fraction_end": "Dose delivered when everything has stopped, fraction",
    "volume_ratio_at_intended_end": "Volume delivered by the intended end over intended volume",
    "t50_ratio": "Time to half the dose over intended time to half the dose",
    "t_bag_empty_h": "Time until the bag is empty, h",
    "frac_tubing": "Dose left in the tubing, fraction",
    "frac_chamber_pool": "Dose left in the drip chamber, fraction",
    "frac_priming_waste": "Dose lost in priming, fraction",
    "frac_hub_and_cannula": "Dose left in hub and cannula, fraction",
    "frac_bag": "Dose left in the bag, fraction",
    "n_alarms": "Device alarms per infusion",
}


def code_checksum(config: str = "dripito_case") -> str:
    """Short checksum over the model code and the parameter files this configuration reads, so that a stale
    results file can be seen. Overlays of other configurations do not enter."""
    h = hashlib.sha256()
    src = ROOT / "src" / "infusionsim"
    skip = {"cli.py", "view.py"}        # command line and 3D view: they cannot change a result
    extra = () if config in ARMS_OF else ("overlay_pinch_valve",)
    data = [src / "data" / f"{name}.yaml" for name in (*CONFIGS[config], *extra)]
    for f in sorted(f for f in src.glob("*.py") if f.name not in skip) + data:
        h.update(f.read_bytes().replace(b"\r\n", b"\n"))
    return h.hexdigest()[:12]


def main(n=1000, config="dripito_case"):
    sys.stdout.reconfigure(encoding="utf-8")
    files = CONFIGS[config]
    nom = make_params(files).nominal()
    t_int = nom["bag_nominal_mL"] / nom["rate_mLh"]
    res = {"n": n, "config": config, "intended_h": t_int, "code_checksum": code_checksum(config),
           "written": time.strftime("%d.%m.%Y %H:%M"), "arms": {}}
    md = [f"# Delivered dose with uncertainty: {config}", "",
          f"Produced by `analysis/dripito_case.py {n} {config}` with {n} samples per arm (Latin hypercube over all "
          f"uncertain parameters). {nom['bag_nominal_mL']:g} mL bag, {nom['rate_mLh']:g} mL/h, "
          f"{nom['drop_factor_nominal']:g} drops/mL set, 24G cannula. Intended: the whole dose in {t_int:g} h. "
          "Model results, not measurements. Research tool, not for clinical dosing decisions.", "",
          f"Written {res['written']}; checksum of the model code and parameter files: `{res['code_checksum']}` "
          f"(printed by `python analysis/dripito_case.py checksum {config}`; a different value means this file is stale).", ""]
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.6), sharey=True)
    fig2, axes2 = plt.subplots(2, 2, figsize=(13, 8))
    for j, (arm, dev) in enumerate(ARMS_OF.get(config, ARMS).items()):
        ps = make_params(files, device=dev)
        t0 = time.time()
        mc = monte_carlo(ps, n=n, device=dev, seed=7)
        print(f"{arm}: {n} runs in {time.time() - t0:.0f} s")
        a = {"quantiles": {}, "ranking": {}, "by_end_action": {}}
        md += [f"## Arm: {arm}", "", "| Output | 2.5 % | 25 % | median | 75 % | 97.5 % |", "|---|---|---|---|---|---|"]
        for k, text in OUTPUTS.items():
            q = mc.quantiles(k)
            a["quantiles"][k] = q.tolist()
            md.append(f"| {text} | " + " | ".join(f"{x:.3f}" for x in q) + " |")
        md.append("")
        still = float(np.mean(mc.out["still_running"])) if "still_running" in mc.out else 0.0
        a["share_still_running_at_t_max"] = still
        md += [f"Runs still flowing when the simulated time ended ({nom.get('t_max_factor', 4.0):g} times the intended "
               f"duration): {100 * still:.1f} %. Their final values are lower bounds and they have no time to empty.", ""]
        ea = np.array([s["end_action"] for s in mc.inputs])
        md += ["| End of bag practice | Share of runs | Final delivered fraction, median (2.5 to 97.5 %) | Delivered by the intended end, median |", "|---|---|---|---|"]
        for e in ("clamp", "leave", "flush"):
            m = ea == e
            if m.any():
                y = mc.out["delivered_fraction_end"][m]
                y4 = mc.out["delivered_fraction_at_intended_end"][m]
                a["by_end_action"][e] = {"share": float(m.mean()), "final": np.percentile(y, [2.5, 50, 97.5]).tolist(),
                                          "at_intended_end_median": float(np.median(y4))}
                md.append(f"| {e} | {100 * m.mean():.0f} % | {np.median(y):.3f} ({np.percentile(y, 2.5):.3f} to {np.percentile(y, 97.5):.3f}) | {np.median(y4):.3f} |")
        md.append("")
        if "pump_vtbi_rule" in mc.inputs[0]:
            vr = np.array([s["pump_vtbi_rule"] for s in mc.inputs])
            md += ["| Volume programmed on the pump | Share of runs | Final delivered fraction, median (2.5 to 97.5 %) | Delivered by the intended end, median | Dose left in the bag, median |", "|---|---|---|---|---|"]
            a["by_vtbi_rule"] = {}
            for e in ("nominal", "until_empty"):
                m = vr == e
                if m.any():
                    y = mc.out["delivered_fraction_end"][m]
                    y4 = mc.out["delivered_fraction_at_intended_end"][m]
                    yb = mc.out["frac_bag"][m]
                    a["by_vtbi_rule"][e] = {"share": float(m.mean()), "final": np.percentile(y, [2.5, 50, 97.5]).tolist(),
                                            "at_intended_end_median": float(np.median(y4)), "bag_median": float(np.median(yb))}
                    md.append(f"| {e} | {100 * m.mean():.0f} % | {np.median(y):.3f} ({np.percentile(y, 2.5):.3f} to {np.percentile(y, 97.5):.3f}) | {np.median(y4):.3f} | {np.median(yb):.3f} |")
            md.append("")
        tm = np.array([s.get("transport_mode", "laminar") for s in mc.inputs])
        md += ["| Transport in the tube | Share of runs | Final delivered fraction, median | Delivered by the intended end, median | Time to half the dose over intended, median |", "|---|---|---|---|---|"]
        a["by_transport_mode"] = {}
        for e in ("laminar", "plug"):
            m = tm == e
            if m.any():
                vals = [float(np.nanmedian(mc.out[k][m])) for k in ("delivered_fraction_end", "delivered_fraction_at_intended_end", "t50_ratio")]
                a["by_transport_mode"][e] = {"share": float(m.mean()), "final": vals[0], "at_intended_end": vals[1], "t50_ratio": vals[2]}
                md.append(f"| {e} | {100 * m.mean():.0f} % | {vals[0]:.3f} | {vals[1]:.3f} | {vals[2]:.3f} |")
        md.append("")
        if "reset_creep_on_check" in mc.inputs[0] and dev is None and nom.get("source", "gravity") != "pump":
            rc = np.array([s["reset_creep_on_check"] for s in mc.inputs])
            ci = np.array([s["check_interval_min"] for s in mc.inputs])
            md += ["Model-form choice: how much of the creep starts again when the clamp is reset at a check (0: none, "
                   "1: all). No data separate the two; the one 6 h run lies between them.", "",
                   "| Reset fraction | Runs with checks | Delivered by the intended end, median (2.5 to 97.5 %) | Volume ratio at the intended end, median |", "|---|---|---|---|"]
            a["by_reset_fraction"] = {}
            for lo, hi in ((0.0, 1 / 3), (1 / 3, 2 / 3), (2 / 3, 1.0001)):
                m = (rc >= lo) & (rc < hi) & (ci > 0)
                if m.sum() >= 10:
                    y = mc.out["delivered_fraction_at_intended_end"][m]
                    v = mc.out["volume_ratio_at_intended_end"][m]
                    a["by_reset_fraction"][f"{lo:.2f}-{min(hi, 1):.2f}"] = {"n": int(m.sum()), "at_intended_end": np.percentile(y, [2.5, 50, 97.5]).tolist(), "volume_ratio": float(np.median(v))}
                    md.append(f"| {lo:.2f} to {min(hi, 1):.2f} | {int(m.sum())} | {np.median(y):.3f} ({np.percentile(y, 2.5):.3f} to {np.percentile(y, 97.5):.3f}) | {np.median(v):.3f} |")
            m = ci == 0
            if m.sum() >= 10:
                y = mc.out["delivered_fraction_at_intended_end"][m]
                v = mc.out["volume_ratio_at_intended_end"][m]
                a["never_checked"] = {"n": int(m.sum()), "at_intended_end": np.percentile(y, [2.5, 50, 97.5]).tolist(), "volume_ratio": float(np.median(v))}
                md.append(f"| never checked | {int(m.sum())} | {np.median(y):.3f} ({np.percentile(y, 2.5):.3f} to {np.percentile(y, 97.5):.3f}) | {np.median(v):.3f} |")
            md.append("")
        for i, out in enumerate(("delivered_fraction_at_intended_end", "delivered_fraction_end")):
            rows = rank_inputs(mc, out)
            a["ranking"][out] = rows[:15]
            md += [f"Ranked causes of the spread of: {OUTPUTS[out]}", "", format_ranking(rows, top=10), ""]
            ax = axes2[i, j]
            top = rows[:10][::-1]
            ax.barh([r["input"] for r in top], [100 * r["s1_binned"] for r in top], color="C0", alpha=0.8, label="binned first-order share")
            ax.barh([r["input"] for r in top], [100 * r["srrc2"] for r in top], height=0.35, color="C1", label="rank regression share")
            ax.axvline(100 * rows[0]["noise_floor_s1"], color="0.5", ls=":", lw=0.8)
            ax.set_title(f"{arm}: {OUTPUTS[out][:48]}", fontsize=9)
            ax.set_xlabel("share of the output variance (%)")
            ax.tick_params(labelsize=7)
            if i == 0 and j == 0:
                ax.legend(fontsize=7)
        res["arms"][arm] = a
        # band figure
        ax = axes[j]
        th = mc.t_grid / 3600.0
        b = mc.band("m_frac")
        ax.fill_between(th, 100 * b[0], 100 * b[4], color="C0", alpha=0.2, label="95 % of runs")
        ax.fill_between(th, 100 * b[1], 100 * b[3], color="C0", alpha=0.4, label="50 % of runs")
        ax.plot(th, 100 * b[2], "C0", label="median")
        ax.plot([0, t_int, th[-1]], [0, 100, 100], "k--", lw=1, label="intended")
        ax.set_title(arm)
        ax.set_xlabel("time (h)")
        ax.set_xlim(0, 2.5 * t_int)
        ax.grid(alpha=0.3)
        if j == 0:
            ax.set_ylabel("drug through the cannula tip (% of the dose)")
            ax.legend(fontsize=8, loc="lower right")
        res["arms"][arm]["band_t_h"] = th.tolist()
        res["arms"][arm]["band_m_frac"] = b.tolist()
    fig.tight_layout()
    fig2.tight_layout()
    (ROOT / "docs" / "figures").mkdir(parents=True, exist_ok=True)
    (ROOT / "docs" / "results").mkdir(parents=True, exist_ok=True)
    fig.savefig(ROOT / "docs" / "figures" / f"{config}.png", dpi=130)
    fig2.savefig(ROOT / "docs" / "figures" / f"{config}_ranking.png", dpi=130)
    (ROOT / "docs" / "results" / f"{config}.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    (ROOT / "docs" / "results" / f"{config}.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "checksum":
        print(code_checksum(sys.argv[2] if len(sys.argv) > 2 else "dripito_case"))
        sys.exit(0)
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 1000, sys.argv[2] if len(sys.argv) > 2 else "dripito_case")
