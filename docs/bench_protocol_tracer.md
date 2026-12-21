# Bench protocol: tracer time course at the outlet of a gravity line

Written on 21.12.2026, before any measurement. On that date no run of this protocol exists.

Research tool. Nothing here is fit for clinical dosing decisions.

No fluid, set or cannula from this bench is used on a person. A peripheral cannula has a steel needle inside: take
it out before the run and put it into a sharps container.

## 1. Why

The model moves the drug through the tube in one of two ways (`docs/model.md`, section 7). No published time course
of a drug or tracer at the cannula outlet of a gravity line was found (`docs/validation.md`, "Parts of the model
with no validation data"). The only transport test so far is a pump-driven 2 m line without a drip chamber
(`docs/validation.md`, case 6). This protocol is experiment 5 of `docs/bench_experiments.md`, written out so that
the data can go straight into `validation/tracer_timecourse.py`.

Two experiments:

- **A, step-in.** The line holds plain carrier. The bag holds tracer. The outlet concentration is recorded until
  the bag is empty and the line has drained.
- **B, washout.** The line holds tracer. The bag holds plain carrier. The outlet concentration is recorded until
  it has fallen to the carrier level.

Rates: 10, 25 and 100 mL/h. At least two repeats of each.

Before the bench day, run the comparison script once in its demo mode. It shows the output you will get, and it
prints how far apart the two model curves are for a given rate:

```
.venv/Scripts/python validation/tracer_timecourse.py --demo --demo-rate 25
```

Everything the demo writes is synthetic, is labelled so, and goes to `out/tracer_demo/` only.

## 2. Tracer: the options

Three options were asked for. The first two are tracers. The third is a way of sampling that goes with either.

### 2.1 Table salt with a conductivity meter (chosen for the main series)

Needs: table salt without additives, one batch of carrier water for the whole day, a conductivity meter that
shows the temperature of the sample, small sample tubes with caps, a wash bottle.

Why it is chosen: the calibration is a set of mixtures made by weight, the reading is a number and not a colour,
and salt is not expected to stick to the tube. That last point is an assumption. The protocol checks it with a
mass balance (section 7.4).

What limits it:

- **Temperature.** Conductivity rises with temperature. The page "Frequently Asked Questions About Salinity",
  section "The effect of temperature", of the USDA Agricultural Research Service (opened on 21.12.2026) says:
  "Generally for most aqueous samples, a coefficient of 2.1% per degree Celcius is used in temperature
  compensation", with the formula CT = C25 [1 + 0.021 (T - 25)]. One degree is therefore about 2 percent of the
  reading. Read all samples and all calibration mixtures at one temperature, with the same setting of the meter.
  Note the setting.
- **Calibration curve.** The reading is not exactly proportional to the salt concentration. How far it bends in
  your range must be found on the bench (section 6). Do not use a formula from a book.
- **Density.** Salt makes the solution denser than the carrier. A density difference can mix the tube
  cross-section by buoyancy. That is what the plug mode of the model stands for (`docs/model.md`, section 7). The
  model file `src/infusionsim/fluids.py` gives 0.9 percent saline a density 1.0063 times that of water (derived
  there from Comesana 2003; I read the file, not the paper). So the salt concentration is itself an experimental
  factor. Record the density of both liquids (section 5.6).
- **Diffusivity.** The laminar mode needs the molecular diffusivity of the tracer. For NaCl in water at 25 degC it
  is about 1.5e-9 m2/s. Typical, to be checked: this number is from memory. A search result named Rard and Miller,
  Journal of Solution Chemistry, 1979, as a measurement; I did not open it. Look the value up, write the source
  into the setup file, and leave the field empty until you have it.
- **Sample volume.** A meter needs a minimum liquid volume to read. That volume is in the manual of your meter. I
  do not know it. If it is larger than a fraction, dilute each fraction by weight with a fixed amount of the same
  carrier and calibrate with mixtures diluted the same way.
- **Range.** Check that the meter covers the reading of the bag solution and resolves 1 percent of it.

Proposed concentrations (choices, not sourced values): main series with about 1 g of salt per litre of carrier,
which keeps the density difference small. One extra pair of runs with about 9 g per litre, which has a clear
density difference. Whether the small difference of the main series still mixes the tube is not known. Comparing
the two concentrations shows it.

### 2.2 Food dye with a phone camera or a cheap photometer

Needs: one food dye (note the maker and the E number), identical clear vials or cuvettes, a fixed white light
behind them, a phone on a stand with exposure and white balance locked, or a photometer with one wavelength.

What it adds: at a few milligrams per litre the dye does not change the density. It is the cleaner test of the
laminar idealisation. The front can also be filmed in the tube, which shows by eye whether the dye runs ahead in
the middle of the tube or sinks to one side.

What limits it:

- **A phone is not a photometer.** The picture is processed and the response is not linear. Calibrate with a
  dilution series that stands in the same picture as the samples, every time. Expect a larger uncertainty than
  with the conductivity meter. How large must be found from repeat pictures of the same vials.
- **Linear range.** Absorbance is proportional to concentration only when the solution is dilute enough. Choose
  the bag concentration so that the calibration over 0 to 1 is close to a straight line in your vial. Typical, to
  be checked on the bench: an absorbance of the bag solution below about 1.
- **Diffusivity.** I do not know the diffusivity of any food dye, and the repository has no sourced value for a
  dye (`docs/validation.md`, case 6, says the same for methylene blue). It must be looked up for the exact dye.
  Without it the laminar mode cannot be tested sharply with a dye. The plug mode does not need it.
- **Sticking.** A dye may stick to the tube wall or to the chamber. The mass balance and a washout that does not
  return to zero would show it.

### 2.3 Weighed fractions, measured later

This is the sampling method for both tracers when no small flow-through cell is at hand. The outlet drips into
numbered, pre-weighed tubes. Each tube is capped, weighed, and read later.

Needs: 30 to 40 capped tubes per run, a tube rack, a stopwatch or a clock with seconds, a second person at the
100 mL/h runs.

What limits it: each fraction gives one mean value over its volume (the script averages the model the same way),
the swap times are taken by hand, open tubes lose water by evaporation, and the work is long. What it gains: no
detector volume, all samples read at one temperature, and a sample can be read again.

Reading a probe inside the collecting vessel on the scale is not recommended. It gives the mean of everything
collected so far, the difference between two readings is noisy, and the probe disturbs the scale.

Salt could also be found by drying a fraction and weighing the residue. With a few milligrams of salt per
fraction this needs a balance that resolves 0.1 mg or better. It is not part of this protocol.

## 3. Equipment

- Gravity sets of one type and one lot: one per run series, and one spare to cut up for the geometry.
- Bags of carrier. Cannulas of one type. A stand.
- The precision scale with a data cable, logging one reading per second to a computer. A reference weight.
- A collecting vessel with a lid that has a small hole for the outlet.
- A tape measure, a caliper, a thermometer, a clock that the computer and the phone agree with.
- A drop counter on the chamber, if one is at hand.
- The tracer equipment of section 2.

## 4. How much fits into one day

The time of a run is set by the liquid volume of the line. The model line with its default geometry holds about
18 mL (the comparison script prints this number). Measure yours (section 5.2). The change at the outlet is over
after about two line volumes.

| Rate | Time for two line volumes of 18 mL |
|---|---|
| 100 mL/h | about 22 min |
| 25 mL/h | about 1.5 h |
| 10 mL/h | about 3.6 h |

Both experiments at three rates with two repeats are 12 passages and about 22 hours of running, plus the bags
running empty. That does not fit into one day on one line. What fits into one long day of about 10 hours, with
45 mL in each tracer bag (2.5 line volumes):

- Line 1, on the logging scale: 100 mL/h and 25 mL/h, experiments B and A in a chain (section 7.3), two repeats
  each. About 8 hours of running.
- Line 2, same lot, in parallel, by timed fractions: one chain B and A at 10 mL/h. About 8 hours. Without a
  second scale there is no one-per-second record for this line; the outlet mass comes from the weighed fractions.
- The second repeat at 10 mL/h needs a second day or a third line.

These times assume the target rate holds. A roller clamp lets the flow fall during a run, so allow more. The plan
is tight. If time runs out, drop the second repeat at 25 mL/h before anything else and say so.

Reading the fractions takes about as long again. Capped salt samples can be read the next morning. Weigh three
of them again before reading to see what evaporated.

## 5. What to record so that the model can be set up for the same run

Every item below has a field in `research/data/tracer_bench_template/setup_template.yaml`. Copy the template once
per run. Leave a field empty if you did not measure it. Do not type in a guess: the script then uses the model
default and says so in its output.

### 5.1 Set

Set type as printed, lot number, expiry date, drop factor in drops/mL.

### 5.2 Tube and priming volume

- **Tube length:** chamber outlet to the end of the tube, with the tape measure.
- **Inner diameter, by the mass of water per metre.** Cut a piece of about 1 m from the spare set. Measure its
  length L. Weigh it dry. Fill it with water without bubbles, wipe the outside, weigh it again. With m the mass
  of the water and rho its density: d = sqrt(4 m / (pi rho L)). Arithmetic for orientation: a 3.0 mm bore holds
  7.07 mL per metre. Do it three times. Record the raw mass per metre as well.
- **Priming volume of the whole set:** weigh the spare set dry before cutting it, prime it as in the run with
  the chamber at the level you will use, weigh it again. Mass difference over density is the liquid volume from
  spike to outlet tip. The comparison script prints the volume of the model line next to this number. If the two
  differ by more than 10 percent, the 50 percent level will differ for that reason alone.
- **Regulator position:** chamber outlet to the regulator, along the tube.
- **Tube path:** the height of the lowest point of the loop, and whether the tube hangs free, is coiled, or lies
  on a table. Take a photo. The model has two vertical legs and no horizontal run.

### 5.3 Drip chamber

Chamber volume (fill a spare chamber with water, by mass), chamber length from drip tip to outlet (caliper), the
fill level at the start in millimetres above the chamber outlet (mark it with a pen), and the liquid volume at
that level (by mass on the spare). The chamber pool is a well-mixed volume in the model. It spreads the front, so
its volume matters as much as the tube bore. Do not squeeze the chamber during a run.

### 5.4 Bag

Printed size. Mass of the full bag before spiking and of the same bag after the run. The liquid volume at the
start of the run is the mass difference over the density, minus what was taken out before the start. Height of
the liquid surface above the bag outlet. Whether the bag holds air that can follow the liquid.

### 5.5 Head

Height of the bag outlet above the floor and height of the outlet tip above the floor, with the tape measure.
The outlet tip stays in the air above the collecting vessel and touches nothing.

### 5.6 Cannula, regulator, room, fluid

- Cannula: gauge and length as printed, type and lot. Inner diameter only if the maker states it. Liquid volume
  of hub and connector, by mass, if you can.
- Regulator: type (roller clamp, pinch valve). Every time it is set or touched, with the time in the run and
  what was done. After the first setting, leave it alone.
- Room temperature at the start and at the end. The temperature of the bag liquid if you can measure it.
- Fluid: which carrier, from which batch. Density of the carrier and of the tracer solution: weigh the same
  filled volumetric flask or the same full syringe with each, three times.
- Tracer: what exactly, how much was weighed into how much carrier, diffusivity with its source or empty.

### 5.7 During the run

- **Timestamps.** One clock. t = 0 is the moment the clamp is opened. Write down the clock time of t = 0.
- **Scale:** one reading per second, with the computer time, in a raw file that is kept.
- **Drop times,** if a counter is present, in a raw file.
- **Fractions:** tube number, time of the swap to the next tube, tare mass, gross mass, reading. Or, for an
  inline cell: reading and time, and the liquid volume between the outlet tip and the cell.
- Anything that happened: a bubble, a touched tube, a missed swap.

## 6. Calibration of the tracer reading

Do this on the day, with the liquids of the day, before the first run. Repeat three points after the last run.

1. Take about 50 mL from the tracer bag and 200 mL of the carrier.
2. Make mixtures by weight with the tracer fractions 0, 0.02, 0.05, 0.10, 0.25, 0.50, 0.75, 0.90, 0.95, 0.98
   and 1. The fraction is the mass of bag solution over the total mass. The mass fraction and the volume
   fraction differ by less than the density difference of the two liquids, which you have measured.
3. Treat each mixture exactly like a fraction: same tube, same dilution, same waiting time, same temperature.
4. Read each mixture three times, with rinsing in between.
5. Fit a smooth curve of fraction against reading (a straight line if it fits, otherwise a quadratic). Keep the
   residuals. The curve turns a reading into c_rel directly. No absolute concentration is needed.
6. Make three more mixtures at 0.05, 0.50 and 0.95 without looking at the first set. Read them through the curve.
   Their errors are your check of the whole chain (section 8).

For the phone camera: the calibration vials stand in every picture.

## 7. Procedure

### 7.1 Preparation, once

1. Geometry of section 5 on the spare set.
2. Solutions. Mix the tracer bag well: turn it over 20 times. Take the reference sample from the bag itself.
3. Calibration of section 6.
4. Scale check: reference weight, ten repeat weighings of one tube.
5. Evaporation blank: the collecting vessel with 20 mL of water on the scale for 30 minutes, lid as in the run.
6. Fill in the setup file as far as it is known.

### 7.2 Experiment A, step-in

1. Hang a bag of plain carrier. Prime the whole line with it. Set the chamber level to the mark. Remove all
   bubbles. Close the clamp.
2. Take the spike out of the carrier bag and put it into the weighed tracer bag. Hang the bag at the recorded
   height. Do not squeeze the chamber. If air got into the spike, note it.
3. Put the outlet tip over the first tube or over the collecting vessel. Start the scale log.
4. Open the clamp. This is t = 0. Set the target drop rate (drops per minute = rate in mL/h times drop factor
   over 60). Note when the setting was finished. Do not touch the regulator again.
5. Sample by volume. With V_L the priming volume of the set:
   - from 0 to 0.35 V_L: fractions of about 2 mL;
   - from 0.35 V_L to 1.7 V_L: fractions of about 1 mL, or 0.5 mL if the meter allows it;
   - from 1.7 V_L to 2.5 V_L: fractions of about 2 mL;
   - after that: one fraction of about 2 mL for every 10 mL, the rest into the collecting vessel on the scale.

   The bounds 0.35 and 1.7 come from the model with its default geometry: in laminar flow the middle of the tube
   moves at twice the mean speed, so nothing can arrive before half the tube volume has passed, and both modes
   are above 95 percent by 1.6 line volumes in the model runs. This is a model prediction, not a measurement. If
   the reading starts to move earlier, switch to small fractions at once.
6. Go on until the bag is empty and no more drops leave the outlet. Take fractions of about 1 mL while the line
   drains. Note the time at which the bag ran empty and where the air stopped in the tube.
7. Note the end time and the room temperature. Weigh the bag. Drain what is left in the set into a tube, weigh
   it and read it.

### 7.3 Experiment B, washout, and the chain B then A

1. Fill the line with tracer: prime it from the tracer bag, or take a line at the end of a step-in whose last
   three fractions read above 0.98. Close the clamp.
2. Move the spike to a weighed bag of plain carrier. Do not squeeze the chamber.
3. Start as in 7.2, steps 3 and 4. Sample as in step 5.
4. Stop when three fractions in a row read below 0.01, or when the bag is empty. Close the clamp.

Chain to save time: run B first. When B has ended, close the clamp, move the spike to the tracer bag and run A on
the same line until the bag is empty and the line has drained. A tracer bag with about 45 mL (2.5 line volumes)
is enough for A; draw the rest out with a syringe before weighing the bag. Each
part is its own run with its own setup file and its own t = 0. Write into the notes that the run was part of a
chain and what the last reading of the part before was.

### 7.4 After each run

1. Compute the outlet volume of each fraction from its mass and the density.
2. Compute c_rel and u_c_rel for each row (sections 6 and 8).
3. Mass balance: the sum of c_rel times fraction volume, plus what was drained from the set, against what left
   the bag. A gap of more than a few percent means a lost fraction, a calibration error, or tracer on the wall.
   Write the number into the notes.
4. Fill in `run_template.csv` (a copy) and the rest of the setup file. Save both, with the raw files, in a new
   folder under `research/data/`, with a README. Not in the template folder.
5. Run the comparison:

   ```
   .venv/Scripts/python validation/tracer_timecourse.py <run>.yaml <run>.csv --plot out/tracer/<run>.png --json out/tracer/<run>.json
   ```

6. When all runs are in: `--combine out/tracer/*.json` prints the rate dependence.

## 8. Uncertainty of each measured quantity and how to estimate it

State a standard uncertainty (one standard deviation) for each. Where a number is given below it is typical, to
be checked, unless a source is named.

| Quantity | Main causes | How to estimate it on the bench |
|---|---|---|
| Time of a row | clock offset, reaction time at a swap | Compare the clocks at the start and the end. Take 2 s for a swap by hand unless you measured it on video. |
| Outlet mass, scale log | resolution, drift, draughts, evaporation, the drop hanging at the tip | Ten repeat weighings of a reference weight. The 30 minute blank gives evaporation in g/h; at 10 mL/h compare it with the flow. One drop at the tip is the step size. |
| Fraction mass | tare, evaporation between capping and weighing, liquid on the tube rim | Weigh three capped fractions again after the waiting time. |
| Outlet volume | mass and density | Density from three weighings of one known volume. The density changes from carrier to tracer solution during the run; use the carrier density and state the difference as a bound. |
| Tracer reading | repeatability, temperature, carry-over | Three readings per sample with rinsing. Temperature of each reading; for conductivity about 2 percent per degree (USDA ARS page quoted in section 2.1). |
| c_rel | reading, calibration curve, the two ends of the scale, dilution | The three blind mixtures of section 6: their errors at 0.05, 0.50 and 0.95 are the uncertainty there. Take the larger of that error and the spread of the three readings. Interpolate between the levels for the rows in between. Never write zero. |
| The ends of the scale | drift of the meter, the bag not fully mixed | Read the carrier and the bag sample before and after each run. The 95 percent level depends directly on the upper end. |
| Tube inner diameter | mass, length, bubbles, water left in the dry piece | u(d)/d = 0.5 sqrt((u(m)/m)^2 + (u(L)/L)^2), and the spread of the three fillings. |
| Tube length, heights | tape, sag | 2 mm for a length on the table, 5 mm for a height. |
| Chamber pool volume | level reading, meniscus | Level to 1 mm, times the chamber volume per millimetre from your own chamber volume and length. |
| Priming volume | drops left in the dry set, bubbles | Prime and weigh the spare set three times. |
| Bag volume | scale, liquid left in the bag and the port | Weigh the bag after the run with what is left in it. |
| Temperature | thermometer, the liquid may differ from the room | Thermometer resolution; note both if the bag was stored elsewhere. |
| Flow | regulator creep, head falling as the bag empties | Slope of the scale log over 5 minute windows. Report the first and the last window. |
| Everything together | | The two repeats. If the outlet volumes at 5, 50 and 95 percent differ between two repeats by more than 10 percent, the experiment cannot apply the criterion of the script. Say so. |

Write the method you used for u_c_rel into the setup file (`measurement.u_c_rel_method`).

## 9. What this experiment can and cannot decide

The model treats the tube in one of two ways and makes no claim about which is right. It reports both as a
bracket (`docs/model.md`, section 7 and section 18, item 5).

- **Laminar with molecular diffusion.** The liquid in the middle of the tube moves at twice the mean speed and
  the liquid at the wall stands still. Only molecular diffusion moves tracer across the tube. The first tracer
  then arrives at the outlet earlier than in plug mode, and earlier still at a higher rate.
- **Plug.** The cross-section is fully mixed at every position. The curve against outlet volume is then the same
  at every rate.

### What it can decide

- Whether the measured curve against outlet volume, for this set at these rates, is matched by the laminar mode,
  by the plug mode, by both or by neither. The criterion is in the docstring of
  `validation/tracer_timecourse.py`. It was fixed on 21.12.2026, before any measurement.
- Whether the first arrival of the tracer depends on the rate. In the model this is the clearest difference
  between the two modes. It needs runs at the lowest and the highest rate.
- Whether a density difference changes the curve (the two salt concentrations, or salt against dye). If the
  denser tracer behaves like plug and the dye like laminar, the reading of the plug mode as buoyancy mixing has
  support. If both behave the same, it has none from this bench.
- Whether the liquid volume of the model line is right. The 50 percent level is set mostly by that volume in
  both modes. The model line is known to hold more than the stated volumes of several sets
  (`docs/validation.md`, case 7).
- Whether the chamber pool behaves as a well-mixed volume. The tail of both curves is set by it.
- How much carrier a flush needs to bring the outlet to 5 percent, for this set.
- If neither mode matches: that the bracket does not hold for this set. A layer that stays behind in a
  horizontal run is one known candidate (`docs/model.md`, section 18, item 5).

### What it cannot decide

- **Drug sorption.** Salt and dye are not a drug. Whether a drug is taken up by the tube wall is not tested. The
  wall uptake of the model stays without data.
- **A drug's own diffusivity, density and viscosity.** A larger molecule diffuses more slowly than salt. The
  result for the laminar mode does not carry over to it without a new run of the model, and that run is again
  unchecked.
- **Infiltration.** The outlet is open to the air. Nothing is learned about a cannula that has left the vein.
- **The patient.** No venous pressure, no movement, no crying, no arm position, no mixing in the vein, and
  nothing about what the drug does in the body.
- **The flow model.** The script runs the model at the measured mean flow. Creep, the drop volume and the
  hydraulics are not tested here.
- **Other sets.** One set type and one lot. Filters, Y-sites and extension sets only if they were on the line.
- **Unmixed bags.** The bag is mixed on purpose.
- **Rates where the two modes lie close together.** The model itself predicts that the two curves are close at
  10 mL/h for a tracer that diffuses as fast as salt (with the unchecked diffusivity of section 2.1), and further
  apart at 100 mL/h. The script prints for each run whether the two model
  curves differ by more than twice the stated uncertainty. If they do not, the run cannot choose between them,
  whatever the two verdicts say.
- **Fitness for clinical use.** A passed comparison on a bench with salt water does not make any number of the
  model fit for a dosing decision.

## 10. Sources opened for this protocol

- USDA Agricultural Research Service, Agricultural Water Efficiency and Salinity Research Unit, "Frequently Asked
  Questions About Salinity", page 7, section "The effect of temperature". Opened on 21.12.2026 at
  `https://www.ars.usda.gov/pacific-west-area/riverside-ca/agricultural-water-efficiency-and-salinity-research-unit/docs/about/frequently-asked-questions-about-salinity/page-7/`.
  Read: the sentence and the formula quoted in section 2.1. The page does not name the salt.
- Files of this repository: `docs/model.md`, `docs/validation.md`, `docs/bench_experiments.md`,
  `src/infusionsim/fluids.py`, `src/infusionsim/data/params_base.yaml`.

Not opened, so every number tied to them is marked "typical, to be checked": any source for the diffusivity of
NaCl or of a dye, any conductivity table of NaCl solutions, any manual of a conductivity meter, any data sheet of
a cannula or a set.
