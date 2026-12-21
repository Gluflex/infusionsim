# Validation of the infusion line model

Written 21.12.2026. Scripts: `validation/` (run everything with
`.venv/Scripts/python validation/run_all.py` from the repository root, about 4 minutes).
Numbers: `validation/results/<case>.json`. Figures:
`docs/figures/<case>.png`.

This is a research model. Nothing in this document shows that it is fit for clinical dosing decisions, and it is not.

How to read this document:

- CALIBRATION means a model parameter was fitted to that data. Agreement there only shows the fit worked.
- VALIDATION means the data were not used for any fit. Even then the data are thin (see "what limits the comparison" in
  every case). Several cases use values read from figures, one run, or abstracts.
- Verdict words: agrees, partly, fails. The criterion for each case is written in the script docstring and repeated
  below before the result. The criteria were fixed before the numbers of that script were looked at. No model
  parameter was changed to make a case pass.

## Summary table

| # | Case | Type | Data (read level) | Verdict | Key numbers |
|---|---|---|---|---|---|
| 1a | Creep amplitude, roller clamp, fit reproduced | CALIBRATION | Donders 2021 Fig 84, 4 runs (extraction from PDF vector graphics) | agrees | full line model 0.0518, analytic 0.0508, scratch fit 0.051; single runs 0.043 to 0.060 |
| 1b | Same, first 5 min (not in the fit) | CALIBRATION data, not fitted | same | agrees | RMS 0.014 in Q/Q(5 min), minutes 1 to 4 |
| 1c | Creep amplitude, steel 14 mm pincher, fit reproduced | CALIBRATION | Donders 2021 Fig 27, 4 runs | agrees | 0.103 against 0.104 in the overlay file; single runs 0.093 to 0.114 |
| 1d | Same, first 5 min | CALIBRATION data, not fitted | same | fails | RMS 0.061; model starts at 1.62 x Q(5 min), data 1.17 to 1.26 |
| 2 | 6 h roller clamp run at 21 mL/h | VALIDATION (N = 1) | Donders 2021 Fig 43 (extraction), Fig 44 labels, Simon 2011 abstract | partly (both reset rules) | shape within 0.057 of Q/Q(5 min); absolute flow 12 % to 21 % off; Simon 1 h loss 33.6 % against 28.5 % |
| 3 | Drop volume law | CALIBRATION (Horiuchi, Leetang, Rev-B); VALIDATION (Oh 2025) | tables, figure readings, whole-run values | agrees (Oh 2025) | 116 of 120 points inside the 95 % band; the band is +-9.8 % wide, so the test is weak |
| 4 | Chamber to outlet coupling, Rev-B runs 02, 03, 05 | VALIDATION of volume conservation; consistency check for `drop_cv` | Rev-B derived numbers (own bench data) | agrees | 6 of 6 window CVs within a factor 1.5 of observed |
| 5 | Viscosity, regulator set for saline | VALIDATION | Ko 2022 Table 1 (full text) | fails | 7 of 12 rows within 5 %, 8 of 12 within 10 %; albumin 31 % off, hetastarch at 250 mL/h 15 % off |
| 6 | Dye flush, 2 m / 2 mL line | VALIDATION | Doesburg 2020 Table 1 (full text) | laminar mode fails, plug mode agrees | laminar 4.55 to 5.93 mL and rate dependent (+19 to +23 %); plug 4.05 mL, rate independent; data 3.57 to 3.93 mL |
| 7 | Set volumes | VALIDATION (arithmetic) | Bolla 2020, Donders 2021 App. B, BD pages | fails | model holds +53 % (180 cm) and +34 % (235 cm) more than measured; tube only +12 % and +5 % |
| 8 | Volumetric pump: occlusion alarm times, bolus, short-term flow | CALIBRATION (3 alarm times, 2 min window); VALIDATION (18 alarm times, longer windows) | three pump manuals, tables and figure readings | alarm times partly; flow spread inside the spread of the pumps | alarm time model / manual 0.69 to 1.85, median 1.11, 12 of 18 within 30 % |

## Parts of the model with no validation data

No data were found for these, so nothing in this document tests them:

- drug time course at the outlet of a gravity line (case 6 tests the transport on a pump-driven 2 m line without drip
  chamber and without drug sorption, nothing else);
- tubing compliance;
- cannula pressure and flow at drip rates;
- venous pressure events in children and their effect on flow;
- end-of-bag drainage and air passing the regulator;
- drop volume for drug solutions, against tilt, or against temperature (the temperature coefficient
  `drop_temp_coeff` is a textbook value from memory, and only a 20 to 24 degC spread is in the data);
- pinch valve creep on a second dataset (the pinch amplitude 0.104 comes from Figure 27 and has no independent test);
- unmixed bags (one measured concentration only, Hoehne 2015, `research/notes/B_problem_size.md`).

Also without independent data: the 1000 min creep term (the calibration runs last 55 to 60 min; the 6 h run in case 2 is
the only longer record and is one run), the quasi-steady chamber and capillary pressure terms (`p_cap_Pa`,
`p_cap_ripple_Pa`), and the chamber and pool volumes.

---

## Case 1: creep amplitude (CALIBRATION)

Script: `validation/creep_calibration.py`. Result:
`validation/results/creep_calibration.json`. Figure: `figures/creep_calibration.png`.

![creep calibration](figures/creep_calibration.png)

