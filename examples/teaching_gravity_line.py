"""Worked example for teaching: three things a gravity infusion line does, shown with the model.

    python examples/teaching_gravity_line.py

The reference line of the package (100 mL bag, 20 drops/mL set with a roller clamp, 24G cannula, 25 mL/h):

  A  Height of the bag. The clamp is set once, then the bag is hung higher or lower. Flow against height.
  B  Fluid. The clamp opening is the same for water, 0.9 % saline and 10 % dextrose. Flow against fluid.
  C  Time. The clamp is set once and left alone. The tube under the roller creeps and the flow falls.

For A and B the creep of the tube is switched off (creep_scale = 0), so that the flow is steady and only the
varied quantity acts. C has it switched on. The figure out/examples/teaching_gravity_line.png has one panel per
demonstration, and a short explanation of each is printed.

These are results of a model. Its viscosity scaling failed a check against measured viscous fluids
(docs/validation.md case 5), and its creep law comes from one set type in one laboratory (docs/limitations.md).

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

# reference palette (dataviz skill, light mode): one hue for the model line, neutral for reference lines
C_MODEL, C_REF = "#257de0", "#8c8c8c"
C_TEXT, C_TEXT2, C_GRID = "#191919", "#666666", "#e7e7e7"

STEADY = {"check_interval_min": 0, "creep_scale": 0.0}      # nobody resets the clamp; no creep of the tube
FLUIDS = (("water", "water"), ("saline_0_9", "0.9 % saline"), ("dextrose_10", "10 % dextrose"))


def mean_flow(r: isim.Result, t_a: float, t_b: float) -> float:
    """Mean flow at the cannula between two times, mL/h, from the delivered volume."""
    return (r.at(t_b, "v_del") - r.at(t_a, "v_del")) / (t_b - t_a) * 3600.0


# ----------------------------------------------------------------------------------------------- A: height
def flow_against_height(shifts_m, t_run_s: float = 600.0, seed: int = 1) -> dict:
    """The clamp is set at the reference height. Two minutes later the bag is moved by shift_m and stays there."""
    ps = isim.make_params(overrides=STEADY)
    p = ps.nominal()
    height0 = p["z_bag_m"] - p["z_site_m"]          # bag outlet above the cannula, m
    heights, flows = [], []
    for shift in shifts_m:
        # the library disturbance bag_lowered moves the bag; here with a height of our own and a long hold
        events = [isim.make_event("bag_lowered", 120.0, magnitude=shift, hold=3600.0)] if shift else []
        r = isim.run(p, events=events, seed=seed, t_max_s=t_run_s, dt_out=2.0)
        heights.append(height0 + shift)
        flows.append(mean_flow(r, 240.0, t_run_s))
    slope, offset = np.polyfit(heights, flows, 1)
    return {"height_m": heights, "flow_mLh": flows, "height_set_m": height0, "rate_mLh": p["rate_mLh"],
            "height_zero_flow_m": float(-offset / slope), "slope_mLh_per_m": float(slope)}


# ------------------------------------------------------------------------------------------------ B: fluid
def _short_run(fluid: str, start_error: float, t_end_s: float, seed: int) -> isim.Result:
    ps = isim.make_params(line={"fluid": fluid}, overrides=dict(STEADY, set_error=start_error))
    return isim.run(ps.nominal(), seed=seed, t_max_s=t_end_s, dt_out=2.0)


def flow_against_fluid(t_run_s: float = 480.0, seed: int = 1) -> dict:
    """The same clamp opening for each fluid.

    The simulator sets the clamp by a drop rate, for whatever fluid is in the line. To keep the opening the same,
    the example first reads the opening that gives the set rate with saline (Result.gap_um), and then searches
    for each fluid the start rate (parameter set_error) at which the model reports that same opening.
    """
    gap_ref = float(_short_run("saline_0_9", 0.0, 1.0, seed).gap_um[0])
    names, flows, gaps = [], [], []
    for fluid, label in FLUIDS:
        e0, e1 = 0.0, 0.1
        f0 = float(_short_run(fluid, e0, 1.0, seed).gap_um[0]) - gap_ref
        for _ in range(12):                              # secant search on the start rate
            if abs(f0) < 1e-4:
                e1 = e0
                break
            f1 = float(_short_run(fluid, e1, 1.0, seed).gap_um[0]) - gap_ref
            if abs(f1) < 1e-4 or f1 == f0:
                break
            e0, e1, f0 = e1, e1 - f1 * (e1 - e0) / (f1 - f0), f1
        r = _short_run(fluid, e1, t_run_s, seed)
        names.append(label)
        flows.append(mean_flow(r, 120.0, t_run_s))
        gaps.append(float(r.gap_um[0]))
    return {"fluid": names, "flow_mLh": flows, "gap_um": gaps, "gap_ref_um": gap_ref}


# ------------------------------------------------------------------------------------------------- C: time
def flow_against_time(t_end_s: float, seed: int = 1) -> dict:
    """The clamp is set once to the set rate and left alone; the creep of the tube is on."""
    ps = isim.make_params(overrides={"check_interval_min": 0})
    p = ps.nominal()
    r = isim.run(p, seed=seed, t_max_s=t_end_s, dt_out=5.0)
    t = np.arange(60.0, t_end_s + 1e-6, 30.0)
    q = (np.interp(t, r.t, r.v_del) - np.interp(t - 60.0, r.t, r.v_del)) * 60.0
    return {"t_min": (t / 60.0).tolist(), "flow_mLh": q.tolist(), "rate_mLh": p["rate_mLh"],
            "flow_first_minute_mLh": float(q[0]), "flow_last_minute_mLh": float(q[-1])}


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


def figure(a: dict, b: dict, c: dict, path: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, (ax, bx, cx) = plt.subplots(1, 3, figsize=(14.5, 4.7))
    top = 1.12 * max(max(a["flow_mLh"]), max(b["flow_mLh"]), max(c["flow_mLh"]), a["rate_mLh"])

    ax.plot(a["height_m"], a["flow_mLh"], color=C_MODEL, lw=1.8, marker="o", ms=6, mec="white", mew=1.0)
    ax.axvline(a["height_set_m"], color=C_REF, lw=1.0, ls="--")
    ax.text(a["height_set_m"] + 0.015, 0.04 * top, "clamp set\nat this\nheight", fontsize=8, color=C_TEXT2,
            ha="left", va="bottom")
    ax.set_xlim(0.0, max(a["height_m"]) + 0.12)
    ax.set_xlabel("height of the bag outlet above the cannula (m)")
    ax.set_title("A  Varied: height of the bag (clamp untouched)", fontsize=10, loc="left", color=C_TEXT)

    bars = bx.bar(b["fluid"], b["flow_mLh"], color=C_MODEL, width=0.55)
    for rect, q in zip(bars, b["flow_mLh"]):
        bx.text(rect.get_x() + rect.get_width() / 2, q + 0.012 * top, f"{q:.1f}", fontsize=9, color=C_TEXT,
                ha="center", va="bottom")
    bx.set_xlabel("fluid in the bag and the line")
    bx.set_title("B  Varied: fluid (same clamp opening)", fontsize=10, loc="left", color=C_TEXT)

    cx.plot(c["t_min"], c["flow_mLh"], color=C_MODEL, lw=1.8)
    cx.axhline(c["rate_mLh"], color=C_REF, lw=1.0, ls="--")
    cx.text(c["t_min"][-1], c["rate_mLh"] + 0.012 * top, f"set rate {c['rate_mLh']:g} mL/h", fontsize=8,
            color=C_TEXT2, ha="right", va="bottom")
    cx.set_xlabel("time since the clamp was set (min)")
    cx.set_title("C  Varied: time (clamp set once, tube creeps)", fontsize=10, loc="left", color=C_TEXT)

    for k, axis in enumerate((ax, bx, cx)):
        axis.set_ylim(0, top)
        axis.set_ylabel("flow at the cannula (mL/h)" if k != 2 else "flow at the cannula, 60 s mean (mL/h)")
        style(axis)
    bx.grid(False, axis="x")
    fig.suptitle("Model of a gravity infusion line: 100 mL bag, 20 drops/mL set with roller clamp, 24G cannula. "
                 "Simulation only. Model results, not measurements. Not for clinical dosing decisions.",
                 fontsize=9, color=C_TEXT2, x=0.01, y=0.995, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.98))
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main(quick: bool = False, out_dir: str | Path | None = None) -> dict:
    """Run the three demonstrations, print the explanations, write the figure.

    quick=True: three heights, shorter averaging windows and 10 min of creep in place of 2 h."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    out = Path(out_dir) if out_dir is not None else OUT
    t0 = time.perf_counter()
    if quick:
        a = flow_against_height((-0.4, 0.0, 0.3), t_run_s=360.0)
        b = flow_against_fluid(t_run_s=240.0)
        c = flow_against_time(10 * 60.0)
    else:
        a = flow_against_height((-0.7, -0.6, -0.5, -0.4, -0.3, -0.2, -0.1, 0.0, 0.1, 0.2, 0.3))
        b = flow_against_fluid()
        c = flow_against_time(120 * 60.0)
    wall = time.perf_counter() - t0

    print("A  Height of the bag, clamp untouched")
    print("   height of the bag outlet above the cannula (m): " + "  ".join(f"{h:5.2f}" for h in a["height_m"]))
    print("   flow at the cannula (mL/h):                     " + "  ".join(f"{q:5.1f}" for q in a["flow_mLh"]))
    print(f"   The clamp was set at {a['height_set_m']:.2f} m by the drop rate that stands for {a['rate_mLh']:g} "
          "mL/h on a 20 drops/mL set.")
    print("   The drops of the model are a little larger than 1/20 mL, so the flow there is slightly above that.")
    print("   The flow follows the pressure that drives it. That pressure is the weight of the liquid column")
    print("   between the bag and the cannula minus the pressure in the vein. Each 10 cm of height changes the")
    print(f"   flow by the same amount ({a['slope_mLh_per_m'] / 10:.1f} mL/h here), so the points lie on a straight "
          "line. The line does not")
    print(f"   start at zero height: it reaches zero flow near {a['height_zero_flow_m']:.2f} m, where the column "
          "only balances the vein.")
    print("   Halving the height therefore more than halves the flow.")
    print()
    print("B  Fluid, same clamp opening")
    print("   " + "   ".join(f"{n}: {q:.1f} mL/h" for n, q in zip(b["fluid"], b["flow_mLh"])))
    print("   A thicker (more viscous) fluid passes the same narrow opening more slowly. In the model the flow")
    print("   through the clamp goes with 1 / viscosity; the higher density of the sugar solution adds a little")
    print("   driving pressure and gives a small part back. A clamp set with saline runs slower with dextrose.")
    print("   This part of the model failed its check for more viscous fluids (docs/validation.md case 5: for")
    print("   5 % albumin the measured flow is 31 % higher than the model gives). Read the bars as the direction")
    print("   of the effect.")
    print()
    print("C  Time, clamp set once")
    print(f"   first minute: {c['flow_first_minute_mLh']:.1f} mL/h   after {c['t_min'][-1]:.0f} min: "
          f"{c['flow_last_minute_mLh']:.1f} mL/h   set rate: {c['rate_mLh']:g} mL/h")
    print("   The roller squeezes a soft plastic tube. The squeezed wall keeps giving way for hours, the opening")
    print("   gets narrower and the flow falls: fast in the first minutes, then more and more slowly. Nothing")
    print("   was touched. This is why a drop rate that was counted right at the start is too low later.")
    print("   The creep law of the model was fitted to four runs of one set type in one laboratory at 100 mL/h")
    print("   (Donders 2021) and checked on one run near this rate (docs/validation.md cases 1 and 2).")
    print()
    print("In A and B the creep is switched off (creep_scale = 0) so that only one thing changes. A real line")
    print("does all three at once.")
    path = out / "teaching_gravity_line.png"
    figure(a, b, c, path)
    print(f"\nFigure: {path.relative_to(ROOT).as_posix() if path.is_relative_to(ROOT) else path}")
    print(f"Run time: {wall:.1f} s.")
    print(NOTICE)
    return {"height": a, "fluid": b, "time": c, "figure": path}


if __name__ == "__main__":
    main()
