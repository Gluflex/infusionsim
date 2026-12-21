# Four worked examples

Research tool. Model results, not measurements. Nothing here is fit for clinical dosing decisions.

Four scripts in `examples/`, one per kind of reader. Each one runs from the repository root, prints a short
report, writes one figure into `out/examples/` and ends with the sentence above. The folder `out/` is not
committed, so the figures exist only after you have run the scripts.

```
python examples/device_developer.py
python examples/pharmacist_flush.py
python examples/teaching_gravity_line.py
python examples/researcher_add_parameter.py
```

| Example | For whom | Files it writes | Run time |
|---|---|---|---|
| `device_developer.py` | someone building a drip monitor or controller | `out/examples/device_developer.png` | 16 s |
| `pharmacist_flush.py` | a hospital pharmacist asking what stays in the set | `out/examples/pharmacist_flush.png` | 43 s |
| `teaching_gravity_line.py` | a teacher | `out/examples/teaching_gravity_line.png` | 7 s |
| `researcher_add_parameter.py` | a researcher with a measured value | `out/examples/researcher_add_parameter.png`, `out/examples/researcher_overlay.yaml` | 24 s |

The run times are wall times of one run each on 21.12.2026, including the start of Python, on a desktop computer
with 16 logical processors that was busy with another simulation at the time. On a free machine the first three
are shorter. The fourth example runs its simulations in parallel processes and takes longer on a machine with
fewer processors.

The examples use only the names that `infusionsim` exports (`src/infusionsim/__init__.py`) and documented keys of
the parameter files. Every example has a function `main(quick=False, out_dir=None)`. `quick=True` runs a shorter
case; `tests/test_examples.py` calls it that way.

The numbers quoted below were printed on 21.12.2026. They change when the model or a parameter file changes.
They are quoted so that you can check that your run does the same thing. None of them is a measurement.

## 1. `device_developer.py`: write a device and compare it

For whom: you are building something that clips onto the drip chamber, counts drops and perhaps moves a pinch
valve, and you want to see how your logic behaves before a bench exists.

What it does. It defines two small devices as subclasses of `infusionsim.Device`:

- `FixedDropMonitor` counts the drops it is shown and multiplies by one fixed drop volume (50 uL).
- `StepController` has the same reading and moves the pinch valve by one fixed step of 0.0005 mm after every
  three drops when the drop rate is more than 3 % off target. After ten target intervals without a drop it
  raises an alarm and closes.

It registers both (`isim.DEVICES["step_controller"] = StepController`) and runs three setups on the same 2 h of
a 25 mL/h infusion with the same seed and the same three disturbances (crying at minute 20, an arm raised at
minute 40, an elbow flexed at minute 70): the roller clamp alone, the built-in `drop_rate_controller`, and the
`StepController`.

What it prints: one row per reading with the true volume at the cannula (`Result.v_del`), what the device
believes (`Result.est[name]["v"]`, the property `volume_mL` of the device), the difference and the alarms.
On 21.12.2026:

| Setup | Reading of | True mL | Believed mL | Difference |
|---|---|---|---|---|
| roller clamp alone | `fixed_drop_monitor` | 33.48 | 32.85 | -1.9 % |
| built-in `drop_rate_controller` | `drop_rate_controller` | 50.16 | 49.25 | -1.8 % |
| built-in `drop_rate_controller` | `fixed_drop_monitor` | 50.16 | 49.25 | -1.8 % |
| `step_controller` | `step_controller` | 47.24 | 46.35 | -1.9 % |

The plan for 2 h at the set rate is 50 mL.

What it writes: `out/examples/device_developer.png`. Upper panel: flow at the cannula (60 s mean) for the three
setups, with the disturbances shaded. Lower panel: believed volume minus true volume for each reading.

How to read it.

