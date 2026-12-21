# Stream L: local data (DropAdjust thesis and Rev-B bench), 21.12.2026

Data folders written: `research/data/dropadjust_thesis/` and `research/data/revb_bench/` (each has a README with provenance, columns, problems). Scripts: local, not committed. In the source table, `dripito-v3/` is the private Dripito project folder (unpublished, held by the author) and `dripito-revb/` is the public repository https://github.com/Gluflex/dripito. All files below were read in full from local disk on 21.12.2026; nothing was fetched from the web.

## 1. Answer (15 lines)

1. DropAdjust (Donders 2021) gives creep time courses of flow at a fixed roller clamp or pincher on 3.0 x 4.1 mm PVC at 1.87 m head: 100 mL/h start, 50 to 60 min, 4 runs each, and 21 mL/h start, 6 h, 1 run each. They are tenth-order polynomial derivatives, not raw flow. I extracted them from the PDF vector graphics, and the extraction reproduces the thesis's own 6 h and 60 min error numbers.
2. At a fixed roller clamp the flow drops 14 to 20 % between minute 5 and minute 50 (Figure 84 curves). At 21 mL/h start, with 15 min settling before recording, the roller clamp still falls from 19.0 to 15.2 mL/h at 50 min (-20 %) and to 13.5 mL/h at 360 min (-29 %). A plastic wheel alone falls to 52 to 55 % of its 5 min value by minute 50, a steel 14 mm pincher to 63 to 70 %, a steel 44 mm pincher to 55 to 70 %.
3. Flow versus stage position is very steep: for a 14 mm pincher the flow drops from 200 to about 15 to 35 mL/h over 0.06 mm of travel (about 3000 mL/h per mm). Free flow of the whole set at 1.87 m with no cannula is 18,771 to 19,345 mL/h.
4. The thesis has no drop data and no drop volume. It cannot calibrate the drop-to-volume coupling. Flow was measured by a load cell under a measuring cup (free drip, 21 degC assumed).
5. Rev-B: the only paired data (drops at the chamber, mass at the tubing end) show that scale mass per counted chamber drop is constant at 52 to 55 uL over 60 s and 300 s windows, with scatter equal to the counting and outlet-step quantisation floor (60 s: CV 1.7, 2.5, 2.7 % observed against 1.6, 3.0, 3.1 % floor; 300 s: 0.36, 0.48, 0.69 % against 0.33, 0.44, 0.70 %).
6. That holds only for a free-drip outlet on a balance, rates 48 to 120 mL/h, one 20 gtt/mL set, and an unknown time offset of tens of seconds between the two clocks (the run mean moves by at most 2 % over a -30 to +60 s offset). It says nothing about a closed line into a vein.
7. Error found in the Rev-B record: the V_50_02 gravimetric mass (13.3097 g) subtracts a residual 5.6 g that was tared away at t = 26.5 s. The scale shows 18.87 g (120 mL/h, 55.8 uL per drop), not 13.31 g (83.55 mL/h, 39.26 uL). Rev-B's "39 to 186 uL, 4.7x, flow-rate dependent drop size" claim loses its low end. UART gaps in V_50_01, 03, 04 (44.5 s, 21.8 s + 46.8 s, 370 s in total) explain the high end; with gaps filled the drop volume is 53 to 58 uL in all four runs.
8. The outlet drop on the balance is about 40 mg (39.6 to 42.0 mg by run, SD 1 to 3 mg), so about 1.3 outlet drops per chamber drop, not 1.5 to 2.

## 2. Source table

