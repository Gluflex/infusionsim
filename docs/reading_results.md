# Reading the results

Research tool. Nothing here is fit for clinical dosing decisions.

For a reader who has run `infusionsim run` and `infusionsim mc` and is looking at the tables in `docs/results/`.
This page describes the code as it was on 21.12.2026 and names the file and function each time.

## 1. The five labels of a parameter

Every model input is an entry in `src/infusionsim/data/*.yaml` with a value, a unit, a label and a source or a
note. The meanings of the labels are those of `CONTRIBUTING.md` and of the top of `src/infusionsim/params.py`;
the examples are entries of `src/infusionsim/data/params_base.yaml`.

| Label | Meaning | Example: entry and its text |
|---|---|---|
| measured | a published or own measurement of this quantity | `pvp_mmHg`: "Peripheral venous pressure in 30 children, hand catheter, supine: mean 13.7, SD 6.3, range 0.0 to 33.0 mmHg (Leipoldt 2006, abstract only, N:E1_patient_disturbances.md row 1)." |
| standard | the text of a standard or a manufacturer specification | `tube_len_m`: "Volumed set 2200 mm tubing, priming volume 16 mL (Donders 2021 Appendix B). Other sets: 180 cm with 11.3 mL and 235 cm with 15.8 mL measured (Bolla 2020, N:B_problem_size.md), BD 42000 264 cm with 17 mL (N:E2_hardware_parameters.md, via fetch summary)." |
| derived | arithmetic on sourced inputs; the method is stated in the note | `reg_width_mm`: "Width of the flattened 3.0 mm lumen, pi d / 2 (dripito-v3/research/hydraulics_findings.md)." |
| estimate | not verified; a placeholder. Must carry a distribution, and a wide one | `spike_vol_mL`, which has a note and no source: "Liquid volume of the spike and drip tube. Not found in an opened source." Its distribution is uniform from 0.2 to 0.8 mL. |
| choice | defined by the scenario (dose, rate, bag size, set type); never sampled | `bag_nominal_mL`: "Scenario: 100 mL bag." |

`infusionsim params` prints every entry with its label, its text ("Source or note") and the file or component it
comes from ("From"). Its last line counts the labels of the base file. On 21.12.2026 it read: "Labels: 2 measured,
4 standard, 12 derived, 43 estimate, 12 choice (73 entries)." Read the text as well as the label: only the text
says how a source was read ("abstract only", "via fetch summary"). "N:" stands for `research/notes/`. The code
does not check that an estimate carries a distribution (`Param.__post_init__`): 9 of the 43 estimates of the base
file are fixed values (counted on 21.12.2026, for example `p_cap_Pa`), and their uncertainty is in no table.

## 2. Distributions and how the Monte Carlo samples them

An entry may carry a distribution under `dist` (the types are listed at the top of `params.py`); an entry without
one is fixed. The distribution stands for everything that makes the value differ from one simulated infusion to
the next: real differences between patients, sets and nurses, and lack of knowledge about a number. The code does
not keep the two apart.

`infusionsim run` is one run with the `value` of every entry; it ignores the distributions (`ParamSet.nominal`).
`infusionsim mc` and the scripts in `analysis/` call `monte_carlo` in `src/infusionsim/uq.py`, which samples with
`ParamSet.sample`. That is a Latin hypercube (`scipy.stats.qmc.LatinHypercube`) over all entries with a
distribution: for n runs the probability range of each input is cut into n equal slices, each slice is used once,
and the slices of the inputs are paired at random. `Param.ppf` turns each number into a value through the inverse
cumulative distribution. So n runs cover the range of every single input evenly. Each sample is one full
simulation with its own seed for what is random inside a run (drop volumes, errors at checks). `infusionsim mc`
uses 200 runs unless you give `-n`, prints a short quantile table and two rankings, and writes no file.

- Inputs are sampled independently; no correlation between inputs is modelled. Inputs that belong together share
  one entry (`creep_scale` moves the four creep amplitudes as one).
- A value set in a scenario under `set:` is held fixed and is no longer sampled (`ParamSet.set_value`).
- In the base file 45 entries are sampled and 34 of them are labelled estimate (counted on 21.12.2026).

## 3. What one run reports

`infusionsim run` prints the keys of `Result.summary()` (`src/infusionsim/sim.py`), the drug balance and the
liquid left in the set. The intended duration is `bag_nominal_mL / rate_mLh`.

| Key | Meaning |
|---|---|
| `delivered_fraction_end` | drug mass that has passed the cannula tip into the vein when the run ends, over the dose |
| `delivered_fraction_at_intended_end` | the same at the intended end |
| `volume_at_intended_end_mL`, `volume_ratio_at_intended_end` | net liquid volume through the cannula tip by the intended end; the same over rate x intended duration, which is the nominal bag volume |
| `t50_ratio` | time at which half the dose has been delivered, over half the intended duration; `nan` if half the dose never arrives |
| `t_bag_empty_h` | time at which the bag ran empty (with a flush: the flush bag); `nan` if it did not |
| `t_end_h`, `still_running` | simulated time at the end; 1 if that time (`t_max_factor` times the intended duration) ended while liquid was still flowing. The final values of such a run are lower bounds |
| `frac_<place>` | one entry of the drug balance over the dose |

