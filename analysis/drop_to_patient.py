"""The drop-to-patient question: how does the volume counted at the drip chamber relate to the volume and the
drug mass that pass the cannula tip, per drop and over windows of 1, 5 and 60 minutes?

For each rate the script runs the base case (roller clamp, no device, no disturbance), then the same with
disturbances, and compares for every window

    counted volume   = detected drops x nominal drop volume (1 / drop factor)
    true volume      = volume through the cannula tip in the window
    inferred drug    = counted volume x concentration that was mixed into the bag
    true drug        = drug mass through the cannula tip in the window

It reports the ratio true / counted as: systematic part (mean over the run) and scatter (SD over windows), and
the same after an ideal calibration of the drop volume. A Monte Carlo over the uncertain parameters gives the
spread of the systematic part between sets, fluids and wards.

Run:  python analysis/drop_to_patient.py [--quick]
Writes docs/results/drop_to_patient.json, docs/results/drop_to_patient.md and docs/figures/drop_to_patient.png
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from infusionsim.patient import make_event
from infusionsim.scenario import make_params
from infusionsim.sim import run

ROOT = Path(__file__).resolve().parents[1]
WINDOWS_MIN = (1, 5, 60)


def window_stats(r, t_start, t_stop, w_s, step_s=None):
    """Ratios true / counted over sliding windows of length w_s between t_start and t_stop."""
    step_s = step_s or max(w_s / 6.0, 10.0)
    gtt = r.info["target_drops_per_min"] * 60.0 / r.info["rate_mLh"]
    dt = np.sort(r.drop_times)
    starts = np.arange(t_start, t_stop - w_s, step_s)
    n = np.searchsorted(dt, starts + w_s) - np.searchsorted(dt, starts)
    v_true = np.interp(starts + w_s, r.t, r.v_del) - np.interp(starts, r.t, r.v_del)
    m_true = np.interp(starts + w_s, r.t, r.m_del) - np.interp(starts, r.t, r.m_del)
    ok = n > 0
    v_counted = n[ok] / gtt
    c_bag = r.info["c_bag"]
    return {"n_windows": int(ok.sum()), "drops_per_window": float(n[ok].mean()) if ok.any() else 0.0,
            "vol_ratio_mean": float(np.mean(v_true[ok] / v_counted)), "vol_ratio_sd": float(np.std(v_true[ok] / v_counted)),
            "vol_ratio_min": float(np.min(v_true[ok] / v_counted)), "vol_ratio_max": float(np.max(v_true[ok] / v_counted)),
            "drug_ratio_mean": float(np.mean(m_true[ok] / (v_counted * c_bag))),
            "drug_ratio_sd": float(np.std(m_true[ok] / (v_counted * c_bag))),
            "drug_ratio_min": float(np.min(m_true[ok] / (v_counted * c_bag))),
            "drug_ratio_max": float(np.max(m_true[ok] / (v_counted * c_bag)))}


def per_drop(r, t_start, t_stop):
    """Volume through the cannula between consecutive drops against the volume of the drop that fell."""
    dt = np.asarray(r.drop_times)
    m = (dt > t_start) & (dt < t_stop)
    idx = np.where(m)[0]
    idx = idx[idx > 0]
    v_at = np.interp(dt, r.t, r.v_del)
    v_between = v_at[idx] - v_at[idx - 1]
    v_drop = r.drop_vols[idx]
    gtt = r.info["target_drops_per_min"] * 60.0 / r.info["rate_mLh"]
    return {"n": int(len(idx)), "drop_volume_mean_uL": float(v_drop.mean() * 1e3), "drop_volume_cv": float(v_drop.std() / v_drop.mean()),
            "outflow_per_interval_mean_uL": float(v_between.mean() * 1e3), "outflow_per_interval_cv": float(v_between.std() / v_between.mean()),
            "ratio_to_nominal_mean": float(v_between.mean() * gtt), "ratio_to_nominal_sd": float(np.std(v_between * gtt)),
            "ratio_to_own_drop_sd": float(np.std(v_between / v_drop))}


def one_case(rate, events=(), label="steady", prime_with_drug=1, bag=500.0, hours=None, seed=11, device=None,
             extra=None):
    over = {"rate_mLh": rate, "bag_nominal_mL": bag, "bag_overfill_mL": 0.1 * bag, "additive_mL": 0.0,
            "check_interval_min": 0.0, "end_action": "clamp", "prime_with_drug": prime_with_drug,
            "transport_mode": "laminar"}
    over.update(extra or {})
    ps = make_params(overrides=over, device=device)
    p = ps.nominal()
    hours = hours or min(8.0, 0.8 * bag / rate)
    r = run(p, events=events, device=device, seed=seed, dt_out=1.0, t_max_s=hours * 3600.0)
    r.info["c_bag"] = p["dose"] / (p["bag_nominal_mL"] + p["bag_overfill_mL"] + p["additive_mL"])
    t0, t1 = 600.0, r.t[-1] - 60.0
    out = {"label": label, "rate_mLh": rate, "hours": hours, "flow_start_mLh": r.at(600.0, "q_can"),
           "flow_end_mLh": r.at(t1, "q_can"), "per_drop": per_drop(r, t0, t1)}
    for w in WINDOWS_MIN:
        if t1 - t0 > 2 * w * 60:
            out[f"window_{w}min"] = window_stats(r, t0, t1, w * 60.0)
    return out, r


def report(res) -> str:
    """The answer in words and tables, from the numbers of this run."""
    s = res["systematic"]
    md = ["# Drop count and what reaches the patient", "",
          "Produced by `analysis/drop_to_patient.py`. Model results, not measurements. Research tool, not for "
          "clinical dosing decisions.", "",
          "Question: is the volume the patient receives equal to the volume of the drops that fell, per drop and "
          "over time, and what does that mean for the drug?", "",
          "Counted volume = detected drops x nominal drop volume (0.05 mL for a 20 drops/mL set). "
          "True volume = volume through the cannula tip.", "",
          "## 1. Volume, steady line", "",
          "Roller clamp set once to the rate in the first column and not reset, so the flow falls during the run "
          "(creep) and the drops per window are fewer than the starting rate gives. Windows slide over the run; "
          "windows without a drop are left out.", "",
          "| Rate (mL/h) | Window | Drops per window | True / counted, mean | Scatter between windows (SD) | Lowest | Highest |",
          "|---|---|---|---|---|---|---|"]
    for c in res["steady"]:
        for w in WINDOWS_MIN:
            k = f"window_{w}min"
            if k in c:
                x = c[k]
                md.append(f"| {c['rate_mLh']} | {w} min | {x['drops_per_window']:.1f} | {x['vol_ratio_mean']:.3f} | "
                          f"{x['vol_ratio_sd']:.4f} | {x['vol_ratio_min']:.3f} | {x['vol_ratio_max']:.3f} |")
    md += ["", "Per drop:", "", "| Rate (mL/h) | Drop volume (uL) | Drop volume CV | Outflow at the cannula per drop interval, CV |",
           "|---|---|---|---|"]
    for c in res["steady"]:
        pd = c["per_drop"]
        md.append(f"| {c['rate_mLh']} | {pd['drop_volume_mean_uL']:.1f} | {100 * pd['drop_volume_cv']:.1f} % | "
                  f"{100 * pd['outflow_per_interval_cv']:.1f} % |")
    md += ["",
           f"Systematic part: the mean of true / counted is the true mean drop volume over the nominal one. Over the "
           f"parameter distributions ({s['n']} samples: drop volume of the set, rate, temperature, surface tension of "
           f"the solution) it is {s['mean']:.3f} with SD {s['sd']:.3f} (95 % of samples between {s['p2_5']:.3f} and "
           f"{s['p97_5']:.3f}).", "",
           "## 2. Volume, with patient disturbances", "",
           "Roller clamp, crying, arm raised, cuff, coughing fit, elbow flexed, bag lowered, room warming.", "",
           "| Rate (mL/h) | Window | True / counted, mean | SD | Lowest | Highest |", "|---|---|---|---|---|---|"]
    for c in res["disturbed"]:
        for w in WINDOWS_MIN:
            x = c[f"window_{w}min"]
            md.append(f"| {c['rate_mLh']} | {w} min | {x['vol_ratio_mean']:.3f} | {x['vol_ratio_sd']:.4f} | "
                      f"{x['vol_ratio_min']:.3f} | {x['vol_ratio_max']:.3f} |")
    md += ["", "## 3. Drug", "",
           "100 mL bag, 25 mL/h, controller, not flushed. Inferred = counted volume x the concentration mixed into "
           "the bag.", ""]
    for label, rows in res["whole_infusion"].items():
        md += [f"Line {label}:", "", "| Time (min) | Drops | Counted volume (mL) | True volume (mL) | Drug inferred from drops (% of dose) | Drug through the cannula (% of dose) |",
               "|---|---|---|---|---|---|"]
        for r in rows:
            md.append(f"| {r['t_min']:.0f} | {r['drops']} | {r['counted_volume_mL']:.1f} | {r['true_volume_mL']:.1f} | "
                      f"{100 * r['inferred_drug_frac']:.1f} | {100 * r['true_drug_frac']:.1f} |")
        md.append("")
    md += ["## 4. What a drop measurement can and cannot claim", "",
           "Can claim:", "",
           "- Volume over tens of minutes. Between the drip tip and the cannula the line stores less than one drop "
           "in normal running, so every drop that falls pushes its own volume through the cannula within a second. "
           "Over 60 min the scatter of true / counted is a fraction of a percent at every rate.",
           "- That flow has stopped or changed (the drop interval reacts within one or two drops).", "",
           "Cannot claim without more information:", "",
           "- Volume in absolute terms better than the drop volume is known. The nominal drop volume is off by a "
           "few percent, differently for each set type, fluid and temperature. This is the largest term and it is a "
           "bias: averaging does not remove it. One gravimetric calibration of the set type and fluid removes most "
           "of it.",
           "- Volume over short windows at low rates. At 5 mL/h a 20 drops/mL set gives 1.7 drops per minute, so a "
           "1 min count is off by up to one drop. Using the time between drops (not counts per window) avoids "
           "this.",
           "- Drug mass. The drops say what volume left the chamber, not what concentration left the cannula. If "
           "the line was primed with plain carrier, the first volume of about the tubing content delivers no drug "
           "(second table of section 3). At the end the drug "
           "still in the tubing and chamber has been counted as drops but has not reached the patient unless the "
           "line is flushed.",
           "- Where the fluid went. Drops fall the same way when the cannula has left the vein.", ""]
    return "\n".join(md) + "\n"


def main(quick=False):
    sys.stdout.reconfigure(encoding="utf-8")
    res = {"steady": [], "disturbed": [], "carrier_primed": None, "systematic": {}}
    rates = (5, 25, 100) if quick else (5, 10, 25, 50, 100, 200)
    runs = {}
    for q in rates:
        out, r = one_case(q)
        res["steady"].append(out)
        runs[q] = r
        pd = out["per_drop"]
        print(f"steady {q:4d} mL/h: flow {out['flow_start_mLh']:.1f} to {out['flow_end_mLh']:.1f}; drop {pd['drop_volume_mean_uL']:.1f} uL "
              f"CV {100*pd['drop_volume_cv']:.1f} %, outflow per drop interval CV {100*pd['outflow_per_interval_cv']:.1f} %")
        for w in WINDOWS_MIN:
            k = f"window_{w}min"
            if k in out:
                s = out[k]
                print(f"    {w:2d} min: {s['drops_per_window']:6.1f} drops, volume true/counted {s['vol_ratio_mean']:.4f} "
                      f"SD {s['vol_ratio_sd']:.4f} (min {s['vol_ratio_min']:.3f}, max {s['vol_ratio_max']:.3f}); "
                      f"drug true/inferred {s['drug_ratio_mean']:.4f} SD {s['drug_ratio_sd']:.4f}")
    # disturbances at 25 mL/h: crying, arm raised, cuff, room warming, elbow flexed
    ev = [make_event("room_warms", 20 * 60), make_event("crying", 60 * 60), make_event("arm_raised", 80 * 60),
          make_event("bp_cuff_same_arm", 100 * 60), make_event("coughing_fit", 120 * 60),
          make_event("elbow_flexed", 140 * 60), make_event("bag_lowered", 160 * 60)]
    for q in ((25,) if quick else (10, 25)):
        out, r = one_case(q, events=ev, label="disturbed", bag=500.0, hours=4.0)
        res["disturbed"].append(out)
        runs[("dist", q)] = r
        for w in WINDOWS_MIN:
            s = out[f"window_{w}min"]
            print(f"disturbed {q} mL/h {w:2d} min: volume true/counted {s['vol_ratio_mean']:.4f} SD {s['vol_ratio_sd']:.4f} "
                  f"(min {s['vol_ratio_min']:.3f}, max {s['vol_ratio_max']:.3f})")
    # drug: line primed with plain carrier, 100 mL bag at 25 mL/h, whole infusion
    for label, pw in (("primed with drug solution", 1), ("primed with plain carrier", 0)):
        over = {"check_interval_min": 0.0, "end_action": "clamp", "prime_with_drug": pw, "transport_mode": "laminar"}
        ps = make_params(overrides=over, device={"type": "drop_rate_controller"})
        p = ps.nominal()
        r = run(p, device={"type": "drop_rate_controller"}, seed=5, dt_out=5.0)
        gtt = p["drop_factor_nominal"]
        c_bag = p["dose"] / (p["bag_nominal_mL"] + p["bag_overfill_mL"] + p["additive_mL"])
        rows = []
        t_end_min = r.t[-1] / 60.0
        for tm in [x for x in (15, 30, 60, 120, 180, 240) if x < t_end_min] + [t_end_min]:
            n = int(np.searchsorted(np.sort(r.drop_times), tm * 60.0))
            rows.append({"t_min": float(tm), "drops": n, "counted_volume_mL": n / gtt, "true_volume_mL": r.at(tm * 60.0, "v_del"),
                         "inferred_drug_frac": n / gtt * c_bag / p["dose"], "true_drug_frac": r.at(tm * 60.0) / p["dose"]})
        res.setdefault("whole_infusion", {})[label] = rows
        runs[label] = r
        print(label)
        for row in rows:
            print(f"    t={row['t_min']:6.1f} min drops {row['drops']:5d}: counted {row['counted_volume_mL']:6.2f} mL, true {row['true_volume_mL']:6.2f} mL; "
                  f"drug inferred {100*row['inferred_drug_frac']:5.1f} %, true {100*row['true_drug_frac']:5.1f} % of the dose")
    # systematic part: spread of (volume per counted drop) x drop factor over the uncertain parameters
    n_mc = 48 if quick else 400
    ps = make_params(overrides={"check_interval_min": 0.0, "end_action": "clamp", "bag_nominal_mL": 250.0,
                                "bag_overfill_mL": 25.0})
    mc_ratio = []
    samples = ps.sample(n_mc, seed=21)
    from infusionsim.line import GravityLine
    for k, p in enumerate(samples):
        line = GravityLine(p, seed=k)
        q = p["rate_mLh"] * 1e-6 / 3600.0
        mc_ratio.append(line.mean_drop_volume(q) * 1e6 * p["drop_factor_nominal"])
    mc_ratio = np.array(mc_ratio)
    res["systematic"] = {"n": n_mc, "mean": float(mc_ratio.mean()), "sd": float(mc_ratio.std()),
                         "p2_5": float(np.percentile(mc_ratio, 2.5)), "p97_5": float(np.percentile(mc_ratio, 97.5))}
    print("systematic ratio true/counted volume over parameter uncertainty:", res["systematic"])

    out_dir = ROOT / "docs" / "results"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "drop_to_patient.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    (out_dir / "drop_to_patient.md").write_text(report(res), encoding="utf-8")

    # figure
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.4))
    r = runs[25]
    gtt = 20.0
    dtm = np.sort(r.drop_times)
    for w, col in zip(WINDOWS_MIN, ("#9ecae1", "#3182bd", "#08306b")):
        starts = np.arange(600.0, r.t[-1] - w * 60.0 - 60.0, max(w * 10.0, 10.0))
        n = np.searchsorted(dtm, starts + w * 60.0) - np.searchsorted(dtm, starts)
        v = np.interp(starts + w * 60.0, r.t, r.v_del) - np.interp(starts, r.t, r.v_del)
        ax[0].plot((starts + w * 30.0) / 60.0, v / (n / gtt), ".", ms=2 if w == 1 else 4, color=col, label=f"{w} min windows")
    ax[0].axhline(1.0, color="k", lw=0.8)
    ax[0].set_xlabel("time (min)")
    ax[0].set_ylabel("volume through cannula / (drops x 0.05 mL)")
    ax[0].set_title("25 mL/h, no disturbance")
    ax[0].legend(fontsize=8)
    r = runs[("dist", 25)]
    dtm = np.sort(r.drop_times)
    for w, col in zip((1, 5), ("#9ecae1", "#3182bd")):
        starts = np.arange(600.0, r.t[-1] - w * 60.0 - 60.0, 10.0)
        n = np.searchsorted(dtm, starts + w * 60.0) - np.searchsorted(dtm, starts)
        v = np.interp(starts + w * 60.0, r.t, r.v_del) - np.interp(starts, r.t, r.v_del)
        okw = n > 0
        ax[1].plot((starts[okw] + w * 30.0) / 60.0, v[okw] / (n[okw] / gtt), ".", ms=2 if w == 1 else 4, color=col, label=f"{w} min windows")
    for e in ev:
        ax[1].axvline(e.t0 / 60.0, color="0.6", lw=0.6)
        ax[1].text(e.t0 / 60.0, 1.19, e.name.replace("_", " "), rotation=90, fontsize=6, va="top", ha="right")
    ax[1].axhline(1.0, color="k", lw=0.8)
    ax[1].set_ylim(0.8, 1.2)
    ax[1].set_xlabel("time (min)")
    ax[1].set_title("25 mL/h, with disturbances")
    ax[1].legend(fontsize=8, loc="lower left")
    for label, ls in (("primed with drug solution", "-"), ("primed with plain carrier", "--")):
        r = runs[label]
        n = np.searchsorted(np.sort(r.drop_times), r.t)
        c_bag = r.info["dose"] / 115.0
        ax[2].plot(r.t / 60.0, 100 * r.m_del / r.info["dose"], "C3", ls=ls, label="drug through the cannula, " + label)
        if ls == "-":
            ax[2].plot(r.t / 60.0, 100 * n / gtt * c_bag / r.info["dose"], "C0", label="drops x 0.05 mL x bag concentration")
    ax[2].set_xlabel("time (min)")
    ax[2].set_ylabel("percent of the dose")
    ax[2].set_title("100 mL bag, 25 mL/h, controller, not flushed")
    ax[2].legend(fontsize=7)
    fig.tight_layout()
    (ROOT / "docs" / "figures").mkdir(parents=True, exist_ok=True)
    fig.savefig(ROOT / "docs" / "figures" / "drop_to_patient.png", dpi=130)
    print("written", out_dir / "drop_to_patient.json")


if __name__ == "__main__":
    main(quick="--quick" in sys.argv)
