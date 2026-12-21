# Delivered dose with uncertainty: dripito_case

Produced by `analysis/dripito_case.py 1000 dripito_case` with 1000 samples per arm (Latin hypercube over all uncertain parameters). 100 mL bag, 25 mL/h, 20 drops/mL set, 24G cannula. Intended: the whole dose in 4 h. Model results, not measurements. Research tool, not for clinical dosing decisions.

Written 21.12.2026 20:58; checksum of the model code and parameter files: `090594767de7` (printed by `python analysis/dripito_case.py checksum dripito_case`; a different value means this file is stale).

## Arm: roller clamp

| Output | 2.5 % | 25 % | median | 75 % | 97.5 % |
|---|---|---|---|---|---|
| Dose delivered by the intended end, fraction | 0.327 | 0.533 | 0.608 | 0.684 | 0.804 |
| Dose delivered when everything has stopped, fraction | 0.789 | 0.834 | 0.856 | 0.881 | 0.987 |
| Volume delivered by the intended end over intended volume | 0.434 | 0.634 | 0.714 | 0.798 | 0.925 |
| Time to half the dose over intended time to half the dose | 1.254 | 1.503 | 1.655 | 1.879 | 2.924 |
| Time until the bag is empty, h | 3.994 | 4.720 | 5.280 | 6.123 | 10.255 |
| Dose left in the tubing, fraction | 0.000 | 0.096 | 0.114 | 0.133 | 0.174 |
| Dose left in the drip chamber, fraction | 0.000 | 0.000 | 0.000 | 0.019 | 0.033 |
| Dose lost in priming, fraction | 0.000 | 0.000 | 0.012 | 0.027 | 0.042 |
| Dose left in hub and cannula, fraction | 0.000 | 0.002 | 0.003 | 0.004 | 0.006 |
| Dose left in the bag, fraction | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| Device alarms per infusion | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |

Runs still flowing when the simulated time ended (4 times the intended duration): 0.2 %. Their final values are lower bounds and they have no time to empty.

| End of bag practice | Share of runs | Final delivered fraction, median (2.5 to 97.5 %) | Delivered by the intended end, median |
|---|---|---|---|
| clamp | 60 % | 0.848 (0.789 to 0.904) | 0.608 |
| leave | 30 % | 0.869 (0.784 to 0.918) | 0.610 |
| flush | 10 % | 0.934 (0.822 to 1.000) | 0.604 |

| Transport in the tube | Share of runs | Final delivered fraction, median | Delivered by the intended end, median | Time to half the dose over intended, median |
|---|---|---|---|---|
| laminar | 50 % | 0.857 | 0.606 | 1.657 |
| plug | 50 % | 0.855 | 0.610 | 1.653 |

Model-form choice: how much of the creep starts again when the clamp is reset at a check (0: none, 1: all). No data separate the two; the one 6 h run lies between them.

| Reset fraction | Runs with checks | Delivered by the intended end, median (2.5 to 97.5 %) | Volume ratio at the intended end, median |
|---|---|---|---|
| 0.00 to 0.33 | 234 | 0.686 (0.490 to 0.837) | 0.800 |
| 0.33 to 0.67 | 228 | 0.635 (0.431 to 0.804) | 0.745 |
| 0.67 to 1.00 | 238 | 0.603 (0.397 to 0.771) | 0.710 |
| never checked | 300 | 0.526 (0.285 to 0.749) | 0.611 |

Ranked causes of the spread of: Dose delivered by the intended end, fraction

| Rank | Input | Share (rank regression) | Share (binned) | Direction |
|---|---|---|---|---|
| 1 | `check_interval_min` | 29.6 % | 28.4 % | n/a |
| 2 | `set_error` | 21.5 % | 26.1 % | more gives more |
| 3 | `drop_vol_uL` | 5.2 % | 6.6 % | more gives more |
| 4 | `reset_creep_on_check` | 5.8 % | 4.7 % | more gives less |
| 5 | `creep_scale` | 5.3 % | 5.7 % | more gives less |
| 6 | `prime_with_drug` | 3.0 % | 3.7 % | n/a |
| 7 | `bag_overfill_mL` | 1.9 % | 2.4 % | more gives less |
| 8 | `sigma_rel` | 0.6 % | 2.1 % | more gives more |
| 9 | `alarm_response_min` | 0.1 % | 1.4 % | more gives less |
| 10 | `r_drip_ref` | 0.0 % | 1.4 % | more gives less |

Rank regression explains 76 % of the rank variance. An input without effect shows about 0.7 % in the binned column.

Ranked causes of the spread of: Dose delivered when everything has stopped, fraction

