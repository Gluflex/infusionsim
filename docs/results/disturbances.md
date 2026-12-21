# Disturbance scenarios with and without a device

Produced by `analysis/disturbances.py`. Base case: 100 mL bag, 25 mL/h, nominal parameters, not flushed.
Intended at 3 h: 75 mL and 75 % of the dose. Each disturbance starts at minute 75 (bad_day: nine disturbances between minute 20 and 160). The value in brackets is the range over the magnitude range of the disturbance library. Highest flow is the highest 60 s mean. Alarms are counted over the whole infusion; the controller raises one at the end of the bag in every run. Arms: clamp_once is a roller clamp set at the start and never touched, clamp_hourly is reset to the target every hour, controller is the simple closed-loop drop-rate controller, pump is a volumetric pump with nominal parameters (mean rate 2.6 % low, see `src/infusionsim/data/overlay_pump.yaml`). Model results, not measurements. Research tool, not for clinical dosing decisions.

| Disturbance | Label | Arm | Volume at 3 h (mL) | Dose at 3 h (%) | Change of volume in the 30 min after onset (mL) | Change at 3 h against undisturbed (mL) | Alarms | Highest 60 s flow after onset (mL/h) | Largest reflux (uL) |
|---|---|---|---|---|---|---|---|---|---|
| none | n/a | clamp_once | 48.7 | 42.4 | +0.00 | +0.00 | 0 | 16 | 0 |
| none | n/a | clamp_hourly | 64.8 | 56.4 | +0.00 | +0.00 | 0 | 26 | 0 |
| none | n/a | controller | 75.9 | 66.0 | +0.00 | +0.00 | 1 | 26 | 0 |
| none | n/a | pump | 73.2 | 63.6 | +0.00 | +0.00 | 2 | 25 | 0 |
| cough | estimate | clamp_once | 48.7 | 42.4 | -0.00 (-0.00 to -0.00) | -0.00 | 0 | 16 | 31 |
| cough | estimate | clamp_hourly | 64.8 | 56.4 | -0.00 (-0.01 to -0.00) | -0.00 | 0 | 26 | 30 |
| cough | estimate | controller | 75.9 | 66.0 | -0.00 (-0.00 to -0.00) | +0.00 | 1 | 26 | 33 |
| cough | estimate | pump | 73.2 | 63.6 | -0.00 (-0.00 to -0.00) | -0.00 | 2 | 25 | 23 |
| coughing_fit | estimate | clamp_once | 48.7 | 42.4 | -0.02 (-0.04 to -0.01) | -0.02 | 0 | 16 | 31 |
| coughing_fit | estimate | clamp_hourly | 64.8 | 56.3 | -0.03 (-0.06 to -0.01) | -0.03 | 0 | 26 | 30 |
| coughing_fit | estimate | controller | 75.9 | 66.0 | -0.01 (-0.02 to -0.00) | -0.01 | 1 | 27 | 33 |
| coughing_fit | estimate | pump | 73.2 | 63.6 | -0.00 (-0.00 to -0.00) | -0.00 | 2 | 25 | 27 |
| crying | estimate | clamp_once | 48.6 | 42.3 | -0.13 (-0.22 to -0.04) | -0.13 | 0 | 17 | 14 |
| crying | estimate | clamp_hourly | 64.6 | 56.2 | -0.21 (-0.34 to -0.07) | -0.20 | 0 | 26 | 12 |
| crying | estimate | controller | 75.9 | 66.0 | -0.01 (-0.03 to -0.01) | -0.01 | 1 | 30 | 14 |
| crying | estimate | pump | 73.2 | 63.6 | -0.00 (-0.00 to -0.00) | -0.00 | 2 | 25 | 14 |
| straining | measured | clamp_once | 48.7 | 42.4 | -0.02 (-0.03 to -0.02) | -0.02 | 0 | 18 | 0 |
| straining | measured | clamp_hourly | 64.8 | 56.3 | -0.04 (-0.05 to -0.02) | -0.04 | 0 | 27 | 0 |
| straining | measured | controller | 75.9 | 66.0 | -0.01 (-0.01 to -0.00) | -0.00 | 1 | 29 | 0 |
| straining | measured | pump | 73.2 | 63.6 | -0.00 (-0.00 to -0.00) | -0.00 | 2 | 26 | 2 |
| bp_cuff_same_arm | estimate | clamp_once | 48.7 | 42.3 | -0.09 (-0.13 to -0.03) | -0.08 | 0 | 19 | 47 |
| bp_cuff_same_arm | estimate | clamp_hourly | 64.7 | 56.3 | -0.14 (-0.20 to -0.05) | -0.13 | 0 | 28 | 40 |
| bp_cuff_same_arm | estimate | controller | 75.8 | 65.9 | -0.06 (-0.10 to -0.01) | -0.05 | 1 | 32 | 48 |
| bp_cuff_same_arm | estimate | pump | 73.2 | 63.6 | -0.00 (-0.00 to -0.00) | -0.00 | 2 | 28 | 15 |
| tourniquet | estimate | clamp_once | 48.5 | 42.2 | -0.22 (-0.31 to -0.12) | -0.22 | 0 | 19 | 43 |
| tourniquet | estimate | clamp_hourly | 64.5 | 56.1 | -0.35 (-0.48 to -0.18) | -0.35 | 0 | 28 | 39 |
| tourniquet | estimate | controller | 75.7 | 65.8 | -0.18 (-2.46 to -0.04) | -0.19 | 1 | 36 | 45 |
| tourniquet | estimate | pump | 73.2 | 63.6 | -0.00 (-0.01 to -0.00) | -0.00 | 2 | 27 | 31 |
| arm_raised | estimate | clamp_once | 48.7 | 42.4 | -0.05 (-0.16 to +0.00) | -0.05 | 0 | 16 | 1 |
| arm_raised | estimate | clamp_hourly | 64.7 | 56.3 | -0.07 (-0.25 to +0.01) | -0.07 | 0 | 26 | 0 |
| arm_raised | estimate | controller | 75.9 | 66.0 | -0.00 (-0.02 to -0.01) | -0.00 | 1 | 26 | 0 |
| arm_raised | estimate | pump | 73.2 | 63.6 | -0.00 (-0.00 to +0.00) | -0.00 | 2 | 25 | 0 |
| arm_lowered | estimate | clamp_once | 48.7 | 42.4 | -0.01 (-0.02 to -0.00) | -0.01 | 0 | 17 | 0 |
| arm_lowered | estimate | clamp_hourly | 64.8 | 56.4 | -0.02 (-0.03 to -0.01) | -0.02 | 0 | 26 | 0 |
| arm_lowered | estimate | controller | 75.9 | 66.0 | -0.01 (-0.00 to -0.00) | -0.00 | 1 | 26 | 0 |
| arm_lowered | estimate | pump | 73.2 | 63.6 | -0.00 (-0.00 to -0.00) | -0.00 | 2 | 25 | 0 |
| patient_sits_up | estimate | clamp_once | 47.6 | 41.4 | -1.14 (-1.70 to -0.57) | -1.10 | 0 | 17 | 0 |
| patient_sits_up | estimate | clamp_hourly | 63.1 | 54.8 | -1.78 (-2.67 to -0.89) | -1.76 | 0 | 26 | 0 |
| patient_sits_up | estimate | controller | 75.8 | 65.9 | -0.07 (-0.65 to -0.02) | -0.07 | 1 | 35 | 0 |
| patient_sits_up | estimate | pump | 73.1 | 63.6 | -0.02 (-0.02 to -0.01) | -0.01 | 2 | 25 | 4 |
| bed_raised | estimate | clamp_once | 45.5 | 39.5 | -3.37 (-4.49 to -2.25) | -3.29 | 0 | 16 | 0 |
| bed_raised | estimate | clamp_hourly | 59.6 | 51.8 | -5.23 (-6.97 to -3.49) | -5.20 | 0 | 26 | 0 |
| bed_raised | estimate | controller | 75.8 | 65.9 | -0.33 (-0.54 to -0.18) | -0.09 | 1 | 35 | 0 |
| bed_raised | estimate | pump | 73.1 | 63.6 | -0.05 (-0.07 to -0.03) | -0.04 | 2 | 25 | 2 |
| elbow_flexed | estimate | clamp_once | 48.5 | 42.2 | -0.22 | -0.21 | 0 | 20 | 0 |
| elbow_flexed | estimate | clamp_hourly | 64.5 | 56.0 | -0.37 | -0.37 | 0 | 29 | 0 |
| elbow_flexed | estimate | controller | 73.4 | 63.8 | -2.46 | -2.45 | 2 | 26 | 0 |
| elbow_flexed | estimate | pump | 73.1 | 63.6 | -0.02 | -0.01 | 2 | 49 | 0 |
| site_partly_occluded | estimate | clamp_once | 46.8 | 40.7 | -1.98 (-2.55 to -0.14) | -1.92 | 0 | 18 | 0 |
| site_partly_occluded | estimate | clamp_hourly | 61.4 | 53.4 | -3.42 (-4.06 to -0.33) | -3.38 | 0 | 27 | 0 |
| site_partly_occluded | estimate | controller | 72.8 | 63.3 | -3.06 (-4.93 to -0.00) | -3.06 | 1 | 45 | 0 |
| site_partly_occluded | estimate | pump | 73.0 | 63.5 | -0.13 (-5.00 to -0.00) | -0.13 | 2 | 38 | 0 |
| tube_kinked | estimate | clamp_once | 48.3 | 42.0 | -0.48 | -0.47 | 0 | 20 | 0 |
| tube_kinked | estimate | clamp_hourly | 64.0 | 55.7 | -0.79 | -0.78 | 0 | 29 | 0 |
| tube_kinked | estimate | controller | 73.4 | 63.8 | -2.46 | -2.45 | 2 | 26 | 0 |
| tube_kinked | estimate | pump | 70.7 | 61.4 | -2.50 | -2.49 | 2 | 25 | 0 |
| bag_lowered | estimate | clamp_once | 47.8 | 41.6 | -0.95 (-1.38 to -0.38) | -0.92 | 0 | 17 | 15 |
| bag_lowered | estimate | clamp_hourly | 63.3 | 55.1 | -1.49 (-2.15 to -0.60) | -1.48 | 0 | 26 | 10 |
| bag_lowered | estimate | controller | 75.2 | 65.4 | -0.69 (-2.45 to -0.02) | -0.71 | 1 | 40 | 15 |
| bag_lowered | estimate | pump | 73.1 | 63.6 | -0.02 (-0.02 to -0.01) | -0.01 | 2 | 26 | 6 |
| stand_bumped | estimate | clamp_once | 48.7 | 42.4 | +0.00 (+0.00 to +0.00) | +0.00 | 0 | 16 | 0 |
| stand_bumped | estimate | clamp_hourly | 64.8 | 56.4 | +0.00 (+0.00 to +0.00) | +0.00 | 0 | 26 | 0 |
| stand_bumped | estimate | controller | 75.9 | 66.0 | +0.00 (+0.00 to +0.07) | +0.00 | 1 | 26 | 0 |
| stand_bumped | estimate | pump | 73.2 | 63.6 | +0.00 (+0.00 to +0.00) | +0.00 | 2 | 25 | 0 |
| chamber_tilted | measured | clamp_once | 48.7 | 42.4 | +0.00 (+0.00 to +0.00) | +0.00 | 0 | 16 | 0 |
| chamber_tilted | measured | clamp_hourly | 64.8 | 56.4 | +0.00 (+0.00 to +0.00) | +0.00 | 0 | 26 | 0 |
| chamber_tilted | measured | controller | 69.5 | 60.4 | -6.34 (-6.34 to +0.00) | -6.36 | 4 | 26 | 0 |
| chamber_tilted | measured | pump | 73.2 | 63.6 | +0.00 (+0.00 to +0.00) | +0.00 | 2 | 25 | 0 |
| room_warms | estimate | clamp_once | 51.2 | 44.5 | +0.43 (+0.17 to +0.86) | +2.43 | 0 | 17 | 0 |
| room_warms | estimate | clamp_hourly | 66.0 | 57.4 | +0.66 (+0.26 to +1.33) | +1.19 | 0 | 26 | 0 |
| room_warms | estimate | controller | 75.7 | 65.8 | +0.12 (+0.05 to +0.25) | -0.18 | 1 | 26 | 0 |
| room_warms | estimate | pump | 73.2 | 63.6 | +0.00 (+0.00 to +0.00) | +0.00 | 2 | 25 | 0 |
| infiltration | estimate | clamp_once | 44.9 | 19.2 | -1.14 (-4.20 to +1.77) | -3.80 | 0 | 14 | 7 |
| infiltration | estimate | clamp_hourly | 62.0 | 21.5 | -1.76 (-6.51 to +2.75) | -2.81 | 0 | 26 | 6 |
| infiltration | estimate | controller | 75.8 | 27.3 | -0.09 (-0.48 to +0.10) | -0.12 | 1 | 26 | 6 |
| infiltration | estimate | pump | 73.1 | 26.5 | -0.03 (-0.07 to +0.04) | -0.05 | 2 | 25 | 4 |
| tube_kinked_upstream | estimate | clamp_once | 48.2 | 41.9 | -0.54 | -0.53 | 0 | 16 | 0 |
| tube_kinked_upstream | estimate | clamp_hourly | 64.0 | 55.6 | -0.85 | -0.84 | 0 | 26 | 0 |
| tube_kinked_upstream | estimate | controller | 73.4 | 63.9 | -2.43 | -2.43 | 2 | 26 | 0 |
| tube_kinked_upstream | estimate | pump | 71.1 | 61.9 | -2.03 | -2.03 | 3 | 25 | 0 |
| bad_day | n/a | clamp_once | 50.5 | 43.9 | +0.74 | +1.72 | 0 | 24 | 47 |
| bad_day | n/a | clamp_hourly | 77.0 | 67.0 | -0.21 | +12.19 | 0 | 45 | 42 |
| bad_day | n/a | controller | 70.6 | 61.4 | -0.51 | -5.29 | 3 | 35 | 49 |
| bad_day | n/a | pump | 70.6 | 61.4 | -0.00 | -2.52 | 2 | 48 | 28 |
