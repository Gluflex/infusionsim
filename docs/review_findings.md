# Review findings

Research tool. Nothing here is fit for clinical dosing decisions.

Four internal checks were made on 21.12.2026. The reviewers were AI agents. None of them had written the code or
the text it reviewed. R reviewed the model and the code. R2 reviewed the pump, the load cell and the weighing
devices, which were added after R. X compared the scope decision in `docs/decision_scope.md` with the research
notes. Y compared 88 parameter entries with their sources. The original notes are held by the author and are not
published. This file lists what each check found and what the repository shows about each finding.

## How to read the status

The status of every finding was checked again for this file on 21.12.2026, by an AI agent that had written
neither the code nor the reviews. It was checked against the files of the repository, not against the review
notes or any status line. The words mean:

- fixed: the file named in the row shows the fix (a line of code, a parameter value, a test).
- documented, not fixed: the behaviour is still there and the named file says so.
- open: nothing was found that fixes or documents it.
- status not verified: it could not be decided from the files; the row says what was looked at.

The reference state is commit `ca68761` of 21.12.2026. Work on the repository went on while this file was
written. Changes made after that commit are not covered, and a status given here can be out of date for them.

What the check did: it read the code in `src/infusionsim/`, the parameter files in `src/infusionsim/data/`, the
tests, `docs/`, `validation/` and `analysis/`. It ran the test suite (68 passed, 3 skipped; the 3 need the
unpublished Dripito v3 bench), the checksum command of `analysis/dripito_case.py`, and one pump run for R2, M3.
What it did not do: it did not rerun the experiments of the reviewers, the Monte Carlo analyses or the validation
scripts. A row that says fixed therefore means that the fix is in the code and, where a test is named, that the
test passes. It does not mean that the reviewer's own experiment was repeated.

Findings are cited as "R, M3" or "R2, M5". R and R2 use the same identifiers (C1, M1 and so on) for different
findings, so the prefix is needed. Each row has an anchor. Critical and major findings: `#r-c1`, `#r-m3`,
`#r2-m5`. Minor findings of R (m1 to m13): `#r-m1-minor` to `#r-m13-minor`. Minor points of R2: `#r2-minor-1` to
`#r2-minor-8`. Items of Y: `#y-1` to `#y-16`.

Severity, as R defines it: critical means a published or computed result is wrong; major means a result is
questionable by more than about 10 percent or for a class of runs; minor means a small effect, documentation or
robustness.

## R: review of the model and the code

Scope as the reviewer states it: the code in `src/infusionsim/`, the parameter files, `docs/model.md`,
`docs/validation.md`, the published tables in `docs/results/`, the tests, and a sample of parameters against the
research notes and the extracted data. The reviewer worked on a frozen copy of the code of 21.12.2026 02:08 and
ran its own experiments. The test suite had 34 tests at that time, all passing.

Result: 2 critical, 4 major and 13 minor findings.

### Findings of R

