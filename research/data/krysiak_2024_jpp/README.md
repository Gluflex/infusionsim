# krysiak_2024_jpp: multi-infusion at neonatal flow rates, methylene blue time to steady state and delivered fraction

Created 21.12.2026. Derived numbers only.

Read level: 9 of the 12 rows of the CSV, and the time values of a tenth row, are a secondary read through a tool that
returns a summary of the page (column source_verification, values that start with `secondary_read`). They are not
confirmed against the paper. Only the 5 values that also stand in the PubMed abstract are confirmed. Details under
"How the paper was read".

## Source

Krysiak K, Cleary B, McCallion N, O'Brien F. "The effect of patient's body weight, infusion connection point, and infusion pump position on
intravenous multi-infusion drug delivery at low infusion rates suitable for premature neonates." J Pharm Pharmacol 2024;76(1):34-43,
DOI 10.1093/jpp/rgad108, PubMed 38041860. Licence of the source (checked 21.12.2026): CC BY 4.0 (Crossref licence URL; Europe PMC licence field "cc by").
Raw data: "Data will be made available on request" (no repository).

## How the paper was read (important)

The publisher page blocks scripted downloads (bot protection), and the paper is not in PubMed Central. It was read through a fetch tool that
returns a model-written summary of the page. The page text itself was not seen. The numbers in the CSV are therefore a SECONDARY READ. Verification
against the PubMed abstract (verbatim, opened 21.12.2026): the following five values match the abstract exactly: 337 +/- 30 min (500 g, distal, neutral),
18 +/- 12 min (1000 g, proximal, neutral), 100.4 +/- 4.7 percent and 100.2 +/- 2.7 percent (proximal, neutral, 500 g and 1000 g), 27.5 +/- 5.8 percent
(500 g, distal, neutral). The other values are not independently confirmed. A person should compare the CSV with Tables 2 and 3 (and Figure 4) of the paper
before the numbers go into a validation. Column source_verification marks each row.

## Setup (from the fetched text, short verbatim excerpts)

- Six infusions: one methylene blue (MD) and five glucose 5 percent, "one Baxter Colleague CXE volumetric pump and five BBraun Perfusor Space syringe pumps"
  into "a double-lumen umbilical central venous catheter (CVC) (Vygon, UK)".
- 500 g model: "the total hourly fluid intake equalled 2.1 ml/h", "MD infusion was administered at an infusion rate of 0.1 ml/h".
  1000 g model: "the total hourly fluid intake equalled 7.5 ml/h", MD at 0.5 ml/h.
- Dead volumes: "The DV of the IV infusion set-up was 0.43 ml and 1.09 ml from the PICP" (proximal and distal connection point).
- Detector: "An 80 ul micro-volume flow-through absorption cell", 664 nm, real time. Pump positions 50 cm below, level with, 50 cm above the detection cell.
- Steady state defined as MD concentration within +/-10 percent of 100 percent for at least 10 min. Amount delivered is the area under the curve as a percentage of the
  theoretical amount. Expected time is "estimated based on calculations of the dead volume (DV)".
- Tubing inner diameters and lengths are not given in the text I could read.

## Columns

neonate_model, total_flow_mL_per_h, drug_flow_mL_per_h, connection_point, dead_volume_mL, pump_position (relative to detector),
expected_time_to_steady_state_min (plug-flow estimate by the authors), observed_time_mean_min and observed_time_sd_min (time to +/-10 percent, n = 6),
amount_delivered_pct_of_expected_mean and sd (AUC as percent of the theoretical amount; the low distal values probably reflect an observation window that ended before
steady state, but I did not confirm this, check the paper), n, source_verification.

## What this data can and cannot do

The observed time to the +/-10 percent band is shorter than the plug-flow expectation (for example 18 versus 51.6 min). Laminar (Poiseuille) flow lets the
leading edge arrive early, so this is the direction a 1D model with dispersion should reproduce; the data are a test of that. Good for very low flows (2 to 8 mL/h). Not usable as a full curve: Figure 4 (median and IQR curves) would have to be digitized from the paper.
