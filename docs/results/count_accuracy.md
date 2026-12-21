# Does the accuracy of the drop count matter?

Produced by `analysis/count_accuracy.py`. Model results, not measurements. Research tool, not for clinical dosing decisions.

Dripito case, nominal parameters, 8 runs per row (different random drops), values at half the intended time (2 h, intended 50 mL; later the bag runs empty and hides the difference): mean (standard deviation). The sensor misses the stated share of drops at random. False counts are not modelled. The controller is the simple one of this package, not the Dripito firmware.

## monitor (roller clamp reset hourly)

| Drops missed | Volume delivered by 2 h over intended | Counted volume over true volume | Bag empty after (h) | Highest 60 s flow after minute 10 (mL/h) | Alarms before 2 h |
|---|---|---|---|---|---|
| 0 % | 0.788 (0.050) | 0.981 (0.001) | 4.80 (0.19) | 25.9 | 0.0 |
| 0.5 % | 0.791 (0.022) | 0.975 (0.004) | 4.74 (0.22) | 25.7 | 0.0 |
| 1 % | 0.791 (0.022) | 0.970 (0.004) | 4.74 (0.22) | 25.7 | 0.0 |
| 2 % | 0.791 (0.022) | 0.962 (0.003) | 4.74 (0.22) | 25.7 | 0.0 |
| 5 % | 0.791 (0.022) | 0.934 (0.007) | 4.74 (0.22) | 25.7 | 0.0 |
| 10 % | 0.791 (0.022) | 0.884 (0.009) | 4.74 (0.22) | 25.7 | 0.0 |
| 20 % | 0.791 (0.022) | 0.786 (0.011) | 4.74 (0.22) | 25.7 | 0.0 |

## controller

| Drops missed | Volume delivered by 2 h over intended | Counted volume over true volume | Bag empty after (h) | Highest 60 s flow after minute 10 (mL/h) | Alarms before 2 h |
|---|---|---|---|---|---|
| 0 % | 1.008 (0.001) | 0.981 (0.001) | 3.80 (0.00) | 25.8 | 0.0 |
| 0.5 % | 1.013 (0.003) | 0.975 (0.003) | 3.78 (0.01) | 27.8 | 0.0 |
| 1 % | 1.016 (0.003) | 0.971 (0.003) | 3.77 (0.01) | 28.0 | 0.0 |
| 2 % | 1.024 (0.002) | 0.962 (0.002) | 3.74 (0.01) | 28.7 | 0.0 |
| 5 % | 1.049 (0.005) | 0.935 (0.006) | 3.65 (0.01) | 30.4 | 0.0 |
| 10 % | 1.095 (0.005) | 0.885 (0.005) | 3.51 (0.03) | 33.9 | 0.0 |
| 20 % | 1.202 (0.011) | 0.786 (0.007) | 3.20 (0.05) | 38.6 | 0.0 |

## Reading

- With a perfect count the counted volume is 0.981 of the true volume at nominal parameters. That offset is the drop volume (nominal 50 uL against the true mean), not the count. Across sets and fluids it is 0.89 to 1.08 (`docs/results/drop_to_patient.md`).
- A monitor under-reads the volume by the share of drops it misses, one to one.
- The controller of this package: volume by 2 h over intended is 1.008 with a perfect count, 1.016 with 1 % missed, 1.049 with 5 % and 1.202 with 20 %.
- Compare with what a count cannot see at all: the drug still in the line at the end (`docs/results/dripito_case.md`) and whether the fluid goes into the vein.

