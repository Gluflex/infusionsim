"""Pump model against the technical data of three pump manuals.

A. Time to the downstream occlusion alarm. The compliance of the line below the pump was calibrated on the three
   25 mL/h values of manual 1. Checks: the same manual at 1 and 100 mL/h, and a second manual (another maker)
   at 1, 25 and 100 mL/h and four alarm pressures.
B. Bolus after the occlusion is released, with the pump's bolus reduction (calibrated on manual 1; shown only).
C. Trumpet curve (IEC 60601-2-24: largest and smallest error of the mean flow in windows of 2, 5, 11, 19 and
   31 min during the second hour, sampled every 30 s). One number, the pause share of the pump cycle, was
   fitted to the 2 min windows of the three manuals at 1 and 25 mL/h together, so all 2 min values are
   calibration. The longer windows are weak checks only: for a periodic flow the spread falls about in
   proportion to cycle time over window, so they follow largely from the 2 min value. The mean error of each
   pump is removed (the model pump runs with bias 0), because the bias is an input and not a prediction.

Sources: research/notes/F_pump.md, files in research/downloads/F_pump/. Manual 1: bbraun_space_ifu_shopify.pdf
pp. 66 and 69. Manual 2: agilia_volumat_mc_shopify.pdf p. 53. Manual 3: alaris_gp_user_manual_shopify.pdf DFU
p. 37 (figure reading). Manual 4: fk_ifu_agilia_vp_4_3_de.pdf pp. 108 to 110 (printed values).

Run:  python validation/pump_manuals.py
Writes validation/results/pump_manuals.json and docs/figures/pump_manuals.png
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

from infusionsim.patient import Event
from infusionsim.scenario import make_params
from infusionsim.sim import run

ROOT = Path(__file__).resolve().parents[1]
MMHG = 0.133322      # kPa
# alarm pressure mmHg -> {rate mL/h: time to alarm s}
OCC_1 = {226: {1: 547, 25: 33, 100: 7}, 563: {1: 1553, 25: 74, 100: 15}, 900: {1: 2810, 25: 126, 100: 24}}
OCC_2 = {100: {1: 420, 25: 15, 100: 2}, 300: {1: 1320, 25: 45, 100: 9}, 400: {1: 2040, 25: 56, 100: 12},
         750: {1: 3480, 25: 112, 100: 27}}
BOLUS_1 = {226: 0.0347, 563: 0.0987, 900: 0.1787}       # mL, largest bolus after release
WINDOWS = (2, 5, 11, 19, 31)
# trumpet: rate -> pump -> (max list, min list) in percent, second hour
TRUMPET = {
    1: {"manual 1 (figure reading)": ([32.8, 23.4, 13.3, 3.8, 3.2], [-37.8, -25.8, -16.3, -6.3, -6.9]),
        "manual 3 (figure reading)": ([12.7, 6.4, 3.9, 2.3, 1.7], [-8.0, -5.0, -1.5, -0.6, 0.5]),
        "manual 4 (printed)": ([25.1, 12.9, 4.3, 1.7, 0.6], [-43.2, -11.7, -7.7, -3.7, -4.2])},
    25: {"manual 1 (figure reading)": ([2.1, 0.6, 0.3, 0.1, 0.1], [-1.8, -1.0, -0.5, -0.2, -0.3]),
         "manual 3 (figure reading)": ([1.4, 1.1, 1.0, 1.0, 1.0], [-0.3, 0.1, 0.2, 0.2, 0.4]),
         "manual 4 (printed)": ([-2.5, -3.5, -4.1, -4.2, -4.3], [-6.3, -5.3, -4.7, -4.7, -4.5])},
}


def base(rate, **over):
    o = {"rate_mLh": float(rate), "bag_nominal_mL": 500.0, "bag_overfill_mL": 30.0, "end_action": "clamp",
         "pump_bias": 0.0, "pump_vtbi_rule": "until_empty", "alarm_response_min": 600.0}
    o.update(over)
    return make_params(("params_base", "overlay_pump"), overrides=o).nominal()


def occlusion(args):
    rate, mmhg, relief = args
    p = base(rate, pump_occl_alarm_kPa=mmhg * MMHG, pump_occl_relief_frac=relief)
    t0 = 600.0
    t_hold = 4500.0
    ev = [Event("kink", t0, float("inf"), rise=0.05, hold=t_hold, fall=0.05, name="occlusion")]
    r = run(p, events=ev, seed=1, dt_out=1.0, t_max_s=t0 + t_hold + 120.0)
    t_al = [t for t, a in r.alarms if a == "pump_occlusion_downstream"]
    t_alarm = t_al[0] - t0 if t_al else float("nan")
    bolus = r.at(t0 + t_hold + 100.0, "v_del") - r.at(t0 + t_hold - 5.0, "v_del")
    return rate, mmhg, relief, t_alarm, bolus


def trumpet(rate):
    p = base(rate)
    r = run(p, seed=1, dt_out=30.0, t_max_s=7300.0)
    sel = (r.t >= 3600.0 - 1e-6) & (r.t <= 7200.0 + 1e-6)
    v = r.v_del[sel]
    out = {}
    for w in WINDOWS:
        n = w * 2
        q = (v[n:] - v[:-n]) / (w / 60.0)
        out[w] = (100 * (q.max() / rate - 1.0), 100 * (q.min() / rate - 1.0))
    return rate, out


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    jobs = [(rate, mm, 0.0) for mm in sorted(set(OCC_1) | set(OCC_2)) for rate in (1, 25, 100)]
    jobs += [(25, mm, 0.8) for mm in OCC_1]
    with ProcessPoolExecutor(max_workers=10) as ex:
        occ = list(ex.map(occlusion, jobs))
        tr = dict(ex.map(trumpet, (1, 25)))
    res = {"occlusion": [], "bolus": [], "trumpet": {}}
    print("A. Time to the downstream occlusion alarm (s)")
    print("| Manual | Alarm pressure (mmHg) | Rate (mL/h) | Manual | Model | Model / manual | Used for |")
    print("|---|---|---|---|---|---|---|")
    ratios = []
    for tag, table in (("1", OCC_1), ("2", OCC_2)):
        for mm, row in table.items():
            for rate, t_ref in row.items():
                t_mod = next(o[3] for o in occ if o[0] == rate and o[1] == mm and o[2] == 0.0)
                use = "calibration" if (tag == "1" and rate == 25) else "check"
                res["occlusion"].append({"manual": tag, "mmHg": mm, "rate": rate, "t_manual_s": t_ref, "t_model_s": t_mod, "use": use})
                if use == "check":
                    ratios.append(t_mod / t_ref)
                print(f"| {tag} | {mm} | {rate} | {t_ref} | {t_mod:.0f} | {t_mod / t_ref:.2f} | {use} |")
    ratios = np.array(ratios)
    within = float(np.mean(np.abs(ratios - 1.0) <= 0.30))
    res["occlusion_check"] = {"n": int(len(ratios)), "median_ratio": float(np.median(ratios)), "min": float(ratios.min()),
                              "max": float(ratios.max()), "share_within_30pct": within}
    print(f"\nChecks: n = {len(ratios)}, model / manual median {np.median(ratios):.2f}, range {ratios.min():.2f} to {ratios.max():.2f}, "
          f"{100 * within:.0f} % within 30 % (manual 2 states its own times can vary by 20 %).")
    print("\nB. Bolus after release at 25 mL/h (mL), manual 1 states the largest value")
    print("| Alarm pressure (mmHg) | Manual 1, largest | Model without reduction | Model with reduction 0.8 |")
    print("|---|---|---|---|")
    for mm, b_ref in BOLUS_1.items():
        b0 = next(o[4] for o in occ if o[0] == 25 and o[1] == mm and o[2] == 0.0)
        b8 = next(o[4] for o in occ if o[0] == 25 and o[1] == mm and o[2] == 0.8)
        res["bolus"].append({"mmHg": mm, "manual_max_mL": b_ref, "model_no_reduction_mL": b0, "model_reduction_mL": b8})
        print(f"| {mm} | {b_ref:.3f} | {b0:.3f} | {b8:.3f} |")
    print("\nC. Trumpet curve, second hour: half the spread between the largest and smallest error (%), per window")
    print("| Rate (mL/h) | Source | " + " | ".join(f"{w} min" for w in WINDOWS) + " |")
    print("|---|---|" + "---|" * len(WINDOWS))
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.4))
    for j, rate in enumerate((1, 25)):
        mod = [0.5 * (tr[rate][w][0] - tr[rate][w][1]) for w in WINDOWS]
        res["trumpet"][str(rate)] = {"model_half_spread_pct": mod, "model_max_min": {str(w): tr[rate][w] for w in WINDOWS}, "manuals": {}}
        for name, (mx, mn) in TRUMPET[rate].items():
            hs = [0.5 * (a - b) for a, b in zip(mx, mn)]
            res["trumpet"][str(rate)]["manuals"][name] = hs
            print(f"| {rate} | {name} | " + " | ".join(f"{x:.1f}" for x in hs) + " |")
            mid = [0.5 * (a + b) for a, b in zip(mx, mn)]
            ax[j].plot(WINDOWS, np.array(mx) - np.array(mid), "o-", ms=4, lw=0.9, label=name)
            ax[j].plot(WINDOWS, np.array(mn) - np.array(mid), "o-", ms=4, lw=0.9, color=ax[j].lines[-1].get_color())
        print(f"| {rate} | model | " + " | ".join(f"{x:.1f}" for x in mod) + " |")
        ax[j].plot(WINDOWS, mod, "k--", lw=1.6, label="model")
        ax[j].plot(WINDOWS, [-x for x in mod], "k--", lw=1.6)
        ax[j].set_title(f"{rate} mL/h, second hour, mean error of each pump removed", fontsize=9)
        ax[j].set_xlabel("observation window (min)")
        ax[j].set_ylabel("largest and smallest error of the mean flow (%)")
        ax[j].grid(alpha=0.3)
        ax[j].legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(ROOT / "docs" / "figures" / "pump_manuals.png", dpi=130)
    out = ROOT / "validation" / "results"
    out.mkdir(parents=True, exist_ok=True)
    (out / "pump_manuals.json").write_text(json.dumps(res, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
