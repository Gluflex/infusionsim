# Drop count and what reaches the patient

Produced by `analysis/drop_to_patient.py`. Model results, not measurements. Research tool, not for clinical dosing decisions.

Question: is the volume the patient receives equal to the volume of the drops that fell, per drop and over time, and what does that mean for the drug?

Counted volume = detected drops x nominal drop volume (0.05 mL for a 20 drops/mL set). True volume = volume through the cannula tip.

## 1. Volume, steady line

Roller clamp set once to the rate in the first column and not reset, so the flow falls during the run (creep) and the drops per window are fewer than the starting rate gives. Windows slide over the run; windows without a drop are left out.

| Rate (mL/h) | Window | Drops per window | True / counted, mean | Scatter between windows (SD) | Lowest | Highest |
|---|---|---|---|---|---|---|
| 5 | 1 min | 1.0 | 1.011 | 0.1028 | 0.496 | 1.281 |
| 5 | 5 min | 5.0 | 1.025 | 0.0840 | 0.847 | 1.268 |
| 5 | 60 min | 60.2 | 1.020 | 0.0070 | 1.006 | 1.036 |
| 10 | 1 min | 2.0 | 1.049 | 0.2190 | 0.678 | 2.061 |
| 10 | 5 min | 10.0 | 1.021 | 0.0447 | 0.926 | 1.127 |
| 10 | 60 min | 120.2 | 1.019 | 0.0042 | 1.010 | 1.026 |
| 25 | 1 min | 5.0 | 1.027 | 0.0914 | 0.849 | 1.289 |
| 25 | 5 min | 24.9 | 1.019 | 0.0181 | 0.976 | 1.069 |
| 25 | 60 min | 298.1 | 1.019 | 0.0019 | 1.015 | 1.023 |
| 50 | 1 min | 9.8 | 1.021 | 0.0420 | 0.914 | 1.154 |
| 50 | 5 min | 49.2 | 1.020 | 0.0093 | 0.997 | 1.045 |
| 50 | 60 min | 588.4 | 1.019 | 0.0012 | 1.016 | 1.021 |
| 100 | 1 min | 20.8 | 1.021 | 0.0209 | 0.960 | 1.086 |
| 100 | 5 min | 104.0 | 1.021 | 0.0049 | 1.007 | 1.032 |
| 100 | 60 min | 1246.1 | 1.021 | 0.0006 | 1.020 | 1.022 |
| 200 | 1 min | 44.6 | 1.023 | 0.0101 | 0.998 | 1.049 |
| 200 | 5 min | 222.7 | 1.023 | 0.0025 | 1.018 | 1.031 |

Per drop:

| Rate (mL/h) | Drop volume (uL) | Drop volume CV | Outflow at the cannula per drop interval, CV |
|---|---|---|---|
| 5 | 50.9 | 2.4 % | 2.4 % |
| 10 | 51.0 | 2.5 % | 2.5 % |
| 25 | 51.0 | 2.5 % | 2.5 % |
| 50 | 51.0 | 2.5 % | 2.5 % |
| 100 | 51.0 | 2.5 % | 2.5 % |
| 200 | 51.2 | 2.5 % | 2.5 % |

Systematic part: the mean of true / counted is the true mean drop volume over the nominal one. Over the parameter distributions (400 samples: drop volume of the set, rate, temperature, surface tension of the solution) it is 0.983 with SD 0.048 (95 % of samples between 0.893 and 1.081).

## 2. Volume, with patient disturbances

Roller clamp, crying, arm raised, cuff, coughing fit, elbow flexed, bag lowered, room warming.

| Rate (mL/h) | Window | True / counted, mean | SD | Lowest | Highest |
|---|---|---|---|---|---|
| 10 | 1 min | 1.041 | 0.2000 | 0.000 | 2.161 |
| 10 | 5 min | 1.014 | 0.0528 | 0.822 | 1.345 |
| 10 | 60 min | 1.008 | 0.0126 | 0.984 | 1.033 |
| 25 | 1 min | 1.018 | 0.0974 | 0.000 | 2.003 |
| 25 | 5 min | 1.012 | 0.0190 | 0.966 | 1.063 |
| 25 | 60 min | 1.009 | 0.0053 | 1.002 | 1.021 |

## 3. Drug

100 mL bag, 25 mL/h, controller, not flushed. Inferred = counted volume x the concentration mixed into the bag.

Line primed with drug solution:

| Time (min) | Drops | Counted volume (mL) | True volume (mL) | Drug inferred from drops (% of dose) | Drug through the cannula (% of dose) |
|---|---|---|---|---|---|
| 15 | 118 | 5.9 | 6.0 | 5.1 | 5.2 |
| 30 | 242 | 12.1 | 12.4 | 10.5 | 10.7 |
| 60 | 491 | 24.6 | 25.0 | 21.3 | 21.8 |
| 120 | 989 | 49.5 | 50.4 | 43.0 | 43.9 |
| 180 | 1487 | 74.3 | 75.9 | 64.7 | 66.0 |
| 235 | 1892 | 94.6 | 96.8 | 82.3 | 84.2 |

Line primed with plain carrier:

| Time (min) | Drops | Counted volume (mL) | True volume (mL) | Drug inferred from drops (% of dose) | Drug through the cannula (% of dose) |
|---|---|---|---|---|---|
| 15 | 118 | 5.9 | 6.0 | 5.1 | 0.0 |
| 30 | 242 | 12.1 | 12.4 | 10.5 | 0.1 |
| 60 | 491 | 24.6 | 25.0 | 21.3 | 7.7 |
| 120 | 989 | 49.5 | 50.4 | 43.0 | 33.8 |
| 180 | 1487 | 74.3 | 75.9 | 64.7 | 60.3 |
| 235 | 1892 | 94.6 | 96.8 | 82.3 | 82.1 |

## 4. What a drop measurement can and cannot claim

Can claim:

- Volume over tens of minutes. Between the drip tip and the cannula the line stores less than one drop in normal running, so every drop that falls pushes its own volume through the cannula within a second. Over 60 min the scatter of true / counted is a fraction of a percent at every rate.
- That flow has stopped or changed (the drop interval reacts within one or two drops).

Cannot claim without more information:

- Volume in absolute terms better than the drop volume is known. The nominal drop volume is off by a few percent, differently for each set type, fluid and temperature. This is the largest term and it is a bias: averaging does not remove it. One gravimetric calibration of the set type and fluid removes most of it.
- Volume over short windows at low rates. At 5 mL/h a 20 drops/mL set gives 1.7 drops per minute, so a 1 min count is off by up to one drop. Using the time between drops (not counts per window) avoids this.
- Drug mass. The drops say what volume left the chamber, not what concentration left the cannula. If the line was primed with plain carrier, the first volume of about the tubing content delivers no drug (second table of section 3). At the end the drug still in the tubing and chamber has been counted as drops but has not reached the patient unless the line is flushed.
- Where the fluid went. Drops fall the same way when the cannula has left the vein.