| ID | Severity | Finding | Status on 21.12.2026 |
|---|---|---|---|
| <a id="r-c1"></a>R, C1 | critical | A pinch valve that was commanded to a position at or below its closed position could never reopen. The next no-flow alarm then called nobody, so the infusion stopped without notice until the end of the simulated time. One of 200 controller runs hit this, and that run was reported with `flush_done = True` although no flush reached the patient. | fixed. `src/infusionsim/sim.py` keeps the alarm closure in its own flag (`alarm_closed`), moves the valve whenever that flag is clear, and sets the time at which a person answers whenever a device closes the valve by alarm. `set_valve_position` in `src/infusionsim/line.py` decides open or closed from the position. Tests in `tests/test_sim.py`: `test_valve_commanded_shut_can_open_again`, `test_flush_with_a_device_reaches_the_patient`. |
| <a id="r-c2"></a>R, C2 | critical | The published Dripito case table had been produced by code older than the code next to it (reset rule fixed at 1, chamber pool 4.0 mL). `reset_creep_on_check` did not appear in the tables, although it moved the dose by 4 h from 0.57 to 0.71 in the reviewer's runs. | fixed, with two points open. `docs/results/dripito_case.md` was regenerated with 1000 samples per arm; `reset_creep_on_check` is rank 4 there and has its own table. `analysis/dripito_case.py` writes a checksum of the model code and the parameter files into the three Monte Carlo tables (`dripito_case.md`, `microdrip_60.md`, `pump_case.md`). Open, first point: at commit `ca68761` the checksum command prints `a766a0d1e898`, `6c8b27ec816e` and `b9fff7621b1d`, while the three files state `95d3a4094151`, `369e7139de75` and `f361153caaf3`. The stated values belong to the commit before it (`f7a9ee9`). Commit `ca68761` changed only path text in a comment and in `source` and `note` fields of `params_base.yaml` and `overlay_pinch_valve.yaml`, no value (git diff read). By their own rule the three tables count as stale until they are regenerated. Open, second point: the other result files carry no checksum. `docs/results/weighing.md` and `docs/results/disturbances.md` were written before `devices.py`, `line.py`, `pump.py` and `sim.py` changed again in a commit of 15:00 on 21.12.2026; whether their numbers match the present code was not verified. |
| <a id="r-m1"></a>R, M1 | major | The creep law and the rule for what a reset of the clamp does decide the dose delivered by 4 h. Both rest on one set type from one laboratory (amplitude fitted at 100 mL/h) and on one 6 h run at 21 mL/h, which cannot tell a partial reset from a smaller creep. The reset rule alone moves the dose by 4 h by about plus or minus 12 percent. | documented, not fixed. No new data exist. `docs/results/dripito_case.md` reports the dose by the intended end per reset fraction. `docs/model.md` section 18, items 3 and 14, and the addendum of `docs/validation.md` state the limit. Experiment 1 in `docs/bench_experiments.md` is the bench run that would settle it. |
| <a id="r-m2"></a>R, M2 | major | The four creep amplitudes were calibrated as one common amplitude but sampled independently. The total creep then varied about half as much as the calibration spread implies, and no creep input reached the top of the ranking. | fixed. `creep_scale` is one sampled factor on all four terms (`params_base.yaml`: uniform 0.75 to 1.25; `overlay_pinch_valve.yaml`: 0.5 to 1.35; applied in `GravityLine.__init__` in `line.py`). The 1, 10 and 100 min amplitudes have no distribution of their own. The 1000 min amplitude keeps its own range (0.02 to 0.08) in addition. `creep_scale` is rank 5 for the dose by the intended end in `docs/results/dripito_case.md`. |
| <a id="r-m3"></a>R, M3 | major | The model line held more liquid than the set its parameters cite: 19.4 mL against a stated priming volume of 16 mL. The nominal bore of 3.0 mm sat at the top of its range. The dose left in the line was therefore probably too high. | fixed in part; the rest is documented, not fixed. `tube_id_mm` is now 2.85 mm, the middle of its range 2.6 to 3.1 mm, with the label estimate. It is not centred on the about 2.65 mm that the stated priming volume implies. `docs/model.md` section 18, item 12, states that the line still holds about 18 mL against 16 mL. Validation case 7 still fails: `validation/results/set_volume_bolla2020.json` gives the model total 47 and 30 percent above the two measured sets, at a 3.0 mm bore. A report of the dose left in the line against the set volume, which the reviewer asked for, was not found. |
| <a id="r-m4"></a>R, M4 | major | The simple controller had no anti-windup. During a partial occlusion it kept opening, and when the occlusion cleared the flow overshot (71 mL/h at a target of 25 mL/h in the reviewer's run). The disturbance table reported this overshoot as a device result. | fixed. `DropRateController` in `src/infusionsim/devices.py` has an opening ceiling (`max_open_mm`, default 0.03 mm, plus `ceiling_rate_mm_min`). Test: `test_controller_does_not_wind_up_during_a_partial_occlusion` in `tests/test_sim.py`. The overshoot is limited, not removed: `docs/results/disturbances.md` gives 45 mL/h as the highest 60 s flow for `site_partly_occluded` with the controller. `docs/device_interface.md` describes the ceiling and says that its numbers are choices. |
| <a id="r-m1-minor"></a>R, m1 | minor | Runs still flowing at the end of the simulated time (2.5 times the intended duration) were reported as finished: 7 of 200 roller clamp runs. Their time to empty was missing, which biased the upper quantiles of that time low. | fixed. `t_max_factor` is 4 (`params_base.yaml`). `sim.py` marks such a run `still_running`, and every Monte Carlo table prints their share (0.2 percent in the roller clamp arm of `docs/results/dripito_case.md`). These runs still have no time to empty and drop out of that quantile; the table says so. |
| <a id="r-m2-minor"></a>R, m2 | minor | The drain mode never ended. The air front approached its balance without reaching it, so the run lasted until the end of the simulated time. The final value was right, the end time was not. | fixed. `_step_drain` in `line.py` sets the mode to `held` when the flow falls below 0.001 mL/h. Test: `test_drain_ends_in_held_when_the_column_is_balanced` in `tests/test_line.py`. |
| <a id="r-m3-minor"></a>R, m3 | minor | After air had passed the regulator, the whole downstream resistance was scaled by the liquid fraction of tube 2. Only the resistance of tube 2 should be scaled. This changes the drain speed, not the final state. | fixed. `_step_drain` in `line.py` scales the tube 2 term only. No test targets this line. |
| <a id="r-m4-minor"></a>R, m4 | minor | A bag change created up to 0.4 mL of liquid, because the emptied part of the spike was reset without being refilled from the new bag. No drug error; about 1.6 percent of a 25 mL flush. | fixed. `new_bag` in `line.py` takes the refill from the new bag. Test: `test_bag_change_creates_no_liquid` in `tests/test_line.py`. |
| <a id="r-m5-minor"></a>R, m5 | minor | The Newton iteration left its loop silently after 40 iterations. This never happened in 424 runs of the reviewer. | fixed. `line.py` counts such steps (`n_not_converged`) and `sim.py` reports the count as `steps_not_converged` in `Result.info`. |
| <a id="r-m6-minor"></a>R, m6 | minor | `liquid_volume()` leaves out the tube contents, so it is not a valid conservation check while the tube drains. | documented, not fixed. The docstring of `liquid_volume()` in `line.py` states the restriction, which the reviewer named as an acceptable answer. |
| <a id="r-m7-minor"></a>R, m7 | minor | `rank_inputs` encodes each categorical input by the mean output of its category, and prints the rank regression even when the number of runs is close to the number of inputs. The reviewer found the ranking correct at 1000 runs and meaningless at 48. | open in the code. `src/infusionsim/uq.py` does not refuse to rank when the runs are few compared with the inputs (the reviewer proposed at least 10 runs per input), it has no bootstrap interval, and the encoding is unchanged; `tests/test_sim.py` calls it with 24 runs. What limits the effect: the published tables use 1000 samples per arm, and each table prints the noise floor of the binned share. The number of sampled inputs, counted for this file, is 45 with the roller clamp, 44 with the pinch valve and 54 with the pump (the 60 drops/mL configuration was not counted). `docs/model.md` section 10 describes the encoding but not the limit on the number of runs. |
| <a id="r-m8-minor"></a>R, m8 | minor | The stop of the air front at the regulator uses the ideal slit. A squeezed tube has corner channels with a far lower entry pressure. Effect on the dose: 2 to 3 percentage points for a line that is left open. | documented, not fixed. `docs/model.md` section 18, item 13. The reviewer asked for a note only. |
| <a id="r-m9-minor"></a>R, m9 | minor | `docs/model.md` gave the time constant of the chamber cushion as about 0.03 s. The reviewer's hand calculation gives about 0.11 s through the drip tube. No effect on results. | fixed. `docs/model.md` section 3 now says about 0.1 s. |
| <a id="r-m10-minor"></a>R, m10 | minor | The section of `docs/validation.md` on errors in the model files was stale (it still described a logarithmic creep term and a 4.0 mL pool). | fixed by dating, which the reviewer named as an acceptable answer. The heading now reads "as of 02:00 on 21.12.2026", and an addendum lists what changed since. The old sentences are still inside the dated section. |
| <a id="r-m11-minor"></a>R, m11 | minor | `sensor_tilt_limit_deg` was labelled measured with a nominal value of 15 degrees, which no tested counter has. The data are two counters, at 10 and 20 degrees. | fixed. `params_base.yaml`: two values, 10 and 20 degrees, with equal weight; nominal 20. The label measured is kept. |
| <a id="r-m12-minor"></a>R, m12 | minor | `reg_width_mm` is fixed at 4.7 mm (the width of a flattened 3.0 mm lumen) while `tube_id_mm` is sampled from 2.6 to 3.1 mm. No effect on the roller clamp arm; a small effect on the gain of the pinch valve. | open. `reg_width_mm` is still 4.7 mm without a distribution, and `line.py` reads it as it is. The central bore is now 2.85 mm, so the two no longer match at the nominal values either. No file mentions this (searched `docs/`, `src/`, `tests/`, `validation/`, `analysis/` for `reg_width`). |
| <a id="r-m13-minor"></a>R, m13 | minor | The transport volume of the chamber pool and its hydraulic volume differ by a storage term. The difference is below 0.01 mL. | open, as the reviewer left it: the reviewer asked for no change, and none was found in `line.py` or `docs/model.md`. |

### Parameter spot check of R

R rechecked a sample of the entries of `params_base.yaml` against the notes and the extracted data. Most rows
were confirmed. The rows that were not are covered by R, M1, M2, M3, m11 and m12 above, or are listed here.

| Parameter | Remark of the reviewer | Status on 21.12.2026 |
|---|---|---|
| `drop_vol_uL` | The source text quoted 52.9 and 55.2 uL for two Rev-B runs; the data file gives 53.03 and 55.79 for the whole runs. | fixed. The source text in `params_base.yaml` now gives 53.0 and 55.8 and names `run_summary.csv`. |
| `drop_vol_uL` | One abstract (Spigner 2026) reports a non-human inaccuracy of -26.7 to -6.8 percent. The distribution does not cover this if it is an effect of the drop volume. | open. The distribution is unchanged (mean 51.5, SD 2.3, limits 45 to 58 uL) and the source text does not mention the remark. |
| `drop_cv` | The lower end of the range, 0.01, has no run behind it. | open. The range is still 0.01 to 0.035. |
| `can_id_mm` | Labelled standard for a number that was never seen as raw text. | open as to the label, which is still standard. The source text says that the number came through a summarising fetch tool and was never seen as raw text, and a range of 0.47 to 0.53 mm was added. See also Y, item 7. |

### What R checked and found correct

As the reviewer reports it; not rerun for this file. The implicit two-by-two time step, the chamber gas law with
water vapour, the cannula law, `set_flow`, the creep update, the drop count, the reflux bookkeeping, the order of
the transport flush, the three transport elements and the Latin hypercube sampler were read and found correct.
The nominal case was converged in the time step, the transport step and the axial and radial resolution (changes
of the dose fraction of at most 0.0001 for the variants tried). The drug mass balance closed to below 1e-15 relative
in 24 runs with violent disturbances and to 1.05e-12 of the dose at worst in 400 Monte Carlo runs. No run gave an
exception, a NaN or a negative volume.

### Model form: what R expects to be wrong by more than 10 percent

These are the reviewer's estimates on the code as it was before the fixes above. They were not recomputed.

1. Creep law and reset rule. Within the model's own choices the nominal dose by 4 h ran from 0.547 to 0.795. The
   reviewer's estimate: the dose by 4 h of the roller clamp arm is uncertain by at least plus or minus 10 percent
   from this alone, with no evidence for the direction. The final dose fraction is almost unaffected. See R, M1.
2. Line volume. The reviewer expected the published median dose left in the tubing (0.114) to be 10 to 25
   percent too high for a typical paediatric gravity set. See R, M3.
3. Air in the bag at the end. `bag_has_air` (weights 0.8 and 0.2, a guess) moved the dose left in the line from
   0.125 to 0.166. A bag with a small amount of air, which the reviewer calls the common case, is not modelled.
4. Drop volume. Plus or minus 3 percent per 1.5 uL. Not a 10 percent issue unless the non-human error of one
   abstract (-7 to -27 percent) reflects real drop volumes.
5. Transport in the tube. Not a 10 percent issue for the dose outputs.
6. Disturbances. The responses conserve mass and the effects on volume are small. The larger unknowns are
   whether the slit gap depends on the line pressure, the floor of the venous pressure at 0 mmHg, and for the
   controller arm the two findings R, C1 and R, M4.

## R2: review of the pump, the load cell and the weighing devices

Scope as the reviewer states it: the code and data of the two commits that added the volumetric pump, the load
cell on the bag hook and the devices that weigh the bag. It is a review of the code and the data, not of the
author's conclusions. Runs used the nominal parameters unless stated.

Result: 1 critical and 5 major findings, 8 minor points, and a list of label and source mismatches in the two
parameter files. The reviewer numbered the minor points 1 to 8 without a letter; they are cited here as
"R2, minor 1" to "R2, minor 8".

### Findings of R2

| ID | Severity | Finding | Status on 21.12.2026 |
|---|---|---|---|
| <a id="r2-c1"></a>R2, C1 | critical | The monitor that only weighs the bag treated every fall of more than 0.233 g between two seconds as a disturbance and removed it. Any flow above about 840 mL/h therefore vanished from its reading. In free flow at 917 mL/h it read 39.3 mL after 20 min; the truth was 305.8 mL. | fixed. `LoadCellMonitor` in `src/infusionsim/devices.py` puts removed changes back when five in a row were removed (`persist_bins`), so a lasting change of the flow is followed. Tests in `tests/test_pump_and_weighing.py`: `test_weight_monitor_sees_every_flow_rate` (25, 600, 1000 and 3000 mL/h) and `test_weight_monitor_sees_free_flow_that_starts_during_the_run`. `docs/results/weighing.md` section 6: in free flow at 917 mL/h the weight-only reading is 0.11 mL low at 305.8 mL. |
| <a id="r2-m1"></a>R2, M1 | major | The pressure at the pump inlet was taken from the previous time step. With a partly blocked inlet it alternated from step to step, the delivered flow was wrong, and the upstream alarm never fired. Example: at 1e12 Pa s/m3 and 100 mL/h the pump delivered 57.1 mL/h without an alarm. | fixed. `_step_run` in `line.py` solves the mean pump flow and the inlet pressure together (bisection on `VolumetricPump.rate`), and the alarm compares that cycle mean with its limit. Test: `test_partly_blocked_inlet_gives_a_steady_pressure_and_the_alarm` (one upstream alarm at 1e12 Pa s/m3; full rate and no alarm at 2e11). The outlet pressure is still taken from the previous step; `docs/model.md` section 13 says so. |
| <a id="r2-m2"></a>R2, M2 | major | The pendant drop was counted twice in the true load on the hook. The load stayed flat while a drop grew and fell by one drop mass at each drop, which a real hook does not see. This moved the numbers of the monitor that uses drops and weight. | fixed. `HookLoad.value` in `src/infusionsim/sensors.py` no longer adds the pendant drop. Test: `test_true_hook_load_does_not_react_to_a_falling_drop`. |
| <a id="r2-m3"></a>R2, M3 | major | A pump run with air in the bag ended 30 s after the air alarm. Nobody answered the alarm and the flush never happened, whatever the end-of-bag practice was. In the reviewer's run 84.8 percent of the dose was delivered and 14.2 percent stayed in the tubing; with a collapsible bag and a flush it was 97.5 percent. | fixed as to the stop rule; documented, not fixed as to the flush. `sim.py` now lets a person answer the air alarm after `alarm_response_min`. A run made for this file (100 mL/h, flush, nominal otherwise): air alarm at 61.8 min, end at 67.2 min, `flush_too_late` and `ended_on_air_alarm` set, 84.8 percent delivered, 14.2 percent in the tubing; without air in the bag the flush is done and 97.5 percent is delivered. The person stops; clearing the air and flushing is not modelled. `docs/model.md` section 13 and section 18, item 18, say this and call the result a lower bound. |
| <a id="r2-m4"></a>R2, M4 | major | The weighing Monte Carlo said that it varied the fluid, but every sample was 0.9 % saline. The devices that weigh assume 1.000 g/mL, so density is their largest bias: +1.55 percent with 5 % dextrose in the reviewer's run. | fixed. `analysis/weighing.py` draws the carrier fluid of each sample in Part 4 and in the controller runs (saline 0.9 %, dextrose 5 %, dextrose 10 %; the shares are an estimate). `docs/results/weighing.md` section 4 reports the error by fluid: weight only +0.22, +1.56 and +3.46 percent (medians). |
| <a id="r2-m5"></a>R2, M5 | major | The pump validation stated inconsistently what was fitted and what was checked. One source text quoted a stale model value (29 percent; the result file has 25.5). The validation ran with a confirmation time of 0 s while the nominal value was 2 s. | fixed. The docstring of `validation/pump_manuals.py` and case 8 of `docs/validation.md` call the whole 2 min column calibration, fitted at 1 and 25 mL/h together, and the longer windows weak checks. The source text of `pump_cycle_pause_frac` in `overlay_pump.yaml` now gives 25.5 and 1.2 percent, as `validation/results/pump_manuals.json` does. `pump_occl_confirm_s` is now 0 in `overlay_pump.yaml`, so the validation uses the nominal value. |
| <a id="r2-minor-1"></a>R2, minor 1 | minor | The jump limits of the weight monitor were not symmetric (0.15 g upwards, 0.233 g downwards). With noise of 0.10 g per reading, twice the top of the parameter range, the reading was 19.5 percent high at 5 mL/h over 3 h. A bag swing of 20 degrees left a lasting offset of +0.44 mL. | fixed. The rule is now the same in both directions (`_reject_step` in `devices.py`). Test: `test_weight_monitor_is_not_biased_by_noise` (noise 0.10 g, 5 mL/h). `docs/results/weighing.md` section 3 gives a change of +0.00 mL for `bag_swings` at the nominal magnitude and -0.11 to +0.14 mL over its range. |
| <a id="r2-minor-2"></a>R2, minor 2 | minor | Liquid that a pump takes back after a downstream occlusion alarm is booked twice by the weight monitor: +2.15 mL (+5.6 percent) after 5 alarms at 100 mL/h. | documented, not fixed. The docstring of `LoadCellMonitor` and `docs/model.md` section 14 state it (about 0.4 mL per alarm). |
| <a id="r2-minor-3"></a>R2, minor 3 | minor | The weighing analysis stopped at 3 h, before the end of the bag. At the end the two monitors that count drops lose the volume that drains after the drops stop. Part 3 also left out the disturbances that hurt only the drop counter. | fixed. `analysis/weighing.py` has a Part 6 with a run to the end of the bag; `docs/results/weighing.md` section 6 gives -7.02 mL (drop count), -4.78 mL (drops and weight) and +0.26 mL (weight only) when the flow has stopped. Section 3 now says that the disturbances that hurt only the drop count are in `docs/results/count_accuracy.md`. |
| <a id="r2-minor-4"></a>R2, minor 4 | minor | Part 3 of the weighing results was noisy. For `bed_raised` the weight-only change was +1.18 mL at the nominal magnitude but +0.17 to +0.44 mL at the low and high magnitudes. Three runs are too few to separate this. | documented, not fixed. Part 3 still uses three runs per disturbance. Its text now says that changes below the scatter of section 1 are not caused by the disturbance, and that the weight column depends on how fast each disturbance is assumed to happen. In the present table the `bed_raised` row reads -0.02 mL (-0.03 to -0.02) for weight only, after the change of the rejection rule (R2, C1). |
| <a id="r2-minor-5"></a>R2, minor 5 | minor | `pump_cycle_uL` and `pump_cycle_pause_frac` were sampled independently although only their product is tied to data. | fixed. `pump_cycle_uL` has no distribution in `overlay_pump.yaml`; only the pause share is sampled (0.1 to 0.4). |
| <a id="r2-minor-6"></a>R2, minor 6 | minor | Some tests passed with a wrong model (the reviewer changed the model on purpose and two tests still passed). Tests were missing for liquid conservation with a pump, a partly blocked inlet, the weight monitor above 300 mL/h and the jump rejection with noise. One test allowed 1.5 percent for the weight reading. | fixed for the missing tests: `test_pump_conserves_the_liquid`, `test_partly_blocked_inlet_gives_a_steady_pressure_and_the_alarm`, `test_weight_monitor_sees_every_flow_rate`, `test_weight_monitor_removes_a_tug_and_a_jump_with_noise`. The alarm window of `test_downstream_occlusion_alarm_and_bolus` is now 27 to 40 s (was 15 to 60 s), and the weight tolerance is 0.8 percent. Status not verified for the rest: the reviewer's deliberate model changes were not repeated, so it is not shown that the two named tests now fail on a wrong model. |
| <a id="r2-minor-7"></a>R2, minor 7 | minor | The pump case ranking had been made with 24 samples and listed inputs that cannot act on a pump line (`pinch_c`, `check_error_sd`, `creep_scale`, `set_error`). | fixed. `docs/results/pump_case.md` was regenerated with 1000 samples; none of the four inputs is in the top ten of either ranking. The checksum remark of R, C2 applies to this file. |
| <a id="r2-minor-8"></a>R2, minor 8 | minor | The hook load leaves out hysteresis and repeatability of the cell (each about 0.5 g on a 1 kg cell) and samples the load at instants, while the converter averages. Neither changes a conclusion, by the reviewer's judgment. | documented, not fixed. `docs/model.md` section 18, item 17. |

### Label and source mismatches found by R2

R2 checked the entries of `overlay_pump.yaml` and `overlay_load_cell.yaml` against the extracted texts of the
manuals and data sheets. It found the cited values to match, with the exceptions below.

| Parameter | Remark of the reviewer | Status on 21.12.2026 |
|---|---|---|
| `tube_compliance_uL_kPa_m` (pump) | The range quoted for a second manual (1.04 to 1.3 uL/mmHg) is 0.97 to 1.42 in that manual. | fixed. The source text now gives 0.97 to 1.42. |
| `pump_inlet_coeff_per_kPa` | The sign of the figure from one manual is the research note's own reading. | open. The source text does not say this. |
| `pump_inlet_ref_kPa` | The value is a choice; the label standard is too strong. | fixed. The label is estimate. |
| `pump_wear_per_h` | The value 0 is a choice; the label derived is too strong. | fixed. The label is estimate. |
| `pump_cycle_pause_frac` | "The model gives 29" is stale. | fixed. See R2, M5. |
| `pump_occl_alarm_kPa` | A selectable level; choice fits better than standard. | open. The label is still standard. The source text says that the level is selectable. |
| `pump_occl_relief_frac` | The bolus column of the manual is one column for all rates, not a value at 25 mL/h. | fixed. The source text says so and gives the share for the other rates (0.73 to 0.82). |
| `tube_od_mm` | One product page is not a standard. The outer diameter belongs to a 3.0 mm bore, while the bore is sampled independently, so the wall area varies by about 25 percent without a source. | fixed as to the label (estimate). Open as to the sampling: the outer diameter (3.9 to 4.3 mm) and the bore (2.6 to 3.1 mm) are still sampled independently. |
| `tube_wall_density_kg_m3` | A data sheet value of other tubing; the label measured is too strong. | fixed. The label is estimate. |
| `lc_noise_g` | The value is twice the bound by choice; estimate, not derived. | fixed. The label is estimate. |
| `lc_creep_frac` | The data sheet figure is the creep reached in 3 min and has either sign; with the model's time constant it implies about 0.0019, and the range allowed one sign only. | fixed. Value 0.001, range -0.0019 to +0.0019, label estimate; the source text gives the arithmetic. |
| `lc_zero_tc_g_K` | A third data sheet states 0.2 g/K on a 1 kg cell, outside the range. | fixed. The range is -0.2 to +0.2 g/K and the source text names the third sheet. |
| `lc_span_tc_per_K` | The nominal value is half the data sheet bound, a choice. | open. The label is still standard and the source text does not say that the value is a choice. |
| `lc_resolution_g` | A placeholder; the label should be choice. | open. The label is estimate. |

### What R2 checked and found correct

As the reviewer reports it; not rerun for this file. Liquid conservation with the pump (largest error 1.1e-4 uL
over 12 cases), the drug balance (largest relative error 4.2e-13), the sign and size of the pump inlet pressure
against a hand estimate, the pump's volume count, the pendulum term, the units and terms of the hook load (apart
from R2, M2), the drop volume calibration on a synthetic weight, and that no device reads the true volume, the
density or future data.

