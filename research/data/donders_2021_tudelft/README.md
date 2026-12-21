# Donders 2021, TU Delft MSc thesis: roller clamp creep and flow regulator bench data

Read: full text (PDF, 94 pages), 21.12.2026. Local copy, which is not part of the repository: `research/downloads/C2_validation_gravity/tudelft/tud.pdf`

## Citation
Donders WEC. "DropAdjust: infusion flow regulator. Design and development of a precise and accurate manually controlled over-line flow regulator for gravity-driven infusion." MSc thesis, Mechanical Engineering (BioMechanical Design), Delft University of Technology, graduation date 14.09.2021 according to the repository record. Repository record: https://repository.tudelft.nl/record/uuid:7a00a60f-ed0b-4576-9fba-b5b72b414d32 ; file: https://repository.tudelft.nl/file/File_67c7bb29-c3fc-48ab-81a2-d6015254e721

## Licence status
The repository record (checked 21.12.2026 through a fetch tool that returns a summary of the page) says "License info not available" and the standard TU Delft statement: "Other than for strictly personal use, it is not permitted to download, forward or distribute the text or part of it, without the consent of the author(s) and/or copyright holder(s), unless the work is under an open content license such as Creative Commons." The thesis itself is not copied here. The files hold values read from its Figures 27, 28, 43 and 44 and from its Appendix C, as listed under Files. Cite the thesis for every use. Ask the author or TU Delft before redistributing figures.

## Setup (verbatim quotes in the notes file [research/notes/C2_validation_gravity.md](../../notes/C2_validation_gravity.md))
- Water, purified, about 21 degC (density 998.02 kg/m3, viscosity 0.0009775 Pa s used in the thesis).
- Wide reservoir (57 x 39 x 17 cm, 7 L filled), "Bag-cannula height" (reservoir water level to tube end) 1.87 m.
- Infusion set: Arcomed "Volumed Set", DEHP-free PVC, 235 cm, Robson clamp, priming volume 16 mL, cut so that total height is 1.87 m. Tube 3 mm inner diameter, 4.1 mm outer (3x4.1 mm). No cannula: the tube end drips into a measuring cup on a load cell.
- Flow initially set with a Monidrop drop counter (stated accuracy +-1.8 %), then recorded with the load cell scale. The dripping signal was smoothed with a tenth-order polynomial and differentiated to get flow rate. Smoothing distorts the first and last minutes.
- Flow regulators: a 14 mm wide plastic wheel (material unknown), a steel wheel of the same shape, a commercial roller clamp (with tapered groove), and the thesis prototype "DropAdjust".

## Files

Not in the public repository: `fig43_21mLh_6h_digitised.csv`. The thesis has no open licence and its repository record does not allow parts of it to be passed on without consent, so these point-by-point extractions are held back until the author agrees. The thesis itself is public at the address above, and the entry of that file below says how the curves were read from it. The results and figures made with these files on 21.12.2026 are in `validation/results/` and `docs/figures/`.

- `free_flow_6_sets.csv`: free flow of six sets, mL/h, roller clamp fully open, head 1.87 m. Source Appendix C.
- `hourly_mean_accuracy_error_21mLh_6h.csv`: Figure 44 bar labels. Flow set to 21 mL/h, reset after 15 min settling, recorded 6 h, one run each. "Mean flow rate accuracy error" is not defined by a formula in the thesis. It is most likely the mean of |Q(t) - Q_set| / Q_set over the window (my reading, consistent with Figures 27 and 28, not stated).
- `material_experiment_100mLh_50min_mean_error.csv`: Figure 28 bar labels, 4 runs each, set to 100 mL/h, no settling, 50 min.
- `fig43_21mLh_6h_digitised.csv`: flow rate versus time for the roller clamp and the DropAdjust, 15 minute steps. Obtained by colour detection on a 300 dpi render of Figure 43. Calibration from the printed axis ticks. Reading uncertainty about 0.15 mL/h and 3 min, plus the smoothing of the original polynomial fit. The t = 0 values are the data tip labels printed in the figure (18.9901 and 21.1335). Time zero is after the 15 min settling and after the flow was set again to 21 mL/h, so the roller clamp curve starts at 18.99 mL/h, not 21.
- `fig27_100mLh_initial_flow_vs_time_read_by_eye.csv`: flow versus time for 4 plastic wheel runs and 4 steel wheel runs, initial setting 100 mL/h, read by eye from a 300 dpi render of Figure 27, uncertainty about +-2 mL/h. Not exact.

## Overlap with another folder
`research/data/dropadjust_thesis/` holds a more precise extraction of the same figures from the PDF vector graphics. My raster readings agree with it within about 0.1 mL/h for Figure 43 and within 1 mL/h for Figure 27. Prefer that folder for fitting. These files here serve as an independent check.

## What it is good for
Time course of flow decay at a fixed clamp setting (creep of PVC under a roller or pinch): flow falls by roughly 37 to 65 percent within 50 min at 100 mL/h without settling (read from Figure 27; steel wheels lose less than plastic wheels), and by about 29 percent between 0 and 360 min at 21 mL/h after a 15 min settling period (roller clamp, Figure 43: 18.99 to about 13.5 mL/h). The decay is still falling after 25 minutes of settling, so the thesis recommends at least 40 min.
