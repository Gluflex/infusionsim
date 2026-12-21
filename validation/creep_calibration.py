"""Case 1: creep amplitude of the roller clamp and of the steel 14 mm pincher.   CALIBRATION.

A model parameter is fitted to this data: the single creep amplitude a (creep_a_1min = creep_a_10min =
creep_a_100min = creep_a_1000min) of the Regulator in src/infusionsim/line.py, gap h = h_el - sum of four creep
states with time constants 1, 10, 100 and 1000 min. The result is not a validation of the creep law.

Data: research/data/dropadjust_thesis/creep_timecourses.csv
  roller clamp: Figure 84, four runs at 100 mL/h start, device "roller clamp (data from contact area experiment)"
  steel pincher: Figure 27, four runs, device "steel wheel 14 mm" (also fitted: plastic wheel 14 mm)
Flow is taken relative to its value at 5 min and fitted from minute 5 to minute 55 (to the last point for
Figure 27, which ends at minute 49). The first 5 minutes are NOT used in the fit and are shown as a check of the
1 min term.

Model: full line model (GravityLine) in the thesis bench configuration: water 21 degC, reservoir surface 1.87 m
above the free tube end, 1.5 m of 3.0 mm tube, no cannula, outlet at atmospheric pressure, constant reservoir
level; the regulator is set so that the flow at t = 0 equals the first value of the run, with fresh creep states.
The analytic relation Q ~ h^3 (Q(t)/Q(5 min) = (g(t)/g(5 min))^3 with g = 1 - a sum_k (1 - exp(-t/tau_k))) is
fitted too, and compared with the full model.

Criteria (set before the numbers were looked at in this script):
  fit reproduced:   |a_full_model - 0.051| <= 0.002 (roller clamp) and |a_full_model - 0.104| <= 0.004 (steel),
                    and the full model and the analytic relation differ by at most 0.5 percent of Q/Q(5 min)
  first 5 minutes:  RMS over minutes 1 to 4 and all four runs of (model - data) in Q/Q(5 min):
                    agrees <= 0.03, partly <= 0.06, fails above
"""
from __future__ import annotations

import math

import numpy as np
from common import (
    C_ALT,
    C_GREY,
    C_MODEL,
    MLH,
    bench_env,
    bench_params,
    creep_groups,
    make_bench_line,
    plt,
    print_table,
    run_line,
    save_fig,
    save_json,
    verdict_word,
)
from scipy.optimize import minimize_scalar

CASE = "creep_calibration"
TAUS = np.array([60.0, 600.0, 6000.0, 60000.0])
A_SCRATCH_ROLLER, A_YAML_STEEL = 0.051, 0.104
FIT_T0, FIT_T1 = 5.0, 55.0


def analytic_ratio(t_min, a):
    t = np.asarray(t_min, float) * 60.0
    def g(s):
        return 1.0 - a * sum(1.0 - np.exp(-s / tk) for tk in TAUS)

    return (g(t) / g(300.0)) ** 3


_BENCH_CACHE: dict = {}


def model_ratio(t_min, a, q0, overlay):
    """Q(t)/Q(5 min) from the full line model; t_min array (minutes)."""
    p = bench_params(overlay=overlay, creep_a_1min=a, creep_a_10min=a, creep_a_100min=a, creep_a_1000min=a)
    env = bench_env()
    line = make_bench_line(p, env)
    ok = line.set_flow(q0 * MLH, env, reset_creep=True)
    assert ok
    r = run_line(line, env, 3360.0, 2.0, 10.0)
    q = np.interp(np.asarray(t_min, float) * 60.0, r["t"], r["q_inst"])
    q5 = np.interp(300.0, r["t"], r["q_inst"])
    return q / q5


def prep_runs(groups, figure, device_prefix):
    runs = []
    for (fig, dev, run), arr in sorted(groups.items()):
        if fig == figure and dev.startswith(device_prefix):
            t, q = arr[:, 0], arr[:, 1]
            q5 = float(np.interp(5.0, t, q))
            m = (t >= FIT_T0 - 1e-9) & (t <= FIT_T1 + 1e-9)
            early = (t >= 0.0) & (t < FIT_T0 - 1e-9)
            runs.append(dict(run=run, t=t, q=q, q0=float(q[0]), q5=q5, y=q / q5, fit=m, early=early))
    return runs