## X: check of the scope decision against the research notes

X compared every factual statement and number in `docs/decision_scope.md` with the notes of the nine research
streams and the README files of the extracted data. It did not edit the decision. It listed 26 statements: 3
that the notes contradict in whole or in part, 3 that no note supports, 1 between weak and unsupported, 18 with
weak support (an abstract only, a single snippet, an inference, or a dropped qualifier), and 1 that it could not
check. The decision text was then corrected in 25 places. The 25 corrections are listed at the end of
`docs/decision_scope.md` under "Corrections after the check" and are not repeated here. For this file the 25
rows of the check were compared with the present text of the decision: each is reflected in it. The decision
itself (build the gravity line as a whole, no multi-infusion pump model) was not changed.

Kinds of corrections:

- A figure attached to the wrong study or the wrong quantity (a 16 percent deviation that belongs to the pump
  arm of another paper; a 14 percent figure that is a share of a range and not a relative error).
- A claim of absence that was stronger than the search: "the one", "the only", "not available anywhere", "no
  standard covers them", "none publishes usable code". These now read "not found in this search", with the
  studies that do exist named.
- A missing read level: sources read as abstracts only, or not opened, are now marked as such.
- Dropped qualifiers put back (adult wards, "for the majority of flow rates and set types", an infusion method
  that the abstract does not state).
