# The setups side by side

Produced by `analysis/setups.py 0` on 21.12.2026 21:52. One run per setup at nominal parameters, seed 0: 100 mL bag, 25 mL/h, 20 drops/mL set (the hospital pump uses its own pump set), intended end after 4 h. The setups are defined in `src/infusionsim/data/setups.yaml`. Model results, not measurements. Research tool, not for clinical dosing decisions.

One run each shows how the setups differ. It does not show the uncertainty of any of them: for that see `dripito_case.md` (roller clamp and controller) and `pump_case.md`. The low-cost pump rests on estimates only (`src/infusionsim/data/overlay_pump_lowcost.yaml`); its row says what those estimates imply, nothing about a real pump.

## Disturbances: None

| Setup | Volume in the vein at 2 h, mL (intended 50) | At the intended end, mL (intended 100) | Dose in the vein at the intended end | Dose in the vein when all has stopped | Alarms | Reading minus true volume at 2 h, mL (percent of the true volume) |
|---|---|---|---|---|---|---|
| Roller clamp only | 34.4 | 73.1 | 63.6 % | 85.2 % | 0 | ideal_drop_count -0.67 (-2.0 %) |
| Dripito v1 (Rev-A, counts drops) | 34.4 | 73.1 | 63.6 % | 85.2 % | 0 | dripito_v1 -0.72 (-2.1 %); ideal_drop_count -0.67 (-2.0 %) |
| Dripito v2 (Rev-B, sizes each drop) | 34.4 | 73.1 | 63.6 % | 85.2 % | 0 | dripito_v2 -8.02 (-23.3 %); ideal_drop_count -0.67 (-2.0 %) |
| Dripito v3 (holds the drop rate) | 50.3 | 96.8 | 84.2 % | 84.2 % | 1 | drop_rate_controller -0.95 (-1.9 %) |
| Hospital volumetric pump | 48.8 | 97.5 | 84.8 % | 84.8 % | 2 | ideal_drop_count -0.92 (-1.9 %); pump_display +1.23 (+2.5 %) |
| Low-cost pump (all values estimates) | 50.4 | 100.6 | 87.5 % | 87.5 % | 1 | ideal_drop_count -0.96 (-1.9 %); pump_display -0.41 (-0.8 %) |

## Disturbances: Bad day (nine disturbances)

| Setup | Volume in the vein at 2 h, mL (intended 50) | At the intended end, mL (intended 100) | Dose in the vein at the intended end | Dose in the vein when all has stopped | Alarms | Reading minus true volume at 2 h, mL (percent of the true volume) |
|---|---|---|---|---|---|---|
| Roller clamp only | 33.5 | 83.5 | 72.6 % | 84.7 % | 0 | ideal_drop_count -0.51 (-1.5 %) |
| Dripito v1 (Rev-A, counts drops) | 33.5 | 83.5 | 72.6 % | 84.7 % | 0 | dripito_v1 -0.56 (-1.7 %); ideal_drop_count -0.51 (-1.5 %) |
| Dripito v2 (Rev-B, sizes each drop) | 33.5 | 83.5 | 72.6 % | 84.7 % | 0 | dripito_v2 -7.92 (-23.7 %); ideal_drop_count -0.51 (-1.5 %) |
| Dripito v3 (holds the drop rate) | 47.5 | 95.7 | 83.2 % | 84.2 % | 3 | drop_rate_controller -0.67 (-1.4 %) |
| Hospital volumetric pump | 48.7 | 95.0 | 82.6 % | 84.5 % | 2 | ideal_drop_count -0.69 (-1.4 %); pump_display +1.26 (+2.6 %) |
| Low-cost pump (all values estimates) | 50.3 | 100.4 | 87.3 % | 87.3 % | 1 | ideal_drop_count -0.70 (-1.4 %); pump_display -0.30 (-0.6 %) |

Notes:

- `ideal_drop_count` is a counter that misses nothing and uses the nominal drop volume of the set. It is in each gravity setup as the reference for the Dripito readings.
- Dripito v2 drew the volume ratio 0.803 for this run (one of the four measured Rev-B runs: 1.051, 0.893, 1.081, 0.803). With another seed its reading error changes by that ratio; the stretches without counted drops take about a further 6 % off.
- Dripito v1 and v2 only watch. The line they watch is the roller clamp line, so the delivered volume is the same in the first three rows.
- `pump_display` is the volume the pump shows (set rate times running time).
