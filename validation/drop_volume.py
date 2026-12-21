"""Case 3: drop volume law of the model against published and bench drop volumes of 20 drops/mL sets.

CALIBRATION for Horiuchi 2020, Leetang 2013 and Rev-B (these five sets set drop_vol_uL = 51.5 uL, sd 2.3 uL, and the
three/four rate slopes set drop_rate_slope = 0.003, sd 0.02 per 100 mL/h in params_base.yaml).
VALIDATION for Oh 2025 (three dial-type sets, 120 points; not used for any parameter).

Model law (GravityLine.mean_drop_volume in src/infusionsim/line.py):
  V(q, T) = drop_vol_uL * (1 + drop_rate_slope * (q / 100 mL/h - 0.5)) * (1 + drop_temp_coeff * (T - 22)) * sigma_rel
Band: 95 percent interval of V over the distributions in params_base.yaml of drop_vol_uL (normal 51.5, 2.3, clipped
45 to 58), drop_rate_slope (normal 0.003, 0.02) and drop_temp_coeff (uniform -0.003 to -0.001), with sigma_rel = 1
(water or saline, no drug). Every datum is an average over 100 or more drops, so the drop-to-drop scatter
(drop_cv) is not part of the band (it would add 0.25 percent at 100 drops).

Data:
  research/notes/B_problem_size.md (Horiuchi 2020 Table 2, 20 drops/mL JMS nozzle,
      and three values quoted from the results text; water, 21 to 25 degC, read from a quoted table: full text read by stream B)
  research/data/leetang_2013_imeko_drop_volume/fig3_fig4_drop_volume_vs_flow_read_by_eye.csv
      (read from a figure by eye, +-0.5 uL; water 20 degC)
  research/data/revb_bench/run_summary.csv (whole-run mass per counted chamber drop,
      UART gaps filled for runs 01 and 03; run 04 is exploratory and is plotted but not counted; water, 22 degC assumed)
  research/data/oh_2025_drop_weight/oh2025_suppl_tables_7_8_9_mass_of_100_drops.csv
      (mass of 100 drops, resolution 0.1 g = 1 mg per drop = 2 percent; saline 0.9 percent at 24 degC; the dial
      setting is used as the flow, and the paper's own Table 4 puts the dial 7 to 19 percent away from the actual flow)

Criteria (set before the numbers were looked at):
  VALIDATION (Oh 2025): fraction of the 120 points inside the 95 percent band, agrees >= 0.90, partly >= 0.70.
  Reported as well, without a verdict: set means against the model mean, and the within-set rate slope.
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
    verdict_word,
)

from infusionsim.fluids import density
from infusionsim.scenario import make_params

CASE = "drop_volume"
CRIT_OK, CRIT_LOOSE = 0.90, 0.70
N_MC = 40000


def _ppf_vec(param, u):
    """Vectorised version of Param.ppf for the normal (optionally clipped) and uniform distributions used here."""
    from scipy import stats
    d = param.dist
    if d["type"] == "uniform":
        return d["low"] + u * (d["high"] - d["low"])
    if d["type"] == "normal":
        lo, hi = d.get("low", -np.inf), d.get("high", np.inf)
        a, b = (lo - d["mean"]) / d["sd"], (hi - d["mean"]) / d["sd"]
        return stats.truncnorm.ppf(u, a, b, loc=d["mean"], scale=d["sd"])
    raise ValueError(d)


def model_band(ps, q, temp_c, n=N_MC, seed=0):
    """Mean and 95 percent band of the model drop volume (uL) at flows q (mL/h) and temperature temp_c."""
    rng = np.random.default_rng(seed)
    u = rng.random((n, 3))
    v0 = _ppf_vec(ps["drop_vol_uL"], u[:, 0])
    sl = _ppf_vec(ps["drop_rate_slope"], u[:, 1])
    tc = _ppf_vec(ps["drop_temp_coeff"], u[:, 2])
    q = np.atleast_1d(np.asarray(q, float))
    temp = np.broadcast_to(np.asarray(temp_c, float), q.shape)
    v = v0[:, None] * (1.0 + sl[:, None] * (q[None, :] / 100.0 - 0.5)) * (1.0 + tc[:, None] * (temp[None, :] - 22.0))
    return v.mean(axis=0), np.percentile(v, 2.5, axis=0), np.percentile(v, 97.5, axis=0)


def check_against_model_code():
    """GravityLine.mean_drop_volume at nominal parameters against the formula above, and drops of a short run."""
    p = bench_params(temp_c=22.0, fluid="water")
    env = bench_env(temp_c=22.0)
    out = []
    for q in (25.0, 100.0, 250.0):
        line = make_bench_line(p, env, seed=3)
        line.set_flow(q * MLH, env, True)
        formula = 51.5 * (1.0 + 0.003 * (q / 100.0 - 0.5))
        code = line.mean_drop_volume(q * MLH) * 1e9
        run_line(line, env, 3600.0, 0.5, 60.0)
        sim = float(np.mean(np.array(line.drop_vols) * 1e9))
        out.append({"q_mlh": q, "formula_uL": formula, "mean_drop_volume_uL": code, "simulated_mean_uL": sim,
                    "n_drops": len(line.drop_vols)})
    return out


def slope_per_100(q, v, ref_q=50.0):
    """Relative slope per 100 mL/h by least squares, relative to the fitted value at ref_q (the model's definition)."""
    c = np.polyfit(q, v, 1)
    return float(c[0] * 100.0 / (c[0] * ref_q + c[1]))


def main():
    ps = make_params()
    rho_saline_24 = density("saline_0_9", 24.0) / 1000.0     # g/mL, from the model's own fluid table

    # ------------------------------------------------------------------------------------------ data
    sets = []     # dicts: name, kind, flows, vols, temp, counted
    hq = np.array([25, 50, 100, 150, 200, 250, 500.0])
    hv = np.array([47.43, 48.11, 49.30, 50.02, 51.21, 51.63, 53.95])
    sets.append(dict(name="Horiuchi 2020 Table 2 (JMS 20 drops/mL)", kind="CALIBRATION", q=hq, v=hv, temp=23.0, counted=True))
    sets.append(dict(name="Horiuchi 2020 results text (25, 150, 500 mL/h)", kind="CALIBRATION", q=np.array([25, 150, 500.0]),
                     v=np.array([47.5, 50.1, 53.8]), temp=23.0, counted=True))
    lee = read_csv(DATA / "leetang_2013_imeko_drop_volume" / "fig3_fig4_drop_volume_vs_flow_read_by_eye.csv")
    for s in ("20gtt_no1", "20gtt_no2", "20gtt_no3"):
        rows = [r for r in lee if r["iv_set"] == s]
        sets.append(dict(name=f"Leetang 2013 {s}", kind="CALIBRATION", q=np.array([num(r["flow_mL_per_h"]) for r in rows]),
                         v=np.array([num(r["gravimetric_drop_volume_mL_read_from_figure"]) * 1000.0 for r in rows]),
                         temp=20.0, counted=True))
    rb = {r["run"]: r for r in read_csv(DATA / "revb_bench" / "run_summary.csv")}
    revb_q, revb_v, revb_run = [], [], []
    for run, col in (("V50_01", "ul_per_drop_if_gaps_are_missed_drops"), ("V50_02", "ul_per_counted_drop_whole_run"),
                     ("V50_03", "ul_per_drop_if_gaps_are_missed_drops"), ("V50_05", "ul_per_counted_drop_whole_run"),
                     ("V50_04", "ul_per_drop_if_gaps_are_missed_drops")):
        revb_run.append(run)
        revb_q.append(num(rb[run]["scale_flow_mlh"]))
        revb_v.append(num(rb[run][col]))
    sets.append(dict(name="Rev-B runs 01, 02, 03, 05 (run 04 exploratory)", kind="CALIBRATION", q=np.array(revb_q[:4]),
                     v=np.array(revb_v[:4]), temp=22.0, counted=True))
    sets.append(dict(name="Rev-B run 04 (exploratory, many UART gaps)", kind="not counted", q=np.array(revb_q[4:]),
                     v=np.array(revb_v[4:]), temp=22.0, counted=False))

    oh = read_csv(DATA / "oh_2025_drop_weight" / "oh2025_suppl_tables_7_8_9_mass_of_100_drops.csv")
    oh_q = np.array([num(r["iifr_dial_mL_per_h"]) for r in oh])
    oh_v = np.array([num(r["mass_per_drop_mg"]) for r in oh]) / rho_saline_24        # mg / (g/mL) = uL
    oh_prod = np.array([r["product"] for r in oh])
    oh_trial = np.array([r["trial"] for r in oh])
    oh_res = np.array([num(r["residual_bag_volume_mL"]) for r in oh])

    # ------------------------------------------------------------------------------------------ coverage
    res_sets = []
    for s in sets:
        mu, lo, hi = model_band(ps, s["q"], s["temp"])
        inside = (s["v"] >= lo) & (s["v"] <= hi)
        res_sets.append({"name": s["name"], "kind": s["kind"], "n": int(len(s["v"])), "inside_95_band": int(inside.sum()),
                         "mean_data_uL": float(np.mean(s["v"])), "mean_model_uL": float(np.mean(mu)),
                         "mean_relative_difference_pct": float(100.0 * np.mean(s["v"] / mu - 1.0)),
                         "slope_per_100_mlh": slope_per_100(s["q"], s["v"]) if len(s["q"]) >= 3 and np.ptp(s["q"]) > 100 else None})
    mu_o, lo_o, hi_o = model_band(ps, oh_q, 24.0)
    inside_o = (oh_v >= lo_o) & (oh_v <= hi_o)
    frac_o = float(inside_o.mean())
    per_prod = {}
    for pr in ("A", "B", "C"):
        m = oh_prod == pr
        per_prod[pr] = {"n": int(m.sum()), "inside": int(inside_o[m].sum()), "mean_uL": float(oh_v[m].mean()),
                        "mean_model_uL": float(mu_o[m].mean()), "relative_difference_pct": float(100 * (oh_v[m].mean() / mu_o[m].mean() - 1)),
                        "slope_per_100_mlh_all_bags": slope_per_100(oh_q[m], oh_v[m]),
                        "slope_per_100_mlh_by_curve": {}}
        for tr in ("1", "2"):
            for rv in (900.0, 500.0, 100.0):
                mm = m & (oh_trial == tr) & (oh_res == rv)
                per_prod[pr]["slope_per_100_mlh_by_curve"][f"trial{tr}_bag{int(rv)}"] = slope_per_100(oh_q[mm], oh_v[mm])
    slope_dist = ps["drop_rate_slope"].dist
    sl_all = [v for pr in per_prod.values() for v in pr["slope_per_100_mlh_by_curve"].values()]
    # residual bag volume effect
    bag_eff = {}
    for pr in ("A", "B", "C"):
        m9 = (oh_prod == pr) & (oh_res == 900.0)
        m1 = (oh_prod == pr) & (oh_res == 100.0)
        bag_eff[pr] = float(100 * (oh_v[m1].mean() / oh_v[m9].mean() - 1))
    # the 120 points cluster in three sets; with only three sets the coverage is mostly a test of the set-to-set scatter
    set_means = [per_prod[k]["mean_uL"] for k in "ABC"]
    verdict = verdict_word(frac_o >= CRIT_OK, frac_o >= CRIT_LOOSE)
    band_halfwidth_pct = float(np.mean((hi_o - lo_o) / 2.0 / mu_o) * 100.0)
    code_check = check_against_model_code()

    # ------------------------------------------------------------------------------------------ print
    rows = [[s["name"], s["kind"], s["n"], f'{s["inside_95_band"]}/{s["n"]}', s["mean_data_uL"], s["mean_model_uL"],
             s["mean_relative_difference_pct"], "" if s["slope_per_100_mlh"] is None else s["slope_per_100_mlh"]]
            for s in res_sets]
    rows.append(["Oh 2025, all 120 points (saline, 24 degC)", "VALIDATION", 120, f"{int(inside_o.sum())}/120", float(oh_v.mean()),
                 float(mu_o.mean()), float(100 * np.mean(oh_v / mu_o - 1)), ""])
    print_table("Drop volume (uL), data against the model band", ["set", "kind", "n", "inside 95 %", "mean data", "mean model",
                                                                "diff %", "slope /100 mL/h"], rows)
    print(f"\nOh 2025: {inside_o.sum()}/120 inside the 95 percent band = {frac_o:.2f} -> {verdict} "
          f"(band half width {band_halfwidth_pct:.1f} percent of the mean)")
    for pr, d in per_prod.items():
        print(f"  product {pr}: mean {d['mean_uL']:.1f} uL (model {d['mean_model_uL']:.1f}), inside {d['inside']}/{d['n']}, "
              f"slope {100 * d['slope_per_100_mlh_all_bags']:.1f} %/100 mL/h (model N({slope_dist['mean']}, {slope_dist['sd']}))")
    print(f"  residual bag 100 mL against 900 mL, drop volume change (%): {bag_eff} (not in the model)")
    print("  code check:", [(c['q_mlh'], round(c['formula_uL'], 2), round(c['simulated_mean_uL'], 2)) for c in code_check])

    # ------------------------------------------------------------------------------------------ figure
    fig, ax = plt.subplots(1, 2, figsize=(13.0, 5.6))
    qq = np.linspace(0, 520, 261)
    mu, lo, hi = model_band(ps, qq, 22.0)
    for a_, xmax in ((ax[0], 520), (ax[1], 320)):
        a_.fill_between(qq, lo, hi, color=C_MODEL, alpha=0.15, label="model 95 percent band (22 degC)")
        a_.plot(qq, mu, color=C_MODEL, lw=2.0, label="model mean")
        a_.axhspan(45.0, 55.0, color=C_GREY, alpha=0.10, lw=0, label="ISO 8536-4: 50 uL +- 10 percent")
        a_.set_xlim(0, xmax)
        a_.set_xlabel("flow rate (mL/h)")
        a_.set_ylabel("drop volume (uL)")
        a_.grid(alpha=0.25)
    mk = {"A": "o", "B": "s", "C": "^"}
    for pr in "ABC":
        m = oh_prod == pr
        for a_ in ax:
            a_.plot(oh_q[m], oh_v[m], mk[pr], color=C_ALT, ms=4, alpha=0.55, mfc="none",
                    label=f"Oh 2025 set {pr} (VALIDATION, {int(m.sum())} points)")
    mk2 = ["D", "v", "P", "X", "*", "h", "<"]
    for k, s in enumerate(sets):
        for a_ in ax:
            a_.plot(s["q"], s["v"], mk2[k % len(mk2)], color=C_DATA if s["counted"] else C_GREY, ms=6, mfc="none" if not s["counted"] else C_DATA,
                    label=f"{s['name']} (CALIBRATION)" if s["counted"] else s["name"])
    ax[0].set_title(f"All data, 0 to 520 mL/h\nOh 2025: {int(inside_o.sum())} of 120 points inside the band, verdict: {verdict}")
    ax[1].set_title("Zoom, 0 to 320 mL/h")
    ax[1].set_ylim(42, 62)
    ax[0].set_ylim(42, 62)
    h, labs = ax[0].get_legend_handles_labels()
    seen, H, L = set(), [], []
    for hh, ll in zip(h, labs):
        if ll not in seen:
            seen.add(ll)
            H.append(hh)
            L.append(ll)
    fig.suptitle("Case 3: drop volume law, calibration sets (black) and Oh 2025 validation points (orange)", fontsize=11)
    fig.tight_layout(rect=(0, 0.17, 1, 1))
    fig.legend(H, L, fontsize=7, loc="lower center", ncol=3)
    save_fig(fig, CASE)

    save_json(CASE, {"case": CASE, "kind": "CALIBRATION (Horiuchi, Leetang, Rev-B) and VALIDATION (Oh 2025)",
                     "data_files": ["research/notes/B_problem_size.md (Horiuchi 2020 quotes)",
                                    "research/data/leetang_2013_imeko_drop_volume/fig3_fig4_drop_volume_vs_flow_read_by_eye.csv",
                                    "research/data/revb_bench/run_summary.csv",
                                    "research/data/oh_2025_drop_weight/oh2025_suppl_tables_7_8_9_mass_of_100_drops.csv"],
                     "saline_density_24C_g_mL": rho_saline_24, "calibration_sets": res_sets,
                     "oh2025": {"n": 120, "inside": int(inside_o.sum()), "fraction": frac_o, "verdict": verdict,
                                "criteria": {"agrees": CRIT_OK, "partly": CRIT_LOOSE}, "per_product": per_prod,
                                "set_means_uL": set_means, "mean_all_uL": float(oh_v.mean()), "mean_model_uL": float(mu_o.mean()),
                                "band_half_width_pct": band_halfwidth_pct,
                                "slopes_by_curve_per_100_mlh": sl_all, "model_slope_dist": slope_dist,
                                "slopes_outside_model_95pct_interval": int(sum(abs(v - slope_dist["mean"]) > 1.96 * slope_dist["sd"] for v in sl_all)),
                                "slopes_n": len(sl_all),
                                "residual_bag_100_vs_900_change_pct": bag_eff},
                     "code_check": code_check})


if __name__ == "__main__":
    main()
