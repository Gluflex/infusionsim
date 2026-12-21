"""Case 4: coupling between counted chamber drops and outlet volume, Rev-B bench runs 02, 03 and 05.   VALIDATION.

What is checked: mass (volume) conservation between the drip chamber and the free tube outlet, with the window
method of stream L (research/notes/L_local_data.md): outlet volume per counted chamber drop in 60 s and 300 s
windows, sliding by 10 s, mean, SD and CV.
Limits (L_local_data.md): free-drip outlet on a balance, rates 38 to 120 mL/h, one 20 drops/mL set, an unknown clock
offset of tens of seconds between the drop file and the scale file, tubing and head not recorded. The data cannot
show any coupling variability below the counting and outlet-step quantisation floor (about 1 percent at 60 s,
0.3 percent at 300 s). This case cannot show lag or damping between chamber and outlet.

The model parameter drop_cv (0.025) was taken from the Rev-B drop interval CV (2.3 to 3.6 percent), so the part of
the result that depends on drop_cv is a consistency check, not an independent test. The 40 mg outlet drop is taken
from the same runs (step_core_median_mg). The rest (volume conservation, quantisation by outlet drops) is not fitted.

Data:
  research/data/revb_bench/run_summary.csv (flow, outlet drop mass and SD)
  research/data/revb_bench/window_stats.csv (observed window statistics)
  research/data/revb_bench/quantisation_expectation.csv (floor)

Model set-up: base parameter values for everything that was not recorded (tubing 2.2 m of 3.0 mm, head 0.91 m,
chamber 10 mL with 4 mL pool, base creep), water at 22 degC (assumed), no cannula, atmospheric outlet; regulator set
so that the mean flow over the 600 s run equals the scale flow of the run. The simulated outlet volume is turned into
outlet drops of the run's median step mass (random phase, drop mass scattered with the run's step SD), the chamber
drops are those of the model (GravityLine.drop_times). 20 seeds.

Criterion (set before the numbers were looked at): for each of 3 runs x 2 window lengths the model CV (mean over
seeds) lies within a factor 1.5 of the observed CV. agrees: 6 of 6; partly: at least 4 of 6; fails otherwise.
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
    make_bench_line,
    num,
    plt,
    print_table,
    read_csv,
    run_line,
    save_fig,
    save_json,
)

CASE = "revb_coupling"
RUNS = ["V50_02", "V50_03", "V50_05"]
RHO_REF = 0.9977            # g/mL used for the observed uL per drop
T_END = 600.0
DT = 0.1
N_SEEDS = 20
FACTOR = 1.5


def simulate(q_set, seed, env, p):
    line = make_bench_line(p, env, seed=seed)
    line.set_flow(q_set * MLH, env, True)
    v0 = line.liquid_volume()
    r = run_line(line, env, T_END, DT, 10.0, fine=True)
    drift = (line.liquid_volume() - v0) / max(line.v_del, 1e-12)
    return line, r, drift


def calibrate_flow(q_target, env, p):
    """Initial regulator flow such that the mean flow over the run equals q_target (two secant steps)."""
    q = q_target
    for _ in range(3):
        line, r, _ = simulate(q, 0, env, p)
        mean_q = r["v_del"][-1] / T_END * 3600.0
        q *= q_target / mean_q
    return q


def window_ratios(t_chamber, t_out, m_out_g, w, step=10.0):
    ratios = []
    t0 = 0.0
    while t0 + w <= T_END + 1e-9:
        n_c = int(np.sum((t_chamber >= t0) & (t_chamber < t0 + w)))
        sel = (t_out >= t0) & (t_out < t0 + w)
        if n_c > 0:
            ratios.append(float(np.sum(m_out_g[sel]) / RHO_REF / n_c * 1000.0))     # uL per chamber drop
        t0 += step
    return np.array(ratios)


def main():
    summ = {r["run"]: r for r in read_csv(DATA / "revb_bench" / "run_summary.csv")}
    wst = read_csv(DATA / "revb_bench" / "window_stats.csv")
    qex = read_csv(DATA / "revb_bench" / "quantisation_expectation.csv")
    p = bench_params(tube_len_m=2.2, temp_c=22.0)
    env = bench_env(head_m=0.91, temp_c=22.0)

    out = {}
    rows = []
    n_ok = 0
    for run in RUNS:
        q_scale = num(summ[run]["scale_flow_mlh"])
        m_med, m_sd = num(summ[run]["step_core_median_mg"]), num(summ[run]["step_core_sd_mg"])
        q_set = calibrate_flow(q_scale, env, p)
        res = {"scale_flow_mlh": q_scale, "q_initial_set_mlh": q_set, "outlet_drop_mg": m_med, "outlet_drop_sd_mg": m_sd}
        series = {60: [], 300: []}
        means = {60: [], 300: []}
        drifts, n_ch, mean_q = [], [], []
        for seed in range(N_SEEDS):
            line, r, drift = simulate(q_set, seed, env, p)
            drifts.append(drift)
            mean_q.append(r["v_step"][-1] / T_END * 3600.0)
            rng = np.random.default_rng(1000 + seed)
            rho = line.rho / 1000.0                                       # g/mL
            v_step = r["v_step"]                                          # mL
            t_step = np.arange(len(v_step)) * DT
            # outlet drops: cumulative thresholds with random phase and scattered masses
            n_max = int(v_step[-1] * rho / (0.5 * m_med / 1000.0)) + 5
            masses = np.clip(rng.normal(m_med, m_sd, n_max), 0.5 * m_med, 1.5 * m_med) / 1000.0     # g
            thresh = np.cumsum(masses) - rng.random() * masses[0]      # random phase of the first drop
            cum_g = v_step * rho
            idx = np.searchsorted(cum_g, thresh, side="left")
            keep = idx < len(cum_g)
            t_out = t_step[idx[keep]]
            m_out = masses[keep]
            t_ch = np.array(line.drop_times)
            n_ch.append(len(t_ch))
            for w in (60, 300):
                x = window_ratios(t_ch, t_out, m_out, w)
                series[w].append(x)
                means[w].append((x.mean(), x.std(ddof=1), 100 * x.std(ddof=1) / x.mean()))
        res["model_mean_flow_mlh"] = float(np.mean(mean_q))
        res["chamber_drops_per_run"] = float(np.mean(n_ch))
        res["liquid_volume_drift_relative_to_delivered"] = float(np.max(np.abs(drifts)))
        for w in (60, 300):
            a = np.array(means[w])
            obs = [r_ for r_ in wst if r_["run"] == run and r_["window_s"] == str(w) and r_["kind"] == "overlapping_10s_step"][0]
            floor = [r_ for r_ in qex if r_["run"] == run and r_["window_s"] == str(w)][0]
            cv_obs = num(obs["cv_pct"])
            cv_mod = float(a[:, 2].mean())
            ok = cv_obs / FACTOR <= cv_mod <= cv_obs * FACTOR
            n_ok += int(ok)
            res[f"w{w}"] = {"n_windows_obs": int(num(obs["n"])), "mean_obs_uL": num(obs["mean"]), "sd_obs_uL": num(obs["sd"]),
                            "cv_obs_pct": cv_obs, "floor_cv_pct": num(floor["ratio_cv_pct"]),
                            "mean_model_uL": float(a[:, 0].mean()), "sd_model_uL": float(a[:, 1].mean()),
                            "cv_model_pct": cv_mod, "cv_model_pct_p5_p95": [float(np.percentile(a[:, 2], 5)), float(np.percentile(a[:, 2], 95))],
                            "within_factor_1.5": bool(ok)}
            rows.append([run, w, f'{num(obs["mean"]):.2f}', f'{a[:, 0].mean():.2f}', f"{cv_obs:.2f}", f'{num(floor["ratio_cv_pct"]):.2f}',
                         f"{cv_mod:.2f}", f'{np.percentile(a[:, 2], 5):.2f} to {np.percentile(a[:, 2], 95):.2f}', "yes" if ok else "no"])
        res["_series_first_seed"] = {w: series[w][0] for w in (60, 300)}
        out[run] = res

    verdict = "agrees" if n_ok == 6 else ("partly" if n_ok >= 4 else "fails")
    print_table("Outlet volume per counted chamber drop, windows of 60 s and 300 s (uL; CV in percent)",
                ["run", "window s", "mean obs", "mean model", "CV obs", "CV floor", "CV model", "model 5-95 %", "within x1.5"], rows)
    print(f"\n{n_ok} of 6 comparisons within a factor 1.5 -> {verdict}")
    for run in RUNS:
        print(f"  {run}: scale flow {out[run]['scale_flow_mlh']:.1f}, model mean flow {out[run]['model_mean_flow_mlh']:.1f} mL/h, "
              f"chamber drops {out[run]['chamber_drops_per_run']:.0f}, liquid volume drift/delivered {out[run]['liquid_volume_drift_relative_to_delivered']:.1e}")

    # ------------------------------------------------------------------------------------------ figure
    fig, ax = plt.subplots(1, 3, figsize=(14.0, 4.8))
    for k, run in enumerate(RUNS):
        res = out[run]
        w = np.arange(2) + 0
        labels = ["60 s", "300 s"]
        x = np.arange(2)
        obs = [res["w60"]["cv_obs_pct"], res["w300"]["cv_obs_pct"]]
        flo = [res["w60"]["floor_cv_pct"], res["w300"]["floor_cv_pct"]]
        mod = [res["w60"]["cv_model_pct"], res["w300"]["cv_model_pct"]]
        lo = [res["w60"]["cv_model_pct_p5_p95"][0], res["w300"]["cv_model_pct_p5_p95"][0]]
        hi = [res["w60"]["cv_model_pct_p5_p95"][1], res["w300"]["cv_model_pct_p5_p95"][1]]
        ax[k].bar(x - 0.27, obs, 0.25, color=C_DATA, label="observed CV")
        ax[k].bar(x, flo, 0.25, color=C_GREY, label="quantisation floor (data)")
        ax[k].bar(x + 0.27, mod, 0.25, color=C_MODEL, label="model CV (mean of 20 seeds)")
        ax[k].errorbar(x + 0.27, mod, yerr=[np.array(mod) - np.array(lo), np.array(hi) - np.array(mod)], fmt="none", color="k", capsize=3)
        for xi, o in zip(x, obs):
            ax[k].plot([xi - 0.4, xi + 0.4], [o * FACTOR] * 2, color=C_ALT, lw=1.0, ls=":")
            ax[k].plot([xi - 0.4, xi + 0.4], [o / FACTOR] * 2, color=C_ALT, lw=1.0, ls=":")
        ax[k].set_xticks(x)
        ax[k].set_xticklabels(labels)
        ax[k].set_ylabel("CV of outlet uL per chamber drop (%)")
        ax[k].set_title(f"{run}, {res['scale_flow_mlh']:.0f} mL/h\nmean obs {res['w60']['mean_obs_uL']:.1f} uL, model {res['w60']['mean_model_uL']:.1f} uL")
        ax[k].grid(alpha=0.25, axis="y")
    ax[0].legend(fontsize=7)
    fig.suptitle(f"Case 4, VALIDATION (consistency check for drop_cv): window CV of outlet volume per chamber drop; dotted: factor 1.5; verdict: {verdict}", fontsize=10)
    fig.tight_layout()
    save_fig(fig, CASE)

    for run in RUNS:
        out[run].pop("_series_first_seed")
    save_json(CASE, {"case": CASE, "kind": "VALIDATION of volume conservation (drop_cv part is a consistency check)",
                     "data_files": ["research/data/revb_bench/run_summary.csv", "research/data/revb_bench/window_stats.csv",
                                    "research/data/revb_bench/quantisation_expectation.csv"],
                     "assumed": "tubing 2.2 m, head 0.91 m, 22 degC, no cannula (base values; not recorded in Rev-B)",
                     "criterion": "model CV within factor 1.5 of observed CV; agrees 6/6, partly >= 4/6",
                     "n_within": n_ok, "verdict": verdict, "runs": out})


if __name__ == "__main__":
    main()
