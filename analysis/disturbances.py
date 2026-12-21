"""Disturbance scenarios with and without a device.

Base case: 100 mL bag, 25 mL/h, 20 drops/mL set, 24G cannula, nominal parameters, line not flushed.
Arms:
    clamp_once      roller clamp set at the start and never touched
    clamp_hourly    roller clamp, drop rate reset every 60 min (with the nominal resetting error)
    controller      simple closed-loop drop-rate controller on a pinch valve (devices.DropRateController)
    pump            volumetric pump (pump.py, data/overlay_pump.yaml), programmed for the nominal bag volume
Each disturbance from the library starts at minute 60. The script reports, per arm, the delivered volume and
drug mass at the intended end (4 h) against the intended course and against the undisturbed run of the same arm,
the alarms, the largest flow after the disturbance and the largest blood reflux into the line.

Run:  python analysis/disturbances.py [--quick]
Writes docs/results/disturbances.json, docs/results/disturbances.md, docs/figures/disturbances.png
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
ARMS = {
    "clamp_once": (None, {"check_interval_min": 0.0}),
    "clamp_hourly": (None, {"check_interval_min": 60.0}),
    "controller": ({"type": "drop_rate_controller"}, {}),
    "pump": (None, {}),
}
FILES = {"pump": ("params_base", "overlay_pump")}
NO_FLOW_EFFECT = ("hook_force", "bag_swing", "tube_off_hook")      # kinds that act only on a weighing sensor
T_EVENT = 75 * 60.0      # not at the same moment as an hourly check
T_REPORT = 3 * 3600.0    # the controller arm has emptied the bag before the intended end of 4 h
BAD_DAY = [("crying", 30), ("arm_raised", 50), ("elbow_flexed", 70), ("bp_cuff_same_arm", 90), ("coughing_fit", 100),
           ("patient_sits_up", 110), ("tube_kinked", 140), ("stand_bumped", 160), ("room_warms", 20)]


def job(args):
    arm, name, variant = args
    device, over = ARMS[arm]
    over = dict(over)
    over["end_action"] = "clamp"
    ps = make_params(FILES.get(arm, ("params_base",)), overrides=over, device=device)
    p = ps.nominal()
    lib = load_disturbances()
    if name == "none":
        ev = []
    elif name == "bad_day":
        ev = [make_event(n, t * 60.0, lib) for n, t in BAD_DAY]
    else:
        kw = {}
        if variant in ("low", "high") and "range" in lib[name]:
            kw["magnitude"] = lib[name]["range"][0 if variant == "low" else 1]
        ev = [make_event(name, T_EVENT, lib, **kw)]
    r = run(p, events=ev, device=device, seed=4, dt_out=2.0)
    ti = T_REPORT
    q60 = (np.interp(r.t + 60.0, r.t, r.v_del) - r.v_del) * 60.0     # mL/h, mean over the next 60 s
    after = r.t >= (T_EVENT if name != "bad_day" else 0.0)
    out = {"arm": arm, "disturbance": name, "variant": variant,
           "v_at_end_mL": r.at(ti, "v_del"), "m_frac_at_end": r.at(ti) / r.info["dose"],
           "v_30min_after_mL": r.at(T_EVENT + 1800.0, "v_del") - r.at(T_EVENT, "v_del"),
           "m_frac_final": float(r.m_del[-1] / r.info["dose"]), "t_bag_empty_h": (r.info["t_bag_empty_s"] or np.nan) / 3600.0,
           "alarms": [(round(t / 60.0, 1), a) for t, a in r.alarms], "restarts": r.info.get("restarts", 0),
           "q_max_after_mLh": float(q60[after].max()), "q_min_after_mLh": float(q60[after & (r.t < r.t[-1] - 600.0)].min()),
           "reflux_max_uL": 1e3 * r.info["v_reflux_max_mL"]}
    curve = (r.t[::15].tolist(), r.v_del[::15].tolist(), r.q_can[::15].tolist()) if variant == "nominal" else None
    return out, curve


def main(quick=False):
    sys.stdout.reconfigure(encoding="utf-8")
    lib = load_disturbances()
    names = ["none"] + [n for n in lib if lib[n]["kind"] not in NO_FLOW_EFFECT] + ["bad_day"]
    jobs = []
    for arm in ARMS:
        for n in names:
            jobs.append((arm, n, "nominal"))
            if not quick and n in lib and "range" in lib[n]:
                jobs.append((arm, n, "low"))
                jobs.append((arm, n, "high"))
    with ProcessPoolExecutor(max_workers=10) as ex:
        res = list(ex.map(job, jobs))
    rows = [r[0] for r in res]
    base = {r["arm"]: r for r in rows if r["disturbance"] == "none"}
    for r in rows:
        b = base[r["arm"]]
        r["dv_end_vs_undisturbed_mL"] = r["v_at_end_mL"] - b["v_at_end_mL"]
        r["dm_end_vs_undisturbed_pct"] = 100 * (r["m_frac_at_end"] - b["m_frac_at_end"])
        r["dv_30min_vs_undisturbed_mL"] = r["v_30min_after_mL"] - b["v_30min_after_mL"]
    out_dir = ROOT / "docs" / "results"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "disturbances.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")

    md = ["# Disturbance scenarios with and without a device", "",
          "Produced by `analysis/disturbances.py`. Base case: 100 mL bag, 25 mL/h, nominal parameters, not flushed.",
          "Intended at 3 h: 75 mL and 75 % of the dose. Each disturbance starts at minute 75 (bad_day: nine "
          "disturbances between minute 20 and 160). The value in brackets is the range over the magnitude range of "
          "the disturbance library. Highest flow is the highest 60 s mean. Alarms are counted over the whole "
          "infusion; the controller raises one at the end of the bag in every run. Arms: clamp_once is a roller "
          "clamp set at the start and never touched, clamp_hourly is reset to the target every hour, controller is "
          "the simple closed-loop drop-rate controller, pump is a volumetric pump with nominal parameters "
          "(mean rate 2.6 % low, see `src/infusionsim/data/overlay_pump.yaml`). Model results, not measurements. Research tool, not for clinical dosing "
          "decisions.", "",
          "| Disturbance | Label | Arm | Volume at 3 h (mL) | Dose at 3 h (%) | Change of volume in the 30 min after onset (mL) | Change at 3 h against undisturbed (mL) | Alarms | Highest 60 s flow after onset (mL/h) | Largest reflux (uL) |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for n in names:
        for arm in ARMS:
            r = next(x for x in rows if x["arm"] == arm and x["disturbance"] == n and x["variant"] == "nominal")
            lab = lib[n]["label"] if n in lib else "n/a"
            rng = ""
            lo = [x for x in rows if x["arm"] == arm and x["disturbance"] == n and x["variant"] == "low"]
            hi = [x for x in rows if x["arm"] == arm and x["disturbance"] == n and x["variant"] == "high"]
            if lo and hi:
                a, b = sorted((lo[0]["dv_30min_vs_undisturbed_mL"], hi[0]["dv_30min_vs_undisturbed_mL"]))
                rng = f" ({a:+.2f} to {b:+.2f})"
            md.append(f"| {n} | {lab} | {arm} | {r['v_at_end_mL']:.1f} | {100 * r['m_frac_at_end']:.1f} | "
                      f"{r['dv_30min_vs_undisturbed_mL']:+.2f}{rng} | {r['dv_end_vs_undisturbed_mL']:+.2f} | "
                      f"{len(r['alarms'])} | {r['q_max_after_mLh']:.0f} | {r['reflux_max_uL']:.0f} |")
    (out_dir / "disturbances.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))

    # figure: flow against time for the bad day, three arms
    fig, ax = plt.subplots(2, 1, figsize=(11, 7), sharex=True)
    cols = {"clamp_once": "C3", "clamp_hourly": "C1", "controller": "C0", "pump": "C4"}
    for (o, curve) in res:
        if curve is None or o["disturbance"] not in ("bad_day", "none"):
            continue
        t, v, q = (np.array(c) for c in curve)
        ls = "-" if o["disturbance"] == "bad_day" else ":"
        ax[0].plot(t / 60.0, q, color=cols[o["arm"]], ls=ls, lw=1.0, label=f"{o['arm']} ({'disturbed' if ls == '-' else 'undisturbed'})")
        ax[1].plot(t / 60.0, v, color=cols[o["arm"]], ls=ls, lw=1.2)
    ax[1].plot([0, 240], [0, 100], "k--", lw=0.8, label="intended")
    for n, tm in BAD_DAY:
        ax[0].axvline(tm, color="0.7", lw=0.6)
        ax[0].text(tm, 58, n.replace("_", " "), rotation=90, fontsize=7, va="top", ha="right")
    ax[0].set_ylim(0, 60)
    ax[0].set_ylabel("flow at the cannula (mL/h)")
    ax[0].legend(fontsize=7, ncol=3, loc="lower right")
    ax[1].set_ylabel("delivered volume (mL)")
    ax[1].set_xlabel("time (min)")
    ax[1].set_xlim(0, 420)
    ax[1].legend(fontsize=8)
    fig.tight_layout()
    (ROOT / "docs" / "figures").mkdir(parents=True, exist_ok=True)
    fig.savefig(ROOT / "docs" / "figures" / "disturbances.png", dpi=130)


if __name__ == "__main__":
    main(quick="--quick" in sys.argv)
