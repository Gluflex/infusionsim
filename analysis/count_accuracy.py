"""How much does the accuracy of the drop count matter for what reaches the patient?

Dripito case (100 mL bag, 25 mL/h, 20 drops/mL), nominal parameters, not flushed. The share of drops the sensor
misses is varied; everything else is held. Two uses of the count:
    monitor      roller clamp set once and reset hourly; the count is only used to estimate the volume
    controller   the simple closed-loop controller of devices.py acts on the count (not the Dripito firmware)
False counts (one drop counted twice) are not modelled.

Run:  python analysis/count_accuracy.py
Writes docs/results/count_accuracy.md and docs/results/count_accuracy.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

from infusionsim.scenario import make_params
from infusionsim.sim import run

ROOT = Path(__file__).resolve().parents[1]
MISS = (0.0, 0.005, 0.01, 0.02, 0.05, 0.10, 0.20)
SEEDS = range(8)
DEV = {"type": "drop_rate_controller"}


def one(p, device, seed):
    r = run(p, device=device, seed=seed)
    ti = 0.5 * r.info["t_intended_s"]          # half way: the bag still holds liquid in every arm
    v = r.at(ti, "v_del")
    counted = r.at(ti, "n_detected") / p["drop_factor_nominal"]
    fallen = r.at(ti, "n_drops") / p["drop_factor_nominal"]
    q60 = (np.interp(r.t + 60.0, r.t, r.v_del) - r.v_del) * 60.0
    return {"vol_ratio": v / (r.info["rate_mLh"] * ti / 3600.0), "counted_over_true": counted / v,
            "fallen_over_true": fallen / v, "t_empty_h": (r.info["t_bag_empty_s"] or float("nan")) / 3600.0,
            "q_max": float(q60[(r.t > 600.0) & (r.t < ti)].max()),
            "alarms": float(sum(1 for t, _ in r.alarms if t < ti))}


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    res = {}
    md = ["# Does the accuracy of the drop count matter?", "",
          "Produced by `analysis/count_accuracy.py`. Model results, not measurements. Research tool, not for clinical "
          "dosing decisions.", "",
          "Dripito case, nominal parameters, 8 runs per row (different random drops), values at half the intended "
          "time (2 h, intended 50 mL; later the bag runs empty and hides the difference): mean (standard deviation). The sensor misses the stated share of drops at random. False counts "
          "are not modelled. The controller is the simple one of this package, not the Dripito firmware.", ""]
    for arm, dev, over in (("monitor (roller clamp reset hourly)", None, {"check_interval_min": 60.0}),
                           ("controller", DEV, {})):
        md += [f"## {arm}", "",
               "| Drops missed | Volume delivered by 2 h over intended | Counted volume over true volume | Bag empty after (h) | Highest 60 s flow after minute 10 (mL/h) | Alarms before 2 h |",
               "|---|---|---|---|---|---|"]
        res[arm] = {}
        for miss in MISS:
            p = make_params(overrides=dict(over, end_action="clamp", sensor_miss_prob=miss), device=dev).nominal()
            rows = [one(p, dev, s) for s in SEEDS]
            m = {k: (float(np.mean([r[k] for r in rows])), float(np.std([r[k] for r in rows]))) for k in rows[0]}
            res[arm][str(miss)] = m
            md.append(f"| {100 * miss:g} % | {m['vol_ratio'][0]:.3f} ({m['vol_ratio'][1]:.3f}) | "
                      f"{m['counted_over_true'][0]:.3f} ({m['counted_over_true'][1]:.3f}) | "
                      f"{m['t_empty_h'][0]:.2f} ({m['t_empty_h'][1]:.2f}) | {m['q_max'][0]:.1f} | {m['alarms'][0]:.1f} |")
            print(md[-1])
        md.append("")
    base = res["controller"]["0.0"]
    c = res["controller"]
    md += ["## Reading", "",
           f"- With a perfect count the counted volume is {base['counted_over_true'][0]:.3f} of the true volume at "
           "nominal parameters. That offset is the drop volume (nominal 50 uL against the true mean), not the count. "
           "Across sets and fluids it is 0.89 to 1.08 (`docs/results/drop_to_patient.md`).",
           "- A monitor under-reads the volume by the share of drops it misses, one to one.",
           f"- The controller of this package: volume by 2 h over intended is {c['0.0']['vol_ratio'][0]:.3f} with a "
           f"perfect count, {c['0.01']['vol_ratio'][0]:.3f} with 1 % missed, {c['0.05']['vol_ratio'][0]:.3f} with 5 % "
           f"and {c['0.2']['vol_ratio'][0]:.3f} with 20 %.",
           "- Compare with what a count cannot see at all: the drug still in the line at the end "
           "(`docs/results/dripito_case.md`) and whether the fluid goes into the vein.", ""]
    (ROOT / "docs" / "results").mkdir(parents=True, exist_ok=True)
    (ROOT / "docs" / "results" / "count_accuracy.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    (ROOT / "docs" / "results" / "count_accuracy.json").write_text(json.dumps(res, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
