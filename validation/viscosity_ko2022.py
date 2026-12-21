"""Case 5: flow of a more viscous fluid through a regulator that was set for saline (Ko 2022).   VALIDATION.

No model parameter was fitted to this data.

Data: research/data/ko_2022_viscosity_iifr/ko2022_table1_viscosity_vs_flow.csv
  (Ko E et al., J Korean Med Sci 2022;37(9):e71, Table 1; n = 5 per row; full text read by stream C2).
Setup in the paper: one dial-type regulator (Infu-Green Plus Kit, "IIFR"), container 100 cm above the distal end of
the tubing, tube tip horizontal into a beaker, 6 minutes per trial, presets 20, 100, 250 mL/h, viscosity measured at
20 degC at a shear rate of 200 1/s, volume from weight and relative density, room temperature not stated.

What the model does here: the regulator is set (set_flow) so that the flow with saline equals the measured mean saline
flow at that preset (18.66, 96.24, 247.19 mL/h). Then the same gap is kept and visc_rel is changed to the ratio of the
measured viscosities (fluid / 0.9 percent NaCl, 1.07 mPa s), and the mean flow over 6 simulated minutes is compared
with the measured flow ratio Q(fluid) / Q(saline) at the same preset. Creep is switched off (amplitudes 0), the fluid
density is kept at the saline value, tube 2.2 m (base value; not stated in the paper), no cannula, head 1.0 m.

Where the model's regulator differs: it is a rigid slit with Q ~ h^3 / viscosity, so at a fixed gap every viscous
resistance in the line scales with viscosity, and the flow ratio is 1 / viscosity ratio apart from the small
non-viscous terms (capillary pressure of the drop, which is 55 Pa against 9.8 kPa of head). A dial regulator is a long
channel or orifice whose flow may depend on viscosity differently, especially at high flow. The model contains no
such mechanism.

Criterion (set before the numbers were looked at): per row, |model ratio / measured ratio - 1| <= 0.05 is a hit
(5 percent is the accuracy Ko required of each regulator with saline), <= 0.10 is a near hit. 12 rows
(4 fluids x 3 presets). agrees: at least 11 hits; partly: at least 9 rows within 10 percent; fails otherwise.
"""
from __future__ import annotations

import numpy as np
from common import (
    C_ALT,
    C_GREY,
    C_MODEL,
    DATA,
    ML,
    MLH,
    bench_env,
    bench_params,
    num,
    plt,
    print_table,
    read_csv,
    save_fig,
    save_json,
)

from infusionsim.line import GravityLine

CASE = "viscosity_ko2022"
VISC_SALINE = 1.07
HEAD_M = 1.0
T_RUN = 360.0


def mean_flow_for(p, env, gap, visc_rel):
    p2 = dict(p)
    p2["visc_rel"] = visc_rel
    line = GravityLine(p2, seed=0)
    line.prepare(env, 7000.0 * ML, 1.0, prime_with_drug=True, prime_waste=0.0)
    line.reg.closed = False
    line.reg.h_el = gap
    line.reg.s = [0.0] * 4
    v0 = line.v_del
    for _ in range(int(T_RUN / 1.0)):
        line.step(1.0, env)
    return (line.v_del - v0) / T_RUN / MLH, line.steady_flow(env) / MLH


