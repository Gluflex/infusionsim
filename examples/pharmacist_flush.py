"""Worked example for a hospital pharmacist: how much of the dose stays in the set, and what a flush moves.

    python examples/pharmacist_flush.py

One intermittent gravity infusion from the component library: a 100 mL bag (viaflex_100) with the dose mixed in,
run at 200 mL/h through the giving set bd_42000_20gtt and the cannula bd_insyte_22g, once as it is and once with
the extension line pe_line_100cm. For each line the example compares the end of the bag without a flush (the
clamp is closed) with flush bags of several sizes hung on the same set, in both transport modes of the model
(plug and laminar).

It prints the dose delivered at the cannula tip, where the rest of the dose is (Result.balance) and the liquid
left in the set (Result.info["set_liquid_end_mL"]), and writes out/examples/pharmacist_flush.png.

What the numbers are: results of a model whose set volume failed its check against measured sets
(docs/validation.md case 7) and whose laminar transport mode failed against a flush experiment (case 6; the plug
mode agreed). They show how the model behaves. They are no statement about a real set, a real drug or a flush
volume to use.

Research tool. Model results, not measurements. Nothing here is fit for clinical dosing decisions.
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

import infusionsim as isim

NOTICE = "Research tool. Model results, not measurements. Nothing here is fit for clinical dosing decisions."
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out" / "examples"

# reference palette (dataviz skill, light mode): categorical slots 1 and 2, neutral for reference lines
C_PLUG, C_LAMINAR, C_REF = "#257de0", "#f47230", "#8c8c8c"
C_TEXT, C_TEXT2, C_GRID = "#191919", "#666666", "#e7e7e7"

LINE = {"set": "bd_42000_20gtt", "cannula": "bd_insyte_22g", "bag": "viaflex_100", "fluid": "saline_0_9"}
EXTENSION = "pe_line_100cm"
RATE_MLH = 200.0
DOSE_MG = 1000.0            # only the fraction of the dose matters for the results
# Time from the bag running empty to the person acting (closing the clamp, or hanging the flush bag). At
# 200 mL/h the drip chamber of the model runs dry in under 2 min; see the late flush below.
END_DELAY_MIN = 0.5
LATE_DELAY_MIN = 2.0
MODES = ("plug", "laminar")
# places of Result.balance that are parts of the set
IN_SET = ("spike_and_drip_tube", "chamber_pool", "tubing", "extension_elements", "hub_and_cannula")


def one_run(extension: bool, mode: str, flush_mL: float, end_delay_min: float = END_DELAY_MIN, seed: int = 1,
            bag: str = LINE["bag"]) -> dict:
    """One infusion to its end. flush_mL = 0: no flush, the clamp is closed when the bag is empty."""
    line = dict(LINE, bag=bag)
    if extension:
        line["extension"] = [EXTENSION]
    overrides = {"rate_mLh": RATE_MLH, "dose": DOSE_MG, "transport_mode": mode, "end_delay_min": end_delay_min,
                 "check_interval_min": 0,       # nobody resets the clamp during the 30 min
                 "end_action": "flush" if flush_mL > 0 else "clamp"}
    if flush_mL > 0:
        overrides["flush_mL"] = flush_mL
    ps = isim.make_params(line=line, overrides=overrides)
    r = isim.run(ps.nominal(), seed=seed)
    dose = r.info["dose"]
    frac = {k: v / dose for k, v in r.balance.items()}
    liquid = r.info["set_liquid_end_mL"]
    return {"extension": extension, "mode": mode, "flush_mL": flush_mL, "end_delay_min": end_delay_min,
            "delivered": frac["delivered"], "in_set": sum(frac[k] for k in IN_SET), "tubing": frac["tubing"],
            "extension_elements": frac["extension_elements"], "chamber_pool": frac["chamber_pool"],
            "hub_and_cannula": frac["hub_and_cannula"] + frac["spike_and_drip_tube"],
            "priming_waste": frac["priming_waste"],
            "elsewhere": frac["bag"] + frac["left_in_replaced_bag"] + frac["sorbed_to_wall"]
            + frac["infiltrated_into_tissue"],
            "balance_sum": frac["sum"], "set_liquid_mL": liquid["total"], "set_liquid_by_place_mL": dict(liquid),
            "flush_done": bool(r.info["flush_done"]), "flush_too_late": bool(r.info["flush_too_late"]),
            "volume_delivered_mL": float(r.v_del[-1]), "t_end_min": float(r.t[-1] / 60.0),
            "t_first_bag_empty_min": (r.info["t_first_bag_empty_s"] or float("nan")) / 60.0,
            "rate_reachable": bool(r.info["rate_reachable"])}


def line_name(extension: bool) -> str:
    return f"with {EXTENSION}" if extension else "without extension"


def print_table(rows: list[dict]) -> None:
    head = (f"{'Mode':<9}{'End of the bag':<18}{'Delivered':>10}{'Tubing':>8}{'Ext.':>7}{'Chamber':>9}"
            f"{'Hub etc.':>10}{'Priming':>9}{'Other':>7}{'Sum':>7}{'Liquid in set':>15}")
    for extension in sorted({r["extension"] for r in rows}):
        print(f"\nLine {line_name(extension)}. Drug by place in % of the dose; liquid left in the set in mL.")
        print(head)
        for r in rows:
            if r["extension"] != extension:
                continue
            end = f"flush {r['flush_mL']:g} mL" if r["flush_mL"] > 0 else "no flush, clamp"
            print(f"{r['mode']:<9}{end:<18}{100 * r['delivered']:>9.2f}%{100 * r['tubing']:>8.2f}"
                  f"{100 * r['extension_elements']:>7.2f}{100 * r['chamber_pool']:>9.2f}"
                  f"{100 * r['hub_and_cannula']:>10.2f}{100 * r['priming_waste']:>9.2f}{100 * r['elsewhere']:>7.2f}"
                  f"{100 * r['balance_sum']:>7.1f}{r['set_liquid_mL']:>12.1f} mL")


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


def figure(rows: list[dict], bag: str, path: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    lines = sorted({r["extension"] for r in rows})
    fig, axs = plt.subplots(1, len(lines), figsize=(5.2 * len(lines), 4.6), sharey=True, squeeze=False)
    for ax, extension in zip(axs[0], lines):
        for mode, colour, marker in (("plug", C_PLUG, "o"), ("laminar", C_LAMINAR, "s")):
            sel = sorted((r for r in rows if r["extension"] == extension and r["mode"] == mode),
                         key=lambda r: r["flush_mL"])
            ax.plot([r["flush_mL"] for r in sel], [100 * r["delivered"] for r in sel], color=colour, lw=1.8,
                    marker=marker, ms=6, mec="white", mew=1.0, label=f"transport mode: {mode}")
        ceiling = 100 * (1.0 - max(r["priming_waste"] for r in rows if r["extension"] == extension))
        ax.axhline(ceiling, color=C_REF, lw=1.0, ls="--")
        ax.text(ax.get_xlim()[1], ceiling + 0.2, "dose minus the part run out in priming ", fontsize=7.5,
                color=C_TEXT2, ha="right", va="bottom")
        ax.set_ylim(100 * min(r["delivered"] for r in rows) - 1.0, 101.0)
        ax.set_title(f"Line {line_name(extension)}", fontsize=10, loc="left", color=C_TEXT)
        ax.set_xlabel("volume of the flush bag (mL); 0 = no flush, clamp closed")
        style(ax)
    axs[0][0].set_ylabel("dose delivered at the cannula tip (% of the dose)\nthe axis does not start at 0")
    axs[0][0].legend(fontsize=8, frameon=False, labelcolor=C_TEXT, loc="lower right")
    fig.suptitle(f"Model: dose delivered against flush volume. Bag {bag} at {RATE_MLH:g} mL/h, set {LINE['set']}, "
                 f"cannula {LINE['cannula']}.\nSimulation only. Model results, not measurements. "
                 "Not for clinical dosing decisions.", fontsize=9, color=C_TEXT2, x=0.01, y=0.995, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main(quick: bool = False, out_dir: str | Path | None = None) -> dict:
    """Run the comparison, print the tables, write the figure.

    quick=True: one line, one flush volume and the 50 mL bag viaflex_50, so that the run is short."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    out = Path(out_dir) if out_dir is not None else OUT
    flushes = (0.0, 25.0) if quick else (0.0, 5.0, 10.0, 15.0, 25.0, 50.0)
    lines = (False,) if quick else (False, True)
    bag = "viaflex_50" if quick else LINE["bag"]
    t0 = time.perf_counter()
    rows = [one_run(ext, mode, fl, bag=bag) for ext in lines for mode in MODES for fl in flushes]
    late = None if quick else one_run(False, "plug", 25.0, end_delay_min=LATE_DELAY_MIN)
    late_ref = None if quick else one_run(False, "plug", 0.0, end_delay_min=LATE_DELAY_MIN)
    wall = time.perf_counter() - t0

    print(f"Intermittent infusion: bag {bag}, {DOSE_MG:g} mg mixed in, {RATE_MLH:g} mL/h, set {LINE['set']}, "
          f"cannula {LINE['cannula']}.")
    print(f"The person acts {END_DELAY_MIN:g} min after the bag runs empty: closes the clamp, or hangs a flush bag "
          "of plain carrier on the same set.")
    print_table(rows)
    print("\n'Ext.' is the extension line, 'Hub etc.' the hub, the cannula and the spike, 'Priming' the solution")
    print("run out of the end of the line during priming (1 mL here), 'Other' the bag, the tube wall and tissue.")
    print("'Liquid in set' counts liquid, with or without drug: after a flush the set is full of carrier.")
    for extension in lines:
        base = next(r for r in rows if r["extension"] == extension and r["flush_mL"] == 0 and r["mode"] == "plug")
        by_place = ", ".join(f"{k.replace('_', ' ')} {v:.2f}" for k, v in base["set_liquid_by_place_mL"].items()
                             if k != "total" and v > 0.005)
        print(f"Line {line_name(extension)}, no flush: {100 * base['in_set']:.1f} % of the dose is in the set, in "
              f"{base['set_liquid_mL']:.1f} mL of liquid ({by_place}).")
    print("\nTransport modes. Without a flush both modes give the same numbers, because the whole line holds the")
    print("bag concentration. They differ once carrier follows the drug: plug moves the drug out as a block,")
    print("laminar leaves a tail near the tube wall. In the flush experiment of docs/validation.md case 6")
    print("(Doesburg 2020 Table 1, full text: a 2 m, 2 mL line on a syringe pump) the plug mode agreed and the")
    print("laminar mode failed. That line is much narrower than a giving set and has no drip chamber. No data")
    print("were found for the drug time course at the end of a gravity line, so neither mode is checked for")
    print("this case.")
    if late is not None:
        print(f"\nA flush that comes late. With {LATE_DELAY_MIN:g} min between the empty bag and the person, the "
              "drip chamber of the model has run dry")
        print(f"and air is in the tube. The model then counts the flush as too late (flush_too_late = "
              f"{late['flush_too_late']}) and closes the clamp:")
        print(f"delivered {100 * late['delivered']:.2f} % with the 25 mL flush bag against "
              f"{100 * late_ref['delivered']:.2f} % without one. Priming the set again is not modelled.")
    bore = isim.make_params(line=LINE)["tube_id_mm"]
    length_cm = 100.0 * isim.make_params(line=LINE)["tube_len_m"].value
    tube_mL = [3.14159 / 4.0 * (d / 10.0) ** 2 * length_cm for d in (bore.dist["low"], bore.value, bore.dist["high"])]
    print("\nLimits. The set volume of the model failed its check against measured and stated set volumes")
    print("(docs/validation.md case 7). The bore of this set is not stated by its maker; the library value of")
    print(f"{bore.value:g} mm is an {bore.label} with a range of {bore.dist['low']:g} to {bore.dist['high']:g} mm, "
          f"which puts the tube alone at {tube_mL[0]:.1f} to {tube_mL[2]:.1f} mL")
    print(f"({tube_mL[1]:.1f} mL in these runs). So the liquid and the dose left in the set are uncertain by several")
    print("mL. The cannula data come from a search snippet (docs/components.md). The drug does not sorb to the")
    print("tube in these runs, and drug stability is not part of the model.")
    path = out / "pharmacist_flush.png"
    figure(rows, bag, path)
    print(f"\nFigure: {path.relative_to(ROOT).as_posix() if path.is_relative_to(ROOT) else path}")
    print(f"Run time: {wall:.1f} s for {len(rows) + (2 if late else 0)} runs.")
    print(NOTICE)
    return {"rows": rows, "late_flush": late, "late_no_flush": late_ref, "figure": path}


if __name__ == "__main__":
    main()
