"""Case 6: flush volume of a dye-filled 2 m, 2 mL line (Doesburg 2020), transport only.   VALIDATION.

No model parameter was fitted to this data.

Data: research/data/separator_fluid_2020/table1_flush_volume_part1.csv
  (Doesburg F et al., J Vasc Access 2020, doi 10.1177/1129729820917262, Table 1; 3 repeats per row; full text read by
  stream C1 from PubMed Central). Single 2 m, 2 mL line (6 French, inner diameter not stated) filled with methylene blue
  (MB), flushed by syringe pump at 50, 100 and 200 mL/h; the volume of separator fluid until the outlet MB concentration
  is 2 percent of the initial one, read from a curve fit of 0.67 mL samples. The shared infusion volume (tubing plus
  stopcocks) is 2.52 mL, so the stopcocks hold 0.52 mL. The 2 percent volume is 3.57 to 3.93 mL in all 12 rows and does
  not depend on the rate (NS to NS row: 3.80, 3.93, 3.93 mL).

Model: AnnularTube (inner radius from 2 mL over 2 m: area 1.0e-6 m2, radius 0.564 mm, diameter 1.13 mm; derived, not
stated in the paper) plus a well-mixed volume of 0.52 mL for the stopcocks, both filled with c = 1, flushed with c = 0 at
constant flow. Main variant: the mixed volume sits at the inlet (stopcock at the pump); variant: at the outlet. The
diffusivity of methylene blue in water is NOT sourced; 4e-10 to 7e-10 m2/s is a guess around the value of glucose that
params_base.yaml uses (6.8e-10, Mogi 2007). Two transport modes: laminar (plug = False, parabolic profile with
radial diffusion) and plug (plug = True, every annulus moves with the mean speed). Numerics: n_r = 24 annuli,
n_x = 400 axial cells; convergence is checked with n_x = 200 and 800 and n_r = 12.

Criteria (set before the numbers were looked at), V = model flush volume to 2 percent:
  value: agrees if V is within 10 percent of the NS to NS mean 3.89 mL (3.50 to 4.28 mL) at every rate and diffusivity;
         partly if within 25 percent (2.92 to 4.86 mL); fails otherwise.
  rate independence: agrees if |V(200 mL/h) / V(50 mL/h) - 1| <= 0.05 (data: +0.034 NS to NS, +0.023 mean of the four
         rows); partly <= 0.15; fails otherwise.
  The verdict of a mode is the worse of the two, over all diffusivities.
"""
from __future__ import annotations

import math

import numpy as np
from common import C_ALT, C_DATA, C_GREY, C_MODEL, DATA, ML, num, plt, print_table, read_csv, save_fig, save_json

from infusionsim.transport import AnnularTube, MixedVolume

CASE = "flush_doesburg2020"
V_TUBE, L_TUBE, V_MIX = 2.0e-6, 2.0, 0.52e-6
RATES = (50.0, 100.0, 200.0)
DIFFS = (4e-10, 5.5e-10, 7e-10)
DV = 0.01e-6               # volume step, m3
V_MAX = 12e-6
OBS_REF = 3.89


def flush_curve(q_mlh, d, plug, n_x=400, n_r=24, mixed_at="inlet"):
    area = V_TUBE / L_TUBE
    a = math.sqrt(area / math.pi)
    tube = AnnularTube(a, L_TUBE, d, n_r=n_r, n_x=n_x, c0=1.0)
    tube.plug = plug
    mix = MixedVolume(V_MIX, c0=1.0)
    q = q_mlh * ML / 3600.0
    dt = DV / q
    vs, cs = [0.0], [1.0]
    n = int(round(V_MAX / DV))
    for k in range(n):
        if mixed_at == "inlet":
            m_out = mix.step(DV, 0.0, DV)
            c_in = m_out / DV
            m_t = tube.step(DV, dt, c_in)
            c_out = m_t / DV
        else:
            m_t = tube.step(DV, dt, 0.0)
            mix.m += m_t
            mix.v += DV
            m_out = mix.step(0.0, 0.0, DV)
            c_out = m_out / DV
        vs.append((k + 1) * DV / ML)
        cs.append(c_out)
    return np.array(vs), np.array(cs)


