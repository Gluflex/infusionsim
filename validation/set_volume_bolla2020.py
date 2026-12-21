"""Case 7: line volume held by the model against measured and stated set volumes (arithmetic).   VALIDATION.

No parameter was fitted to these volumes, but tube_len_m and tube_id_mm in params_base.yaml were chosen with them in
view (the YAML sources name the Volumed set, Bolla 2020 and BD 42000), so the check is weak against that choice.

Data (stated volumes, read levels in the sources):
  Bolla 2020 (JAC Antimicrob Resist, PMC8210093), residual volume measured in-house, full text read by stream B,
      quoted in research/notes/B_problem_size.md:
      B. Braun Intrafix Safeset, 180 cm: 11.33 mL (range 10.82 to 12.11); Volumat VL ST 02, 235 cm: 15.83 mL (15.06 to 16.47)
  Volumed set (Donders 2021 Appendix B): tubing 2200 mm of 3 x 4.1 mm, "Priming Volume 16 ml"
      (research/data/dropadjust_thesis/README.md)
  BD 42000 (264 cm, priming volume 17 mL, drop factor 20) and BD 42434E (264 cm, 23 mL, drop factor 60, three Y-sites):
      manufacturer product pages, read through a fetch summary, not checked on raw text
      (research/notes/E2_hardware_parameters.md)

What the model holds (the volume that prepare() draws from the bag to prime the line): spike and drip tube, chamber pool,
tube (3.0 mm bore, the full set length), hub, cannula, and the wall store of segment 2. The base values are used for
spike (0.4 mL), pool (4.0 mL), hub (0.15 mL), 24G cannula (19 mm, 0.521 mm). The stated volumes are priming or residual
volumes of sets without a cannula; whether they include the liquid left in the drip chamber is not stated in any source.
The model is therefore compared in two ways: total (as prepare() uses it) and tube only (3.0 mm bore times length).

Criterion (set before the numbers were looked at): the model total is within 10 percent of the stated volume (agrees),
within 25 percent (partly), beyond that fails. Case verdict: the worst of the Bolla sets, which are the measured ones.
The bore that would match is reported for both readings (for the total reading: spike, pool, hub and cannula kept).

Addendum of 21.12.2026 (no new verdict). Bolla 2020 measured a residual volume: liquid left in the set after an
infusion. The comparison above uses the volume needed to prime the set, which is a different quantity. The model now
reports the liquid left in the set at the end of a run (Result.info["set_liquid_end_mL"]). It is listed here for the
two Bolla sets at the base bore of 2.85 mm and at the stated 3.0 mm, for two end states that the source does not tell
apart ("Residual volumes were obtained in-house from an average of three measurements in clinical practice"):
  run dry: the bag has air in it, nobody clamps, the air front runs down the tube until the flow stops;
  stopped full: the bag has collapsed and is empty, chamber and tube are still full.
A set clamped by a nurse somewhere in between lies between the two. This table was added after case 7 had failed and
after a first look at these numbers, so it is a description and not a validation; the verdict of case 7 stays.
"""
from __future__ import annotations

import math

import numpy as np
from common import C_ALT, C_DATA, C_GREY, C_MODEL, ML, plt, print_table, save_fig, save_json

from infusionsim.line import Env, GravityLine
from infusionsim.scenario import make_params
from infusionsim.sim import run

CASE = "set_volume_bolla2020"
SETS = [
    ("Bolla: Intrafix Safeset 180 cm", 1.80, 11.33, (10.82, 12.11), "measured, Bolla 2020"),
    ("Bolla: Volumat VL ST 02 235 cm", 2.35, 15.83, (15.06, 16.47), "measured, Bolla 2020"),
    ("Volumed 2200 mm tubing", 2.20, 16.0, None, "stated priming volume, Donders 2021 App. B"),
    ("BD 42000, 264 cm, 20 gtt", 2.64, 17.0, None, "manufacturer page (fetch summary)"),
    ("BD 42434E, 264 cm, 60 gtt, 3 Y-sites", 2.64, 23.0, None, "manufacturer page (fetch summary)"),
]


def model_volume(length_m):
    p = make_params().nominal()
    p["tube_len_m"] = length_m
    p["tube_id_mm"] = 3.0
    env = Env()
    line = GravityLine(p)
    line.prepare(env, 100e-6, 1.0)
    parts = {"spike_and_drip_tube": line.v_spike / ML, "chamber_pool": line.pool.v / ML,
             "tube": (line.tube1.volume + line.tube2.volume) / ML, "hub": line.hub.v / ML, "cannula": line.v_can / ML,
             "wall_store": line.store2.v / ML}
    return parts, p


def residual_by_end_state():
    """Liquid left in the set at the end of a simulated infusion (mL), for the two sets measured by Bolla 2020."""
    out, rows = [], []
    for name, length, measured, files in (("Bolla: Intrafix Safeset 180 cm (gravity)", 1.80, 11.33, ("params_base",)),
                                          ("Bolla: Volumat VL ST 02 235 cm (pump)", 2.35, 15.83,
                                           ("params_base", "overlay_pump"))):
        for bore in (2.85, 3.0):
            for state, air in (("run dry", 1), ("stopped full", 0)):
                over = {"tube_len_m": length, "tube_id_mm": bore, "end_action": "leave", "bag_has_air": air,
                        "rate_mLh": 100.0, "set_error": 0.0, "check_interval_min": 60.0}
                r = run(make_params(files, overrides=over).nominal(), seed=0)
                left = r.info["set_liquid_end_mL"]
                dev = left["total"] / measured - 1.0
                out.append({"set": name, "bore_mm": bore, "end_state": state, "measured_mL": measured,
                            "model_left_mL": left, "deviation": dev, "mode_end": r.info["mode_end"]})
                rows.append([name, bore, state, measured, left["total"], f"{100 * dev:+.0f}", left["chamber"], left["tube"]])
    print_table("Addendum: liquid left in the set at the end of a run (mL), 100 mL/h, by end state",
                ["set", "bore mm", "end state", "measured", "model", "dev %", "chamber", "tube"], rows)
    return out


