# Counting drops against weighing the bag

Produced by `analysis/weighing.py`. Gravity line with a roller clamp that is reset every hour, and monitors that watch the same run: drop count (drops x nominal drop volume), weight only (weight lost / assumed density 1.000 g/mL), drops and weight (drops x drop volume calibrated by the weight). Reading error = reading minus true volume through the cannula tip. Model results, not measurements. The load cell is a 1 kg strain gauge cell with a 24-bit converter; its parameters and the disturbances, with sources and labels, are in `src/infusionsim/data/overlay_load_cell.yaml` and `src/infusionsim/data/disturbances.yaml`. Every disturbance magnitude that acts on the weight is an estimate: no source gives the pull on a line or the swing of a bag. Research tool, not for clinical dosing decisions.

## 1. Undisturbed

Nominal parameters, mean over 6 runs (SD in brackets). Volume error at 3 h (5 h at 5 mL/h).

| Rate (mL/h) | Monitor | Volume error (mL) | Volume error (%) |
|---|---|---|---|
| 5 | drop count | -0.38 (0.03) | -1.88 (0.12) |
| 5 | weight only | -0.05 (0.04) | -0.23 (0.19) |
| 5 | drops and weight | -0.16 (0.08) | -0.77 (0.39) |
| 25 | drop count | -1.15 (0.09) | -1.92 (0.08) |
| 25 | weight only | +0.14 (0.02) | +0.24 (0.05) |
| 25 | drops and weight | +0.05 (0.04) | +0.08 (0.06) |
| 100 | drop count | -5.08 (0.33) | -2.09 (0.05) |
| 100 | weight only | +0.67 (0.04) | +0.28 (0.01) |
| 100 | drops and weight | +0.45 (0.12) | +0.19 (0.05) |

Scatter of the rate reading: root mean square of (reading minus true mean flow over the same window), in percent of the set rate, from minute 20. The hourly resets of the clamp are included.

| Rate (mL/h) | Drop count, 60 s | Weight only, 60 s | Drop count, 300 s | Weight only, 300 s |
|---|---|---|---|---|
| 5 | 2.4 | 5.3 | 1.7 | 1.7 |
| 25 | 1.7 | 1.1 | 1.5 | 0.7 |
| 100 | 1.7 | 0.5 | 1.7 | 0.6 |

## 2. A blocked line

The tube is shut completely at minute 75. Seconds until the rate reading has fallen to half.

| Rate (mL/h) | Drop count, 60 s | Weight only, 60 s | Drop count, 300 s | Weight only, 300 s |
|---|---|---|---|---|
| 5 | 181 | 70 | 212 | 195 |
| 25 | 40 | 40 | 157 | 160 |
| 100 | 33 | 34 | 152 | 153 |

## 3. Disturbances that move the weight

25 mL/h, the disturbance starts at minute 75 (bad_day: nine between minute 20 and 150). Change of the volume reading error at 3 h against the undisturbed run, in mL, mean of 3 runs. In brackets the range over the magnitude range of the disturbance library. Two undisturbed runs differ by about the SD in section 1, so changes below that are not caused by the disturbance. The weight monitor removes a change of the hook load that is complete within about 4 s and keeps one that takes longer, so its column depends on how fast each disturbance is assumed to happen, which is an estimate for all of them. Disturbances that hurt only the drop count (a tilted chamber, missed drops) are not in this table; they are in `docs/results/count_accuracy.md`.

