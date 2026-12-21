# Findings

State of 21.12.2026. Research tool. Nothing here is fit for clinical dosing decisions. Every number on this page
is a model result unless a measurement is named, and each one names the file it comes from. The files in
`docs/results/` are written by the scripts in `analysis/` and can be reproduced (commands in `README.md`).

## The question

The simulator was built for one design question of the Dripito project, a clip-on drop monitor for gravity
infusions in pediatric wards without pumps: is a drop count that misses nothing worth the effort, given that a
drop does not enter the vein directly but first passes the drip chamber, the tube and the cannula?

Short answer of the model: below about 1 % of missed drops the count is no longer what limits the result. What
limits it is the assumed size of a drop, the drug that stays in the line, and the creep of the tube under the
roller clamp. The sections below give the numbers.

## What the literature search found, and its limits

- The search (`research/prior_art.md`) found models of drug transport in pump lines (SMART 2025, Konings 2017)
  and gravity models for flow only (Simon 2011) or with the drip rate as an input (Mazzara 2022). It found no
  model that covers a gravity line from the bag to the vein together with drug transport.
- It found no infusion line model that reports an uncertainty band from sourced inputs with ranked causes, and
  none that models patient disturbances on a gravity line or offers a plug-in point for a drop counter with a
  valve.
- This is an absence in what could be opened. Many papers were read as abstracts only; the read level of each
  source is stated in `research/prior_art.md`.
- The problem itself is documented: 2 to 33 % of the dose stays in unflushed sets (Bolla 2020, calculated from
  measured residual volumes). But no source was found that asks for a simulator of a gravity line. This
  repository does not claim that there is demand for it.

## Main results for the reference case

Reference case: 100 mL bag with a drug added, 20 drops/mL set, 24G cannula, 25 mL/h, intended end after 4 h.
1000 samples per arm over all uncertain parameters. Source: `docs/results/dripito_case.md`. Median (2.5 to
97.5 %).

| | Roller clamp | Simple controller with a pinch valve |
|---|---|---|
| Dose in the vein by the intended end | 61 % (33 to 80) | 82 % (75 to 87) |
| Dose in the vein when everything has stopped | 86 % (79 to 99) | 83 % (77 to 99) |
| Volume by the intended end over intended volume | 0.71 (0.43 to 0.93) | 0.94 (0.87 to 1.02) |
| Bag empty after | 5.3 h (4.0 to 10.3) | 3.9 h (3.4 to 5.5) |
| Dose left in the tubing, median | 11 % | 12 % |

- Ranked causes of the spread, roller clamp, dose by the intended end: how often the clamp is checked (28 to
  30 % of the spread), the error when setting it (22 to 26 %), the drop volume (5 to 7 %), how much of the creep
  starts again at a check (5 to 6 %), the size of the creep (5 to 6 %). A clamp that is never checked gives a
  median of 53 %; with checks the median is 60 to 69 %, depending on the reset rule.
- Ranked causes of the final dose, both arms: what happens at the end of the bag comes first. With a flush the
  median is 93 % (roller clamp) and 98 % (controller); without a flush it is 83 to 87 %. Tube length and tube
  bore follow.
- A controller that holds the rate does not change the final dose without a flush: the drug in the tube stays
  there.

The same table for a 60 drops/mL set at 10 mL/h is in `docs/results/microdrip_60.md`, and for a volumetric pump
in `docs/results/pump_case.md` (dose when everything has stopped: median 83.2 %, 76.1 to 95.5 %; 14.4 % of the
dose stays in the longer pump set).

## Drop count against what reaches the patient

Source: `docs/results/drop_to_patient.md`, `docs/results/count_accuracy.md`, `docs/results/revb_set.md`.

- Volume: the count follows the delivered volume. In normal running the line stores less than one drop, so the
  outflow per drop interval scatters like the drop volume (coefficient of variation 2.5 %). True over counted
  volume at 25 mL/h scatters by 9 % over 1 min windows, 1.8 % over 5 min and 0.2 % over 60 min.
- What remains is a bias from the true drop volume: true over counted volume is 0.98 on average and 0.89 to 1.08
  across sets and fluids (95 % of samples). Averaging does not remove a bias. One gravimetric calibration of the
  set and fluid removes most of it: for the one set measured on the Rev-B bench with water the range is 0.99 to
  1.04.
- Missed drops: a monitor under-reads the volume by the share of drops it misses. The simple controller of this
  package over-delivers by about that share (volume by 2 h over intended: 1.008 with no drop missed, 1.016 with
  1 %, 1.049 with 5 %, 1.202 with 20 %).
- Drug mass: the count does not give it. With a line primed with plain carrier, 0.1 % of the dose has arrived
  at 30 min while the count implies 10.5 %.
- Where the fluid goes: the count does not show it. In the infiltration scenario the controller holds the
  volume, but 27 % of the dose is in the vein at 3 h against 66 % undisturbed (`docs/results/disturbances.md`).

## Disturbances

Source: `docs/results/disturbances.md`. Volume at 3 h, intended 75 mL. Most disturbance magnitudes are estimates
(labelled in `src/infusionsim/data/disturbances.yaml`), so these numbers show what the estimates imply.

- Undisturbed: clamp set once 48.7 mL, clamp reset every hour 64.8 mL, controller 75.9 mL, pump 73.2 mL.
- Crying, coughing, a cuff and arm movement change the volume by less than 0.4 mL in every arm.
- Clamp reset every hour: bed raised -5.2 mL, site partly occluded -3.4 mL, bag lowered -1.5 mL.
- The controller recovers height changes (0.1 to 0.7 mL lost) but loses 2.5 to 3.1 mL on occlusions, because it
  alarms and waits for a person, and 6.4 mL with a tilted chamber, because the sensor then sees no drops.