Data and read level: `research/data/dropadjust_thesis/creep_timecourses.csv`. This file and the raster reading of
Figure 43 used in case 2 are not in the public repository, because the thesis has no open licence
(`research/data/dropadjust_thesis/README.md`). Without them the scripts of cases 1 and 2 stop with a message, and
`validation/run_all.py` lists the two cases as skipped. The results and figures shown here were made with the
files on 21.12.2026.
Flow curves extracted from the vector graphics of Donders (2021) (MSc thesis, TU Delft), stream L, 21.12.2026. The curves
are derivatives of a tenth-order polynomial fit of a scale signal, so the first and last minutes can ring (README in the
same folder). Roller clamp: Figure 84, 4 runs, 100 mL/h start. Steel 14 mm pincher: Figure 27, 4 runs (the plastic wheel
of the same figure is fitted as well).

What was compared: Q(t) / Q(5 min), fitted from minute 5 to 55 (to minute 49 for Figure 27, which ends there), one
amplitude `a` for the four terms of time constants 1, 10, 100 and 1000 min. Model: the full line model
(`GravityLine`) in the thesis bench: water 21 degC, reservoir surface 1.87 m above the free tube end, 1.5 m of 3.0 mm
tube, no cannula, atmospheric outlet, constant reservoir level, regulator set to the first flow value of each run with
fresh creep states. The analytic relation (flow proportional to gap cubed) was fitted as well.

Criteria before the result: the fit counts as reproduced if |a (full model) - reference| is at most 0.002 (roller clamp,
reference 0.051 from a scratch fit that is not part of the repository) or 0.004
(steel, reference 0.104 from `src/infusionsim/data/overlay_pinch_valve.yaml`), and the
full model and the analytic relation differ by at most 0.5 % of Q/Q(5 min). First 5 minutes: RMS of
(model - data) over minutes 1 to 4 and four runs, agrees at 0.03 or less, partly at 0.06 or less, fails above.

Result (all from `creep_calibration.json`):

| | amplitude, full line model | analytic | reference | single runs (full model) | RMS in fit window | full vs analytic | RMS minutes 1 to 4 |
|---|---|---|---|---|---|---|---|
| roller clamp | 0.0518 | 0.0508 | 0.051 | 0.043 to 0.060 | 0.019 | 0.34 % | 0.014 |
| steel 14 mm | 0.1030 | 0.1040 | 0.104 | 0.093 to 0.114 | 0.022 | 0.42 % | 0.061 |
| plastic 14 mm (extra) | 0.1410 | 0.1403 | 0.140 (YAML note) | 0.130 to 0.148 | 0.021 | 0.29 % | 0.073 |

Verdicts: the fit is reproduced for the roller clamp and for the steel pincher (agrees). The analytic relation is
equivalent to the full line model to 0.4 % because the regulator carries more than 99 % of the resistance at 100 mL/h
(the tube and the spike add less than 1 %). The first 5 minutes of the roller clamp agree (the 1 min term is
compatible with the data there). The first 5 minutes of the steel pincher fail: the model starts at 1.62 x Q(5 min)
while the four runs start at 1.17 to 1.26, a bias of +0.037. The same holds for the plastic wheel (0.073).
At minute 0 even the roller clamp model sits above the data (1.26 against 1.14 to 1.23). The first minutes of the data
include the manual setting of the clamp and the polynomial end effect, so this cannot be separated from a model error.