| Source | Location | Read | Date |
|---|---|---|---|
| Donders, DropAdjust MSc thesis, TU Delft 2021 | `dripito-v3/research/downloads_20261220/flow-mech/tudelft_dropadjust_thesis.pdf` and `dropadjust.txt` | full text, figures rendered and vector data extracted | 21.12.2026 |
| Rev-B data README, results, limitations, testing-and-validation, bench notes V_50_01, 02, 03, 05, position-drift README, 14.05 README | `dripito-revb/data/README.md`, `...\docs\*.md`, `...\docs\bench\*.md` | full text | 21.12.2026 |
| Rev-B raw morning runs 01 to 05 (drop CSV, scale CSV, perdrop CSV), afternoon 13.05 runs, 14.05 captures | `dripito-revb/data/raw/` | all numbers computed from the files | 21.12.2026 |
| Rev-B inventory | `dripito-v3/research/revb_data_inventory.md` | full text, its warnings applied | 21.12.2026 |
| Rev-B tools (`match_scale_drops.py`, `log_scale.py`, `log_uart_run.py`, `bench_capture_paired.py`) | `dripito-revb/tools/` | read for clock handling | 21.12.2026 |

## 3. Rev-B: window analysis and outlet steps (tasks c and d)

Method: scale = deduplicated, tare-corrected mass, 1 s median smoothing; drops counted from the device file with UART time = (abs_ms - first abs_ms), tau = 0; windows start at flow onset and slide in 10 s steps; windows overlapping a UART gap (interval > 2.5 x median) are excluded from the statistics. Density 0.9977 g/mL (22 degC assumed; Rev-B used 1.000). Floor = Monte Carlo with a perfectly regular chamber drip and a regular outlet drip at the measured intervals and random phases. Files: `window_stats.csv`, `quantisation_expectation.csv`, `run_summary.csv`.

| Run | Counted drops | UART gaps | Scale gain (g) | Scale flow (mL/h) | Mass per counted drop, whole run (uL) | Same, gaps filled (uL) | 60 s windows: n, mean +- SD (CV), range (uL) | 60 s floor CV | 300 s windows: n, mean +- SD (CV), range (uL) | 300 s floor CV |
|---|---|---|---|---|---|---|---|---|---|---|
| V50_01 | 65 | 1 (44.5 s) | 4.7605 | 93.2 | 73.4 | 55.5 | 5, 54.50 +- 0.73 (1.35 %), 53.59 to 55.37 | 1.49 % | none fit | 0.35 % |
| V50_02 | 339 | 0 | 18.870 | 120.1 | 55.8 | 55.8 | 46, 55.17 +- 0.95 (1.71 %), 53.02 to 57.23 | 1.58 % | 22, 55.06 +- 0.20 (0.36 %), 54.72 to 55.53 | 0.33 % |
| V50_03 | 180 | 2 (21.8 s, 46.8 s) | 10.635 | 64.0 | 59.2 | 53.0 | 43, 52.93 +- 1.31 (2.47 %), 49.87 to 55.20 | 3.02 % | 19, 52.81 +- 0.25 (0.48 %), 52.43 to 53.39 | 0.44 % |
| V50_04 | 40 | 10 (370 s total) | 7.401 | 44.6 | 185.4 | 58.4 | no valid window | 2.63 % | no valid window | 0.66 % |
| V50_05 | 153 | 0 | 7.908 | 47.7 | 51.8 | 51.8 | 54, 52.22 +- 1.39 (2.67 %), 48.57 to 54.59 | 3.13 % | 30, 52.18 +- 0.36 (0.69 %), 51.53 to 52.96 | 0.70 % |