- The roller clamp falls behind because the tube under the roller creeps (see example 3). Both controllers
  hold the drop rate. The `StepController` needs about half an hour to make up for the creep of the first
  minutes, because its step is small. That is a property of this teaching device.
- All readings are about 2 % low. The devices assume 50 uL per drop and the drops of the model are larger
  (the parameter `drop_vol_uL`, 51.5 uL with its dependence on rate and temperature). A device that counts
  drops cannot see this.
- Two devices on the same run are shown the same drops, so the built-in controller and the monitor that
  watches it report the same volume.
- During the flexed elbow the flow at the cannula stops, but drops keep falling for some seconds, because the
  tube wall takes up liquid. In this run the longest gap between drops was shorter than the alarm time of
  either controller, so neither raised an alarm. With another seed or another alarm time it can.

What the result does not show.

- The magnitudes of 21 of the 23 disturbances are estimates (`docs/limitations.md`, "What the parameters rest
  on"). The comparison is one assumed scenario. It says nothing about how often such an infusion happens.
- The sensor of the model misses drops only by tilt and by a set probability. Splashes, ambient light and
  satellite drops are not generated (`docs/device_interface.md`, "Limits of the interface").
- The first 5 minutes of the creep of a pinch valve failed their check (`docs/validation.md` case 1d), so the
  start-up of a controller on the pinch valve is the least trustworthy part of the figure.
- No hardware was measured for the controller model (`docs/limitations.md`, "About the Dripito device models").

## 2. `pharmacist_flush.py`: what stays in the set and what a flush moves

For whom: you want to know how much of a dose given as a short infusion is still in the giving set when the bag
is empty, and what a flush bag changes in the model.

What it does. One intermittent infusion from the component library (`docs/components.md`): the bag
`viaflex_100` with 1000 mg mixed in, 200 mL/h, the set `bd_42000_20gtt`, the cannula `bd_insyte_22g`, once
without and once with the extension line `pe_line_100cm`. For each line: no flush (the clamp is closed 0.5 min
after the bag runs empty), and flush bags of 5, 10, 15, 25 and 50 mL of plain carrier hung on the same set
(`end_action: flush`, `flush_mL`). Every case runs in both transport modes (`transport_mode: plug` and
`laminar`).

What it prints: per line a table with the dose delivered at the cannula tip, the drug by place from
`Result.balance` (tubing, extension, chamber, hub, priming waste) in percent of the dose, their sum, and the
liquid left in the set from `Result.info["set_liquid_end_mL"]`. On 21.12.2026, line without extension:

| End of the bag | Delivered, plug | Delivered, laminar | Drug in the tubing, plug |
|---|---|---|---|
| no flush, clamp | 83.96 % | 83.96 % | 12.71 % |
| flush 5 mL | 88.79 % | 88.79 % | 9.90 % |
| flush 10 mL | 93.13 % | 93.03 % | 5.81 % |
| flush 15 mL | 97.35 % | 96.09 % | 1.67 % |
| flush 25 mL | 99.08 % | 98.69 % | 0.05 % |
| flush 50 mL | 99.13 % | 99.13 % | 0.00 % |

With the extension line the row without a flush reads 83.10 % delivered, with 0.96 % of the dose in the
extension. The balance sums to 100.0 % in every row.

What it writes: `out/examples/pharmacist_flush.png`, dose delivered against the volume of the flush bag, one
panel per line, one curve per transport mode.

How to read it.

- Without a flush 15.2 % of the dose is still in the set in the model: 17.4 mL of liquid at the bag
  concentration (tube 14.6 mL, chamber 2.7 mL, hub and cannula 0.2 mL).
- "Liquid in set" counts liquid with or without drug. After a flush the set is as full as before, but with
  carrier.
- The curve ends at 99.13 %. The rest is the 1 mL run out of the line during priming (`prime_waste_mL`).
- The two transport modes give the same numbers without a flush, because the whole line holds the bag
  concentration. They differ once carrier follows the drug. In the flush experiment of `docs/validation.md`
  case 6 (Doesburg 2020 Table 1, full text) the plug mode agreed and the laminar mode failed. The script prints
  this.
- A flush that comes late: with 2 min between the empty bag and the person, the drip chamber of the model has
  run dry at 200 mL/h and air is in the tube. The model then sets `flush_too_late` and closes the clamp, and
  the result is that of no flush (86.41 %). Priming the set again is not modelled.

What the result does not show.

- A flush volume to use. The script reports what the model does with the volumes you give it.
- The volume of a real set. The set volume of the model failed its check (`docs/validation.md` case 7). The
  maker does not state the bore of this set; the library value of 2.65 mm is an estimate with a range of 2.4 to
  2.9 mm, which puts the tube alone at 11.9 to 17.4 mL. The dose left in the set is uncertain by the same
  proportion.
- Which transport mode holds for a gravity set. Case 6 is a narrow line (2 mL over 2 m) on a syringe pump
  without a drip chamber. No data were found for the drug time course at the outlet of a gravity line
  (`docs/limitations.md`, "What could not be checked").
- The end of the bag itself: drainage and where the air front stops were not checked against data
  (`docs/limitations.md`, same section). The row without a flush depends on it.
- Sorption of the drug to the tube, drug stability, a second line at a Y-site, an in-line filter
  (`docs/components.md`, "What cannot be described"). The cannula data come from a search snippet.

## 3. `teaching_gravity_line.py`: head, fluid and creep

For whom: you teach how a gravity infusion works and want three pictures with one variable each.

What it does, on the reference line of the package (100 mL bag, 20 drops/mL set with roller clamp, 24G cannula,
25 mL/h):

- A, height. The clamp is set once at the reference height (bag outlet 0.91 m above the cannula). Two minutes
  later the bag is moved and stays there (the disturbance `bag_lowered` with a height of the example's
  choice). Flow against height from 0.21 to 1.21 m.
- B, fluid. The same clamp opening for water, 0.9 % saline and 10 % dextrose.
- C, time. The clamp is set once and left alone for 2 h.

For A and B the creep of the tube is switched off (`creep_scale: 0`), so that only the varied quantity acts.

What it prints: the numbers of each panel and a short explanation in plain words. On 21.12.2026: A, 1.0 mL/h
at 0.21 m, 25.4 mL/h at 0.91 m, 35.8 mL/h at 1.21 m, 3.5 mL/h for each 10 cm; B, water 25.5, saline 25.4,
10 % dextrose 20.2 mL/h; C, 23.8 mL/h in the first minute and 15.3 mL/h after 120 min.

What it writes: `out/examples/teaching_gravity_line.png` with three panels. Each panel title names what is
varied.

How to read it.

- A: the points lie on a straight line that reaches zero flow near 0.18 m. The flow follows the pressure that
  drives it, which is the liquid column minus the pressure in the vein. Halving the height more than halves the
  flow.
- B: a more viscous fluid passes the same opening more slowly. Water and saline are almost equal.
- C: the squeezed tube wall keeps giving way, the opening narrows and the flow falls, fast at first and then
  slowly. Nothing was touched.
- The flow at the reference height is 25.4 mL/h where the set rate is 25 mL/h. The clamp is set by a drop rate,
  and the drops of the model are a little larger than 1/20 mL.

What the result does not show.

- B: the viscosity scaling of the model failed its check for more viscous fluids (`docs/validation.md` case 5;
  for 5 % albumin the measured flow is 31 % higher than the model gives). Read the bars as the direction of the
  effect. Blood products, lipids and colloids are not in the fluid table.
- C: the creep law was fitted to four runs of one set type in one laboratory at 100 mL/h (Donders 2021) and
  checked on one run at 21 mL/h, with the verdict "partly" (`docs/validation.md` cases 1 and 2).
- A: the venous pressure is one resting value (13.7 mmHg, Leipoldt 2006, abstract only). Cannula pressure and
  flow at drip rates were not checked against data (`docs/limitations.md`, "What could not be checked").
- A real line does all three at once, and a person resets the clamp.

## 4. `researcher_add_parameter.py`: replace an estimate by a measured value

For whom: you have measured one input of the model and want to put it in with its label and source, and see what
it does to the uncertainty.

What it does. The case is the infusion of example 2 without a flush. The bore of the set `bd_42000_20gtt` is
an estimate in the component library (`tube_id_mm`, 2.4 to 2.9 mm).

1. It writes an overlay file `out/examples/researcher_overlay.yaml` with one entry in the format of
   `CONTRIBUTING.md` ("Add or change a parameter"): value, unit, label `measured`, source, note, dist.
   **The value in that file is invented for the example. Nobody measured that tube.** Do not copy the entry
   into `src/infusionsim/data/`.
2. It lays the overlay over the parameter set (`ParamSet.from_yaml`, `ParamSet.add(entry, replace=True)`) and
   prints the row of `tube_id_mm` from `ParamSet.table()` before and after, and `ParamSet.label_counts()`.
3. It runs `monte_carlo` with 48 runs for the estimate and for the example measured value at the same seed, and
   the estimate once more with another seed. It prints the spread of the drug left in the tubing
   (`frac_tubing`) and the tables of `format_ranking(rank_inputs(...))`.

What it prints, on 21.12.2026: the label of `tube_id_mm` changes from estimate to measured and the column
"From" from `component set:bd_42000_20gtt` to `researcher_overlay.yaml`; the counts change from 46 estimates
and 2 measured to 45 and 3.

| Set | Bore sampled (mm) | Median | 5 % to 95 % | SD | Rank of the bore |
|---|---|---|---|---|---|
| estimate, seed 0 | 2.40 to 2.89 | 11.1 | 8.3 to 17.0 | 2.85 | 1 of 43 |
| estimate, seed 1 | 2.40 to 2.90 | 11.1 | 8.7 to 16.3 | 2.46 | 2 of 43 |
| example measured value, seed 0 | 2.65 to 2.74 | 12.1 | 9.3 to 16.5 | 2.19 | 5 of 43 |

The output is the drug left in the tubing at the end in percent of the dose.

What it writes: the overlay file and `out/examples/researcher_add_parameter.png`, one dot per run for each
set.

How to read it.

- Two sets with the same seed use the same sampled values for every other input, so the two seed 0 rows differ
  only in the bore. Their difference is the effect of knowing the bore.
- The two seeds of the estimate differ by an amount of the same order (SD 2.85 against 2.46). A comparison
  across seeds at this number of runs would not show the effect.
- A ranking from so few runs is noisy. 48 runs stand against 43 sampled inputs: the rank regression fits the
  noise, "explains" 99 to 100 % of the variance and prints shares above 100 % (138.5 % for the bore in the
  first table). The binned share of an input without any effect is about 15 % at this number of runs, and most
  rows are at that level. The published tables in `docs/results/` use 1000 runs
  (`docs/review_findings.md`, R, m7). For a result of your own, raise `n` until the rows you care about stop
  moving between seeds.

What the result does not show.

- A ranking of the inputs of this case. See the point above.
- Anything about the real tube. The value is invented.
- The right way to add a value for good. For that, the entry goes into a parameter file or the component
  library with a source you have read yourself, and the result tables are regenerated (`CONTRIBUTING.md`).

Two things to know when you do this with your own value:

- An overlay file named under `params:` in a scenario lies under the components of `line:`
  (`docs/components.md`, order of precedence). If the set you name defines the same parameter, the set wins and
  your value is not used. The example therefore adds the entries last, in Python.
- An override (`set: {tube_id_mm: 2.70}`) fixes the value but keeps the old label and note. A new label and
  source need an entry of their own.