- A judgment written as a fact, now marked as a reading or an assumption (that most of the problem is handling,
  that other groups are better equipped, that a computed drop would not change the delivered dose).
- A wrong description of what a study measured (infusion time in patients, not volume at the set outlet).
- The patent flag: the assignee is given as Google Patents lists it, and the text says that the claims were not
  read.
- The timing of the decision against the final version of one research note.

Several corrections weaken a stated reason for the decision. The list in `docs/decision_scope.md` marks them
"weakens".

What X could not check, by its own account:

- "The second option of the brief": the brief is not in the notes. The statement was left as it was.
- X compared the decision with the notes. It does not say that it opened the original papers, so an error in a
  note is not found by this check. One statement was checked directly in a file of the unpublished Dripito v3
  folder (`dripito-v3/research/hydraulics_findings.md`).
- Its line references into the notes were spot-checked in five places only and may be off by a few lines.
- It records what the notes themselves had not opened: a supplement with error metrics, a data record that
  returned HTTP 403, the claims of the patent, and the full texts of three standards.

X also lists two conflicts between notes that the decision does not mention: whether records for two cited
authors exist, and two different readings of an insulin loss figure. Both are recorded in
`research/prior_art.md` as disagreements between the notes.

## Y: audit of the parameter entries against their sources

