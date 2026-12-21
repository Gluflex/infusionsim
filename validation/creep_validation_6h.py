"""Case 2: prediction of the 6 h roller clamp run of Donders (2021) Figure 43.   VALIDATION.

The creep amplitude (0.051 for all four terms, creep_a_* in src/infusionsim/data/params_base.yaml) was fitted to
the 100 mL/h runs of Figure 84 (case 1). The 6 h run is a different run, at 21 mL/h, and was not used in any fit.
It is one run (N = 1), a derivative of a tenth-order polynomial fit of the scale signal, with a visible wiggle at
t = 100 to 250 min that may be a polynomial artefact (research/data/dropadjust_thesis/README.md).

Data:  research/data/dropadjust_thesis/creep_timecourses.csv
       (Figure 43, roller clamp, 5 min grid)
       research/data/dropadjust_thesis/printed_accuracy_errors.csv
       (printed mean errors, Figures 42 and 44)
       research/data/donders_2021_tudelft/fig43_21mLh_6h_digitised.csv
       (independent raster reading of the same figure, used as a check only)
       research/data/abstract_only_facts/abstract_only_facts.csv (Simon 2011)

Protocol simulated: clamp set to 21 mL/h at t = -15 min with fresh creep states, set again to 21 mL/h at t = 0,
then 6 h recorded. Two rules for the second setting: creep history kept (set_flow(..., reset_creep=False)) and
creep started afresh (reset_creep=True). The choice between the two rules was looked at after seeing this run, so
the better rule is not an independent result. Thesis bench configuration as in case 1.

Criteria (set before the numbers were looked at):
  relative: D_rel = max over t = 10 to 355 min of |Q/Q(5 min) model - Q/Q(5 min) data|
  absolute: D_abs = max over t = 0 to 355 min of |Q model / Q data - 1|
  verdict per rule: agrees if D_rel <= 0.05 and D_abs <= 0.10; partly if D_rel <= 0.10; fails otherwise.
  Simon 2011 (abstract only): model flow loss over the first hour of a freshly set clamp against the reported
  "as much as 28.5 percent": agrees within 5 percentage points, partly within 10, fails beyond.
  Mean errors (thesis definition, mean over the window of |Q(t) - Q(0)| / Q(0)): reported, no verdict.
"""
from __future__ import annotations

import numpy as np
from common import (
    C_ALT,
    C_DATA,
    C_GREY,
    C_MODEL,
    DATA,
    MLH,
    bench_env,
    bench_params,
    creep_groups,
    make_bench_line,
    plt,
    print_table,
    read_csv,
    run_line,
    save_fig,
    save_json,
    verdict_word,
)

CASE = "creep_validation_6h"
Q_SET = 21.0
T_SETTLE = 900.0
D_REL_OK, D_REL_LOOSE, D_ABS_OK = 0.05, 0.10, 0.10
SIMON_LOSS_PCT = 28.5


def simulate(reset_creep: bool, t_end_min=360.0):
    p = bench_params()
    env = bench_env()
    line = make_bench_line(p, env)
    line.set_flow(Q_SET * MLH, env, True)
    run_line(line, env, T_SETTLE, 1.0, 60.0)                   # 15 min settling at the first setting
    line.set_flow(Q_SET * MLH, env, reset_creep)               # second setting, at t = 0 of the recorded run
    r = run_line(line, env, t_end_min * 60.0, 1.0, 60.0)       # first record = flow right after the setting
    t_min = (r["t"] - T_SETTLE) / 60.0
    return t_min, r["q_inst"], p


def thesis_error(t, q, t_hi, t_lo=0.0):
    """Thesis definition: mean over the window of |Q(t) - Q(0)| / Q(0), Q(0) the first value of the run."""
    m = (t >= t_lo - 1e-9) & (t <= t_hi + 1e-9)
    return 100.0 * float(np.mean(np.abs(q[m] - q[0]) / q[0]))