def v_at_level(v, c, level=0.02):
    """First volume at which the outlet concentration has fallen below level (linear interpolation)."""
    i = int(np.argmax(c < level))
    if c[i] >= level:
        return math.nan
    f = (c[i - 1] - level) / (c[i - 1] - c[i])
    return float(v[i - 1] + f * (v[i] - v[i - 1]))


def main():
    rows = read_csv(DATA / "separator_fluid_2020" / "table1_flush_volume_part1.csv")
    obs = {(r["solvent_of_tracer_solution"], r["separator_fluid"], int(num(r["rate_mL_per_h"]))): (num(r["separator_fluid_volume_to_2pct_mL_mean"]), num(r["sd_mL"]))
           for r in rows}
    allv = [v for v, _ in obs.values()]
    nsns = [obs[("NS", "NS", int(r))][0] for r in RATES]

    results = {}
    curves = {}
    for mode, plug in (("laminar", False), ("plug", True)):
        for d in DIFFS:
            for q in RATES:
                v, c = flush_curve(q, d, plug)
                results[(mode, d, q)] = v_at_level(v, c)
                curves[(mode, d, q)] = (v, c)
    # variant and convergence (laminar and plug, middle diffusivity, 100 mL/h)
    extra = {}
    for mode, plug in (("laminar", False), ("plug", True)):
        for label, kw in (("n_x200_n_r24", dict(n_x=200, n_r=24)), ("n_x800_n_r24", dict(n_x=800, n_r=24)),
                          ("n_x400_n_r12", dict(n_x=400, n_r=12)), ("mixed_volume_at_outlet", dict(n_x=400, n_r=24, mixed_at="outlet"))):
            v, c = flush_curve(100.0, 5.5e-10, plug, **kw)
            extra[f"{mode}_{label}"] = v_at_level(v, c)
    analytic_plug = (V_TUBE + V_MIX * math.log(50.0)) / ML

    verdicts = {}
    table = []
    for mode in ("laminar", "plug"):
        worst_val, worst_rate = 0, 0
        for d in DIFFS:
            vals = [results[(mode, d, q)] for q in RATES]
            ratio = vals[2] / vals[0] - 1.0
            dev = max(abs(v / OBS_REF - 1.0) for v in vals)
            lv = 0 if dev <= 0.10 else (1 if dev <= 0.25 else 2)
            lr = 0 if abs(ratio) <= 0.05 else (1 if abs(ratio) <= 0.15 else 2)
            worst_val, worst_rate = max(worst_val, lv), max(worst_rate, lr)
            table.append([mode, f"{d:.1e}", *[f"{v:.2f}" for v in vals], f"{100 * ratio:+.1f}", f"{100 * dev:.1f}",
                          ["agrees", "partly", "fails"][lv], ["agrees", "partly", "fails"][lr]])
        verdicts[mode] = {"value": ["agrees", "partly", "fails"][worst_val], "rate_independence": ["agrees", "partly", "fails"][worst_rate],
                          "overall": ["agrees", "partly", "fails"][max(worst_val, worst_rate)]}
    print_table("Flush volume to 2 percent of the initial concentration (mL); data NS to NS: " + ", ".join(f"{x:.2f}" for x in nsns) +
                f"; all 12 rows {min(allv):.2f} to {max(allv):.2f}",
                ["mode", "D m2/s", "50 mL/h", "100 mL/h", "200 mL/h", "V200/V50 %", "max dev from 3.89 %", "value", "rate"], table)
    print("\nverdicts:", verdicts)
    print(f"analytic plug limit with mixed volume at the inlet: {analytic_plug:.3f} mL")
    print("variants and convergence at 100 mL/h, D = 5.5e-10:", {k: round(v, 3) for k, v in extra.items()})

    # figure
    fig, ax = plt.subplots(1, 2, figsize=(13.0, 5.2))
    cols = {50.0: "#7a3e9d", 100.0: C_MODEL, 200.0: C_ALT}
    for q in RATES:
        for mode, ls in (("laminar", "-"), ("plug", "--")):
            v, c = curves[(mode, 5.5e-10, q)]
            ax[0].semilogy(v, np.maximum(c, 1e-6), color=cols[q], ls=ls, lw=1.6,
                           label=f"{mode}, {q:.0f} mL/h" if True else None)
    for (sol, sep, q), (vv, _sd) in obs.items():
        ax[0].plot(vv, 0.02, "o", color=C_DATA, ms=4, alpha=0.7, label="data: volume at 2 % (12 rows)" if (sol, sep, q) == ("NS", "NS", 50) else None)
    ax[0].axhline(0.02, color=C_GREY, lw=0.8, ls=":")
    ax[0].set_ylim(1e-4, 1.5)
    ax[0].set_xlim(0, 12)
    ax[0].set_xlabel("flushed volume (mL)")
    ax[0].set_ylabel("outlet concentration / initial")
    ax[0].set_title("Model washout curves (D = 5.5e-10 m2/s)")
    ax[0].legend(fontsize=7)
    ax[0].grid(alpha=0.25)
    for (sol, sep), mk in ((("NS", "NS"), "o"), (("NS", "G5"), "s"), (("G5", "NS"), "^"), (("G5", "G5"), "v")):
        ax[1].errorbar(RATES, [obs[(sol, sep, int(q))][0] for q in RATES], yerr=[obs[(sol, sep, int(q))][1] for q in RATES],
                       fmt=mk + "-", color=C_DATA, ms=5, capsize=2, lw=0.8, label=f"data, tracer in {sol}, separator {sep}")
    for mode, col in (("laminar", C_MODEL), ("plug", C_ALT)):
        lo = [min(results[(mode, d, q)] for d in DIFFS) for q in RATES]
        hi = [max(results[(mode, d, q)] for d in DIFFS) for q in RATES]
        ax[1].fill_between(RATES, lo, hi, color=col, alpha=0.25)
        ax[1].plot(RATES, [results[(mode, 5.5e-10, q)] for q in RATES], color=col, lw=2, label=f"{mode} model, D 4e-10 to 7e-10 [{verdicts[mode]['overall']}]")
    ax[1].axhspan(OBS_REF * 0.9, OBS_REF * 1.1, color=C_GREY, alpha=0.12, label="+- 10 % around 3.89 mL (criterion)")
    ax[1].set_xscale("log")
    ax[1].set_xticks(RATES)
    ax[1].set_xticklabels([f"{r:.0f}" for r in RATES])
    ax[1].minorticks_off()
    ax[1].set_xlabel("flush rate (mL/h)")
    ax[1].set_ylabel("flush volume to 2 % (mL)")
    ax[1].set_title("Flush volume to 2 percent against rate")
    ax[1].legend(fontsize=7)
    ax[1].grid(alpha=0.25)
    fig.suptitle("Case 6, VALIDATION: Doesburg 2020 flush volume, transport model (laminar and plug modes)", fontsize=11)
    fig.tight_layout()
    save_fig(fig, CASE)

    save_json(CASE, {"case": CASE, "kind": "VALIDATION", "data_file": "research/data/separator_fluid_2020/table1_flush_volume_part1.csv",
                     "inner_radius_mm": 1e3 * math.sqrt(V_TUBE / L_TUBE / math.pi), "mixed_volume_mL": V_MIX / ML,
                     "model_volumes_mL": {f"{m}_D{d:.1e}_{int(q)}mLh": v for (m, d, q), v in results.items()},
                     "variants_at_100mlh_D5.5e-10": extra, "analytic_plug_mL": analytic_plug,
                     "data_ns_ns_mL": nsns, "data_range_mL": [min(allv), max(allv)], "verdicts": verdicts,
                     "criteria": "value within 10 % (agrees) / 25 % (partly) of 3.89 mL; V200/V50 within 5 % / 15 %"})


if __name__ == "__main__":
    main()
