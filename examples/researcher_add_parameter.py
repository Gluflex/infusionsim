"""Worked example for a researcher who has measured one input of the model.

    python examples/researcher_add_parameter.py

The case: a 100 mL bag run at 200 mL/h through the giving set bd_42000_20gtt, clamp closed at the end, no flush.
The maker of that set does not state the bore of the tube, so the component library carries it as an estimate
with a wide range (tube_id_mm, 2.4 to 2.9 mm). The example plays through what you do when you have measured it:

  1. write the value with its label, its source and its range into a small overlay file
     (out/examples/researcher_overlay.yaml),
  2. lay the overlay over the parameter set and read the parameter table: label, source and the file it is from,
  3. run a small Monte Carlo with the estimate and with the measured value and compare the spread of the dose
     left in the tubing, and the ranking of the inputs.

THE "MEASURED" VALUE IN THIS EXAMPLE IS INVENTED. Nobody measured that tube. It stands in for your own number.

A ranking from 48 runs over more than 40 sampled inputs is noisy; the example shows that by repeating the first
set with another seed. The published tables in docs/results/ use 1000 runs (docs/review_findings.md, R, m7).

Research tool. Model results, not measurements. Nothing here is fit for clinical dosing decisions.
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

import numpy as np

import infusionsim as isim

NOTICE = "Research tool. Model results, not measurements. Nothing here is fit for clinical dosing decisions."
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out" / "examples"

# reference palette (dataviz skill, light mode): categorical slots 1 and 2
C_EST, C_MEAS = "#257de0", "#f47230"
C_TEXT, C_TEXT2, C_GRID = "#191919", "#666666", "#e7e7e7"

LINE = {"set": "bd_42000_20gtt", "cannula": "bd_insyte_22g", "bag": "viaflex_100", "fluid": "saline_0_9"}
SCENARIO = {"rate_mLh": 200, "end_action": "clamp"}        # choices of the scenario, held fixed
QUICK_SCENARIO = dict(SCENARIO, bag_nominal_mL=25.0)       # a smaller bag for the short test run
PARAM = "tube_id_mm"
OUTPUT = "frac_tubing"                                     # drug left in the tubing at the end / dose
N_FULL, N_QUICK = 48, 4

OVERLAY = """\
# Overlay written by examples/researcher_add_parameter.py to show the format of a parameter entry.
# THE VALUE IS INVENTED FOR THE DEMONSTRATION. NO MEASUREMENT WAS MADE. Do not copy this entry into
# src/infusionsim/data/. Replace value, source and range by your own measurement and its record.
tube_id_mm:
  value: 2.70
  unit: mm
  label: measured
  source: >-
    EXAMPLE, NOT A MEASUREMENT. A real entry says what was measured, how, on how many pieces, when and
    where the record is, for example: inner diameter of 10 tube pieces of one lot, pin gauges in 0.01 mm
    steps, lab book page and date.
  note: "Range: mean and standard deviation of the pieces, cut at three standard deviations."
  dist: {type: normal, mean: 2.70, sd: 0.02, low: 2.64, high: 2.76}