def main():
    rows, out = [], []
    for name, length, v_stated, rng, src in SETS:
        parts, p = model_volume(length)
        total = sum(parts.values())
        tube_only = parts["tube"]
        fixed = total - parts["tube"]
        # bore that matches: total reading keeps spike, pool, hub, cannula, wall store; tube-only reading matches the tube
        d_total = 2e3 * math.sqrt(max(v_stated - fixed, 0.0) * ML / (math.pi * length))
        d_tube = 2e3 * math.sqrt(v_stated * ML / (math.pi * length))
        dev_total = total / v_stated - 1.0
        dev_tube = tube_only / v_stated - 1.0
        verdict = "agrees" if abs(dev_total) <= 0.10 else ("partly" if abs(dev_total) <= 0.25 else "fails")
        out.append({"set": name, "length_m": length, "stated_mL": v_stated, "range_mL": rng, "source": src, "model_parts_mL": parts,
                    "model_total_mL": total, "model_tube_only_mL": tube_only, "deviation_total": dev_total, "deviation_tube_only": dev_tube,
                    "bore_total_reading_mm": d_total, "bore_tube_only_reading_mm": d_tube, "verdict_total_reading": verdict})
        rows.append([name, v_stated, total, f"{100 * dev_total:+.0f}", tube_only, f"{100 * dev_tube:+.0f}", f"{d_total:.2f}", f"{d_tube:.2f}", verdict])
    print_table("Line volume (mL): stated against the model (3.0 mm bore)",
                ["set", "stated", "model total", "dev %", "model tube", "dev %", "bore total mm", "bore tube mm", "verdict (total)"], rows)
    bolla = [o for o in out if o["set"].startswith("Bolla")]
    order = {"agrees": 0, "partly": 1, "fails": 2}
    case_verdict = max((o["verdict_total_reading"] for o in bolla), key=lambda v: order[v])
    print(f"\ncase verdict (worst Bolla set, total reading): {case_verdict}")
    print("model parts at 180 cm (mL):", {k: round(v, 3) for k, v in out[0]["model_parts_mL"].items()})

    fig, ax = plt.subplots(1, 2, figsize=(12.5, 5.2))
    x = np.arange(len(out))
    ax[0].bar(x - 0.27, [o["stated_mL"] for o in out], 0.26, color=C_DATA, label="stated or measured")
    ax[0].bar(x, [o["model_total_mL"] for o in out], 0.26, color=C_MODEL, label="model total (spike, pool, tube, hub, cannula)")
    ax[0].bar(x + 0.27, [o["model_tube_only_mL"] for o in out], 0.26, color=C_ALT, label="model tube only (3.0 mm bore)")
    for k, o in enumerate(out):
        if o["range_mL"]:
            ax[0].plot([k - 0.27] * 2, o["range_mL"], color="w", lw=2)
            ax[0].plot([k - 0.27] * 2, o["range_mL"], color=C_GREY, lw=1)
    ax[0].set_xticks(x)
    ax[0].set_xticklabels([o["set"].replace(", ", "\n", 1) for o in out], fontsize=7)
    ax[0].set_ylabel("volume (mL)")
    ax[0].set_title(f"Line volume; Bolla sets, total reading: {case_verdict}")
    ax[0].legend(fontsize=7)
    ax[0].grid(alpha=0.25, axis="y")
    ax[1].bar(x - 0.2, [o["bore_total_reading_mm"] for o in out], 0.38, color=C_MODEL, label="bore that matches, total reading")
    ax[1].bar(x + 0.2, [o["bore_tube_only_reading_mm"] for o in out], 0.38, color=C_ALT, label="bore that matches, tube-only reading")
    ax[1].axhspan(2.9, 3.1, color=C_GREY, alpha=0.2, label="tube_id_mm range in params_base.yaml")
    ax[1].axhline(3.0, color=C_GREY, lw=1)
    ax[1].set_xticks(x)
    ax[1].set_xticklabels([o["set"].replace(", ", "\n", 1) for o in out], fontsize=7)
    ax[1].set_ylabel("inner diameter (mm)")
    ax[1].set_ylim(1.8, 3.6)
    ax[1].set_title("Bore that would reproduce the stated volume")
    ax[1].legend(fontsize=7)
    ax[1].grid(alpha=0.25, axis="y")
    fig.suptitle("Case 7, VALIDATION (arithmetic): set volumes against the volume the model holds", fontsize=11)
    fig.tight_layout()
    save_fig(fig, CASE)
    residual = residual_by_end_state()
    save_json(CASE, {"case": CASE, "kind": "VALIDATION (arithmetic)", "sets": out, "case_verdict": case_verdict,
                     "criterion": "model total within 10 % (agrees) or 25 % (partly) of the stated volume; worst Bolla set",
                     "addendum_residual_by_end_state": {
                         "note": "added 21.12.2026 after the case had failed; a description, not a validation",
                         "rows": residual}})


if __name__ == "__main__":
    main()
