# Rev-B drop monitor bench data, merged and analysed (derived numbers)

Prepared 21.12.2026 from the bench data of the Dripito Rev-B repository, https://github.com/Gluflex/dripito (DOI 10.5281/zenodo.20199232). The CSV files and the figure were made with local scripts that are not part of this repository (python -I, numpy only): `research/scratch/L_local_data/analyse_morning.py`, `analyse_pm.py`, `fig_revb.py`, helpers `common.py`, `lib.py`.

## Origin and licence

- Source repository (read only): https://github.com/Gluflex/dripito (DOI 10.5281/zenodo.20199232), written `dripito-revb/` in this file. Raw files: `dripito-revb/data/raw/2026-05-13_macro20_50mlh_<NN>_board1.csv` (device drop rows), `..._scale.csv` (balance), and `.../2026-05-13_pm_position_drift/`, `.../2026-05-14_pm/`. Inventory used as a guide: `dripito-v3/research/revb_data_inventory.md`, a file in an unpublished project folder that is not part of this repository.
- Licence of the source data: "Code, firmware, docs, data: CC BY 4.0" (`dripito-revb/README.md`, section License; not checked again in the licence check of 21.12.2026). Zenodo DOI in `CITATION.cff`: 10.5281/zenodo.20199232 (software record; the data README says the full dataset "will be deposited on Zenodo under CC BY 4.0").
- The raw Rev-B files are not copied here. The files below contain re-formatted drop times and a de-duplicated balance series.

## What was measured, as far as the docs say

Quotes from `dripito-revb/docs/testing-and-validation.md` unless named:

- Date and place: "2026-05-13", "ETH GHE lab, light-controlled", "Board 1 (only)".
- Set: "Macro 20 gtt/mL nominal" (single drip set; `limitations.md` section 10: "labelled macro 20 gtt/mL (nominal 50 µL/drop)"). Brand, tubing material, tubing length and head height are not recorded. `limitations.md` section 13 says only "A single head height (drip chamber to TOP beam) was used", which is the sensor position, not the bag height.
- Fluid: "Water, ρ = 1.000 g/mL" (`docs/results.md`). Temperature not recorded. This folder uses 0.9977 g/mL (pure water at 22 °C, assumed, about 0.2 % lower than the 1.000 used by Rev-B; 20 to 25 °C would change it by only +0.05 % to -0.07 %).
- Outlet: no cannula. `limitations.md` section 2: "The scale captures mass at the end-of-tubing orifice (where they fall out into the catch vessel)." `docs/results.md`: "The divergence is a bench-measurement artefact of dripping into open air". So the line ends in a free drip onto the balance pan or a vessel on it.
- Clamp: roller clamp, nominal 50 mL/h target, not repeatable: `docs/bench/2026-05-13_V_50_01.md`: "the roller clamp was set to nominal 50 mL/hr but the gravimetric measurement gives 93.09 mL/hr". Actual flows 38 to 120 mL/h (below). V_50_03 "executed with a deliberately slower clamp setting after the first V_50_03 attempt landed in the streaming-regime" (`2026-05-13_V_50_03.md`).
- Balance: "Mettler-Toledo MS-series precision scale (±0.0001 g) streaming SICS SIR at ~23 Hz". 4 decimals in the file.
- Device: beam separation 10.2 mm; the drop is counted where it forms at the chamber tip orifice.

## Time base and its reliability (a)