def fit_amplitude(runs, overlay, use_full):
    def sse(a):
        s = 0.0
        for r in runs:
            tt = r["t"][r["fit"]]
            ym = model_ratio(tt, a, r["q0"], overlay) if use_full else analytic_ratio(tt, a)
            s += float(np.sum((ym - r["y"][r["fit"]]) ** 2))
        return s

    res = minimize_scalar(sse, bounds=(0.005, 0.30), method="bounded", options={"xatol": 1e-5})
    n = sum(int(r["fit"].sum()) for r in runs)
    return float(res.x), math.sqrt(res.fun / n), n


def evaluate(label, runs, overlay, a_ref):
    out = {"label": label}
    a_full, rms_full, n = fit_amplitude(runs, overlay, True)
    a_ana, rms_ana, _ = fit_amplitude(runs, overlay, False)
    out.update(a_full_model=a_full, rms_full_model=rms_full, a_analytic=a_ana, rms_analytic=rms_ana, n_points=n,
               a_reference=a_ref)
    # per run
    per = []
    for r in runs:
        af, rf, _ = fit_amplitude([r], overlay, True)
        per.append({"run": r["run"], "a_full_model": af, "rms": rf, "q0": r["q0"], "q5": r["q5"]})
    out["per_run"] = per
    out["per_run_range"] = [min(x["a_full_model"] for x in per), max(x["a_full_model"] for x in per)]
    # equivalence of full model and analytic relation at the fitted amplitude, on the fit window of every run
    worst = 0.0
    for r in runs:
        tt = r["t"][r["fit"]]
        d = np.abs(model_ratio(tt, a_full, r["q0"], overlay) - analytic_ratio(tt, a_full)) / analytic_ratio(tt, a_full)
        worst = max(worst, float(d.max()))
    out["max_rel_diff_full_vs_analytic"] = worst
    # sensitivity: every run started at 100 mL/h instead of its own first value
    sens = sum((model_ratio(r["t"][r["fit"]], a_full, 100.0, overlay) - model_ratio(r["t"][r["fit"]], a_full, r["q0"], overlay)) ** 2
               for r in runs[:1])
    out["flow_level_sensitivity_rms"] = float(np.sqrt(np.mean(sens)))
    # first five minutes (not in the fit)
    errs, rows = [], []
    for r in runs:
        tt = r["t"][r["early"]]
        ym = model_ratio(tt, a_full, r["q0"], overlay)
        yd = r["y"][r["early"]]
        for t_, m_, d_ in zip(tt, ym, yd):
            rows.append((r["run"], float(t_), float(m_), float(d_)))
            if t_ >= 1.0 - 1e-9:
                errs.append(m_ - d_)
    out["early_rms_min1_to_4"] = float(np.sqrt(np.mean(np.square(errs))))
    out["early_mean_bias_min1_to_4"] = float(np.mean(errs))
    out["early_rows"] = rows
    return out