- Windows overlap (10 s step), so n counts correlated windows. Non-overlapping 60 s windows (V50_02: 8, mean 55.09 +- 0.54; V50_03: 8, 52.71 +- 0.95; V50_05: 9, 52.09 +- 1.90 uL) give the same picture; 300 s windows give n = 1 and are in `window_stats.csv`.
- Windows that overlap a gap (not used above): V50_03 60 s windows reach 1008 uL per counted drop, V50_01 169 uL; this shows what a missed-detection gap does to a ratio estimate.
- Scale flow differs from the Rev-B log in V50_02 only (120.1 against 83.55 mL/h); the others agree within 0.2 %: Rev-B 93.09, 64.07, 44.66, 47.72.
- Drop interval statistics (device, gap intervals excluded): median 2.06, 1.634, 2.945, 4.279, 3.939 s for 01 to 05; CV 2.7, 8.9 (includes a 3.4 s stall), 3.6, 32.7 (many gaps), 2.25 %; 5th to 95th percentile 1.95 to 2.14 s (01), 1.51 to 1.73 s (02), 2.79 to 3.14 s (03), 3.78 to 4.06 s (05). Intervals longer than 1.3 x median: V50_01 one (44.5 s), V50_02 two (3.17 s at t = 172.8 s and 3.40 s at t = 470.2 s, both about 2 x median, so probably one missed drop each, 0.6 % of the count), V50_03 two (21.8 s and 46.8 s, contiguous from t = 489.9 to 558.5 s), V50_05 none. No interval shorter than 0.7 x median in any run. Single missed drops therefore look rare in 02 and 05.
- Slow trend at fixed clamp (60 s bins, `flow_bins_60s.csv`): V50_02 130.1 to 114.4 mL/h over 8 min (-12 %), then 115.5; V50_03 67.3 to 62.8 mL/h over 7 min (-7 %); V50_05 48.4 to 47.0 mL/h over 9 min (-3 %, step-like); V50_01 95.7 to 89.8 mL/h over 2 min (-6 %). The counted drop rate follows the scale flow in each run (`fig_window_ratios.png`), so the coupling ratio does not drift.

Outlet steps (task d), `outlet_steps.csv`, `run_summary.csv`: the scale shows clear discrete steps, one per drop landing on the pan: a rise of about 40 mg in 0.1 to 0.2 s, an overshoot of 3 to 6 mg, and a decay to the settled value within about 1.5 s (example: V50_03 at t = 100.7 s, 9.5629 g to 9.6063 g peak to 9.6027 g settled). Whole-drop steps (35 to 46 mg), median and SD: V50_01 39.95 +- 1.49 mg (n 91), V50_02 39.55 +- 2.66 (337), V50_03 41.98 +- 1.67 (212), V50_04 41.75 +- 1.72 (153), V50_05 39.86 +- 1.07 (160). Estimated outlet drop interval (mass gain / step): 1.55, 1.19, 2.37, 3.38, 3.02 s. Chamber-to-outlet drop rate ratio, gaps filled: 1.31, 1.37, 1.24, 1.30, 1.29. Quantisation: a 60 s window holds 20 to 50 chamber drops and 20 to 50 outlet drops, so one drop on either side shifts the ratio by 2 to 5 %; for 300 s by 0.4 to 1 %. That is the floor in the table and it is as large as the observed scatter, so the window method cannot show any real coupling variability below about 1 % (60 s) or 0.3 % (300 s). Step detection is unreliable in V50_05 (balance logged 2 timestamps per second; step sum = 1.106 x scale gain) and in V50_02 where outlet drops fall 1.2 s apart (step sum = 0.94 x gain).

Afternoon and 14.05 runs (`pm_run_summary.csv`): 60 to 180 s long, 9 to 24 drops, so windows are impossible. Mass per counted drop 13.05 pm: 51.5 to 59.4 uL (10 runs; scale flow 38 to 62 mL/h), 79.2 uL for `iter5b_top_low_highpos` (device counted 9 drops, which Rev-B itself marks as missed drops), no drops in `iter5_pos2`. 14.05: 44.9, 49.9, 51.3 uL (scale flow 22 to 25 mL/h; alignment unknown). Single-run uncertainty from one drop is 4 to 11 %.

## 4. What each dataset can calibrate or validate in a gravity-line model