- Drop file: `abs_ms` is the STM32 uptime in ms at the drop event (firmware time). The scale file `t_ms` is the PC monotonic time since the scale logger started (`tools/log_scale.py`, `t_ms = int((time.monotonic() - t0) * 1000.0)`). The UART capture file carries no host timestamp in the morning runs (`tools/log_uart_run.py` writes the device line only).
- Rev-B's own alignment assumption: `tools/match_scale_drops.py` docstring: "The scale stream's t_ms starts at the same wall-clock moment as the UART capture (the bench orchestrator launches them within ~1 s), so matching by elapsed-since-start time is robust without explicit clock sync." The same tool takes `uart_t0_ms = abs_ms of the first drop`. I use the same convention: `t_uart_s = (abs_ms - abs_ms[0]) / 1000`, scale time `t_s` as logged, offset tau = 0 between them.
- Evidence against a ~1 s alignment: `docs/bench/2026-05-13_V_50_05.md` says "handle the ~22 s offset between UART and scale start"; `V_50_03.md` says "Scale stream was running ahead of the UART for ~90 s after the reflash; both were killed and restarted aligned". In V50_01 the scale sees no inflow before t = 15.8 s and in V50_02 none before t = 33.1 s, while the device already counts drops from UART t = 0. Both would fit a startup offset or a filling delay of the line; the data cannot tell. The `_perdrop.csv` lag of +0.25 s median is produced by nearest-step pairing, so it does not verify the offset.
- Quantified sensitivity (`alignment_scan_60s.csv`, tau from -30 to +60 s in 5 s steps): the mean ratio of scale mass to counted drops over 60 s windows moves from 55.65 to 54.29 uL (V50_02), 53.28 to 52.14 (V50_03), 52.35 to 51.93 (V50_05). So an unknown offset of tens of seconds changes the run mean by at most about 2 %. The SD of the windows has no sharp minimum in tau (see file), so the data cannot fix the offset better than a few tens of seconds. Windows that overlap a UART gap are excluded in the main statistics, and the gap edges move with tau.
- For `pm_*` files (13.05.2026 afternoon, `2026-05-13_pm_position_drift`) the UART log has a host timestamp (seconds since capture start, first tab-separated field) and the scale CSV has `t_s` from the same kind of host clock; I assumed both start together and counted drops with host time inside the scale window. For the 14.05.2026 raw captures there is no host time in the UART log, so only whole-run numbers are possible.

## Files

| File | Columns |
|---|---|
| `V50_01_drops.csv` ... `V50_05_drops.csv` | drop_N, abs_ms, t_uart_s (seconds since first drop in the file), interval_s, after_gap (1 if the interval before this drop is longer than 2.5 x median) |
| `V50_01_scale_dedup.csv` ... `V50_05_scale_dedup.csv` | t_s, mass_g_raw, mass_g_continuous (V50_02 tare removed by adding the jump back; identical to raw elsewhere), n_rows_merged (identical `t_ms` rows averaged) |
| `window_ratios.csv` | run, window_s (60 or 300), t_start_s and t_end_s (scale time), scale_mass_gain_g, chamber_drops, ul_per_drop (mass / 0.9977 / drops), scale_flow_mlh, outlet_steps, overlaps_uart_gap. Sliding windows, 10 s step, start at flow onset, tau = 0. |
| `window_stats.csv` | mean, SD, CV, min, max per run and window length, for gap-free windows (overlapping, 10 s step), non-overlapping windows, and all windows including gap windows |
| `flow_bins_60s.csv` | 60 s bins from flow onset: scale mass gain, scale flow, counted drops, drop rate per hour, uL per drop, gap flag |
| `outlet_steps.csv` | landing events of drops at the tubing outlet on the balance (time, jump in mg) |
| `quantisation_expectation.csv` | Monte Carlo of the scatter expected from drop counting and outlet-step quantisation alone |
| `alignment_scan_60s.csv` | sensitivity of the 60 s window statistics to the assumed offset |
| `run_summary.csv` | one row per run, all summary numbers used in the notes |
| `pm_drops.csv`, `pm_scale_dedup.csv`, `pm_run_summary.csv` | the 11 afternoon runs of 13.05.2026 and the 3 gravimetric runs of 14.05.2026 |
| `fig_window_ratios.png` | window ratios and 60 s flow bins for V50_02, 03, 05 |