Y audited three files as they stood at the time of the audit, before the corrections listed below:
`params_base.yaml`, `overlay_pinch_valve.yaml` and `disturbances.yaml`, all in `src/infusionsim/data/`. It
checked and did not fix. It had no web access; it used the saved raw texts, the extracted data and the research
notes, and it redid the arithmetic behind the derived values.

### Counts

These are the audit's own counts. They were not recounted for this file.

| Verdict of the audit | All | `params_base` | overlay | disturbances |
|---|---|---|---|---|
| entries checked | 88 | 64 | 7 | 17 |
| confirmed | 24 | 17 | 1 | 6 |
| confirmed at notes level only (the evidence is a note or an extracted file, not raw text) | 14 | 12 | 0 | 2 |
| differs from the source | 5 | 4 | 0 | 1 |
| not found in any source | 1 | 1 | 0 | 0 |
| label too strong | 4 | 3 | 0 | 1 |
| distribution not supported by the source | 5 | 3 | 0 | 2 |
| estimate or choice with no source claimed and no number to check | 27 | 20 | 2 | 5 |
| skipped (creep amplitudes, left to another check) | 8 | 4 | 4 | 0 |

So 38 of the 88 entries matched their source, 14 of them only at the level of the notes. 15 entries had a
problem (differs, not found, label too strong, or distribution not supported). 35 had nothing to check or were
skipped. The arithmetic of the derived values was reproduced (drop volume mean and SD, drop rate slope, cannula
coefficient, drip resistance, tube compliance, valve speed), with one false sentence found in a source text
(item 2 below) and one value that did not follow from its own arithmetic (item 3).