def one_hour_loss(reset_creep_first=True):
    """Flow loss over the first hour of a freshly set roller clamp (thesis bench, 100 mL/h)."""
    p = bench_params()
    env = bench_env()
    line = make_bench_line(p, env)
    line.set_flow(100 * MLH, env, True)
    r = run_line(line, env, 3600.0, 2.0, 60.0)
    t = r["t"] / 60.0
    q = r["q_inst"]
    return t, q


def main():
    groups = creep_groups()
    key = [k for k in groups if k[0] == "Figure 43" and k[1].startswith("roller clamp")][0]
    d = groups[key]
    td, qd = d[:, 0], d[:, 1]
    q5d = float(np.interp(5.0, td, qd))
    yd = qd / q5d
    ind = read_csv(DATA / "donders_2021_tudelft" / "fig43_21mLh_6h_digitised.csv")
    t_ind = np.array([float(r["time_min_after_15min_settling"]) for r in ind])
    q_ind = np.array([float(r["roller_clamp_mL_per_h"]) for r in ind])

    results = {}
    sims = {}
    for name, flag in (("history_kept", False), ("fresh_creep", True)):
        t, q, p = simulate(flag)
        sims[name] = (t, q)
        qm = np.interp(td, t, q)
        q5m = float(np.interp(5.0, t, q))
        ym = qm / q5m
        mask = (td >= 10.0 - 1e-9) & (td <= 355.0 + 1e-9)
        d_rel = float(np.max(np.abs(ym[mask] - yd[mask])))
        d_abs = float(np.max(np.abs(qm / qd - 1.0)))
        # mean errors on the data grid
        err_model = {"overall_6h": thesis_error(td, qm, 355.0)}
        err_data = {"overall_6h": thesis_error(td, qd, 355.0)}
        for h in range(1, 7):
            # hourly windows use the run's first value as Q(0), as in the thesis bar labels
            m = (td >= (h - 1) * 60.0 - 1e-9) & (td <= h * 60.0 + 1e-9)
            err_model[f"hour_{h}"] = 100.0 * float(np.mean(np.abs(qm[m] - qm[0]) / qm[0]))
            err_data[f"hour_{h}"] = 100.0 * float(np.mean(np.abs(qd[m] - qd[0]) / qd[0]))
        results[name] = dict(
            D_rel=d_rel, D_abs=d_abs,
            verdict=verdict_word(d_rel <= D_REL_OK and d_abs <= D_ABS_OK, d_rel <= D_REL_LOOSE),
            q_model_t0=float(qm[0]), q_model_5min=q5m, q_model_end=float(qm[-1]),
            y_model_end=float(ym[-1]), y_data_end=float(yd[-1]),
            ratio_t0_to_5min_model=float(qm[0] / q5m),
            diagnostic_D_abs_if_model_scaled_to_data_t0=float(np.max(np.abs(qm * (qd[0] / qm[0]) / qd - 1.0))),
            mean_error_model_pct=err_model,
            relative_curve=[{"t_min": float(a), "model": float(b), "data": float(c)} for a, b, c in zip(td, ym, yd)],
            abs_curve=[{"t_min": float(a), "model": float(b), "data": float(c)} for a, b, c in zip(td, qm, qd)],
        )
        results[name]["mean_error_data_pct"] = err_data
        results[name]["rel_difference_at"] = {str(int(tm)): float(np.interp(tm, td, ym - yd)) for tm in (15, 30, 60, 120, 240, 355)}

    # independent raster reading: same comparison for the absolute values at its grid (check of the extraction only)
    check_diff = float(np.max(np.abs(np.interp(t_ind[t_ind > 0], td, qd) - q_ind[t_ind > 0])))

    # ------------------------------------------------------------------ 60 min mean error and Simon 2011
    t1, q1 = one_hour_loss()
    loss_1h = 100.0 * (1.0 - q1[-1] / q1[0])
    frac15 = (q1[0] - np.interp(15.0, t1, q1)) / (q1[0] - q1[-1])
    err60_model = thesis_error(t1, q1, 60.0)
    fig42 = [float(r["mean_flow_rate_accuracy_error_pct"]) for r in read_csv(DATA / "dropadjust_thesis" / "printed_accuracy_errors.csv")
             if r["figure"] == "Figure 42" and r["device"] == "roller clamp"]
    printed44 = {r["window"] if r["window"] != "overall 6 h" else "overall": float(r["mean_flow_rate_accuracy_error_pct"])
                 for r in read_csv(DATA / "dropadjust_thesis" / "printed_accuracy_errors.csv")
                 if r["figure"] == "Figure 44" and r["device"] == "roller clamp"}
    simon = {"reported_loss_pct_max_1h": SIMON_LOSS_PCT, "model_loss_pct_1h": float(loss_1h),
             "difference_points": float(loss_1h - SIMON_LOSS_PCT),
             "model_fraction_of_1h_loss_in_first_15_min": float(frac15),
             "verdict": verdict_word(abs(loss_1h - SIMON_LOSS_PCT) <= 5.0, abs(loss_1h - SIMON_LOSS_PCT) <= 10.0)}
    err60 = {"model_pct": err60_model, "printed_fig42_runs_pct": fig42, "printed_mean_pct": float(np.mean(fig42)),
             "note": "Figure 42 runs are the Figure 84 curves used in the calibration of case 1: not independent."}

    # ------------------------------------------------------------------ output
    rows = []
    for name in ("history_kept", "fresh_creep"):
        r = results[name]
        rows.append([name, r["q_model_t0"], r["q_model_5min"], r["y_model_end"], r["D_rel"], r["D_abs"], r["verdict"],
                     r["mean_error_model_pct"]["overall_6h"]])
    rows.append(["data", float(qd[0]), q5d, float(yd[-1]), "", "", "", results["history_kept"]["mean_error_data_pct"]["overall_6h"]])
    print_table("6 h roller clamp run, model against Figure 43 (VALIDATION, N = 1)",
                ["", "Q(0) mL/h", "Q(5 min)", "Q(355)/Q(5)", "D_rel", "D_abs", "verdict", "6 h error %"], rows)
    print(f"\nprinted 6 h roller clamp error {printed44.get('overall')} %, hour 1 {printed44.get('hour 1')} %")
    print(f"extraction vs independent raster reading, max difference {check_diff:.2f} mL/h")
    print(f"\nSimon 2011 (abstract only): model 1 h loss {loss_1h:.1f} % against 'as much as 28.5 %' -> {simon['verdict']}; "
          f"{100 * frac15:.0f} % of that loss happens in the first 15 min")
    print(f"60 min mean error, model {err60_model:.1f} % against printed {fig42} (mean {np.mean(fig42):.1f}) -- not independent")

    # ------------------------------------------------------------------ figure
    fig, ax = plt.subplots(2, 2, figsize=(12.5, 8.5))
    cols = {"history_kept": C_MODEL, "fresh_creep": C_ALT}
    labs = {"history_kept": "model, creep history kept", "fresh_creep": "model, creep started afresh"}
    a0 = ax[0, 0]
    a0.plot(td, yd, color=C_DATA, lw=1.8, label="Figure 43 (extraction), N = 1")
    for name, (t, q) in sims.items():
        a0.plot(t, q / np.interp(5.0, t, q), color=cols[name], lw=1.8, label=f"{labs[name]}  [{results[name]['verdict']}]")
    a0.axhspan(0.95, 1.05, color=C_GREY, alpha=0.0)
    a0.set_title("Flow relative to its value at 5 min")
    a0.set_xlabel("time after the second setting (min)")
    a0.set_ylabel("Q(t) / Q(5 min)")
    a0.legend(fontsize=8)
    a1 = ax[0, 1]
    a1.plot(td, qd, color=C_DATA, lw=1.8, label="Figure 43 (extraction)")
    a1.plot(t_ind, q_ind, "x", color=C_GREY, label="independent raster reading (15 min grid)")
    for name, (t, q) in sims.items():
        a1.plot(t, q, color=cols[name], lw=1.8, label=labs[name])
    a1.set_title("Absolute flow (model starts at the 21 mL/h that was set)")
    a1.set_xlabel("time after the second setting (min)")
    a1.set_ylabel("flow (mL/h)")
    a1.legend(fontsize=8)
    a2 = ax[1, 0]
    for name, (t, q) in sims.items():
        qm = np.interp(td, t, q)
        a2.plot(td, (qm / np.interp(5.0, t, q)) - yd, color=cols[name], lw=1.5, label=labs[name])
    a2.axhline(0, color=C_GREY, lw=0.8)
    a2.axhline(D_REL_OK, color=C_GREY, ls=":", lw=0.8)
    a2.axhline(-D_REL_OK, color=C_GREY, ls=":", lw=0.8)
    a2.set_title("Model minus data in Q / Q(5 min); dotted: agreement limit of 0.05")
    a2.set_xlabel("time after the second setting (min)")
    a2.set_ylabel("difference")
    a2.legend(fontsize=8)
    a3 = ax[1, 1]
    labels = ["hour 1", "hour 2", "hour 3", "hour 4", "hour 5", "hour 6", "overall"]
    keys = [f"hour_{h}" for h in range(1, 7)] + ["overall_6h"]
    x = np.arange(len(labels))
    a3.bar(x - 0.3, [printed44.get(lab, np.nan) for lab in labels], 0.2, color=C_GREY, label="printed (Figure 44)")
    a3.bar(x - 0.1, [results["history_kept"]["mean_error_data_pct"][k] for k in keys], 0.2, color=C_DATA, label="extraction, thesis definition")
    a3.bar(x + 0.1, [results["history_kept"]["mean_error_model_pct"][k] for k in keys], 0.2, color=C_MODEL, label="model, history kept")
    a3.bar(x + 0.3, [results["fresh_creep"]["mean_error_model_pct"][k] for k in keys], 0.2, color=C_ALT, label="model, creep afresh")
    a3.set_xticks(x)
    a3.set_xticklabels(labels, fontsize=8)
    a3.set_ylabel("mean |Q - Q(0)| / Q(0) (%)")
    a3.set_title("Thesis mean error; model Q(0) = 21 mL/h, data Q(0) = 18.99 mL/h")
    a3.legend(fontsize=8)
    fig.suptitle("Case 2, VALIDATION: 6 h roller clamp run (Donders 2021, Figure 43), amplitude 0.051 from case 1", fontsize=11)
    fig.tight_layout()
    save_fig(fig, CASE)

    save_json(CASE, {"case": CASE, "kind": "VALIDATION (N = 1 run; choice of reset rule looked at after seeing it)",
                     "data_files": ["research/data/dropadjust_thesis/creep_timecourses.csv",
                                    "research/data/dropadjust_thesis/printed_accuracy_errors.csv",
                                    "research/data/donders_2021_tudelft/fig43_21mLh_6h_digitised.csv",
                                    "research/data/abstract_only_facts/abstract_only_facts.csv"],
                     "creep_amplitude": 0.051, "rules": results, "simon_2011": simon, "mean_error_60min": err60,
                     "printed_fig44_roller_clamp_pct": printed44, "extraction_vs_raster_max_diff_mlh": check_diff,
                     "criteria": {"D_rel_agrees": D_REL_OK, "D_rel_partly": D_REL_LOOSE, "D_abs_agrees": D_ABS_OK,
                                  "simon_points": [5, 10]}})


if __name__ == "__main__":
    main()
