# Delivered dose with uncertainty: microdrip_60

Produced by `analysis/dripito_case.py 1000 microdrip_60` with 1000 samples per arm (Latin hypercube over all uncertain parameters). 50 mL bag, 10 mL/h, 60 drops/mL set, 24G cannula. Intended: the whole dose in 5 h. Model results, not measurements. Research tool, not for clinical dosing decisions.

Written 21.12.2026 21:13; checksum of the model code and parameter files: `7a3b827754b0` (printed by `python analysis/dripito_case.py checksum microdrip_60`; a different value means this file is stale).

## Arm: roller clamp

| Output | 2.5 % | 25 % | median | 75 % | 97.5 % |
|---|---|---|---|---|---|
| Dose delivered by the intended end, fraction | 0.234 | 0.471 | 0.572 | 0.646 | 0.744 |
| Dose delivered when everything has stopped, fraction | 0.466 | 0.641 | 0.700 | 0.753 | 0.990 |
| Volume delivered by the intended end over intended volume | 0.435 | 0.644 | 0.726 | 0.790 | 0.905 |
| Time to half the dose over intended time to half the dose | 1.261 | 1.514 | 1.735 | 2.064 | 3.119 |
| Time until the bag is empty, h | 3.878 | 4.850 | 5.514 | 6.745 | 11.863 |
| Dose left in the tubing, fraction | 0.000 | 0.187 | 0.227 | 0.278 | 0.451 |
| Dose left in the drip chamber, fraction | 0.000 | 0.000 | 0.028 | 0.049 | 0.086 |
| Dose lost in priming, fraction | 0.000 | 0.000 | 0.024 | 0.053 | 0.079 |
| Dose left in hub and cannula, fraction | 0.000 | 0.003 | 0.006 | 0.008 | 0.014 |
| Dose left in the bag, fraction | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| Device alarms per infusion | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |

Runs still flowing when the simulated time ended (4 times the intended duration): 0.3 %. Their final values are lower bounds and they have no time to empty.

| End of bag practice | Share of runs | Final delivered fraction, median (2.5 to 97.5 %) | Delivered by the intended end, median |
|---|---|---|---|
| clamp | 60 % | 0.669 (0.446 to 0.776) | 0.569 |
| leave | 30 % | 0.736 (0.534 to 0.835) | 0.571 |
| flush | 10 % | 0.963 (0.713 to 1.000) | 0.616 |

| Transport in the tube | Share of runs | Final delivered fraction, median | Delivered by the intended end, median | Time to half the dose over intended, median |
|---|---|---|---|---|
| laminar | 50 % | 0.696 | 0.580 | 1.703 |
| plug | 50 % | 0.704 | 0.565 | 1.763 |

Model-form choice: how much of the creep starts again when the clamp is reset at a check (0: none, 1: all). No data separate the two; the one 6 h run lies between them.

| Reset fraction | Runs with checks | Delivered by the intended end, median (2.5 to 97.5 %) | Volume ratio at the intended end, median |
|---|---|---|---|
| 0.00 to 0.33 | 245 | 0.646 (0.378 to 0.771) | 0.797 |
| 0.33 to 0.67 | 225 | 0.608 (0.375 to 0.743) | 0.750 |
| 0.67 to 1.00 | 230 | 0.555 (0.308 to 0.720) | 0.709 |
| never checked | 300 | 0.461 (0.125 to 0.680) | 0.605 |

Ranked causes of the spread of: Dose delivered by the intended end, fraction

| Rank | Input | Share (rank regression) | Share (binned) | Direction |
|---|---|---|---|---|
| 1 | `prime_with_drug` | 21.6 % | 24.0 % | n/a |
| 2 | `check_interval_min` | 22.4 % | 23.2 % | n/a |
| 3 | `set_error` | 10.3 % | 12.3 % | more gives more |
| 4 | `drop_vol_uL` | 7.3 % | 7.0 % | more gives more |
| 5 | `reset_creep_on_check` | 6.0 % | 6.0 % | more gives less |
| 6 | `creep_scale` | 2.5 % | 4.2 % | more gives less |
| 7 | `bag_overfill_mL` | 2.0 % | 2.2 % | more gives less |
| 8 | `tube_len_m` | 1.7 % | 1.9 % | more gives less |
| 9 | `drop_temp_coeff` | 0.0 % | 1.4 % | more gives less |
| 10 | `tube_id_mm` | 0.9 % | 1.3 % | more gives less |

Rank regression explains 77 % of the rank variance. An input without effect shows about 0.7 % in the binned column.

Ranked causes of the spread of: Dose delivered when everything has stopped, fraction