- A day with nine disturbances: clamp reset every hour +12.2 mL (over-infusion), controller -5.3 mL with three
  alarms.

## Counting drops against weighing the bag

Source: `docs/results/weighing.md`. 300 samples, 25 mL/h, error of the volume reading at 3 h (2.5 to 97.5 %).
Every disturbance of the hook load has an estimated size and speed.

| Monitor | Error of the volume reading |
|---|---|
| Drop count with the nominal drop volume | -8.3 to +12.6 % |
| Weight only, density assumed 1.000 g/mL | -0.2 to +3.8 % |
| Drops calibrated by the weight | -1.0 to +3.6 % |

- The weighing error is mostly the density of the carrier, which the device does not know: median +0.2 % in
  saline, +1.6 % in 5 % dextrose, +3.5 % in 10 % dextrose.
- What a drop counter cannot see: after the last drop the chamber and the tube drain. At the end of a 100 mL bag
  left open the drop count is 7.0 mL low of 101.7 mL; the weight is 0.3 mL high.

## Setups side by side

Source: `docs/results/setups.md`. One run per setup at nominal parameters, no disturbances. One run shows how
the setups differ; it does not show the uncertainty of any of them.

| Setup | Volume in the vein at 2 h (intended 50 mL) | Dose in the vein at the intended end | Reading minus true volume at 2 h |
|---|---|---|---|
| Roller clamp only | 34.4 mL | 63.6 % | none (an ideal drop counter would read -2.0 %) |
| Dripito v1, counts drops | 34.4 mL | 63.6 % | -2.1 % |
| Dripito v2, sizes each drop | 34.4 mL | 63.6 % | -23.3 % in this run |
| Dripito v3, holds the drop rate (controller model) | 50.3 mL | 84.2 % | -1.9 % |
| Hospital volumetric pump | 48.8 mL | 84.8 % | pump display +2.5 % |
| Low-cost pump, all values estimates | 50.4 mL | 87.5 % | pump display -0.8 % |

- v1 and v2 only watch, so they deliver what the roller clamp delivers.
- The v2 reading drew the volume ratio 0.803 in this run, one of four measured Rev-B runs (1.051, 0.893, 1.081,
  0.803). That the stretches without a counted drop in the v2 data are missed detections is an inference from
  the drop intervals. The Rev-B documentation reads the same runs as not missing drops.
- The low-cost pump row says what the estimates in `src/infusionsim/data/overlay_pump_lowcost.yaml` imply. No
  such pump was measured. It comes out ahead of the hospital pump only because its rate error is set to zero and
  it uses the shorter gravity set.

## What was checked against data

Full text, criteria and plots: `docs/validation.md`. The criteria were fixed before the results were looked at.

| Part of the model | Data | Kind | Verdict |
|---|---|---|---|
| Creep of the tube under a roller clamp, minutes 5 to 55 | Donders 2021, 4 runs | calibration | fit reproduced |
| Creep, first 5 minutes, pinch valve | Donders 2021, 4 runs | not fitted | fails |
| Roller clamp over 6 h at 21 mL/h | Donders 2021, one run | validation | partly (flow 12 to 21 % off) |
| Drop volume against rate | Oh 2025, 120 points | validation | agrees (weak test, band of about 10 %) |
| Chamber drops against outlet volume | Rev-B bench, 3 runs | validation of volume conservation | agrees |
| Viscosity | Ko 2022, 12 rows | validation | fails (albumin 31 % off) |
| Flush of a dye-filled line, laminar mode | Doesburg 2020 | validation | fails (+19 to +23 %) |
| Flush of a dye-filled line, plug mode | Doesburg 2020 | validation | agrees |
| Volume held by a giving set | Bolla 2020, set data | validation (arithmetic) | fails (22 to 47 % above four of five sets) |
| Pump: time to the occlusion alarm | three operator manuals, 18 values | validation | partly (12 of 18 within 30 %) |

Not verified, because no data were found:

- the drug time course at the outlet of a gravity line. The transport part is checked only on a pump-driven
  2 m line without a drip chamber;
- the creep law at rates near 25 mL/h and what a reset of the clamp does (one run). Between "no creep starts
  again at a check" and "all of it starts again" the median dose by the intended end moves from 69 % to 60 %
  (`docs/results/dripito_case.md`);
- tube compliance, cannula pressure and flow at drip rates, venous pressure events in children;
- most disturbance magnitudes and the practice inputs (how often a clamp is checked, how often a line is
  flushed), which are estimates from abstracts;
- the low-cost pump: no such pump was measured, 9 of its 13 values are estimates.

## Internal reviews

Two independent reviews and a parameter audit were made during the build. What they found and what was done
about each finding is in `docs/review_findings.md`.

## Corrections to earlier material that came out of this work

- Han and Lee 2023 is model output (a spreadsheet calculation), not a measurement. It is not used as validation
  data here.
- Run V_50_02 of the Rev-B bench data has a tare error; the real flow was about 120 mL/h
  (`research/notes/L_local_data.md`).

## Where to go from here

`docs/bench_experiments.md` lists the experiments that would shrink the largest uncertainties. The one that
matters most is a tracer time course at the cannula outlet over a whole bag, because no such data were found.
`docs/limitations.md` lists what the model does not cover.
