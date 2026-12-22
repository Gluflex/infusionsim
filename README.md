# InfusionSim

A simulator of an intravenous infusion line from the bag to the cannula tip: gravity lines with a drip chamber
and a roller clamp or a pinch-valve device, and lines driven by a volumetric pump. It answers one question: of
the drug dose that was put into the bag, how much has entered the vein at each moment, with what uncertainty, and
where is the rest?

**Research tool. Nothing it produces is fit for clinical dosing decisions.**

Read this before you use a number from it:

- Most parameters are estimates. Of the 73 entries of the base parameter file, 43 are labelled estimate, 12
  derived, 12 choice, 4 standard and 2 measured. Each entry names its source and how that source was read.
- The model was compared with published and bench data in eight cases. Three agree, two agree in part and four
  parts fail (table below). The drug time course at the outlet of a gravity line was not compared with any
  measurement, because none was found.
- It was written by AI agents within one day (21.12.2026, starting shortly after midnight) and reviewed by further agents. No
  person has checked the physics or the code line by line. `docs/limitations.md` says what that means.

## Who it is for

- Developers of drip monitors and controllers: run your logic on a line with a patient who cries, moves and
  kinks the tube, before a bench exists. `docs/device_interface.md`, `examples/device_developer.py`.
- Hospital pharmacists: how much of a dose stays in the set, and what a flush moves. `docs/components.md`,
  `examples/pharmacist_flush.py`.
- Metrology and research groups: a line model with labelled inputs, an uncertainty band and ranked causes, to
  decide what is worth measuring. `docs/reading_results.md`, `examples/researcher_add_parameter.py`.
- Teachers: head, viscosity and creep on one line. `examples/teaching_gravity_line.py`.

`docs/examples.md` walks through the four examples.

## Quick start

Python 3.10 or newer.

```
git clone https://github.com/Gluflex/infusionsim
cd infusionsim
python -m venv .venv
```

Activate the environment: `.venv\Scripts\activate` on Windows, `source .venv/bin/activate` on Linux and macOS.
Then:

```
python -m pip install -e ".[dev]"
infusionsim run scenarios/dripito_case.yaml --plot out/run.png
```

This runs a 4 h infusion of 100 mL through a roller clamp (about 1 s), prints the delivered fraction of the dose,
where the rest of the drug is and how much liquid is left in the set, and writes a plot of dose, volume and flow
against time to `out/run.png`.

```
infusionsim mc scenarios/dripito_case.yaml -n 500          # sampled parameters: band and ranked causes (about 3 min)
infusionsim view scenarios/view_demo.yaml                  # 3D view of one run in the browser
infusionsim params                                         # every parameter with value, label and source
infusionsim components                                     # sets, cannulas, bags, fluids, extension lines
infusionsim disturbances                                   # what the virtual patient can do to the line
python -m pytest                                           # the tests (under 1 min)
```

## Describe your own line

```yaml
# my_case.yaml
name: my_case
line:                                    # parts by name, see docs/components.md
  set: bd_42000_20gtt
  cannula: bd_insyte_22g
  bag: viaflex_250
  fluid: dextrose_5
  extension: [pe_line_100cm]
set: {rate_mLh: 100, end_action: flush}  # fix single parameters
device: {type: drop_rate_controller}     # leave out for a roller clamp set by a person
monitors:                                # optional: devices that only watch, any number
  - {type: load_cell_monitor}
events:                                  # names from the disturbance library
  - {name: crying, t_min: 30}
  - {name: arm_raised, t_min: 50, magnitude: 0.4}
```

```
infusionsim run my_case.yaml --plot out/my_case.png
infusionsim params my_case.yaml          # where every number of this case comes from
```

A wrong name stops the run with a message that names the key and the allowed values. The same from Python:

```python
import infusionsim as isim

ps = isim.make_params(line={"set": "bd_42000_20gtt", "cannula": "bd_insyte_22g"}, overrides={"rate_mLh": 100})
r = isim.run(ps.nominal(), events=[isim.make_event("crying", 30 * 60)], seed=1)
print(r.summary())                    # delivered fraction, timing
print(r.balance)                      # drug mass per place, adds up to the dose
print(r.info["set_liquid_end_mL"])    # liquid left in the set
```

