# Limitations

State of 21.12.2026. Research tool. Nothing here is fit for clinical dosing decisions.

This page collects in one place what the model does not cover, what was not checked, and what is known to be
wrong. Read it before you use a number from this repository. Details are in `docs/model.md` (section "Known
simplifications"), `docs/validation.md` and `docs/review_findings.md`.

## How the tool was built

The first version was written in one night and one day (21.12.2026) by AI agents under the direction of the
project owner. Two independent reviews by other agents found real bugs, which were fixed
(`docs/review_findings.md`). More are to be expected. No person has checked every parameter against its source;
an audit by an agent checked 88 entries. The structure and the naming in the code are uneven in places.

## What the parameters rest on

- In the base parameter file (`src/infusionsim/data/params_base.yaml`) 43 of 73 entries carry the label
  estimate, 12 derived, 4 standard, 2 measured, and 12 are scenario choices. The model is therefore a way to
  see what a set of stated assumptions implies, with their ranges. It is not a measured description of a real
  giving set.
- Of the 23 disturbances in `src/infusionsim/data/disturbances.yaml`, 21 have an estimated magnitude. No
  measured venous pressure during crying or coughing in children was found.
- The low-cost pump (`src/infusionsim/data/overlay_pump_lowcost.yaml`) has 13 entries: 9 estimates, 3 choices
  and the tube length of the set (standard). No such pump was measured.
- The creep law of the tube under the regulator comes from one set type in one laboratory (Donders 2021) and
  was fitted at 100 mL/h. It was checked at a rate near 25 mL/h on one run only.
- The practice inputs (how often a clamp is checked, how often a line is flushed, how large the setting error
  is) are estimates from abstracts. They are the largest causes of the spread in the roller clamp results.

## What was checked and failed

Four comparisons with data fail (`docs/validation.md`):

1. Viscosity (Ko 2022): the regulator of the model scales flow with 1 / viscosity. For 5 % albumin the measured
   flow is 31 % higher than the model gives.
2. Flush of a dye-filled line in laminar mode (Doesburg 2020): the model needs 19 to 23 % more flush volume
   than measured and depends on the rate, which the data do not. The plug mode agrees.
3. Volume held by a giving set (Bolla 2020 and set data): the model line holds 22 to 47 % more than stated for
   four of five sets.
4. First 5 minutes of the creep of a pinch valve (Donders 2021): the model starts at 1.62 times the flow at
   minute 5; the four runs start at 1.17 to 1.26 times.

## What could not be checked

No data were found for these parts, so nothing tests them:

- the drug time course at the outlet of a gravity line with the drug in the bag. The transport part is checked
  only on a pump-driven 2 m line without a drip chamber;
- tube compliance; cannula pressure and flow at drip rates;
- venous pressure events in children and their effect on flow;
- the end of the bag: drainage and where the air front stops;
- drop volume for drug solutions, against tilt, or against temperature;
- what a reset of the roller clamp does to the creep.

## What the model does not contain

- One line topology: one bag, one set, one cannula. No secondary (piggyback) line, no Y-site, no burette and no
  multi-infusion. A syringe pump is not modelled. An extension line, a connector or a filter can be put in as an
  extension element with a volume and a resistance that you supply (`docs/components.md`); the air-stopping
  action of a filter, sorption to its membrane and clogging are not modelled.
- The component library changes lengths, bores, drop volumes and bag volumes. No set in it has its own creep law,
  chamber or regulator; those stay at the values of the one set type they were measured or estimated for. Published models for pump lines and
  multi-infusion exist (Konings 2017, SMART 2025); see `research/prior_art.md`.
- One fluid for viscosity and density in the whole line.
- No pharmacokinetics. The boundary is the cannula tip.
- The drop volume is an input, not a result of fluid dynamics.
- Transport in the tube is a bracket between two idealisations (laminar with molecular diffusion, and plug).
- Infiltration is an event set by the scenario. The model does not predict it.
- The table of water properties covers 20 to 40 degC. A temperature outside is held at the nearest end without
  a warning (`src/infusionsim/fluids.py`), so a bench at 18 degC gets the viscosity of 20 degC.
- Numerics: the transport state is brought up to date at every output time, so the output interval changes the
  drug front slightly (about 0.06 mL in the volume of first arrival between an interval of 1 s and of 5 s, in a
  check made while the tracer comparison script was written).
- 9 of the 43 estimates of the base parameter file carry no range and are therefore not varied in a Monte Carlo
  run (`docs/reading_results.md` names them).
- `infusionsim mc` does not attach the monitors of a scenario file. They do not change the delivered dose, so the
  tables are not affected, but their readings are not sampled.
- Pump: after an air alarm the run ends; removing the air and going on is not modelled, so such runs give a
  lower bound. The air stop cannot be switched off, and the collapse of the tube before the pump is tied to the
  upstream alarm threshold, so a pump without sensors is only partly described.
- Weighing: a stand-alone weight monitor counts the liquid that a pump takes back after an occlusion alarm a
  second time (about 0.4 mL per alarm). A weight monitor that assumes water reads high by the density of the
  carrier (median +0.2 % for saline, +1.6 % for 5 % dextrose, +3.5 % for 10 % dextrose,
  `docs/results/weighing.md`).

## About the Dripito device models

- Dripito v2: that its stretches without counted drops are missed detections is an inference from drop
  intervals. The Rev-B documentation reads the same runs as not missing drops. Its volume ratios rest on four
  runs.
- Dripito v3 in the setup list is the controller model of this package, not the firmware. The firmware runs
  through `src/infusionsim/adapters/dripito_v3.py`, which needs the unpublished v3 bench folder.

## About the 3D view

The view plays back numbers the model produced. Shapes, the path of the tube, the patient and the details of a
falling drop are display only and are labelled so in the view. Nothing in the view is evidence.

What is drawn without a number of the model behind it:

- The low-cost pump is drawn as a roller head on the set. Its shape and every dimension are choices for the
  drawing; no such pump was measured. The rotor turns with the delivered volume of the model, the model itself
  has no rotor.
- The 60 drops/mL chamber is drawn with a steel needle of 0.6 mm outer radius. No dimension was found in a
  source; the value is the estimate of `research/notes/P_physics_check.md`, section 1.6.
- The head of the patient is a file generated from CC0 material of the MakeHuman project
  (`src/infusionsim/viewer/assets/README.md`). Age, face, hair and skin tone are choices for the drawing. The
  arm, the hand and the body are built in code.
- With the setup `dripito_v3_firmware` the first frame lies about 1 s after the start, because the bench sets
  its time origin when the firmware enters RUN.

## Ranges of use

The reference case is pediatric: 100 mL bag, 24G cannula, 25 mL/h. The drop volume data cover 10 to 500 mL/h
with water or saline. Which parameter ranges also hold for adult sets and rates is stated per component in
`docs/components.md`.

## Demand

No source was found that asks for a simulator of a gravity line. This repository does not claim that there is
demand for it.