| Rank | Input | Share (rank regression) | Share (binned) | Direction |
|---|---|---|---|---|
| 1 | `end_action` | 17.1 % | 28.1 % | n/a |
| 2 | `tube_len_m` | 18.2 % | 11.7 % | more gives less |
| 3 | `tube_id_mm` | 11.4 % | 7.4 % | more gives less |
| 4 | `bag_has_air` | 11.3 % | 4.2 % | n/a |
| 5 | `prime_waste_mL` | 7.8 % | 5.7 % | more gives less |
| 6 | `end_delay_min` | 4.0 % | 3.2 % | more gives more |
| 7 | `bag_overfill_mL` | 0.8 % | 1.7 % | more gives more |
| 8 | `hub_vol_mL` | 0.4 % | 1.6 % | more gives less |
| 9 | `pvp_mmHg` | 0.0 % | 1.5 % | more gives less |
| 10 | `chamber_len_m` | 0.0 % | 1.5 % | more gives less |

Rank regression explains 71 % of the rank variance. An input without effect shows about 0.7 % in the binned column.

## Arm: controller

| Output | 2.5 % | 25 % | median | 75 % | 97.5 % |
|---|---|---|---|---|---|
| Dose delivered by the intended end, fraction | 0.752 | 0.795 | 0.817 | 0.836 | 0.873 |
| Dose delivered when everything has stopped, fraction | 0.769 | 0.812 | 0.831 | 0.853 | 0.992 |
| Volume delivered by the intended end over intended volume | 0.872 | 0.918 | 0.941 | 0.969 | 1.017 |
| Time to half the dose over intended time to half the dose | 1.066 | 1.148 | 1.213 | 1.291 | 1.439 |
| Time until the bag is empty, h | 3.425 | 3.718 | 3.891 | 4.101 | 5.537 |
| Dose left in the tubing, fraction | 0.000 | 0.103 | 0.121 | 0.140 | 0.189 |
| Dose left in the drip chamber, fraction | 0.000 | 0.022 | 0.026 | 0.030 | 0.037 |
| Dose lost in priming, fraction | 0.000 | 0.000 | 0.012 | 0.028 | 0.042 |
| Dose left in hub and cannula, fraction | 0.000 | 0.001 | 0.003 | 0.004 | 0.006 |
| Dose left in the bag, fraction | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| Device alarms per infusion | 0.000 | 1.000 | 1.000 | 1.000 | 2.000 |

Runs still flowing when the simulated time ended (4 times the intended duration): 0.0 %. Their final values are lower bounds and they have no time to empty.

| End of bag practice | Share of runs | Final delivered fraction, median (2.5 to 97.5 %) | Delivered by the intended end, median |
|---|---|---|---|
| clamp | 60 % | 0.827 (0.767 to 0.873) | 0.816 |
| leave | 30 % | 0.827 (0.769 to 0.871) | 0.815 |
| flush | 10 % | 0.976 (0.908 to 1.000) | 0.834 |

| Transport in the tube | Share of runs | Final delivered fraction, median | Delivered by the intended end, median | Time to half the dose over intended, median |
|---|---|---|---|---|
| laminar | 50 % | 0.832 | 0.816 | 1.215 |
| plug | 50 % | 0.830 | 0.818 | 1.209 |

Ranked causes of the spread of: Dose delivered by the intended end, fraction

| Rank | Input | Share (rank regression) | Share (binned) | Direction |
|---|---|---|---|---|
| 1 | `drop_vol_uL` | 20.1 % | 23.6 % | more gives more |
| 2 | `tube_len_m` | 16.1 % | 12.4 % | more gives less |
| 3 | `tube_id_mm` | 9.5 % | 9.2 % | more gives less |
| 4 | `sigma_rel` | 5.0 % | 5.7 % | more gives more |
| 5 | `end_action` | 1.4 % | 5.6 % | n/a |
| 6 | `prime_with_drug` | 3.4 % | 4.3 % | n/a |
| 7 | `bag_overfill_mL` | 2.3 % | 3.7 % | more gives less |
| 8 | `prime_waste_mL` | 3.3 % | 3.4 % | more gives less |
| 9 | `spike_len_m` | 0.0 % | 1.6 % | more gives less |
| 10 | `reg_pos_m` | 0.1 % | 1.5 % | more gives more |

Rank regression explains 66 % of the rank variance. An input without effect shows about 0.7 % in the binned column.

Ranked causes of the spread of: Dose delivered when everything has stopped, fraction

| Rank | Input | Share (rank regression) | Share (binned) | Direction |
|---|---|---|---|---|
| 1 | `end_action` | 11.4 % | 73.2 % | n/a |
| 2 | `tube_len_m` | 24.6 % | 8.1 % | more gives less |
| 3 | `tube_id_mm` | 15.7 % | 7.2 % | more gives less |
| 4 | `prime_waste_mL` | 9.3 % | 4.5 % | more gives less |
| 5 | `bag_overfill_mL` | 2.0 % | 0.8 % | more gives more |
| 6 | `set_error` | 0.0 % | 2.0 % | more gives less |
| 7 | `pool_vol_mL` | 2.0 % | 1.4 % | more gives less |
| 8 | `prime_with_drug` | 1.8 % | 0.9 % | n/a |
| 9 | `pinch_c` | 0.0 % | 1.4 % | more gives less |
| 10 | `z_heart_m` | 0.0 % | 1.2 % | more gives less |

Rank regression explains 70 % of the rank variance. An input without effect shows about 0.7 % in the binned column.