### What was corrected

The audit changed no file. It listed 16 items: 15 that ask for a change and 1 that asks to keep an entry as it
is. The table gives each item and what the parameter files show on 21.12.2026. By the check made for this file,
10 of the 15 are done in the parameter files and 5 are done in part.

| Item | Entry | What the audit found | Status on 21.12.2026 |
|---|---|---|---|
| <a id="y-1"></a>Y, 1 | `check_interval_min` | The note cited the wrong page and a stronger wording ("hourly") than the page has, and used a study's own reading interval as a nurse's interval. | fixed in `params_base.yaml`: the note quotes "Check the IV infusion rate regularly" and says that no interval is given. Open: the two research notes that the audit named still carry the hourly wording (`research/notes/E1_patient_disturbances.md` row 35, `research/notes/E1_sub_prescriptions.md` line 25). |
| <a id="y-2"></a>Y, 2 | `can_k_quad` | The sentence "at 25 mL/h this term is below 0.01 Pa" is false; it is 2.8 Pa. The 1000 mm test head is an assumption, because the maker does not state its test method. | fixed. The source text gives 2.8 Pa against 69 Pa and calls the head an assumption. |
| <a id="y-3"></a>Y, 3 | `valve_res_um` | The source gives 0.42 um (three counts of 0.14 um); the value was 0.5. | fixed. The value is 0.42. |
| <a id="y-4"></a>Y, 4 | `p_cap_Pa` | The physics note recommends the cycle mean, about 40 Pa; the value was 55 Pa. An estimate without a distribution. | fixed as to the value (40 Pa). Open as to the distribution: there is none. |
| <a id="y-5"></a>Y, 5 | `room_warms` | The temperature range is one ICU, not two, and the "daytime peak 13:00 to 16:00" is the peak of a comfort index at another site, not of a temperature. | fixed in `disturbances.yaml`: one ICU, and the peak is no longer cited. Open: row 29 of `research/notes/E1_patient_disturbances.md` still has both statements. |
| <a id="y-6"></a>Y, 6 | `drop_vol_uL` (citation) | The 51.8 uL of one bench run was cited from the wrong file. The tolerance of the standard is quoted from a paper, not from the standard. | fixed as to the file (`run_summary.csv`). Open: the text does not say that the tolerance is quoted second-hand. |
| <a id="y-7"></a>Y, 7 | `can_id_mm` | A number from a summarising fetch of a product page, never seen as raw text, labelled standard, with no distribution although the bore enters with the fourth power. | fixed in part. A range of 0.47 to 0.53 mm was added and the source text states how the number was read. Open: the label is still standard, and `can_len_mm` does not cite the full-text paper that confirms 19 mm. |
| <a id="y-8"></a>Y, 8 | `temp_c` | Labelled measured, but the value 27.0 is in no source; only the range is measured. | fixed. The label is estimate and the note says that the central value is not from a source. |
| <a id="y-9"></a>Y, 9 | `z_bag_m` | Labelled standard for a sentence of an adult nursing text plus an estimated site height. | fixed. The label is estimate. |
| <a id="y-10"></a>Y, 10 | `arm_raised` | "The slope of 0.74 mmHg per cm is measured" is wrong: it is hydrostatics. | fixed. The source text says "hydrostatics (derived)". |
| <a id="y-11"></a>Y, 11 | `set_error`, `check_error_sd` | The cited study points to a much wider human setting error than SD 0.10 with limits of plus or minus 0.3, and the quoted "overall" figure also contains the drop volume error. | fixed. `set_error`: SD 0.20, limits plus or minus 0.45, and the note quotes the human figures. `check_error_sd`: range 0.05 to 0.25. The note calls the SD a guess below the published figures. |
| <a id="y-12"></a>Y, 12 | `end_action` | The flush weight of 0.26 follows from a figure for gravity and pump sets together. The same abstract gives more than 90 percent unflushed for gravity sets. | fixed. The weights are 0.60 clamp, 0.30 leave, 0.10 flush. |
| <a id="y-13"></a>Y, 13 | `tube_id_mm`, `reg_width_mm` | The range 2.9 to 3.1 mm left out the only other opened number (2.6 to 2.8 mm). The regulator width is fixed while the bore is sampled. | fixed as to the range (2.6 to 3.1 mm). Open as to the width: see R, m12. |
| <a id="y-14"></a>Y, 14 | `crying` | The upper end of the range, 34, is a figure in cmH2O read as mmHg; the quoted range ends at 25 mmHg. | fixed. The range is 5 to 25 mmHg (magnitude 15). |
| <a id="y-15"></a>Y, 15 | `chamber_tilted`, `stand_bumped` | The upper ends of the ranges (30 and 40 degrees) are beyond the 20 degrees that were tested. | fixed for `chamber_tilted` (10 to 20 degrees). Open for `stand_bumped`: the range still ends at 40 degrees; the text says that there is no source for the motion. |
| <a id="y-16"></a>Y, 16 | `drop_temp_coeff` | No source number anywhere; the file says "from memory". Keep the label estimate. | unchanged, as the audit asked. Label estimate, "not checked against an opened source". |

