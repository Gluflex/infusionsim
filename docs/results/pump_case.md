# Delivered dose with uncertainty: pump_case

Produced by `analysis/dripito_case.py 1000 pump_case` with 1000 samples per arm (Latin hypercube over all uncertain parameters). 100 mL bag, 25 mL/h, 20 drops/mL set, 24G cannula. Intended: the whole dose in 4 h. Model results, not measurements. Research tool, not for clinical dosing decisions.

Written 21.12.2026 21:29; checksum of the model code and parameter files: `b4ea21e36e83` (printed by `python analysis/dripito_case.py checksum pump_case`; a different value means this file is stale).

## Arm: volumetric pump

| Output | 2.5 % | 25 % | median | 75 % | 97.5 % |
|---|---|---|---|---|---|
| Dose delivered by the intended end, fraction | 0.754 | 0.800 | 0.820 | 0.837 | 0.863 |
| Dose delivered when everything has stopped, fraction | 0.761 | 0.813 | 0.832 | 0.850 | 0.955 |
| Volume delivered by the intended end over intended volume | 0.881 | 0.926 | 0.948 | 0.968 | 1.007 |
| Time to half the dose over intended time to half the dose | 1.098 | 1.158 | 1.205 | 1.321 | 1.463 |
| Time until the bag is empty, h | 3.371 | 3.553 | 3.698 | 3.837 | 4.107 |
| Dose left in the tubing, fraction | 0.012 | 0.128 | 0.144 | 0.163 | 0.219 |
| Dose left in the drip chamber, fraction | 0.000 | 0.000 | 0.000 | 0.000 | 0.024 |
| Dose lost in priming, fraction | 0.000 | 0.000 | 0.012 | 0.028 | 0.042 |
| Dose left in hub and cannula, fraction | 0.000 | 0.002 | 0.003 | 0.004 | 0.006 |
| Dose left in the bag, fraction | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| Device alarms per infusion | 1.000 | 1.000 | 1.000 | 1.000 | 2.000 |

Runs still flowing when the simulated time ended (4 times the intended duration): 0.0 %. Their final values are lower bounds and they have no time to empty.

| End of bag practice | Share of runs | Final delivered fraction, median (2.5 to 97.5 %) | Delivered by the intended end, median |
|---|---|---|---|
| clamp | 60 % | 0.829 (0.756 to 0.874) | 0.818 |
| leave | 30 % | 0.834 (0.765 to 0.882) | 0.823 |
| flush | 10 % | 0.849 (0.797 to 1.000) | 0.821 |

| Volume programmed on the pump | Share of runs | Final delivered fraction, median (2.5 to 97.5 %) | Delivered by the intended end, median | Dose left in the bag, median |
|---|---|---|---|---|
| nominal | 50 % | 0.829 (0.759 to 0.985) | 0.821 | 0.000 |
| until_empty | 50 % | 0.833 (0.765 to 0.884) | 0.819 | 0.000 |

| Transport in the tube | Share of runs | Final delivered fraction, median | Delivered by the intended end, median | Time to half the dose over intended, median |
|---|---|---|---|---|
| laminar | 50 % | 0.833 | 0.821 | 1.202 |
| plug | 50 % | 0.831 | 0.819 | 1.209 |

Ranked causes of the spread of: Dose delivered by the intended end, fraction

| Rank | Input | Share (rank regression) | Share (binned) | Direction |
|---|---|---|---|---|
| 1 | `bag_has_air` | 20.1 % | 21.3 % | n/a |
| 2 | `pump_bias` | 16.0 % | 13.5 % | more gives more |
| 3 | `tube_id_mm` | 13.6 % | 14.7 % | more gives less |
| 4 | `prime_with_drug` | 9.7 % | 13.0 % | n/a |
| 5 | `tube_len_m` | 1.9 % | 5.0 % | more gives less |
| 6 | `bag_overfill_mL` | 4.2 % | 4.5 % | more gives less |
| 7 | `prime_waste_mL` | 2.0 % | 3.8 % | more gives less |
| 8 | `chamber_vol_mL` | 0.0 % | 2.0 % | more gives less |
| 9 | `reg_pos_m` | 0.7 % | 1.8 % | more gives more |
| 10 | `spike_len_m` | 0.0 % | 1.7 % | more gives more |

Rank regression explains 72 % of the rank variance. An input without effect shows about 0.7 % in the binned column.

Ranked causes of the spread of: Dose delivered when everything has stopped, fraction

| Rank | Input | Share (rank regression) | Share (binned) | Direction |
|---|---|---|---|---|
| 1 | `tube_id_mm` | 24.3 % | 14.1 % | more gives less |
| 2 | `bag_has_air` | 15.7 % | 8.0 % | n/a |
| 3 | `end_action` | 4.3 % | 15.6 % | n/a |
| 4 | `prime_waste_mL` | 7.1 % | 5.8 % | more gives less |
| 5 | `prime_with_drug` | 4.0 % | 3.2 % | n/a |
| 6 | `tube_len_m` | 2.4 % | 3.1 % | more gives less |
| 7 | `reg_pos_m` | 2.3 % | 1.8 % | more gives more |
| 8 | `chamber_vol_mL` | 0.0 % | 1.8 % | more gives more |
| 9 | `bag_overfill_mL` | 0.9 % | 1.6 % | more gives more |
| 10 | `flush_mL` | 0.0 % | 1.5 % | more gives less |

Rank regression explains 68 % of the rank variance. An input without effect shows about 0.7 % in the binned column.