"""


def base_params(quick: bool = False) -> isim.ParamSet:
    return isim.make_params(line=LINE, overrides=QUICK_SCENARIO if quick else SCENARIO)


def with_overlay(ps: isim.ParamSet, overlay_path: Path) -> isim.ParamSet:
    """A copy of ps with every entry of the overlay file laid over it.

    The overlay is laid on last, on purpose. make_params(files=("params_base", overlay_path), line=...) would
    put the file under the components of `line`, and the named set would replace the measured bore again.
    """
    out = ps.copy()
    for entry in isim.ParamSet.from_yaml(overlay_path):
        out.add(entry, replace=True)
    return out


def table_row(ps: isim.ParamSet, name: str) -> str:
    """Header and the one row of ParamSet.table() that belongs to a parameter."""
    lines = ps.table().splitlines()
    return "\n".join(lines[:2] + [row for row in lines[2:] if row.startswith(f"| `{name}` |")])


def spread(mc: isim.MCResult, output: str) -> dict:
    y = np.asarray(mc.out[output], dtype=float)
    q05, q50, q95 = mc.quantiles(output, (5, 50, 95))
    return {"n": mc.n_valid(output), "median": float(q50), "q05": float(q05), "q95": float(q95),
            "sd": float(np.nanstd(y)), "values": y}


def place(rows: list[dict], name: str) -> int:
    return next(i for i, r in enumerate(rows, 1) if r["input"] == name)


def style(ax):
    ax.grid(True, color=C_GRID, lw=0.6)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(C_TEXT2)
    ax.tick_params(colors=C_TEXT2, labelsize=8)
    ax.xaxis.label.set_color(C_TEXT)
    ax.yaxis.label.set_color(C_TEXT)


def figure(sets: list[dict], n: int, path: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(9.5, 1.5 + 0.75 * len(sets)))
    rng = np.random.default_rng(0)
    labels = []
    for k, s in enumerate(sets):
        y = 100.0 * s["spread"]["values"]
        ax.scatter(y, k + rng.uniform(-0.16, 0.16, len(y)), s=22, color=s["colour"], edgecolors="white",
                   linewidths=0.6, alpha=0.9, zorder=3)
        ax.plot([100 * s["spread"]["median"]] * 2, [k - 0.3, k + 0.3], color=C_TEXT, lw=1.6, zorder=4)
        labels.append(s["label"])
    ax.set_yticks(range(len(sets)), labels)
    ax.tick_params(axis="y", labelsize=9, colors=C_TEXT)
    ax.set_ylim(len(sets) - 0.5, -0.5)
    ax.set_xlabel("drug left in the tubing at the end (% of the dose); one dot per run, bar = median")
    ax.set_title(f"Model: drug left in the tubing, {n} Monte Carlo runs per set", fontsize=10, loc="left",
                 color=C_TEXT)
    style(ax)
    ax.grid(False, axis="y")
    fig.suptitle("The measured value is invented for the example. Simulation only. Model results, not "
                 "measurements. Not for clinical dosing decisions.", fontsize=9, color=C_TEXT2, x=0.01, y=0.995,
                 ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main(quick: bool = False, out_dir: str | Path | None = None) -> dict:
    """Write the overlay, print the parameter table rows, run the Monte Carlo sets, write the figure.

    quick=True: 4 runs per set in this process, a 25 mL bag and no second seed. Otherwise 48 runs per set in
    parallel processes (on Windows the calling script then needs the `if __name__ == "__main__":` guard).
    """
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    out = Path(out_dir) if out_dir is not None else OUT
    out.mkdir(parents=True, exist_ok=True)
    n = N_QUICK if quick else N_FULL
    workers = 1 if quick else None

    # ---- 1. the overlay file
    overlay_path = out / "researcher_overlay.yaml"
    with open(overlay_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(OVERLAY)
    shown = overlay_path.relative_to(ROOT).as_posix() if overlay_path.is_relative_to(ROOT) else str(overlay_path)
    print(f"1. Overlay file written: {shown}")
    print("   Its one entry carries value, unit, label, source, note and dist, like every entry of")
    print("   src/infusionsim/data/params_base.yaml. THE VALUE IN IT IS INVENTED FOR THIS EXAMPLE.")

    # ---- 2. the parameter table before and after
    before = base_params(quick)
    after = with_overlay(before, overlay_path)
    print(f"\n2. The entry {PARAM} in ParamSet.table(), before:")
    print(table_row(before, PARAM))
    print("   and with the overlay:")
    print(table_row(after, PARAM))
    counts_before, counts_after = before.label_counts(), after.label_counts()
    print(f"   ParamSet.label_counts() before: {counts_before}")
    print(f"   ParamSet.label_counts() after:  {counts_after}")
    print("   The last column of the table ('From') names the component or the file an entry comes from.")
    print("   A plain override (set: {tube_id_mm: 2.70} in a scenario) would fix the value but keep the label")
    print("   'estimate' and the old note; a new label and source need an entry of their own, as here.")

    # ---- 3. Monte Carlo with the estimate and with the measured value
    t0 = time.perf_counter()
    mc_before = isim.monte_carlo(before, n=n, seed=0, workers=workers)
    mc_after = isim.monte_carlo(after, n=n, seed=0, workers=workers)
    mc_again = None if quick else isim.monte_carlo(before, n=n, seed=1, workers=workers)
    wall = time.perf_counter() - t0
    sets = [{"label": "bore as an estimate\n(2.4 to 2.9 mm), seed 0", "mc": mc_before, "colour": C_EST},
            {"label": "bore as the example measured\nvalue (2.70 mm), seed 0", "mc": mc_after, "colour": C_MEAS}]
    if mc_again is not None:
        sets.insert(1, {"label": "bore as an estimate\n(2.4 to 2.9 mm), seed 1", "mc": mc_again, "colour": C_EST})
    for s in sets:
        s["spread"] = spread(s["mc"], OUTPUT)
        s["ranking"] = isim.rank_inputs(s["mc"], OUTPUT)
        s["place"] = place(s["ranking"], PARAM)
        bore = [run_inputs[PARAM] for run_inputs in s["mc"].inputs]
        s["input_range"] = (float(min(bore)), float(max(bore)))
    n_inputs = len(mc_before.names)
    print(f"\n3. Monte Carlo, {n} runs per set, {n_inputs} sampled inputs. Output: drug left in the tubing at the "
          "end, % of the dose.")
    print(f"   {'Set':<52}{'Bore sampled (mm)':>19}{'Median':>9}{'5 % to 95 %':>16}{'SD':>7}{'Rank of bore':>14}")
    for s in sets:
        sp = s["spread"]
        print(f"   {s['label'].replace(chr(10), ' '):<52}{s['input_range'][0]:>11.2f} to {s['input_range'][1]:.2f}"
              f"{100 * sp['median']:>9.1f}{100 * sp['q05']:>9.1f} to {100 * sp['q95']:.1f}{100 * sp['sd']:>7.2f}"
              f"{s['place']:>9} of {n_inputs}")
    for s in sets:
        print(f"\n   Ranking of the inputs, {s['label'].replace(chr(10), ' ')} (format_ranking, first 6 rows):")
        print("   " + isim.format_ranking(s["ranking"], top=6).replace("\n", "\n   "))
    est, meas = sets[0], sets[-1]
    print("\nHow to read it. Sets with the same seed use the same sampled values for every other input, so the two")
    print("seed 0 sets differ only in the bore. In this run the standard deviation of the output went from "
          f"{100 * est['spread']['sd']:.2f} to {100 * meas['spread']['sd']:.2f}")
    print(f"percent of the dose and the bore moved from rank {est['place']} to rank {meas['place']}. The median "
          "moved as well, because the example")
    print("value is not the middle of the old range.")
    if mc_again is not None:
        print(f"The same estimate set with seed 1 has a standard deviation of {100 * sets[1]['spread']['sd']:.2f}: "
              "the two seeds differ by an amount")
        print("of the same order as the effect of the measured value. Only the comparison at equal seed isolates it.")
    print(f"What not to read from it. {n} runs over {n_inputs} sampled inputs do not give a ranking. The rank")
    print("regression has almost as many inputs as runs and fits the noise: it 'explains' nearly all of the")
    print("variance and can print shares above 100 %. The binned share of an input without any effect is near")
    print("the noise floor printed under each table, and so are most rows. The order of the rows changes with")
    print("the seed. A ranking from so few runs is noisy. The published tables in docs/results/ use 1000 runs")
    print("(docs/review_findings.md, R, m7). For a result of your own, raise n until the rows you care about")
    print("stop moving between seeds.")
    path = out / "researcher_add_parameter.png"
    figure(sets, n, path)
    print(f"\nFigure: {path.relative_to(ROOT).as_posix() if path.is_relative_to(ROOT) else path}")
    print(f"Run time of the Monte Carlo sets: {wall:.1f} s for {len(sets)} x {n} runs.")
    print(NOTICE)
    return {"overlay": overlay_path, "figure": path, "label_counts_before": counts_before,
            "label_counts_after": counts_after, "table_row_before": table_row(before, PARAM),
            "table_row_after": table_row(after, PARAM), "n": n, "n_inputs": n_inputs,
            "sets": [{k: v for k, v in s.items() if k != "mc"} for s in sets]}


if __name__ == "__main__":
    main()