## What it models

- The chain: bag (overfill, additive, mixing), spike, drip chamber (drops, pool, air cushion), tube (resistance,
  wall compliance, the drug front moving and spreading), flow regulator (roller clamp or pinch valve, with creep
  of the tube under it), extension elements in series, cannula, venous pressure, and the handling steps (priming,
  setting the rate, checks, end of the bag, flush).
- A volumetric pump in place of the regulator: rate error, dependence on bag height and back pressure, pressure
  and air alarms, keep-vein-open rate. Parameters from the operator manuals of three pumps; no value describes a
  current product.
- A virtual patient and surroundings: arm and patient movement, venous pressure events (crying, coughing, a
  cuff), kinks, occlusion at the site, bag height, chamber tilt, room temperature, infiltration. 23 disturbances,
  each with a magnitude, a time course, a label and a source; 21 of the magnitudes are estimates.
- A plug-in point for devices. A device sees detected drops (and the bag weight, if it weighs) and may command a
  pinch valve. Provided: a drop-rate controller, monitors that count drops, weigh the bag or do both, models of
  the Dripito drop counters, and an adapter that runs the Dripito v3 firmware build on the simulated line.
- Uncertainty: parameters carry distributions; a Monte Carlo run gives a band for the delivered dose and ranks
  the inputs by how much of the spread each causes.

## What was checked, and what failed

Criteria were fixed before the results were looked at. Calibration (a parameter was fitted to the data) and
validation (data the model had not seen) are kept apart. Full text, plots and numbers: `docs/validation.md`.

| Part of the model | Data | Kind | Verdict |
|---|---|---|---|
| Creep of the tube under a roller clamp, minutes 5 to 55 | Donders 2021, 4 runs | calibration | fit reproduced |
| Creep, first 5 minutes, pinch valve | Donders 2021, 4 runs | not fitted | **fails** |
| Roller clamp over 6 h at 21 mL/h | Donders 2021, one run | validation | partly (flow 12 to 21 % off) |
| Drop volume against rate | Oh 2025, 120 points | validation | agrees (weak test, band of about 10 %) |
| Chamber drops against outlet volume | Dripito Rev-B bench, 3 runs | validation of volume conservation | agrees |
| Viscosity of the fluid | Ko 2022, 12 rows | validation | **fails** (albumin 31 % off) |
| Flush of a dye-filled line, laminar transport | Doesburg 2020 | validation | **fails** (+19 to +23 %) |
| Flush of a dye-filled line, plug transport | Doesburg 2020 | validation | agrees |
| Liquid volume held by a giving set | Bolla 2020 and set data | validation (arithmetic) | **fails** (22 to 47 % above four of five sets) |
| Pump: time to the occlusion alarm | three operator manuals, 18 values | validation | partly (12 of 18 within 30 %) |

Not compared with any data, because none were found: the drug time course at the outlet of a gravity line, the
compliance of the tube, cannula flow at drip rates, the effect of venous pressure events in children, the end of
the bag with air passing the regulator, and drop volume for drug solutions. The list is in `docs/validation.md`.

What the model found for the question it was built for is in `docs/findings.md`. What two independent reviews
found wrong in it, and what is still open, is in `docs/review_findings.md`.

## 3D view

`infusionsim view <scenario>` runs the scenario once and opens a view of the whole line in the browser (served on
`http://127.0.0.1:8765`, this computer only; stop with Ctrl+C). It plays back what the model computed: drop times
and volumes, liquid levels, the drug concentration along the line, the regulator or pump, flows, the delivered
dose, where the rest of the drug is, and what each attached monitor reads.

```
infusionsim view --setup dripito_v3 --disturbances bad_day    # choose what stands on the line, run again from the page
infusionsim view --list-setups
```