Drug balance (`GravityLine.balance()` in `src/infusionsim/line.py`): where the drug mass is at the end, by place,
from `delivered` and `bag` to `tubing` and `priming_waste`. The line `sum` must read 1.0000; if it does not, that
is a bug to report. Drug in `chamber_pool` and `tubing` at the end has left the bag and has not reached the vein.

Liquid left in the set (`GravityLine.set_liquid()`, `Result.info["set_liquid_end_mL"]`): the liquid volume the
set holds at the end, in mL by place. A line that stopped full counts the chamber and the whole tube, a line that
ran dry counts the tube below the air front only. The volume of the model line failed its check against measured
sets (`docs/validation.md`, case 7), so the value is uncertain by several mL (`docs/model.md`, section 16).

## 4. A Monte Carlo table in `docs/results/`

`dripito_case.md`, `microdrip_60.md` and `pump_case.md` are written by `analysis/dripito_case.py`, one part per
arm (for example roller clamp and controller). The first line states the number of samples per arm.

- Quantile table: the 2.5 %, 25 %, 50 % (median), 75 % and 97.5 % points of each output over the runs of the arm
  (`MCResult.quantiles`). Half of the runs lie between the 25 % and 75 % columns, 95 % between the outer ones.
  This is the spread of the model under the distributions of section 2. It is no interval for a real ward,
  because most of those distributions are estimates.
- "Runs still flowing when the simulated time ended": the share of runs with `still_running`. Their final values
  are lower bounds, and they have no time at which the bag ran empty. The tables after it show the same runs
  split by the sampled value of one input.
- Checksum line: `code_checksum` in `analysis/dripito_case.py` hashes `src/infusionsim/*.py` except `cli.py` and
  `view.py`, and the parameter files the configuration reads. `python tools/check_results_fresh.py` computes it
  again and prints `fresh`, `STALE` or `MISSING` per file. Stale means that the code or a parameter file has
  changed since the table was written. The numbers may or may not have moved; regenerate before you cite. The
  checksum does not cover `components.yaml`, `disturbances.yaml`, `src/infusionsim/adapters/` or the installed
  libraries. The other files in `docs/results/` carry no checksum.

## 5. The ranking of causes

`rank_inputs` and `format_ranking` in `src/infusionsim/uq.py` rank the sampled inputs by their share of the
variance of one output, with two measures per input (`docs/model.md`, section 10):

- Share (rank regression): inputs and output are replaced by their ranks, the output ranks are regressed on all
  input ranks together, and the standardised coefficient is squared. It measures a monotonic effect, and its sign
  gives the column "Direction".
- Share (binned): the runs are sorted into 8 groups of equal size by the value of the input. The share is the
  variance of the group means of the output over the total variance. It also sees an effect that rises and falls.

The rows are sorted by the larger of the two, and the shares need not add up to 100 %. A large difference between
the two for one input points to an effect that is not monotonic or that depends on other inputs. Categorical
inputs (text such as `end_action`, or numbers with at most 5 different values) are replaced by the mean output
of each category before ranking; their direction is "n/a".

Noise floor: an input without any effect still shows about (groups - 1) / runs in the binned column, because
group means differ by chance. The code prints 7 / n below the table: 0.7 % for 1000 runs, 3.5 % for 200, 14.6 %
for 48. A binned share near the floor means nothing.

A ranking from few runs is meaningless. The base case has 45 sampled inputs, and a regression on 45 inputs fits
chance unless the runs are many times more. The independent review found the ranking correct at 1000 runs and
meaningless at 48 and proposed at least 10 runs per input (`docs/review_findings.md`, R, m7). The code does not
refuse to rank and gives no interval. The default 200 runs of `infusionsim mc` are below that proposal for the
base case; the tables in `docs/results/` use 1000 runs per arm.

What a high rank means: the distribution of that input moves the output of the model most. Look up the label of
the input. If it is an estimate, the statement is "this assumption decides the result". That is a reason to
measure the quantity and no finding about real lines. Example: in `docs/results/dripito_case.md` as written on
21.12.2026 15:13, `check_interval_min` and `set_error` are ranks 1 and 2 for the dose delivered by the intended
end with the roller clamp. Both are labelled estimate, and the note of the first calls its values guesses.

## 6. Calibration, validation and the failed cases

`docs/validation.md` uses two words. CALIBRATION: a parameter was fitted to that data, so agreement only shows
that the fit worked. VALIDATION: the data were not used for any fit. Each case has a criterion fixed before the
result and a verdict: agrees, partly or fails. A table in `docs/results/` is neither; it is model output.

Four comparisons fail (summary table of `docs/validation.md`; `docs/limitations.md`, "What was checked and
failed"): case 1d, the first 5 minutes of the creep of the pinch valve; case 5, the flow of viscous fluids;
case 6 in laminar transport mode, the flush of a dye-filled line (the plug mode agrees); case 7, the liquid
volume a giving set holds. Numbers: `validation/results/<case>.json`. Figures: `docs/figures/`.

`docs/validation.md` also lists the parts of the model for which no data were found. The first of them is the
drug time course at the outlet of a gravity line, which is what the tables of section 4 report.