DropAdjust:
- Creep of the flow regulator and tubing at a fixed setting (decay of Q(t)/Q(5 min) at 100 mL/h start: plastic wheel 0.52 to 0.55 at 50 min, steel 14 mm 0.63 to 0.70, steel 44 mm 0.55 to 0.70, roller clamp 0.81 to 0.86; Fig 43: roller clamp 21 mL/h setting, 19.0 mL/h at t = 0, 15.2 at 50 min and 13.5 at 360 min; the DropAdjust prototype rises from 21.1 to 24.3 mL/h in the first 15 min and ends at 21.6). Use it as a validation target for a viscoelastic or creep law of the pinched PVC wall, not as a fitted law with uncertainties: N = 4, polynomial-smoothed, first minutes include manual setting.
- Flow versus pinch position for a 14 mm and 44 mm pincher and a double pincher: calibrates the orifice-style constriction model of a pinch valve (steepness near closure, plateau of a wide pincher). Caveats: absolute stage position, 30 s averaging, creep mixed in, capped at 200 mL/h.
- Free-flow resistance of the whole set: 19,000 mL/h at 18.3 kPa gives 3.47e9 Pa s/m3 (my calculation); the 1.5 m of 3 mm tube explains 21 % of it by Hagen-Poiseuille, the rest is the drip chamber nozzle, spike, filter, open clamp and connectors. A model needs a lumped series resistance of about 2.7e9 Pa s/m3 for that set. The thesis's Reynolds number "229" does not match its own inputs (2287).
- Validation of a head or reservoir-drop effect: 0.6 % pressure change over the run, so it is a clean creep-only test.
- Not covered: drop volume, drop formation, cannula, venous pressure, drug sorption, anything about the patient end. The thesis states one head and one rate (100 mL/h; 21 mL/h for 1 run).

Rev-B bench:
- Chamber drop volume of a nominal 20 gtt/mL macro set with water at 38 to 120 mL/h: mass per counted drop 52 to 56 uL (nominal 50 uL), no strong dependence on rate in this range once the two Rev-B record errors are corrected. Usable to calibrate drop formation for the chamber model, with the caveat that missed counts cannot be separated from larger drops (an undetected single miss changes the mean by 1 to 3 %).
- Drop-count to outlet-mass coupling at the line outlet: validated within about 1 % (60 s) and 0.3 % (300 s) for an open-air outlet. Gives the simulator a check that mass is conserved in a gravity line without compliance effects.
- Outlet drop: 40 mg per detached drop at the tube end (free outlet geometry; not the cannula).
- Drop interval jitter at a fixed clamp: CV 2.3 to 3.6 %, slow flow decline 3 to 12 % over 7 to 9 min.
- Not covered: closed outlet or cannula (so no compliance, no back-pressure, no lag between chamber and outlet that can be separated from clock offset), tubing and head not recorded, fluid other than water, tilt, drug, bag height changes.

## 5. Caveats

- Clock offset between drop file and scale file is unknown (tens of seconds). It moves run means by at most 2 % but blocks any lag, damping or hold-up analysis between chamber and outlet.
- "Mass per counted drop" assumes the device missed no drop outside the visible gaps; a single missed drop is not visible in the intervals of a 3 to 4 s drip if the device later recovers (not detected here).
- Density: Rev-B used 1.000; this job 0.9977. Water at 22 degC was assumed, no temperature was recorded.
- The Rev-B records for V_50_02 (mass) and V_50_01, 03, 04 (counts) are wrong or unusable as stated. I did not write to the Rev-B repository. The corrections here are derived from the raw files and are inference where I say "gaps look like missed detections".
- DropAdjust numbers come from smoothed curves; the thesis's 50 min bar values (Figures 28, 31, 32) cannot be reproduced from its own curves (8 to 18 points higher) while its 60 min and 6 h values can.
- Rev-B repository data licence: CC BY 4.0 (own data). DropAdjust: no licence in the PDF, cite Donders (2021) and check the TU Delft repository record before redistribution.

## 6. Leads not opened

None used. The Rev-B `analysis/` notebooks and `analysis\figs\...` files were not opened; the inventory file's numbers for them were not used.

## 7. Not found

- Tubing length, head height, bag or bottle type, room temperature and cannula state for the Rev-B bench: searched `docs\*.md`, `docs\bench\*.md`, `data\README.md`, position-drift README, `tools\*.py` for "tubing", "head", "height", "clamp", "temperature", "cannula", "catch", "beaker", "orifice", "bag". Only the quotes in the Rev-B README were found.
- Any statement of a drop volume or drop factor of the Volumed set in the DropAdjust thesis (searched "drop factor", "drops/", "drops per", "gtt", "drop volume", "drop size"): only the generic "20 drops per millilitre" for macrodrip chambers (printed p.4).
- A licence statement in the thesis PDF (searched "licen", "Creative Commons", "Copyright").