| Rank | Input | Share (rank regression) | Share (binned) | Direction |
|---|---|---|---|---|
| 1 | `end_action` | 35.8 % | 54.6 % | n/a |
| 2 | `prime_with_drug` | 12.6 % | 8.6 % | n/a |
| 3 | `tube_len_m` | 11.4 % | 6.3 % | more gives less |
| 4 | `tube_id_mm` | 7.3 % | 5.7 % | more gives less |
| 5 | `bag_has_air` | 5.1 % | 2.3 % | n/a |
| 6 | `prime_waste_mL` | 4.8 % | 1.8 % | more gives less |
| 7 | `bag_overfill_mL` | 2.9 % | 2.3 % | more gives more |
| 8 | `end_delay_min` | 0.7 % | 1.8 % | more gives more |
| 9 | `chamber_vol_mL` | 0.0 % | 1.8 % | more gives less |
| 10 | `drop_temp_coeff` | 0.1 % | 1.6 % | more gives more |

Rank regression explains 78 % of the rank variance. An input without effect shows about 0.7 % in the binned column.

## Arm: controller

| Output | 2.5 % | 25 % | median | 75 % | 97.5 % |
|---|---|---|---|---|---|
| Dose delivered by the intended end, fraction | 0.432 | 0.605 | 0.658 | 0.706 | 0.853 |
| Dose delivered when everything has stopped, fraction | 0.432 | 0.605 | 0.659 | 0.709 | 0.983 |
| Volume delivered by the intended end over intended volume | 0.658 | 0.754 | 0.813 | 0.882 | 1.025 |
| Time to half the dose over intended time to half the dose | 1.039 | 1.151 | 1.241 | 1.366 | 1.689 |
| Time until the bag is empty, h | 3.113 | 3.641 | 4.030 | 4.452 | 8.038 |
| Dose left in the tubing, fraction | 0.000 | 0.200 | 0.241 | 0.295 | 0.470 |
| Dose left in the drip chamber, fraction | 0.000 | 0.045 | 0.055 | 0.065 | 0.100 |
| Dose lost in priming, fraction | 0.000 | 0.000 | 0.024 | 0.053 | 0.080 |
| Dose left in hub and cannula, fraction | 0.000 | 0.003 | 0.005 | 0.008 | 0.014 |
| Dose left in the bag, fraction | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| Device alarms per infusion | 0.000 | 1.000 | 1.000 | 1.000 | 2.000 |

Runs still flowing when the simulated time ended (4 times the intended duration): 0.0 %. Their final values are lower bounds and they have no time to empty.

| End of bag practice | Share of runs | Final delivered fraction, median (2.5 to 97.5 %) | Delivered by the intended end, median |
|---|---|---|---|
| clamp | 60 % | 0.647 (0.432 to 0.745) | 0.647 |
| leave | 30 % | 0.648 (0.429 to 0.750) | 0.647 |
| flush | 10 % | 0.956 (0.814 to 1.000) | 0.798 |

| Transport in the tube | Share of runs | Final delivered fraction, median | Delivered by the intended end, median | Time to half the dose over intended, median |
|---|---|---|---|---|
| laminar | 50 % | 0.660 | 0.658 | 1.247 |
| plug | 50 % | 0.658 | 0.658 | 1.237 |

Ranked causes of the spread of: Dose delivered by the intended end, fraction

| Rank | Input | Share (rank regression) | Share (binned) | Direction |
|---|---|---|---|---|
| 1 | `prime_with_drug` | 29.6 % | 28.6 % | n/a |
| 2 | `end_action` | 7.9 % | 27.5 % | n/a |
| 3 | `tube_len_m` | 16.0 % | 11.1 % | more gives less |
| 4 | `tube_id_mm` | 9.5 % | 6.7 % | more gives less |
| 5 | `prime_waste_mL` | 5.9 % | 4.6 % | more gives less |
| 6 | `bag_overfill_mL` | 4.5 % | 5.1 % | more gives more |
| 7 | `z_bag_m` | 0.1 % | 1.7 % | more gives less |
| 8 | `creep_scale` | 0.0 % | 1.6 % | more gives less |
| 9 | `tube_compliance_uL_kPa_m` | 0.0 % | 1.5 % | more gives less |
| 10 | `drop_vol_uL` | 0.1 % | 1.2 % | more gives more |

Rank regression explains 76 % of the rank variance. An input without effect shows about 0.7 % in the binned column.

Ranked causes of the spread of: Dose delivered when everything has stopped, fraction

| Rank | Input | Share (rank regression) | Share (binned) | Direction |
|---|---|---|---|---|
| 1 | `end_action` | 10.1 % | 58.9 % | n/a |
| 2 | `prime_with_drug` | 24.5 % | 14.9 % | n/a |
| 3 | `tube_len_m` | 14.5 % | 6.7 % | more gives less |
| 4 | `tube_id_mm` | 8.9 % | 4.7 % | more gives less |
| 5 | `prime_waste_mL` | 6.6 % | 4.3 % | more gives less |
| 6 | `bag_overfill_mL` | 5.5 % | 4.7 % | more gives more |
| 7 | `hub_vol_mL` | 0.3 % | 1.4 % | more gives less |
| 8 | `spike_len_m` | 0.2 % | 1.3 % | more gives less |
| 9 | `pool_vol_mL` | 1.2 % | 1.2 % | more gives less |
| 10 | `creep_scale` | 0.0 % | 1.2 % | more gives less |

Rank regression explains 73 % of the rank variance. An input without effect shows about 0.7 % in the binned column.