def main():
    groups = creep_groups()
    roller = prep_runs(groups, "Figure 84", "roller clamp")
    steel = prep_runs(groups, "Figure 27", "steel wheel 14 mm")
    plastic = prep_runs(groups, "Figure 27", "plastic wheel 14 mm")
    assert len(roller) == 4 and len(steel) == 4 and len(plastic) == 4

    res_r = evaluate("roller clamp, Figure 84, 4 runs", roller, False, A_SCRATCH_ROLLER)
    res_s = evaluate("steel 14 mm pincher, Figure 27, 4 runs", steel, True, A_YAML_STEEL)
    res_p = evaluate("plastic 14 mm wheel, Figure 27, 4 runs (YAML note: 0.140)", plastic, True, 0.140)

    for res, tol in ((res_r, 0.002), (res_s, 0.004)):
        ok_a = abs(res["a_full_model"] - res["a_reference"]) <= tol
        ok_eq = res["max_rel_diff_full_vs_analytic"] <= 0.005
        res["fit_reproduced"] = bool(ok_a and ok_eq)
        res["fit_verdict"] = "agrees" if (ok_a and ok_eq) else "fails"
        res["early_verdict"] = verdict_word(res["early_rms_min1_to_4"] <= 0.03, res["early_rms_min1_to_4"] <= 0.06)

    rows = []
    for res in (res_r, res_s, res_p):
        rows.append([res["label"], res["a_full_model"], res["a_analytic"], res["a_reference"],
                     f"{res['per_run_range'][0]:.3f} to {res['per_run_range'][1]:.3f}",
                     res["rms_full_model"], res["max_rel_diff_full_vs_analytic"] * 100, res["early_rms_min1_to_4"]])
    print_table("Creep amplitude fits (CALIBRATION)",
                ["case", "a full model", "a analytic", "a reference", "single runs", "rms fit", "full vs analytic %",
                 "rms min 1-4"], rows)
    print(f"\nroller clamp: fit reproduced = {res_r['fit_verdict']}, first 5 min = {res_r['early_verdict']}")
    print(f"steel pincher: fit reproduced = {res_s['fit_verdict']}, first 5 min = {res_s['early_verdict']}")

    # ------------------------------------------------------------------------------------------ figure
    fig, ax = plt.subplots(2, 2, figsize=(11.5, 8.0))
    for col, (runs, res, overlay, title) in enumerate(((roller, res_r, False, "Roller clamp (Figure 84)"),
                                                       (steel, res_s, True, "Steel 14 mm pincher (Figure 27)"))):
        tt = np.linspace(0.0, 55.0, 276)
        a = res["a_full_model"]
        a_ref = res["a_reference"]
        for r in runs:
            ax[0, col].plot(r["t"], r["y"], color=C_GREY, lw=1.0, alpha=0.9,
                            label="data, single runs" if r is runs[0] else None)
            ax[1, col].plot(r["t"][r["t"] <= 5.01], r["y"][r["t"] <= 5.01], "o-", color=C_GREY, ms=3, lw=1.0,
                            label="data, single runs" if r is runs[0] else None)
        q0m = float(np.mean([r["q0"] for r in runs]))
        ax[0, col].plot(tt, model_ratio(tt, a, q0m, overlay), color=C_MODEL, lw=2.0,
                        label=f"line model, a = {a:.3f} (fitted)")
        ax[0, col].plot(tt, model_ratio(tt, a_ref, q0m, overlay), color=C_ALT, lw=1.4, ls="--",
                        label=f"line model, a = {a_ref:.3f} (value in the YAML file)")
        ax[0, col].axvspan(FIT_T0, FIT_T1, color=C_MODEL, alpha=0.06, label="fit window (5 to 55 min)")
        t5 = np.linspace(0, 5, 51)
        ax[1, col].plot(t5, model_ratio(t5, a, q0m, overlay), color=C_MODEL, lw=2.0, label="line model (fitted a)")
        ax[0, col].set_title(f"{title}\nQ / Q(5 min) over the fit window")
        ax[1, col].set_title(f"First 5 minutes, not used in the fit\nRMS (min 1 to 4) = {res['early_rms_min1_to_4']:.3f}, "
                             f"bias = {res['early_mean_bias_min1_to_4']:+.3f}")
        for k in (0, 1):
            ax[k, col].set_xlabel("time (min)")
            ax[k, col].set_ylabel("Q(t) / Q(5 min)")
            ax[k, col].grid(alpha=0.25)
        ax[0, col].legend(fontsize=8)
        ax[1, col].legend(fontsize=8)
    fig.suptitle("Case 1, CALIBRATION: creep amplitude fitted to Donders (2021) bench runs", fontsize=11)
    fig.tight_layout()
    save_fig(fig, CASE)

    save_json(CASE, {"case": CASE, "kind": "CALIBRATION",
                     "data_file": "research/data/dropadjust_thesis/creep_timecourses.csv",
                     "roller_clamp": res_r, "steel_pincher_14mm": res_s, "plastic_wheel_14mm": res_p,
                     "criteria": {"fit": "abs(a_full - ref) <= 0.002 (roller) or 0.004 (steel) and full vs analytic <= 0.5 percent",
                                  "first_5_min": "RMS min 1-4: agrees <= 0.03, partly <= 0.06"}})


if __name__ == "__main__":
    main()