| Disturbance | Label | Drop count | Weight only | Drops and weight |
|---|---|---|---|---|
| arm_raised | estimate | +0.02 (+0.02 to +0.03) | +0.01 (-0.04 to +0.00) | -0.08 (-0.03 to +0.04) |
| arm_lowered | estimate | +0.01 (+0.01 to +0.02) | +0.01 (+0.01 to +0.01) | -0.03 (-0.04 to -0.02) |
| patient_sits_up | estimate | +0.05 (+0.04 to +0.07) | -0.01 (-0.01 to -0.00) | -0.01 (-0.05 to +0.01) |
| bed_raised | estimate | +0.13 (+0.09 to +0.15) | -0.02 (-0.03 to -0.02) | -0.05 (-0.04 to -0.03) |
| bag_lowered | estimate | +0.06 (+0.03 to +0.06) | +0.01 (+0.00 to +0.01) | +0.01 (-0.01 to -0.01) |
| tube_pulled | estimate | +0.00 (+0.00 to +0.00) | +0.03 (+0.03 to +0.04) | -0.00 (-0.00 to +0.00) |
| tube_laid_on_bed | estimate | +0.00 (+0.00 to +0.00) | +0.02 (+0.00 to +0.03) | +0.00 (-0.00 to +0.00) |
| bag_swings | estimate | +0.00 (+0.00 to +0.00) | +0.00 (-0.11 to +0.14) | -0.00 (-0.01 to -0.00) |
| bag_handled | estimate | +0.00 (+0.00 to +0.00) | -0.01 (-0.01 to -0.00) | -0.00 (-0.00 to +0.01) |
| room_warms | estimate | +0.19 (+0.08 to +0.36) | -0.19 (-0.38 to -0.08) | -0.14 (-0.27 to -0.07) |
| bad_day | n/a | +0.25 | -0.12 | -0.13 |

## 4. Over the parameter distributions

300 samples of all uncertain inputs (drop volume of the set, temperature, load cell, line, practice), 25 mL/h, undisturbed. The carrier fluid of each sample is drawn from saline 0.9 % (50 %), dextrose 5 % (35 %), dextrose 10 % (15 %); these shares are an estimate. The devices that weigh assume 1.000 g/mL for every fluid. Volume reading error at 3 h in percent of the true volume.

| Monitor | Median | 2.5 % | 97.5 % | SD |
|---|---|---|---|---|
| drop count | +1.53 | -8.33 | +12.57 | 5.29 |
| weight only | +0.73 | -0.18 | +3.84 | 1.16 |
| drops and weight | +0.46 | -0.96 | +3.58 | 1.21 |

Median error by carrier fluid (the density at 20 degC is 1.0045, 1.0172 and 1.0375 g/mL):

| Carrier | Samples | drop count | weight only | drops and weight |
|---|---|---|---|---|
| saline 0.9 % | 154 | +1.53 | +0.22 | -0.09 |
| dextrose 5 % | 105 | +1.60 | +1.56 | +1.14 |
| dextrose 10 % | 41 | +0.38 | +3.46 | +3.18 |

## 5. Controllers: holding drops/min against holding mL/h

Pinch valve controllers at 25 mL/h. Volume delivered by 2 h over the intended 50 mL.

| Controller | Case | Volume by 2 h / intended | Reading error of the device at 2 h (%) | Alarms |
|---|---|---|---|---|
| drop_rate_controller | nominal parameters, undisturbed | 1.009 | -1.96 | 0 |
| drop_rate_controller | nominal parameters, bad day | 0.953 | -1.53 | 1 |
| drop_rate_controller | 300 samples of the parameter distributions, undisturbed | 0.979 (0.884 to 1.072) | +1.05 (-7.68 to +12.01) | |
| weight_calibrated_controller | nominal parameters, undisturbed | 0.991 | -0.17 | 0 |
| weight_calibrated_controller | nominal parameters, bad day | 0.941 | -0.38 | 1 |
| weight_calibrated_controller | 300 samples of the parameter distributions, undisturbed | 0.982 (0.951 to 1.001) | +0.54 (-0.91 to +3.72) | |

## 6. Free flow, and the end of the bag

One run each, nominal parameters. Reading error in mL (reading minus true volume through the cannula).

Free flow: a 500 mL bag with the clamp fully open from the start. The line gives 917 mL/h. Rate reading after 20 min: drop count 848 mL/h, weight only 898 mL/h. At this rate the drops follow each other within about 0.2 s; whether a real drop sensor still separates them is not modelled (the model detects every drop).

End of the bag: 25 mL/h, nobody closes the clamp. The bag is empty at minute 273; the drip chamber and the tube then drain until the flow stops at minute 295. No drop falls while they drain.

| Case | Moment | True volume (mL) | drop count | weight only | drops and weight |
|---|---|---|---|---|---|
| free flow | after 5 min | 78.3 | -3.57 | -0.89 | -3.57 |
| free flow | after 20 min | 305.8 | -13.86 | -0.11 | +0.73 |
| end of the bag | when the bag is empty | 96.1 | -1.87 | +0.26 | +0.36 |
| end of the bag | when the flow has stopped | 101.7 | -7.02 | +0.26 | -4.78 |
