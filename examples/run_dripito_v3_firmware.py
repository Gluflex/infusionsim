"""Dripito v3 firmware (PC build) against the infusionsim GravityLine, compared with the simple controller.

    .venv\\Scripts\\python examples\\run_dripito_v3_firmware.py [--duration 1800] [--seed 1]
                                                               [--event elbow_flexed] [--event-t 600]

Runs, on the same parameters (params_base plus the pinch valve overlay: 25 mL/h, 20 drops/mL) and seed:
  1. firmware, base case                 (infusionsim.adapters.dripito_v3.run_firmware)
  2. firmware with one disturbance       (default: elbow_flexed at 600 s, full site occlusion for about 61 s)
  3. simple controller, base case        (infusionsim.sim.run with devices.DropRateController)
  4. simple controller with the same disturbance
The two firmware runs go in parallel processes. Writes docs\\figures\\dripito_v3_firmware.png and
out\\dripito_v3\\example_summary.json; the bench outputs of each firmware run go to out\\dripito_v3\\<run name>\\.
Needs the bench folder of a Dripito v3 checkout (unpublished; set DRIPITO_V3_BENCH, read only) and a firmware
DLL there.

Research tool. Nothing here is fit for clinical dosing decisions.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"

import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "docs" / "figures" / "dripito_v3_firmware.png"
OUT = ROOT / "out" / "dripito_v3"

# reference palette (dataviz skill, light mode): categorical slots 1 and 2, neutral for the set rate and bands
C_FW, C_SIMPLE, C_SET, C_BAND = "#257de0", "#f47230", "#8c8c8c", "#e6e6e6"
C_TEXT, C_TEXT2, C_GRID = "#191919", "#666666", "#e0e0e0"


def params():
    from infusionsim.scenario import make_params
    return make_params(device={"type": "drop_rate_controller"}).nominal()


def make_events(name, t_s):
    from infusionsim.patient import make_event
    return [make_event(name, t_s)] if name else []


def firmware_job(job: dict) -> dict:
    """One firmware run in a worker process; returns plain arrays and scalars (picklable)."""
    sys.stdout.reconfigure(encoding="utf-8")
    from infusionsim.adapters.dripito_v3 import run_firmware, summarise
    p = params()
    r = run_firmware(p, events=make_events(job["event"], job["event_t"]), seed=job["seed"],
                     duration_s=job["duration"], name=job["name"], out_dir=OUT, verbose=False)
    keep = {k: v for k, v in r.info.items() if isinstance(v, (int, float, str, bool, type(None)))}
    fw_events = [(round(t, 2), txt) for t, k, txt in r.bench.events if k == "event" and txt.startswith("fw ")]
    return {"name": job["name"], "t": r.t, "v_del": r.v_del, "q_can": r.q_can, "valve_mm": r.valve_mm,
            "gap_um": r.gap_um, "n_drops": r.n_drops, "n_detected": r.n_detected, "alarms": r.alarms,
            "alarm_records": r.info["alarm_records"], "fw_rate": r.info["firmware"]["rate"],
            "fw_events": fw_events, "valve_counts": r.info["valve_counts"], "info": keep,
            "summary": summarise(r, t_marks=job["marks"]), "drop_times": r.drop_times, "drop_vols": r.drop_vols,
            "balance": r.balance}


def simple_run(seed, duration, event, event_t):
    from infusionsim.sim import run
    p = params()
    r = run(p, events=make_events(event, event_t), device={"type": "drop_rate_controller"}, seed=seed,
            t_max_s=duration, dt_out=2.0)
    return r


def v_since(t, v, tm, t0=0.0):
    return float(np.interp(tm, t, v) - np.interp(t0, t, v))


def mean_flow(t, v, a, b):
    """Mean flow (mL/h) between scenario times a and b from the delivered volume."""
    return v_since(t, v, b, a) / ((b - a) / 3600.0)


def style(ax):
    ax.grid(True, color=C_GRID, lw=0.6)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(C_TEXT2)
    ax.tick_params(colors=C_TEXT2, labelsize=8)
    ax.yaxis.label.set_color(C_TEXT)
    ax.xaxis.label.set_color(C_TEXT)


def figure(fb, fd, sb, sd, rate, event, event_t, ev_len, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axs = plt.subplots(2, 2, figsize=(11.5, 7.6))
    m = 60.0
    # A: delivered volume since the origin, base case
    ax = axs[0, 0]
    tf = fb["t"]
    sel = tf >= 0
    ax.plot(tf[sel] / m, fb["v_del"][sel] - np.interp(0, tf, fb["v_del"]), color=C_FW, lw=2, label="v3 firmware")
    ax.plot(sb.t / m, sb.v_del, color=C_SIMPLE, lw=2, label="simple controller")
    tt = np.array([0, tf[-1]])
    ax.plot(tt / m, rate * tt / 3600, color=C_SET, lw=1.2, ls="--", label=f"set rate {rate:g} mL/h")
    ax.set_title("A  Base case: delivered volume since t = 0", fontsize=10, loc="left", color=C_TEXT)
    ax.set_ylabel("volume through the cannula (mL)")
    ax.legend(fontsize=8, frameon=False, labelcolor=C_TEXT)
    # B: flow at the cannula, base case (60 s mean from the delivered volume)
    ax = axs[0, 1]
    for d, c, lab in ((fb, C_FW, "v3 firmware"), (None, C_SIMPLE, "simple controller")):
        t, v = (d["t"], d["v_del"]) if d is not None else (sb.t, sb.v_del)
        g = np.arange(max(t[0], -300.0) + 60, t[-1], 10.0)
        q = (np.interp(g, t, v) - np.interp(g - 60, t, v)) * 60.0
        ax.plot(g / m, q, color=c, lw=2, label=lab)
    ax.axhline(rate, color=C_SET, lw=1.2, ls="--")
    ax.axvspan(fb["t"][0] / m, 0, color=C_BAND, lw=0)
    ax.text(fb["t"][0] / m + 0.1, rate * 1.42, "firmware start-up\n(crack search)", fontsize=7.5, color=C_TEXT2,
            va="top")
    ax.set_title("B  Base case: flow at the cannula (60 s mean)", fontsize=10, loc="left", color=C_TEXT)
    ax.set_ylabel("flow (mL/h)")
    ax.set_ylim(0, rate * 1.6)
    ax.legend(fontsize=8, frameon=False, labelcolor=C_TEXT, loc="lower right")
    # C: flow under the disturbance (10 s mean)
    ax = axs[1, 0]
    lo, hi = event_t - 120, min(event_t + 900, fd["t"][-1])
    for d, c, lab in ((fd, C_FW, "v3 firmware"), (None, C_SIMPLE, "simple controller")):
        t, v = (d["t"], d["v_del"]) if d is not None else (sd.t, sd.v_del)
        g = np.arange(lo, hi, 2.0)
        q = (np.interp(g, t, v) - np.interp(g - 10, t, v)) * 360.0
        ax.plot(g / m, q, color=c, lw=1.6, label=lab)
    ax.axhline(rate, color=C_SET, lw=1.2, ls="--")
    ax.axvspan(event_t / m, (event_t + ev_len) / m, color=C_BAND, lw=0)
    ymax = ax.get_ylim()[1]
    ax.set_ylim(0, ymax * 1.08)
    ax.text(event_t / m - 0.1, ymax * 1.02, event.replace("_", " "), fontsize=8, color=C_TEXT2, ha="right", va="top")
    x_lab = (event_t + ev_len + 150) / m
    for k, (alarms, c, who) in enumerate(((fd["alarms"], C_FW, "firmware"), (sd.alarms, C_SIMPLE, "simple controller"))):
        for ta, n in alarms:
            if lo <= ta <= hi:
                ax.axvline(ta / m, color=c, lw=0.9, ls=":")
                y = ymax * (0.86 - 0.2 * k)
                ax.annotate(f"{who} alarm {n} at {ta / m:.1f} min", xy=(ta / m, y), xytext=(x_lab, y), fontsize=7.5,
                            color=C_TEXT, va="center",
                            arrowprops=dict(arrowstyle="-", color=C_TEXT2, lw=0.6, shrinkA=2, shrinkB=0))
    ax.set_xlim(lo / m, hi / m)
    ax.set_title(f"C  Disturbance at {event_t / m:g} min: flow at the cannula (10 s mean)", fontsize=10, loc="left",
                 color=C_TEXT)
    ax.set_ylabel("flow (mL/h)")
    ax.set_xlabel("time since t = 0 (min)")
    ax.legend(fontsize=8, frameon=False, labelcolor=C_TEXT, loc="upper right")
    # D: pincher position under the disturbance
    ax = axs[1, 1]
    sel = (fd["t"] >= lo) & (fd["t"] <= hi)
    ax.plot(fd["t"][sel] / m, fd["valve_mm"][sel], color=C_FW, lw=1.6, label="v3 firmware (bench valve model)")
    sel2 = (sd.t >= lo) & (sd.t <= hi)
    ax.plot(sd.t[sel2] / m, sd.valve_mm[sel2], color=C_SIMPLE, lw=1.6, label="simple controller")
    ax.axvspan(event_t / m, (event_t + ev_len) / m, color=C_BAND, lw=0)
    ax.axhline(fd["info"]["p_occ_mm"], color=C_SET, lw=1.0, ls="--")
    ax.text(lo / m + 0.1, fd["info"]["p_occ_mm"] + 0.003, "lumen closed (p_occ)", fontsize=7.5, color=C_TEXT2)
    resp = params().get("alarm_response_min", 5.0) * 60.0
    for ta, _name in sd.alarms:
        if lo <= ta <= hi:
            ax.text((ta + 20) / m, fd["info"]["p_occ_mm"] + 0.045,
                    f"simple controller: valve closed by its alarm from {ta / m:.1f} to {(ta + resp) / m:.1f} min\n"
                    "(person reopens after alarm_response_min; sim.run records the last position)",
                    fontsize=7.5, color=C_TEXT2)
    ax.set_xlim(lo / m, hi / m)
    ax.set_title("D  Disturbance: pincher-to-anvil distance", fontsize=10, loc="left", color=C_TEXT)
    ax.set_ylabel("pincher distance (mm)")
    ax.set_xlabel("time since t = 0 (min)")
    ax.legend(fontsize=8, frameon=False, labelcolor=C_TEXT, loc="lower right")
    for a in axs.flat:
        style(a)
    axs[0, 0].set_xlabel("time since t = 0 (min)")
    axs[0, 1].set_xlabel("time since t = 0 (min)")
    fig.suptitle(f"Dripito v3 firmware ({Path(fb['info']['dll_source']).name}, bench calibration "
                 f"{fb['info']['fw_cfg_name']}) against the infusionsim GravityLine; simple controller on the same "
                 "parameters and seed.\nSimulation only, research use, not for clinical dosing decisions.",
                 fontsize=9, color=C_TEXT2, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--duration", type=float, default=1800.0)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--event", default="elbow_flexed")
    ap.add_argument("--event-t", type=float, default=600.0)
    ap.add_argument("--jobs", type=int, default=2)
    a = ap.parse_args()
    from infusionsim.adapters.dripito_v3 import AdapterUnavailable, bench_status
    st = bench_status()
    if not st["bench"]:
        print("Dripito v3 bench not available:", "; ".join(st["missing"]))
        return 2
    marks = tuple(x for x in (300, 600, 900, 1200, 1500, 1800, 2400, 3600) if x <= a.duration)
    jobs = [{"name": f"base_seed{a.seed}", "event": None, "event_t": 0.0},
            {"name": f"{a.event}_{int(a.event_t)}s_seed{a.seed}", "event": a.event, "event_t": a.event_t}]
    for j in jobs:
        j.update(seed=a.seed, duration=a.duration, marks=marks)
    t0 = time.perf_counter()
    try:
        with ProcessPoolExecutor(max_workers=max(1, min(a.jobs, 2))) as ex:
            fb, fd = list(ex.map(firmware_job, jobs))
    except AdapterUnavailable as e:
        print("adapter cannot run:", e)
        return 2
    t_fw = time.perf_counter() - t0
    sb = simple_run(a.seed, a.duration, None, 0.0)
    sd = simple_run(a.seed, a.duration, a.event, a.event_t)
    p = params()
    rate = p["rate_mLh"]
    from infusionsim.patient import make_event
    ev = make_event(a.event, a.event_t)
    ev_len = ev.t_end - ev.t0

    # ---- numbers
    rows = []
    for tm in marks:
        vf = v_since(fb["t"], fb["v_del"], tm)
        vs = v_since(sb.t, sb.v_del, tm)
        rows.append({"t_s": tm, "set_mL": rate * tm / 3600, "firmware_mL": round(vf, 3), "simple_mL": round(vs, 3),
                     "firmware_ratio": round(vf / (rate * tm / 3600), 4), "simple_ratio": round(vs / (rate * tm / 3600), 4)})
    T = a.duration
    w0 = max(T - 600.0, 0.0)
    summary = {
        "date": time.strftime("%d.%m.%Y %H:%M"), "seed": a.seed, "duration_s": T, "event": a.event,
        "event_t_s": a.event_t, "event_len_s": ev_len, "rate_mLh": rate, "wall_s_firmware_runs": round(t_fw, 1),
        "params": p,
        "base_table": rows,
        "base_firmware": {**fb["info"], "summary": fb["summary"], "alarms": fb["alarms"],
                          "mean_flow_last_600s_mLh": round(mean_flow(fb["t"], fb["v_del"], w0, T), 3),
                          "mean_flow_0_T_mLh": round(mean_flow(fb["t"], fb["v_del"], 0.0, T), 3),
                          "true_drop_vol_mean_uL": round(float(np.mean(fb["drop_vols"][fb["drop_times"] >= 0])) * 1e3, 3),
                          "fw_events": fb["fw_events"]},
        "base_simple": {"alarms": sb.alarms, "mean_flow_last_600s_mLh": round(mean_flow(sb.t, sb.v_del, w0, T), 3),
                        "mean_flow_0_T_mLh": round(mean_flow(sb.t, sb.v_del, 0.0, T), 3),
                        "drops": int(sb.n_drops[-1]), "true_drop_vol_mean_uL": round(float(np.mean(sb.drop_vols)) * 1e3, 3),
                        "rate_reachable": sb.info.get("rate_reachable")},
        "dist_firmware": {**fd["info"], "summary": fd["summary"], "alarms": fd["alarms"],
                          "alarm_records": fd["alarm_records"], "fw_events": fd["fw_events"],
                          "v_T_minus_base_mL": round(v_since(fd["t"], fd["v_del"], T) - v_since(fb["t"], fb["v_del"], T), 3)},
        "dist_simple": {"alarms": sd.alarms, "restarts": sd.info.get("restarts", 0),
                        "v_T_minus_base_mL": round(v_since(sd.t, sd.v_del, T) - v_since(sb.t, sb.v_del, T), 3)},
    }
    # valve and flow around the event (firmware)
    t, x = fd["t"], fd["valve_mm"]
    pts = [a.event_t - 10, a.event_t + 30, a.event_t + ev_len - 1, a.event_t + ev_len + 30, a.event_t + ev_len + 120,
           a.event_t + ev_len + 300]
    summary["dist_firmware"]["p_mm_at"] = {round(tp, 1): round(float(np.interp(tp, t, x)), 4) for tp in pts if tp <= T}
    summary["dist_firmware"]["valve_counts_at"] = {round(tp, 1): int(np.interp(tp, t, fd["valve_counts"])) for tp in pts if tp <= T}
    g = np.arange(a.event_t, min(a.event_t + ev_len + 600, T), 2.0)
    qf = (np.interp(g, fd["t"], fd["v_del"]) - np.interp(g - 10, fd["t"], fd["v_del"])) * 360.0
    qs = (np.interp(g, sd.t, sd.v_del) - np.interp(g - 10, sd.t, sd.v_del)) * 360.0
    summary["dist_firmware"]["peak_flow_10s_mLh"] = round(float(qf.max()), 2)
    summary["dist_firmware"]["t_peak_s"] = float(g[int(qf.argmax())])
    summary["dist_simple"]["peak_flow_10s_mLh"] = round(float(qs.max()), 2)
    summary["dist_simple"]["t_peak_s"] = float(g[int(qs.argmax())])
    summary["dist_simple"]["p_mm_at"] = {round(tp, 1): round(float(np.interp(tp, sd.t, sd.valve_mm)), 4) for tp in pts if tp <= T}
    rate_rows = [r for r in fd["fw_rate"] if a.event_t - 30 <= r[0] <= a.event_t + ev_len + 300]
    summary["dist_firmware"]["fw_rate_records"] = rate_rows[:200]

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "example_summary.json").write_text(json.dumps(summary, indent=1, default=str), encoding="utf-8")
    figure(fb, fd, sb, sd, rate, a.event, a.event_t, ev_len, FIG)

    print(f"firmware runs: {t_fw:.1f} s wall for 2 x {T:.0f} s (+ start-up); real-time factor per run "
          f"{fb['info']['real_time_factor']} and {fd['info']['real_time_factor']}")
    print(f"DLL {fb['info']['dll_source']} (sha256 {fb['info']['dll_sha256'][:16]}), fw_cfg {fb['info']['fw_cfg_name']}")
    print(f"start-up {fb['info']['start_up_s']} s, volume before t = 0: {fb['info']['v_del_at_origin_mL']:.3f} mL")
    print(" t (s)   set mL   firmware mL (ratio)   simple mL (ratio)")
    for r in rows:
        print(f"{r['t_s']:6.0f} {r['set_mL']:8.3f}   {r['firmware_mL']:8.3f} ({r['firmware_ratio']:.3f})"
              f"      {r['simple_mL']:8.3f} ({r['simple_ratio']:.3f})")
    print("base alarms: firmware", fb["alarms"], " simple", sb.alarms)
    print(f"disturbance {a.event} at {a.event_t:g} s: firmware alarms {fd['alarms']}, simple alarms {sd.alarms}")
    print("  firmware events in the window:", [e for e in fd["fw_events"] if a.event_t - 5 <= e[0] <= a.event_t + ev_len + 600])
    print("  firmware p_mm:", summary["dist_firmware"]["p_mm_at"], " simple p_mm:", summary["dist_simple"]["p_mm_at"])
    print(f"  volume at {T:.0f} s minus base: firmware {summary['dist_firmware']['v_T_minus_base_mL']} mL, "
          f"simple {summary['dist_simple']['v_T_minus_base_mL']} mL")
    print(f"figure: {FIG}\nsummary: {OUT / 'example_summary.json'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
