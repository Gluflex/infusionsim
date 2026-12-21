# Drop volume of the Rev-B bench set, from the project's own data

Produced by `analysis/revb_set.py`. The points are measurements (scale mass per drop counted at the chamber, Rev-B bench, 13.05.2026 and 14.05.2026). The fit is a calibration for that one set with water. Research tool, not for clinical dosing decisions.

| Run | Flow (mL/h) | Drops | Volume per counted drop (uL) | 1 SD used (uL) | Kind | Used |
|---|---|---|---|---|---|---|
| p1_high_run02 | 22.2 | 16 | 51.3 | 4.1 | 14.05, clocks not shared | yes |
| p3_minus4mm_run01 | 24.0 | 24 | 49.9 | 3.2 | 14.05, clocks not shared | yes |
| p2_minus1mm_run02 | 24.8 | 11 | 44.9 | 4.7 | 14.05, clocks not shared | yes |
| iter7b_stable | 39.2 | 11 | 59.4 | 5.4 | 60 s run | yes |
| iter7_hybrid_pos3 | 40.7 | 13 | 52.1 | 4.0 | 60 s run | yes |
| iter5b_top_low_highpos | 42.9 | 9 | 79.2 | 8.8 | 60 s run | no: the device missed drops (marked so in the Rev-B notes) |
| iter5b_pos3_top_low | 43.3 | 14 | 51.5 | 3.7 | 60 s run | yes |
| V50_04 | 44.5 | 40 | 58.4 | 2.3 | long, gaps filled | no: 10 gaps in the drop record |
| iter5_bot_core_only | 45.4 | 14 | 53.9 | 3.9 | 60 s run | yes |
| V50_05 | 47.7 | 153 | 51.8 | 0.6 | long, no gaps | yes |
| iter3_repos_k0283 | 50.0 | 16 | 51.9 | 3.3 | 60 s run | yes |
| baseline_k127 | 56.5 | 19 | 53.5 | 2.9 | 60 s run | yes |
| iter2_k0566 | 57.0 | 18 | 52.7 | 3.0 | 60 s run | yes |
| iter2_confirm | 57.1 | 18 | 52.9 | 3.0 | 60 s run | yes |
| iter1_k041 | 61.9 | 19 | 54.1 | 2.9 | 60 s run | yes |
| V50_03 | 64.0 | 180 | 53.0 | 1.6 | long, gaps filled | yes |
| V50_01 | 93.2 | 65 | 55.5 | 1.9 | long, gaps filled | yes |
| V50_02 | 120.1 | 339 | 55.8 | 0.6 | long, no gaps | yes |

Fit of V(Q) = V50 (1 + b (Q - 50) / 100):

| Points | V50 (uL) | b (per 100 mL/h) | chi2 / degrees of freedom |
|---|---|---|---|
| all used runs (16) | 52.11 +- 0.49 | +0.104 +- 0.020 | 4.8 / 14 |
| 13.05.2026 only (shared clock) (13) | 52.22 +- 0.51 | +0.099 +- 0.021 | 3.1 / 11 |

Literature values in `params_base.yaml` for any 20 drops/mL set: V50 51.5 +- 2.3 uL, b +0.003 +- 0.020.

## What it does to the count

True volume over counted volume at 25 mL/h (counted = drops x 50 uL), 20000 samples:

| Drop volume from | Conditions | Mean | SD | 2.5 to 97.5 % |
|---|---|---|---|---|
| literature | any 20 drops/mL set, ward temperature 20 to 34 degC, solution surface tension 0.93 to 1.0 of water | 0.983 | 0.049 | 0.888 to 1.081 |
| own set, bench | the Rev-B set, water, 20 to 24 degC | 1.015 | 0.014 | 0.988 to 1.042 |
| own set, ward | the Rev-B set, ward temperature 20 to 34 degC, solution surface tension 0.93 to 1.0 of water | 0.970 | 0.026 | 0.922 to 1.019 |

Limits: one set, one day and a half, water, free drip onto a balance, room temperature not recorded, no run below 22 mL/h, and the three runs near 23 mL/h have no shared clock. The value at 25 mL/h rests on those three runs and on the slope from 39 to 120 mL/h.