De-duplication: the balance stream repeats the same reading several times per timestamp (4574 to 13738 rows per run, but only 1270 to 6291 distinct timestamps, about 10/s in V50_01 to 04 and 2/s in V50_05). I averaged rows with identical `t_ms`.

## Known problems of the source data (found in this re-analysis)

1. **V50_02 gravimetric mass in Rev-B is wrong.** The scale file shows a tare at t = 26.5 s: mass goes from 5.6004 g to 0.0000 g in two steps of -2.8002 g (status S), then rises to 18.9102 g at t = 600 s. Rev-B takes 18.9102 - 5.6036 = 13.3066 g (log: 13.3097 g, "Gravimetric flow rate 83.55 mL/hr"; `docs/bench/2026-05-13_V_50_02.md`: "Total mass: 18.91 g at stream end; net 13.31 g over the active-drip window"). The first reading 5.6036 g was a residual load that was zeroed afterwards. The water that arrived after the tare is 18.87 g from flow onset (18.91 g from the tare), so the flow is 120 mL/h and the mass per counted drop is 55.8 uL, not 83.55 mL/h and 39.26 uL. This changes the Rev-B conclusion that drop volume ranges 39 to 186 uL with flow rate (see the notes file [research/notes/L_local_data.md](../../notes/L_local_data.md)). With the corrected mass, V50_02 agrees with the other runs: about 52 to 56 uL per chamber drop for scale flows from 38 to 120 mL/h.
2. **UART gaps.** V50_01 has one gap of 44.5 s, V50_03 two (21.8 s and 46.8 s), V50_04 ten (370 s in total). In V50_01 and V50_03 the scale flow does not dip while the device logged no drops (60 s bins: V50_01 95.7, 93.5, 89.8 mL/h; V50_03 67.3 down to 62.8, then 60.5 mL/h), so the gaps look like missed detections, not drip pauses. This is an inference from the scale; no camera or second counter exists. If the gap time is filled with drops at the median interval (21 drops in each of V50_01 and V50_03), mass per drop becomes 55.5 and 53.0 uL instead of 73.4 and 59.2 uL.
3. **Mass per drop changes in step at the outlet**, see the steps in the notes: the outlet drop is about 40 mg, the chamber drop about 52 to 56 uL, so there are about 1.3 outlet drops per chamber drop (1.24 to 1.37 for runs 01 to 05 after filling UART gaps; 1.39 to 1.73 for runs 01, 03 without that correction). Rev-B writes "end-orifice drop counts 1.5-2× the chamber-drop counts" in `limitations.md` section 2; the higher figures are consistent with missed chamber counts and with the tare error above.
4. V50_04 is not usable for window statistics (10 gaps, 370 s without counts). V50_03_streaming and V50_04_aborted are not processed (no valid pairing; abort run has a device timer reset, abs_ms spans -16.4 s).
5. The scale transient after each outlet drop (peak about 3 to 6 mg above the settled value, decay within about 1.5 s) is inside the step size used here (jump at 0.3 s). At 2 distinct timestamps per second (V50_05) the transient is not resolved and about 10 % of step events are split or merged (sum of steps = 1.106 x scale gain).
6. Water density: Rev-B used 1.000 g/mL. Here 0.9977. All uL per drop numbers in this folder use 0.9977; mass numbers in grams are unaffected.

## Afternoon and 14.05.2026 runs (usable for whole-run numbers only)

Runs last 60 to 180 s with 9 to 24 drops, so one drop is 4 to 11 % of the count and 60 s or 300 s windows cannot be formed. Whole-run mass per counted drop is in `pm_run_summary.csv` (11 runs of 13.05 pm: 51.5 to 59.4 uL except `iter5b_top_low_highpos` 79.2 uL, where the device missed drops, and `iter5_pos2`, 0 drops; 14.05: 44.9, 49.9, 51.3 uL; all with +-4 to 11 % from drop and step quantisation).