### Labels

Changed after the audit: `temp_c` from measured to estimate, `z_bag_m` from standard to estimate. `tube_id_mm`
went from standard to estimate after R, M3. For `arm_raised` the label was already estimate; the word
"measured" was taken out of its source text.

Questioned by the audit and not changed: `can_id_mm` and `can_len_mm` (standard, from a fetch summary),
`tube_len_m` (standard; the audit accepts it only as the specification of one product), `straining` (measured;
adults at maximal effort, used for a child; the source text says so), and `pvp_mmHg` (measured, from an abstract
only; the audit finds that the label fits the definition).

### Other remarks of the audit

- Sources in the notes that the parameter file had missed. Now used: the chamber dimensions of a modelling paper
  (`chamber_len_m` 0.0645 m, `chamber_vol_mL` 8.0 mL) and the cycle mean for `p_cap_Pa`. Not used: a surface
  tension of 0.0728 N/m in an extracted data file (`sigma_N_m` still says "from memory"), and an extension set
  example of 6.4e10 Pa s/m3 that lies above the upper bound of `r_set_extra_ref` (still 5e10).
- Keys that the code read with a default but that were not in the parameter files. Eight of the nine are now in
  `params_base.yaml` (`dt_s`, `t_max_factor`, `alarm_response_min`, `dt_transport_s`, `n_r`, `dx_m`,
  `visc_rel`, `wall_k_m_s`). `wall_capacity_ratio` is still only a default in `line.py`.
- Estimates without a distribution, although the label rule asks for one. Still without: `bag_layer_mL`,
  `z_site_m`, `p_collapse_mmHg`, `p_cap_Pa`, `sigma_N_m`, `f_mix`, `valve_x_occ_mm`, and `bag_mix_fraction`,
  which the file treats as a scenario. `reset_creep_on_check` now has one.
- The audit noted that the fallback values in `sim.py` agreed with the parameter file. Two no longer do:
  `sim.py` falls back to 0.5 for `valve_res_um` and 15.0 for `sensor_tilt_limit_deg`, the file has 0.42 and
  20.0. The file values are used, because the keys are present.

### What remains unverified

- The 14 entries confirmed at notes level only: `flush_mL`, `z_heart_m`, `chamber_len_m`, `pool_vol_mL`,
  `r_drip_ref`, `p_cap_ripple_Pa`, `drop_cv`, `sigma_rel`, `sigma_N_m`, `tube_len_m`, `r_set_extra_ref`,
  `hub_vol_mL`, `arm_lowered`, `bed_raised`.
- `drop_temp_coeff`: no source found.
- The 27 estimates and choices that claim no source.
- The 8 creep amplitude entries, which Y skipped. R looked at them: the number was reproduced, and the
  distribution was found not defensible (R, M1 and R, M2).