The view adds no physics. Shapes, the path of the tube, the patient and how a falling drop looks are display only
and are labelled so in the view (the list is in `docs/limitations.md`; the head of the patient is generated from
CC0 material of the MakeHuman project, see `NOTICE`); the constants of the drop display, each with its source or the word estimate, are
in `DROP_DISPLAY` in `src/infusionsim/view.py`. The setups (roller clamp, Dripito v1 to v3, hospital pump, a
low-cost pump that was never measured: 9 of its 13 values are estimates) are defined in `src/infusionsim/data/setups.yaml`. One
more setup, `dripito_v3_firmware`, shows the real v3 firmware driving the valve; it needs a local Dripito v3 bench
checkout, which is not published, and says so when the bench is absent (`docs/dripito_adapter.md`, section 7.5). The 3D
library three.js (MIT licence) is included, so the view works without an internet connection.

## Reproduce the results

The tables in `docs/results/` and the figures in `docs/figures/` are written by scripts:

```
python analysis/dripito_case.py 1000                  # delivered dose with uncertainty, ranked causes (about 12 min)
python analysis/dripito_case.py 1000 microdrip_60     # the same for a 60 drops/mL set, 50 mL bag, 10 mL/h
python analysis/dripito_case.py 1000 pump_case        # the same bag through a volumetric pump
python analysis/drop_to_patient.py                    # drop count against delivered volume and drug
python analysis/disturbances.py                       # each disturbance with and without a device
python analysis/count_accuracy.py                     # what a share of missed drops does
python analysis/weighing.py                           # counting drops against weighing the bag (about 15 min)
python analysis/setups.py                             # every setup side by side, one run each
python analysis/revb_set.py                           # drop volume of the Rev-B bench set from its own runs
python validation/run_all.py                          # every comparison with published and bench data (two creep
                                                      # cases are skipped: their thesis curves are not published)
python tools/check_results_fresh.py                   # do the Monte Carlo tables match the present model code?
```

The three Monte Carlo tables carry a checksum of the model code and the parameter files that produced them. The
last command, which also runs in CI, fails when a table was written by other code than the code next to it.

## Where things are

| Path | Content |
|---|---|
| `docs/findings.md` | what the model says about the question it was built for |
| `docs/limitations.md` | how it was built, what failed, what is missing |
| `docs/validation.md` | every comparison with data, with criteria, plots and verdicts |
| `docs/review_findings.md` | findings of the independent reviews and their status |
| `docs/model.md` | the equations and the list of simplifications |
| `docs/components.md` | describing a line by naming set, cannula, bag, fluid, extension elements |
| `docs/reading_results.md` | labels, distributions, Monte Carlo tables and rankings explained |
| `docs/examples.md` | four worked examples |
| `docs/device_interface.md` | how to plug a device in |
| `docs/dripito_adapter.md` | the Dripito v3 firmware on this line |
| `docs/bench_experiments.md` | experiments that would shrink the largest uncertainties |
| `docs/bench_protocol_tracer.md` | protocol for the missing measurement: a tracer time course on a gravity line |
| `docs/decision_scope.md`, `research/prior_art.md` | why this was built, and the search behind it |
| `docs/patents_note.md` | three patents a device builder should have checked by a patent attorney |
| `src/infusionsim/data/` | parameter files, component library, disturbance library; each entry with source and label |
| `research/` | notes of the literature search and datasets copied from publications (`research/README.md`) |

## Sources that are not in this repository

Source texts name some files by a prefix: `dripito-revb/` is a file of the public Dripito Rev-B repository
(https://github.com/Gluflex/dripito, DOI 10.5281/zenodo.20199232); `dripito-v3/` is a file of an unpublished
project folder held by the author of Dripito; paths under `research/downloads/` and `research/scratch/` are local
working copies (downloaded papers, scratch scripts) that are not published. `research/README.md` explains the
conventions.

## Contributing

Reports of wrong numbers and offers of validation data are the most useful contributions. `CONTRIBUTING.md` has
the rules (every number needs a source and a label) and the set-up; `SECURITY.md` covers the local server of the
view.

## Licence

Code: Apache-2.0 (`LICENSE`). Documentation and the files under `docs/` and `research/`: CC BY 4.0
(`LICENSE-docs.md`). Datasets under `research/data/` are copied from the cited publications and keep the terms of
their sources, some of which allow non-commercial use only; see `research/README.md` and the README of each
dataset. Third-party software: `NOTICE`. How to cite: `CITATION.cff`.
