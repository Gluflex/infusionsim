"""Every setup of src/infusionsim/data/setups.yaml on the same infusion, with and without disturbances.

    python analysis/setups.py [seed]

One run per setup and disturbance set at nominal parameters (no Monte Carlo), so the table shows how the setups
differ, not how uncertain each one is. Writes docs/results/setups.md and docs/results/setups.json.
Research tool. Not for clinical dosing decisions.
"""
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
T_READ_S = 2 * 3600.0


def one(job):
    key, dist, seed = job
    from infusionsim.sim import run
    from infusionsim.view import setup_scenario
    sc = setup_scenario(key, dist, seed=seed)
    p = sc.params.nominal()
    r = run(p, events=sc.build_events(), device=sc.device, seed=seed, monitors=sc.monitors)
    ti = r.info["t_intended_s"]
    v_true = r.at(T_READ_S, "v_del")
    row = {"setup": key, "disturbances": dist, "rate_mLh": r.info["rate_mLh"], "t_intended_h": ti / 3600.0,
           "volume_at_2h_mL": v_true, "volume_at_intended_end_mL": r.at(ti, "v_del"),
           "dose_at_intended_end": r.at(ti) / r.info["dose"], "dose_at_end": float(r.m_del[-1] / r.info["dose"]),
           "alarms": [name for _, name in r.alarms], "reading_minus_true_at_2h_mL": {}}
    for name, e in r.est.items():
        row["reading_minus_true_at_2h_mL"][name] = float(np.interp(T_READ_S, r.t, e["v"])) - v_true
    for m in sc.monitors:
        if m.get("type") == "dripito_v2":
            from infusionsim.adapters.dripito_versions import DripitoV2
            row["v2_volume_ratio_of_this_run"] = DripitoV2(seed=seed).volume_ratio
    return row


def main(seed: int = 0) -> None:
    from infusionsim.view import load_setups
    cat = load_setups()
    # a setup with the key `needs` is not run by sim.run (the firmware in its bench loop); it has no row here
    keys = [k for k, v in cat["setups"].items() if not v.get("needs")]
    jobs = [(k, d, seed) for d in ("none", "bad_day") for k in keys]
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=6) as ex:
        rows = list(ex.map(one, jobs))
    rate, t_int = rows[0]["rate_mLh"], rows[0]["t_intended_h"]
    md = ["# The setups side by side", "",
          f"Produced by `analysis/setups.py {seed}` on {time.strftime('%d.%m.%Y %H:%M')}. One run per setup at nominal "
          f"parameters, seed {seed}: 100 mL bag, {rate:g} mL/h, 20 drops/mL set (the hospital pump uses its own pump "
          f"set), intended end after {t_int:g} h. The setups are defined in `src/infusionsim/data/setups.yaml`. "
          "Model results, not measurements. Research tool, not for clinical dosing decisions.", "",
          "One run each shows how the setups differ. It does not show the uncertainty of any of them: for that see "
          "`dripito_case.md` (roller clamp and controller) and `pump_case.md`. The low-cost pump rests on estimates "
          "only (`src/infusionsim/data/overlay_pump_lowcost.yaml`); its row says what those estimates imply, nothing "
          "about a real pump.", ""]
    for dist in ("none", "bad_day"):
        md += [f"## Disturbances: {cat['disturbances'][dist]['label']}", "",
               f"| Setup | Volume in the vein at 2 h, mL (intended {rate * 2:g}) | At the intended end, mL (intended "
               f"{rate * t_int:g}) | Dose in the vein at the intended end | Dose in the vein when all has stopped | "
               "Alarms | Reading minus true volume at 2 h, mL (percent of the true volume) |", "|---|---|---|---|---|---|---|"]
        for r in rows:
            if r["disturbances"] != dist:
                continue
            est = "; ".join(f"{k} {v:+.2f} ({100 * v / r['volume_at_2h_mL']:+.1f} %)"
                            for k, v in r["reading_minus_true_at_2h_mL"].items()) or "no reading"
            md.append(f"| {cat['setups'][r['setup']]['label']} | {r['volume_at_2h_mL']:.1f} | "
                      f"{r['volume_at_intended_end_mL']:.1f} | {100 * r['dose_at_intended_end']:.1f} % | "
                      f"{100 * r['dose_at_end']:.1f} % | {len(r['alarms'])} | {est} |")
        md.append("")
    v2 = next(r for r in rows if r["setup"] == "dripito_v2")
    md += ["Notes:", "",
           "- `ideal_drop_count` is a counter that misses nothing and uses the nominal drop volume of the set. It is in "
           "each gravity setup as the reference for the Dripito readings.",
           f"- Dripito v2 drew the volume ratio {v2['v2_volume_ratio_of_this_run']:g} for this run (one of the four "
           "measured Rev-B runs: 1.051, 0.893, 1.081, 0.803). With another seed its reading error changes by that "
           "ratio; the stretches without counted drops take about a further 6 % off.",
           "- Dripito v1 and v2 only watch. The line they watch is the roller clamp line, so the delivered volume is "
           "the same in the first three rows.",
           "- `pump_display` is the volume the pump shows (set rate times running time).", ""]
    out = ROOT / "docs" / "results"
    (out / "setups.md").write_text("\n".join(md), encoding="utf-8", newline="\n")
    (out / "setups.json").write_text(json.dumps({"seed": seed, "rows": rows}, indent=1), encoding="utf-8", newline="\n")
    print("\n".join(md))
    print(f"written {out / 'setups.md'} in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 0)