- Documents that the audit did not open: the thesis PDF behind the creep and free-flow data (checked through its
  extracted data only), the cannula product page (never saved as raw text; it is the source of the bore and of
  the 20 mL/min flow), the note behind the motor speed of the valve, the makers' documents behind the bag
  overfill table, and two papers read as abstracts only (the flush volume and the share of unflushed sets).
- The 2013 edition of the cannula standard could not be opened; the test head comes from the 1996 edition.

## What the reviews did not cover

By the reviewers' own statements:

- R did not check `src/infusionsim/adapters/dripito_v3.py` beyond one call, or `src/infusionsim/cli.py`.
- R did not rerun any validation script and did not recheck the extraction of the thesis curves.
- R made no runs with the 60 drops/mL overlay; it read only the published result file.
- R read the code for wall uptake and for the layered bag but did not run it.
- R did not spot-check the magnitudes and sources of `disturbances.yaml` (Y audited them).
- R did not rerun `analysis/drop_to_patient.py` or `analysis/disturbances.py`.
- R checked parameters against notes, extracted data and README quotes, not against every original paper.
  Numbers that exist only as fetch summaries cannot be verified offline.
- R did not check the physics of the pendant drop, chamber flooding at large reflux, or the viscosity path for
  fluids other than saline.
- R2 gives no list of what it left out. Its stated scope is the pump, the hook load cell and the weighing
  devices; the code and data, not the author's conclusions; nominal parameters unless stated. It reports that
  two swing cases of its own script ran without their event and were replaced by another script.
- X: see "What X could not check" above.
- Y audited three parameter files only, skipped the creep amplitudes, had no web access, and did not open the
  documents listed under "What remains unverified".

From the scope lines of the reviews and the commit log:

- No review covers what was added after R2: the setup catalogue (`setups.yaml`), the Dripito v1 and v2 sensing
  models (`adapters/dripito_versions.py`, `dripito_versions.yaml`), the low-cost pump overlay
  (`overlay_pump_lowcost.yaml`), the changes to `devices.py`, `line.py`, `pump.py` and `sim.py` that came with
  them, and everything added after commit `ca68761`.
- No review states that it covered the 3D view (`view.py`, `viewer/`), `overlay_revb_set.yaml`, or
  `analysis/count_accuracy.py`, `analysis/revb_set.py` and `analysis/setups.py`.
- The parameter entries of `overlay_microdrip_60.yaml` were audited by none of the four checks. The entries of
  the pump and load cell overlays were checked by R2 against extracted texts, not by Y.

## Changes after the reference commit

Written on 21.12.2026 by the agent that prepared the release, who also made these changes. Nobody independent
has reviewed them.

Findings whose status moved:

- R, C2, first open point (stale checksums): closed. The three Monte Carlo tables were written again on the
  present code with 1000 samples per arm. `python tools/check_results_fresh.py` reports all six files as fresh
  (checksums `090594767de7`, `7a3b827754b0`, `b4ea21e36e83`), and CI runs that check. No number in the three
  tables changed against the versions of 15:13; the lines that differ are the checksum and the time.
- R, C2, second open point (result files without a checksum): verified by running. All other analysis scripts
  (`drop_to_patient`, `disturbances`, `count_accuracy`, `weighing`, `setups`, `revb_set`) and all eight
  validation scripts were run again on the present code. Every table, result file and figure came out identical
  to the stored one, except the time stamp in `docs/results/setups.md`. These files still carry no checksum, so
  the check has to be repeated by hand after a change of the model.
- R, M3 (dose left in the line against the set volume): the report the reviewer asked for now exists. Every run
  gives the liquid left in the set by place (`Result.info["set_liquid_end_mL"]`), and case 7 of
  `docs/validation.md` has an addendum that lists it for the two measured sets in two end states. Case 7 still
  fails; the addendum is a description and no validation.
- R, m7 (ranking with few runs): fixed in part. `format_ranking` now prints a sentence when there are fewer than
  10 runs per sampled input, saying that the shares are mostly noise and can exceed 100 %. There is still no
  bootstrap interval, and the encoding of categorical inputs is unchanged.

Added after the reference commit and covered by no independent review:

- the component library (`src/infusionsim/components.py`, `data/components.yaml`) and the scenario key `line:`;
- extension elements in series and the liquid left in the set (`line.py`, `sim.py`);
- the checks on scenario files, overrides written as full entries, and the rule that a registered device counts as
  a monitor by its class attribute `passive` (`scenario.py`);
- the collection of Monte Carlo outputs that are missing in some runs (`uq.py`);
- the tracer comparison script (`validation/tracer_timecourse.py`) and the four examples in `examples/`.

What was done to check them: tests for each (`tests/test_components.py`, `tests/test_uq.py`,
`tests/test_tracer_script.py`, `tests/test_examples.py`), and a comparison of five reference runs and one
parameter sample before and after the changes, which are identical apart from one new output field. The
component values themselves were taken from the research notes; several rest on a summary of a manufacturer page
or on a search snippet, and each entry says so.

Found while the examples were written, and still open:

- A flush that comes after the drip chamber has run dry does nothing in the model (the run sets `flush_too_late`
  and the person clamps). At 200 mL/h this happens when the person acts 2 min after the bag is empty. The base
  value of `end_delay_min` is 5 min with a range of 0 to 30 min. How often a sampled flush is too late at high
  rates was not counted.
- The drop-rate controller of this package does not alarm on a full occlusion of 60 s in one example run, because
  a drop still falls while the tube wall takes up liquid; it opens the valve meanwhile, so the flow is above the target when
  the occlusion ends. `examples/device_developer.py` shows the run; `docs/examples.md` describes it.
- `end_delay_min` is used twice: before the flush bag is hung and again before the clamp is closed after it.
- The clamp opening cannot be held fixed while another parameter changes; the simulator always sets the clamp
  for a drop rate. `examples/teaching_gravity_line.py` works around this with a search.