def main():
    rows = read_csv(DATA / "ko_2022_viscosity_iifr" / "ko2022_table1_viscosity_vs_flow.csv")
    p = bench_params(fluid="saline_0_9", temp_c=20.0, creep_a_1min=0.0, creep_a_10min=0.0, creep_a_100min=0.0,
                     creep_a_1000min=0.0, tube_len_m=2.2)
    env = bench_env(head_m=HEAD_M, temp_c=20.0)
    sal = {int(num(r["iifr_preset_mL_per_h"])): r for r in rows if r["fluid"] == "0.9% NaCl"}

    # set the regulator with saline for each preset
    gaps, check = {}, {}
    for preset, r in sal.items():
        q = num(r["measured_mean_mL_per_h"])
        line = GravityLine(dict(p, visc_rel=1.0), seed=0)
        line.prepare(env, 7000.0 * ML, 1.0, prime_with_drug=True, prime_waste=0.0)
        ok = line.set_flow(q * MLH, env, True)
        gaps[preset] = line.reg.gap()
        check[preset] = {"gap_um": gaps[preset] * 1e6, "reachable": bool(ok)}
        qm, qs = mean_flow_for(p, env, gaps[preset], 1.0)
        check[preset]["saline_model_flow_mlh"] = qm

    res_rows, out_rows = [], []
    hits = near = 0
    for r in rows:
        if r["fluid"] == "0.9% NaCl":
            continue
        preset = int(num(r["iifr_preset_mL_per_h"]))
        s = sal[preset]
        visc_ratio = num(r["viscosity_mPa_s_at_20C_shear200_per_s"]) / VISC_SALINE
        qm_fluid, qm_steady = mean_flow_for(p, env, gaps[preset], visc_ratio)
        qm_sal, _ = mean_flow_for(p, env, gaps[preset], 1.0)
        ratio_model = qm_fluid / qm_sal
        qf, qs_ = num(r["measured_mean_mL_per_h"]), num(s["measured_mean_mL_per_h"])
        ratio_meas = qf / qs_
        se = ratio_meas * np.hypot(num(r["measured_sd_mL_per_h"]) / qf, num(s["measured_sd_mL_per_h"]) / qs_) / np.sqrt(5.0)
        dev = ratio_model / ratio_meas - 1.0
        hit, nh = abs(dev) <= 0.05, abs(dev) <= 0.10
        hits += int(hit)
        near += int(nh)
        res_rows.append({"fluid": r["fluid"], "preset_mlh": preset, "viscosity_ratio": visc_ratio, "ratio_measured": ratio_meas,
                         "ratio_measured_se": float(se), "ratio_model": ratio_model, "ratio_one_over_viscosity": 1.0 / visc_ratio,
                         "authors_poiseuille_ratio": (num(r["poiseuille_prediction_from_saline_mL_per_h"]) / qs_
                                                      if r["poiseuille_prediction_from_saline_mL_per_h"] else None),
                         "deviation_model_vs_measured": float(dev), "hit_5pct": bool(hit), "within_10pct": bool(nh),
                         "model_flow_mlh": qm_fluid, "measured_flow_mlh": qf})
        out_rows.append([r["fluid"], preset, f"{visc_ratio:.3f}", f"{ratio_meas:.3f} +- {se:.3f}", f"{ratio_model:.3f}",
                         f"{100 * dev:+.1f}", "hit" if hit else ("near" if nh else "miss")])
    verdict = "agrees" if hits >= 11 else ("partly" if near >= 9 else "fails")
    print_table("Flow ratio Q(fluid) / Q(saline) at the same gap (VALIDATION)",
                ["fluid", "preset", "visc ratio", "measured", "model", "dev %", "5 % / 10 %"], out_rows)
    print(f"\nhits within 5 percent: {hits}/12, within 10 percent: {near}/12 -> {verdict}")

    fig, ax = plt.subplots(1, 2, figsize=(12.5, 5.0))
    cols = {20: "#7a3e9d", 100: C_MODEL, 250: C_ALT}
    xs = np.linspace(0.95, 2.9, 50)
    ax[0].plot(xs, 1 / xs, color=C_GREY, lw=1.0, ls="--", label="1 / viscosity ratio (model law)")
    for pre in (20, 100, 250):
        sel = [r for r in res_rows if r["preset_mlh"] == pre]
        ax[0].errorbar([r["viscosity_ratio"] for r in sel], [r["ratio_measured"] for r in sel], yerr=[r["ratio_measured_se"] for r in sel],
                       fmt="o", color=cols[pre], capsize=3, label=f"measured, preset {pre} mL/h")
        ax[0].plot([r["viscosity_ratio"] for r in sel], [r["ratio_model"] for r in sel], "x", color=cols[pre], ms=9, mew=2)
    ax[0].plot([], [], "kx", ms=9, mew=2, label="line model")
    ax[0].set_xlabel("viscosity relative to 0.9 % NaCl (1.07 mPa s)")
    ax[0].set_ylabel("Q(fluid) / Q(saline), same regulator setting")
    ax[0].set_title("Flow ratio against viscosity ratio")
    ax[0].legend(fontsize=8)
    ax[0].grid(alpha=0.25)
    names = [f"{r['fluid'].split()[0]}\n{r['preset_mlh']}" for r in res_rows]
    ax[1].bar(range(len(res_rows)), [100 * r["deviation_model_vs_measured"] for r in res_rows],
              color=[C_MODEL if r["hit_5pct"] else (C_ALT if r["within_10pct"] else "#b03030") for r in res_rows])
    for y in (5, -5):
        ax[1].axhline(y, color=C_GREY, ls=":", lw=1)
    for y in (10, -10):
        ax[1].axhline(y, color=C_GREY, ls="--", lw=1)
    ax[1].set_xticks(range(len(res_rows)))
    ax[1].set_xticklabels(names, fontsize=7)
    ax[1].set_ylabel("model ratio / measured ratio - 1 (%)")
    ax[1].set_title(f"Deviation per row (blue within 5 %, orange within 10 %, red outside); verdict: {verdict}")
    ax[1].grid(alpha=0.25, axis="y")
    fig.suptitle("Case 5, VALIDATION: Ko 2022, viscous fluids through a dial regulator set for saline", fontsize=11)
    fig.tight_layout()
    save_fig(fig, CASE)
    save_json(CASE, {"case": CASE, "kind": "VALIDATION", "data_file": "research/data/ko_2022_viscosity_iifr/ko2022_table1_viscosity_vs_flow.csv",
                     "viscosity_saline_mPa_s": VISC_SALINE, "head_m": HEAD_M, "setting": check, "rows": res_rows,
                     "hits_5pct": hits, "within_10pct": near, "verdict": verdict,
                     "criterion": "agrees >= 11 of 12 within 5 %, partly >= 9 of 12 within 10 %"})


if __name__ == "__main__":
    main()