What limits the comparison: one amplitude is fitted to 4 runs of one bench, the time origin of the creep in the
real runs is not known (the model starts it at t = 0 of each curve), the 1000 min term is not constrained by 60 min
runs, single-run values scatter by +-17 % for the roller clamp, and the 100 mL/h level is the only flow level used.
The sensitivity to the flow level (100 mL/h against each run's own first value) is 0.0015 in Q/Q(5 min).

## Case 2: 6 h roller clamp run (VALIDATION, one run)

Script: `validation/creep_validation_6h.py`. Result:
`validation/results/creep_validation_6h.json`. Figure: `figures/creep_validation_6h.png`.

![6 h run](figures/creep_validation_6h.png)

Data: Figure 43 of Donders (2021) in `research/data/dropadjust_thesis/creep_timecourses.csv`
(extraction, 5 min grid, one run), checked against the independent raster reading
`research/data/donders_2021_tudelft/fig43_21mLh_6h_digitised.csv` (largest difference
0.08 mL/h). Printed mean errors: `research/data/dropadjust_thesis/printed_accuracy_errors.csv`.
Simon 2011: `research/data/abstract_only_facts/abstract_only_facts.csv`, abstract only
(paywalled, the paper was not read).

Protocol simulated: clamp set to 21 mL/h at t = -15 min, set again to 21 mL/h at t = 0, 6 h recorded, amplitude 0.051
(not refitted). The data start at 18.99 mL/h at t = 0 although 21 mL/h was set (thesis README), so the absolute flow of
the model starts 10 % above the data.

Criteria before the result:

- relative: D_rel = largest |model - data| of Q/Q(5 min) over t = 10 to 355 min;
- absolute: D_abs = largest |Q model / Q data - 1| over t = 0 to 355 min;
- agrees if D_rel is at most 0.05 and D_abs at most 0.10; partly if D_rel is at most 0.10; fails otherwise;
- Simon 2011: model flow loss in the first hour of a freshly set clamp (thesis bench, 100 mL/h) against the reported
  "as much as 28.5 %" (abstract): agrees within 5 percentage points, partly within 10, fails beyond;
- mean errors with the thesis definition (mean over the window of |Q(t) - Q(0)| / Q(0), confirmed in
  `research/data/dropadjust_thesis/README.md`): reported, no verdict.

Result (`creep_validation_6h.json`):

| | Q(0) mL/h | Q(5 min) mL/h | Q(355)/Q(5) | D_rel | D_abs | 6 h mean error | hour 1 mean error | verdict |
|---|---|---|---|---|---|---|---|---|
| data (extraction) | 18.99 | 17.62 | 0.771 | | | 23.2 % (printed 23.2 %) | 15.7 % (printed 15.2 %) | |
| model, creep history kept | 20.99 | 20.10 | 0.800 | 0.057 | 0.214 | 18.1 % | 9.1 % | partly |
| model, creep started afresh | 20.91 | 16.68 | 0.729 | 0.058 | 0.121 | 36.9 % | 27.0 % | partly |

Both rules are partly. Details:

- History kept follows the data in the first minutes (Q(0)/Q(5 min) 1.04 against 1.08 in the data) but decays too
  slowly from minute 5 to 60 (model minus data up to +0.057 in Q/Q(5 min)). From minute 5 on it is 14 to 21 % above the
  data in absolute flow (about 10 % of it is the 21 against 18.99 mL/h offset at the start; scaled to the data's first
  value the largest difference is still 0.099).
- Creep started afresh follows the data within 0.022 from minute 5 to 60 but falls too fast in the first 5 minutes
  (Q(0)/Q(5 min) 1.25 against 1.08) and ends too low (-0.055 at 240 min, ratio 0.729 against 0.771).
- The data lie between the two rules: a partial reset. One run cannot tell which rule is right in general.
- The thesis definition gives 18.1 % (history kept) and 36.9 % (afresh) for 6 h against the printed 23.2 %. These depend on
  the model starting at the set value 21 mL/h while the data start at 18.99 mL/h.
- Simon 2011 (abstract only): the model loses 33.6 % in the first hour against "as much as 28.5 %" (5.1 points more:
  partly). 79 % of the model loss happens in the first 15 min, which is in line with the abstract's "the maximum creep
  effect happens during the first 15 min". The abstract gives no head, clamp setting or equations, and its bag drained
  over the hour (250 mL), so the numbers are not like for like.
- 60 min mean error: the model gives 28.3 % against the printed 27.3, 21.8, 22.7 and 22.2 % (Figure 42, mean 23.5 %).
  Figure 42 shows the same runs as Figure 84, which were used in the fit of case 1, so this is not a validation. The
  model is higher because its first minutes decay faster than the data (see case 1).

The choice between the two reset rules was looked at after seeing this run. The better-looking rule is therefore not
an independent result, and the YAML default `reset_creep_on_check = 1` (afresh) was neither changed nor supported by it.

What limits the comparison: one run per device, a polynomial derivative with a possible artefact at t = 100 to 250 min
(thesis README), a 10 % unexplained offset of the first flow value from the set value, an unknown real time origin, and a
Simon abstract without conditions.

## Case 3: drop volume law (CALIBRATION and VALIDATION)

Script: `validation/drop_volume.py`. Result:
`validation/results/drop_volume.json`. Figure: `figures/drop_volume.png`.

![drop volume](figures/drop_volume.png)

Data and read level:

- Horiuchi 2020 (calibration): Table 2 (20 drops/mL, JMS) and three values from the results text, as quoted in
  `research/notes/B_problem_size.md` (full text read by stream B). Water, 21 to 25 degC.
- Leetang 2013 (calibration): `research/data/leetang_2013_imeko_drop_volume/fig3_fig4_drop_volume_vs_flow_read_by_eye.csv`,
  three 20 drops/mL sets, read from a figure by eye (about +-0.5 uL).
- Rev-B (calibration): `research/data/revb_bench/run_summary.csv`, whole-run mass per
  counted chamber drop with UART gaps filled; run 04 is exploratory and is shown but not counted.
- Oh 2025 (validation): `research/data/oh_2025_drop_weight/oh2025_suppl_tables_7_8_9_mass_of_100_drops.csv`,
  120 points (3 dial sets, 2 trials, 3 residual bag volumes, 6 to 7 dial settings), mass of 100 drops with 0.1 g
  resolution (1 mg, about 2 % of a drop), converted with the model's saline density at 24 degC (1.0035 g/mL; the
  paper's own density is not given). The dial setting is used as the flow.

Model law: V(q, T) = `drop_vol_uL` x (1 + `drop_rate_slope` x (q / 100 mL/h - 0.5)) x (1 + `drop_temp_coeff` x (T - 22)),
with `sigma_rel` = 1. The 95 % band is the 2.5 to 97.5 percentile of 40,000 draws from the distributions of the three
parameters in `src/infusionsim/data/params_base.yaml`. The drop-to-drop scatter
`drop_cv` is left out because all data are averages over 100 or more drops. A run of the simulator at 25, 100 and 250
mL/h gives mean drop volumes of 51.48, 51.59 and 51.73 uL against the formula 51.46, 51.58 and 51.81 uL, so the
code follows the law.

Criterion before the result (Oh 2025): fraction of the 120 points inside the band, agrees at 0.90 or more, partly at 0.70
or more.

Result:

| Set | Type | Points inside band | Mean data (uL) | Mean model (uL) | Difference |
|---|---|---|---|---|---|
| Horiuchi Table 2 | CALIBRATION | 7 of 7 | 50.24 | 51.62 | -2.7 % |
| Horiuchi text values | CALIBRATION | 3 of 3 | 50.47 | 51.68 | -2.4 % |
| Leetang sets 1, 2, 3 | CALIBRATION | 3 of 3 each | 52.77, 52.57, 51.27 | 51.88 | +1.7, +1.3, -1.2 % |
| Rev-B runs 01, 02, 03, 05 | CALIBRATION | 4 of 4 | 54.03 | 51.57 | +4.8 % |
| Rev-B run 04 (not counted) | exploratory | 0 of 1 | 58.41 | 51.52 | +13.4 % |
| Oh 2025, all | VALIDATION | 116 of 120 (0.97) | 52.18 | 51.48 | +1.4 % |

Verdict for Oh 2025: agrees (0.97 of the points inside the band). Additional numbers without a verdict:

- Set means of Oh 2025: A 48.9 uL (38 of 42 inside), B 53.5 uL (42 of 42), C 54.5 uL (36 of 36). The three sets are three
  independent draws, so the coverage is mostly a statement about three set means against a band of +-9.8 % of the mean,
  which is as wide as the ISO 8536-4 tolerance of +-10 %. The test can fail only for a set that lies outside about
  +-10 % of the model mean, that is, a set that breaks the ISO tolerance.
- Rate dependence: within the 18 curves of Oh 2025 (3 sets x 6) the relative slope is 0.0 to +5.5 % per 100 mL/h
  (mean +2.5 %), all curves but one positive. The model slope is N(0.003, 0.02): 2 of the 18 curves lie outside its
  95 % interval, and the central value 0.003 is below almost all of them. The calibration data (Horiuchi +0.029) agree
  with Oh 2025 here, the three Leetang sets (-0.018, -0.009, +0.010) do not.
- Residual bag volume 100 mL against 900 mL lowers the drop volume by 0.7 to 1.7 % (sets B, A and C); the model has no
  such effect.
- Rev-B: the four counted runs lie 0.4 to 8 % above the model mean (mean +4.8 %); the parameter source note in params_base.yaml names only
  run 05 (51.8 uL) from Rev-B, while runs 01 to 03 (52.9 to 55.8 uL) were available.

What limits the comparison: the sets are few and differ from each other by more than the model's rate effect, the dial
setting differs from the actual flow by 7 to 19 % (Table 4 of Oh 2025, `oh2025_table2_table4_mape_by_dial_setting.csv`), the
Oh sets are dial regulators and 80 to 300 mL/h only, water or saline only, 100-drop averages, and temperature was
24 degC (the temperature term of the model has no data).

## Case 4: chamber drops against outlet volume, Rev-B runs 02, 03, 05 (VALIDATION of volume conservation)

Script: `validation/revb_coupling.py`. Result:
`validation/results/revb_coupling.json`. Figure: `figures/revb_coupling.png`.

![Rev-B coupling](figures/revb_coupling.png)

Data: derived numbers of the own Rev-B bench, `research/data/revb_bench/run_summary.csv`,
`window_stats.csv` and `quantisation_expectation.csv` (computed from the raw files by stream L, 21.12.2026). Limits stated
in `research/notes/L_local_data.md`: a free drip outlet on a balance, one 20 drops/mL
set, an unknown clock offset of tens of seconds between the drop file and the scale file, tubing and head not recorded.
The data can show no coupling variability below the quantisation floor (about 1 % at 60 s and 0.3 % at 300 s) and say
nothing about lag or damping between the chamber and the outlet.

Model set-up: base values for everything not recorded (tubing 2.2 m, 3.0 mm; head 0.91 m; chamber 10 mL with 4 mL pool;
base creep), water at 22 degC (assumed), no cannula, atmospheric outlet. The regulator is set so that the mean flow over
the 600 s run equals the scale flow (120.1, 64.0 and 47.7 mL/h). The simulated outlet volume is cut into outlet drops of the
median step mass of the run (39.55, 41.98, 39.86 mg, scattered by the step SD, random phase); the chamber drops are those
of the model. Window method as in stream L: 60 s and 300 s, sliding 10 s. 20 seeds.

Part of the result depends on `drop_cv`, which was taken from the Rev-B interval CV (2.3 to 3.6 %), and the outlet drop mass
comes from the same runs. So this is a consistency check for those two parts. What is not fitted is the conservation of
volume between the chamber and the outlet and the quantisation by outlet drops.

Criterion before the result: for 3 runs x 2 window lengths, the model CV (mean over seeds) lies within a factor 1.5 of the
observed CV; agrees for 6 of 6, partly for at least 4 of 6.

| Run | Window | Mean obs (uL) | Mean model (uL) | CV obs | CV floor (data) | CV model (5 to 95 % of seeds) |
|---|---|---|---|---|---|---|
| V50_02 | 60 s | 55.17 | 51.62 | 1.71 % | 1.58 % | 1.40 % (1.13 to 1.59) |
| V50_02 | 300 s | 55.06 | 51.61 | 0.36 % | 0.33 % | 0.30 % (0.24 to 0.37) |
| V50_03 | 60 s | 52.93 | 51.61 | 2.47 % | 3.02 % | 2.64 % (2.35 to 2.98) |
| V50_03 | 300 s | 52.81 | 51.54 | 0.48 % | 0.44 % | 0.54 % (0.43 to 0.61) |
| V50_05 | 60 s | 52.22 | 51.58 | 2.67 % | 3.13 % | 3.53 % (2.98 to 4.20) |
| V50_05 | 300 s | 52.18 | 51.51 | 0.69 % | 0.70 % | 0.72 % (0.62 to 0.87) |

Verdict: agrees (6 of 6 within a factor 1.5; run 05 at 60 s is the nearest to the limit, 1.32 times). The liquid volume
bookkeeping closes to 1e-9 of the delivered volume in all runs (`liquid_volume()` start against end), so volume is
conserved in the code. The model mean per chamber drop is its own drop volume (51.6 uL) and sits 1 to 6 % below the observed
means; the model has about 387 chamber drops in the 120 mL/h run against the 339 counted.

What limits the comparison: the agreement is mostly the quantisation by the outlet drop (the model has no lag or damping
between chamber and outlet, so the ratio of volume to drops is fixed by conservation); the observed CV has 46 overlapping
windows per run, so it is uncertain by 20 % or more; run 05 uses a balance logged at 2 timestamps per second.

## Case 5: viscosity, regulator set for saline (VALIDATION)

Script: `validation/viscosity_ko2022.py`. Result:
`validation/results/viscosity_ko2022.json`. Figure: `figures/viscosity_ko2022.png`.

![viscosity](figures/viscosity_ko2022.png)

Data: Ko et al. 2022, Table 1, `research/data/ko_2022_viscosity_iifr/ko2022_table1_viscosity_vs_flow.csv`
(full text read by stream C2, table checked against a second read). One dial-type regulator (Infu-Green Plus), container
100 cm above the tube end, 6 min per trial, n = 5 per row, presets 20, 100 and 250 mL/h, viscosity at 20 degC and
200 1/s. Fluids: 0.9 % NaCl (1.07 mPa s), Hartmann, a plasma solution, 6 % hetastarch (2.77), 5 % albumin (1.86).

What was done: the roller-clamp slit is set (`set_flow`) so that the saline flow equals the measured saline flow at that
preset, then `visc_rel` is set to the measured viscosity ratio at the same gap, and the 6 min mean flow is compared with the
measured ratio Q(fluid) / Q(saline). Creep off, fluid density kept at saline, tube 2.2 m (not in the paper), no cannula.

Where the model's regulator differs: a rigid slit with R proportional to viscosity / gap cubed, so the flow ratio equals 1 /
viscosity ratio (the model gives exactly that, 0.386 for hetastarch and 0.575 for albumin). A dial regulator is a long channel
or orifice. The model contains no flow dependence of the regulator resistance on anything but viscosity.

Criterion before the result: per row a hit if the model ratio is within 5 % of the measured ratio (the 5 % is the accuracy
Ko required of each regulator with saline), a near hit within 10 %. 12 rows. agrees at 11 or more hits, partly at 9 or more
rows within 10 %, fails otherwise.

| Fluid | Preset (mL/h) | Viscosity ratio | Measured ratio (+- SE) | Model | Deviation |
|---|---|---|---|---|---|
| Hartmann | 20 / 100 / 250 | 1.047 | 0.934 / 1.017 / 0.992 | 0.955 | +2.3 / -6.0 / -3.7 % |
| Plasma solution A | 20 / 100 / 250 | 1.028 | 0.992 / 0.994 / 0.980 | 0.973 | -1.9 / -2.2 / -0.7 % |
| 6 % hetastarch | 20 / 100 / 250 | 2.589 | 0.402 / 0.396 / 0.452 | 0.386 | -4.0 / -2.4 / -14.6 % |
| 5 % albumin | 20 / 100 / 250 | 1.738 | 0.823 / 0.842 / 0.833 | 0.575 | -30.1 / -31.7 / -31.0 % |

Standard errors of the measured ratios are 0.004 to 0.016 (all in the JSON). Result: 7 of 12 rows within 5 %, 8 of 12
within 10 %. Verdict: fails.

Reading: the two fluids close to saline are met. Hetastarch at 20 and 100 mL/h is met, but at 250 mL/h it flows 12 % faster
than 1 / viscosity predicts, ratio 0.452 against 0.386 (the authors saw this too, README of the data folder). The 5 % albumin solution flows at 82 to 84 % of the
saline flow although its viscosity ratio is 1.74. No viscous-linear regulator can reproduce that, whatever its geometry,
so either the regulator is not a laminar resistor for this fluid or the viscosity value measured at 20 degC and 200 1/s does
not hold in the flow test (the room temperature of the flow test is not stated). Both are possible and the data cannot
separate them. A regulator with a part of its resistance independent of viscosity (orifice losses) would explain the
hetastarch deviation at 250 mL/h in direction; the model has no such term.

What limits the comparison: one regulator type that is not a roller clamp, a head of 1.0 m, tube length and temperature unknown,
the viscometer shear rate of 200 1/s for fluids that may not be Newtonian, density differences ignored (hetastarch density
is not in the data folder), and n = 5 per row.

## Case 6: flush of a dye-filled line (VALIDATION of the transport)

Script: `validation/flush_doesburg2020.py`. Result:
`validation/results/flush_doesburg2020.json`. Figure: `figures/flush_doesburg2020.png`.

![flush](figures/flush_doesburg2020.png)

Data: Doesburg et al. 2020, Table 1, `research/data/separator_fluid_2020/table1_flush_volume_part1.csv`
(full text from PubMed Central read by stream C1, 21.12.2026). A 2 m, 2 mL, 6 French line filled with methylene blue,
flushed by syringe pump at 50, 100 and 200 mL/h; separator fluid volume until the outlet concentration is 2 % of the
initial one (3 repeats). Stopcocks bring the shared volume to 2.52 mL. Values: 3.57 to 3.93 mL in all 12 rows; NS to NS
3.80, 3.93, 3.93 mL at 50, 100, 200 mL/h. The inner diameter is not in the paper; 1.13 mm is derived from 2 mL over 2 m.

Model: `AnnularTube` of radius 0.564 mm and length 2 m plus a well-mixed 0.52 mL volume, both filled with c = 1 and
flushed with c = 0 at constant flow. The mixed volume sits at the inlet (variant at the outlet gives the same numbers to
0.001 mL). Diffusivity of methylene blue: not sourced. 4e-10, 5.5e-10 and 7e-10 m2/s were used as a guess around the glucose
value of `params_base.yaml` (6.8e-10, Mogi 2007). Numerics: 24 annuli, 400 axial cells; 200 and 800 cells, or 12 annuli,
change the 2 % volume by at most 0.003 mL (checked at 100 mL/h and 5.5e-10 m2/s). Sampling of 0.67 mL fractions in the
experiment was not modelled; my estimate is that it shifts the 2 % point by about 0.04 mL for the plug tail.

Criteria before the result (V is the model volume to 2 %): value, agrees if V is within 10 % of the NS to NS mean 3.89 mL at
every rate and diffusivity, partly within 25 %, fails beyond; rate independence, agrees if |V(200)/V(50) - 1| is at most 0.05
(data +0.034 for NS to NS, +0.023 for the mean of the four rows), partly at most 0.15, fails beyond. The mode takes the worse
of the two.

| Mode | D (m2/s) | V at 50, 100, 200 mL/h (mL) | V(200)/V(50) | Largest deviation from 3.89 mL | Value | Rate |
|---|---|---|---|---|---|---|
| laminar | 4e-10 | 4.84, 5.32, 5.93 | +22.7 % | 52.5 % | fails | fails |
| laminar | 5.5e-10 | 4.66, 5.08, 5.64 | +21.0 % | 44.9 % | fails | fails |
| laminar | 7e-10 | 4.55, 4.92, 5.43 | +19.5 % | 39.6 % | fails | fails |
| plug | any | 4.05, 4.05, 4.05 | 0.0 % | 4.2 % | agrees | agrees |

Verdicts: laminar mode fails (too large by 4.55 to 5.93 mL against 3.57 to 3.93 mL, and it depends on the rate, which the
data do not). Plug mode agrees with the criterion (4.05 mL, rate independent by construction; the analytic value for a plug
tube plus a mixed volume of 0.52 mL is 4.034 mL). Plug mode is still 3 to 13 % above every one of the 12 measured rows
(3.57 to 3.93 mL), because the observed values sit below the plug limit of the two volumes. A model of the same two
volumes cannot reach them; the real shared volume would have to be smaller than 2.52 mL or the stopcock volume not
fully mixed. The data cannot say which.

Meaning for the model: the data at 1.13 mm bore and 50 to 200 mL/h favour full cross-stream mixing over the parabolic
profile with molecular diffusion. This supports the plug option of `transport_mode` for this geometry and speaks against the
laminar mode as the default for small-bore pump lines; the line of a gravity set has a bore of 3.0 mm, where no data exist.

What limits the comparison: a single point (2 %) per run, tube bore and diffusivity not stated, a syringe-pump line without
a drip chamber, no cannula and no drug sorption, and whether the tube was coiled is not stated in the data folder
(coiling enhances radial mixing, which would favour the plug result).

## Case 7: set volumes (VALIDATION, arithmetic)

Script: `validation/set_volume_bolla2020.py`. Result:
`validation/results/set_volume_bolla2020.json`. Figure: `figures/set_volume_bolla2020.png`.

![set volume](figures/set_volume_bolla2020.png)

Data: Bolla et al. 2020, residual volume measured in-house, 180 cm Intrafix Safeset 11.33 mL (range 10.82 to 12.11) and 235 cm
Volumat VL ST 02 15.83 mL (15.06 to 16.47) (full text read by stream B, quoted in
`research/notes/B_problem_size.md`); Volumed set, 2200 mm tubing, priming volume 16 mL
(Donders 2021 Appendix B, `research/data/dropadjust_thesis/README.md`); BD 42000 (264 cm,
17 mL) and BD 42434E (264 cm, 23 mL, 60 drops/mL, three Y-sites) from the manufacturer pages, read through a fetch summary and
not checked on raw text (`research/notes/E2_hardware_parameters.md`).

The tube length and bore in `params_base.yaml` were chosen with these sets in view, so this is not independent of the
parameter choice. What the model holds is what `prepare()` takes from the bag to prime the line: spike 0.4 mL, chamber pool
4.0 mL, tube (3.0 mm bore, full length), hub 0.15 mL, cannula 0.004 mL, wall store 0.024 mL. No source states whether a
manufacturer priming volume includes the liquid left in the chamber, so a tube-only reading is shown as well.

Criterion before the result: model total within 10 % of the stated volume is agrees, within 25 % partly, beyond that
fails; the case takes the worse of the two Bolla sets.

| Set | Stated (mL) | Model total (mL) | Deviation | Model tube only (mL) | Deviation | Bore that matches, total reading | Bore that matches, tube only |
|---|---|---|---|---|---|---|---|
| Bolla 180 cm | 11.33 | 17.30 | +53 % | 12.72 | +12 % | 2.19 mm | 2.83 mm |
| Bolla 235 cm | 15.83 | 21.21 | +34 % | 16.61 | +5 % | 2.47 mm | 2.93 mm |
| Volumed 2200 mm | 16.0 | 20.14 | +26 % | 15.55 | -3 % | 2.57 mm | 3.04 mm |
| BD 42000, 264 cm | 17.0 | 23.27 | +37 % | 18.66 | +10 % | 2.44 mm | 2.86 mm |
| BD 42434E, 264 cm | 23.0 | 23.27 | +1 % | 18.66 | -19 % | 2.98 mm | 3.33 mm |

Verdict: fails (the worst Bolla set is 53 % above the measured volume). With the chamber pool counted, the model holds 4 to
6 mL more than the sets were measured to hold, for all sets but the 60 drops/mL set with Y-sites. With the tube alone the
model is within 12 % for the Bolla and Volumed sets (+12, +5, -3 %) and +10 % for BD 42000, and a 3.0 mm bore is
a fair average (2.83 to 3.04 mm for four of the five sets, which sit inside or close to the 2.9 to 3.1 mm range of
`tube_id_mm`). The 60 drops/mL BD set needs 3.33 mm on the tube-only reading, which is not a bore but the Y-sites and a
larger chamber. Consequence for the model: the drug residual left in a line depends directly on the line volume, and the
`pool_vol_mL` of 4.0 mL (distribution 2.5 to 6.0 mL) is the part that the measured volumes do not support. For the
volume that remains in the line when the bag runs empty, the model overstates the residual.

What limits the comparison: no source for the liquid volume in the chamber, the measured Bolla volumes are single
averages of three measurements with a technique dependence stated by the authors, and the BD values are a manufacturer
statement of "approximate" volumes.

### Addendum of 21.12.2026: liquid left in the set at the end of a run (a description, no new verdict)

The table above compares a measured residual volume with the volume the model needs to prime the set. These are two
quantities. Bolla 2020 measured what is left in the set after an infusion ("Residual volumes were obtained in-house from
an average of three measurements in clinical practice"); the paper does not say in which state the set was when it was
measured. The model now reports the liquid left in the set at the end of a run (`Result.info["set_liquid_end_mL"]`,
printed by `infusionsim run`). The same script lists it for the two Bolla sets at 100 mL/h, for the base bore of 2.85 mm
and the stated 3.0 mm, and for two end states:

- run dry: the bag has air in it and nobody clamps; the air front runs down the tube until the flow stops;
- stopped full: the bag has collapsed and is empty; chamber and tube are still full.

| Set | Bore | End state | Measured (mL) | Model (mL) | Deviation | Of which chamber | Of which tube |
|---|---|---|---|---|---|---|---|
| Bolla 180 cm, gravity | 2.85 mm | run dry | 11.33 | 9.75 | -14 % | 0 | 9.59 |
| Bolla 180 cm, gravity | 2.85 mm | stopped full | 11.33 | 14.99 | +32 % | 2.93 | 11.50 |
| Bolla 180 cm, gravity | 3.0 mm | run dry | 11.33 | 10.78 | -5 % | 0 | 10.63 |
| Bolla 180 cm, gravity | 3.0 mm | stopped full | 11.33 | 16.23 | +43 % | 2.93 | 12.74 |
| Bolla 235 cm, pump | 2.85 mm | run dry | 15.83 | 12.63 | -20 % | 0 | 12.47 |
| Bolla 235 cm, pump | 2.85 mm | stopped full | 15.83 | 17.49 | +10 % | 1.94 | 15.00 |
| Bolla 235 cm, pump | 3.0 mm | run dry | 15.83 | 13.97 | -12 % | 0 | 13.82 |
| Bolla 235 cm, pump | 3.0 mm | stopped full | 15.83 | 19.11 | +21 % | 1.94 | 16.62 |

Both measured volumes lie between the two end states of the model, at either bore. No end state at the base bore is
within 10 %. A set that a nurse clamps while the chamber still holds liquid lies between the two rows. This table was
written after the case had failed and after a first look at these numbers, so it describes the model and does not
validate it; the verdict of case 7 stays "fails". What it does show: the excess of the priming volume over the measured
residual is the liquid in the chamber and the state at the end, and less the bore of the tube. What would settle it: a
residual volume measured with the end state recorded (chamber level, where the air front stands), on a set of known
bore.

## Case 8: volumetric pump against three manuals (CALIBRATION and VALIDATION)

Script: `validation/pump_manuals.py`. Figure: `docs/figures/pump_manuals.png`. Sources and read levels:
`research/notes/F_pump.md`. Manual 1 and manual 3 are older editions from mirror sites; their curves are figure
readings from the vector graphics. The lead checked the table values used here against the extracted text of the
manuals on 21.12.2026.

What was calibrated: the compliance of the line below the pump, on the three alarm times of manual 1 at 25 mL/h;
the pause share of the pump cycle, on the 2 min window of the trumpet curves of three manuals; the bolus
reduction, on the bolus table of manual 1. The mean rate error of each pump is an input, not a prediction, and
was removed before comparing.

A. Time to the downstream occlusion alarm, values not used for calibration (18): model over manual 0.69 to 1.85,
median 1.11, 12 of 18 within 30 %. At 25 mL/h the second manual (another maker) is met within 4 % at all four
alarm pressures. At 1 mL/h the model is 19 to 48 % slow for manual 1 and 9 to 30 % fast for manual 2. At 100 mL/h
it is slow by 3 to 85 % (the alarm times there are 2 to 27 s, and the tables are in whole seconds). One compliance
does not fit both rates of one pump: the pump segment and the pressure sensor are not modelled as separate
elements. Verdict: partly.

B. Bolus after the release at 25 mL/h: without reduction 0.23, 0.55, 0.87 mL at 226, 563, 900 mmHg; with the
calibrated reduction 0.045, 0.109, 0.173 mL against the stated largest values 0.035, 0.099, 0.179 mL. Calibration,
not a test.

C. Short-term flow (trumpet curve, second hour), half the spread between the largest and smallest window mean:

| Rate | Source | 2 min | 5 min | 11 min | 19 min | 31 min |
|---|---|---|---|---|---|---|
| 1 mL/h | three manuals | 10.3 to 35.3 | 5.7 to 24.6 | 2.7 to 14.8 | 1.4 to 5.0 | 0.6 to 5.1 |
| 1 mL/h | model | 25.5 | 10.1 | 4.5 | 2.7 | 1.7 |
| 25 mL/h | three manuals | 0.8 to 2.0 | 0.5 to 0.9 | 0.3 to 0.4 | 0.2 to 0.4 | 0.1 to 0.3 |
| 25 mL/h | model | 1.2 | 0.5 | 0.2 | 0.1 | 0.1 |

One number, the pause share, was fitted to the 2 min column at both rates together, so the whole 2 min column
is calibration. The longer windows are weak checks only: for a periodic flow the spread falls about in proportion
to cycle time over window, so they follow largely from the 2 min value. The model lies inside the spread of the
three pumps at 1 mL/h and at or just below its lower edge at 25 mL/h from 11 min on. The pumps differ from each
other by a factor of three. The alarm times are computed with the nominal model, whose confirmation time is zero
(any delay of the real pump is contained in the calibrated compliance). Wording corrected after the review of
21.12.2026 (`docs/review_findings.md`, R2, M5).

Not tested: the loss of rate with bag height and back pressure (taken from the manuals, and the one independent
bench study did not show the manuals' trend), the mean rate error of any pump, and anything about drug delivery
through a pump line.

## Errors and doubtful points found in the model files (as of 02:00 on 21.12.2026; see the addendum for what changed since)

- `src/infusionsim/data/params_base.yaml`, `creep_a_1min` source text names the script
  `validation/calibrate_creep.py`; the script is `validation/creep_calibration.py`.
- `pool_vol_mL` (4.0 mL): the line volume it produces is 4 to 6 mL above the measured set volumes (case 7).
- `drop_rate_slope` central value 0.003: Oh 2025 shows +0.025 on average within its sets (case 3); the distribution still
  covers it (2 of 18 curves outside the 95 % interval).
- `drop_vol_uL` source quotes Rev-B run 05 only; the other counted Rev-B runs are 2 to 8 % higher (case 3).
- `transport_mode` laminar at 50 percent weight: case 6 favours the plug option for a 1.13 mm line (a different bore from
  a gravity set).
- A regulator whose flow scales as 1 / viscosity (as built) misses the 5 % albumin and the 250 mL/h hetastarch rows of
  Ko 2022 (case 5); this is a limit of a pure slit model, not a coding error. The draft `docs/model.md`
  still describes the creep law with a logarithmic term (section 4), which is not what `Regulator` in `line.py` does.
- No error was found in `line.py` or `transport.py` while running these cases. The liquid volume bookkeeping closes to
  1e-9 of the delivered volume in case 4, and the transport code reproduces the plug-mode analytic limit (4.05 against 4.034 mL).

## Addendum: changes made after this validation (21.12.2026, by the lead)

The verdicts above were written before these changes and are not rewritten. `validation/run_all.py` was run again
with the final code and parameters at 03:02 on 21.12.2026; every verdict came out the same (log lines in
`validation/results/*.json`).

- `pool_vol_mL` lowered from 4.0 to 3.3 mL (range 2.5 to 4.0) because case 7 failed. Case 7 is therefore no longer
  independent of that parameter. It still fails: the script compares at a 3.0 mm bore and finds the model line 22 to
  47 percent above the stated volumes of four of five sets.
- `tube_id_mm` central value moved from 3.0 to 2.85 mm (range unchanged, label estimate) after the independent
  review (`docs/review_findings.md`, R, M3) pointed out that 3.0 mm does not fit the 16 mL priming volume stated
  for the same set. This is a response to case 7 as well, not a new validation.
- `reset_creep_on_check` changed from 1 to a fraction sampled from 0 to 1 because the 6 h run of case 2 lies between
  the two rules. Case 2 was used for this choice, so it is no longer a pure validation of the reset rule. It remains
  the only check of the creep law at a rate near 25 mL/h (one run).
- The four creep amplitudes now share one sampled factor (`creep_scale`). The central values are unchanged, so cases
  1 and 2 give the same numbers.
- The creep script name in `params_base.yaml` and the creep description in `docs/model.md` were corrected.
- Not changed: the early creep of the pinch valve (case 1d fails), the viscosity law of the regulator (case 5 fails),
  the equal weights of the two transport modes (case 6: laminar fails on a 1.13 mm pump line, plug agrees).
