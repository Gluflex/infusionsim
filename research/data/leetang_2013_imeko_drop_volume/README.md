# Leetang, Samanpiboon, Chinarak 2013: gravimetric drop volume of 20 and 60 drops/mL sets versus flow rate

Read: full text (PDF, 6 pages), 21.12.2026. Local copy, which is not part of the repository: `research/downloads/C2_validation_gravity/imeko/imeko2013_041.pdf`

## Citation
Leetang K, Samanpiboon P, Chinarak T. "Drop volume estimation of intravenous set using gravimetric method." Proc. IMEKO TC9 Flow Measurement conference 2013, paper IMEKO-TC9-2013-041. https://imeko.org/publications/tc9-2013/IMEKO-TC9-2013-041.pdf (King Mongkut's University of Technology Thonburi and National Institute of Metrology, Thailand).

## Licence status
Checked 21.12.2026: the PDF carries no copyright or licence notice (text search of the PDF). IMEKO handles reuse by a permission form (imeko.org/scientific-publications/copyright-permission, seen through a fetch tool that returns a summary of the page). IMEKO makes the paper freely downloadable. Only derived numbers are stored here.

## Setup (from the paper)
- Distilled water, room (20 +-2) degC, (55 +-15) %RH, balance with 1 mg resolution read every 30 s, photoelectric drop sensor, reservoir "water level between the container and the balances (h) ... was set at about 1.5 metres", about 2.5 hours per flow rate, oil film on the collection beaker against evaporation ("less than 1 mg within 5 hours"). Method after IEC 60601-2-24 clause 50.103 (drip-rate controllers).
- Three 20 drops/mL sets and three 60 drops/mL sets, brands not named. Flow rates: 20 gtt/mL sets at 50, 150, 250 mL/h; 60 gtt/mL sets at 10, 50, 120 mL/h. How the flow was regulated is not stated (the figure shows a roller clamp).
- Acceptance band used: 0.05 +-0.005 mL (20 gtt/mL) and 0.0167 +-0.00167 mL (60 gtt/mL), from ISO 8536-4.
- Reported uncertainty of the calibration system: 0.752 % of reading (k = 2).

## Files
- `table2_table3_mean_drop_volume.csv`: Tables 2 and 3. Mean drop volume (average over the three flow rates) by balance (gravimetric) and by Tate's law from the drip tube radius and surface tension 0.0728 N/m. `error_*_pct` is relative to the nominal volume.
- `fig3_fig4_drop_volume_vs_flow_read_by_eye.csv`: gravimetric drop volume at each flow rate, read from Figures 3 and 4 by eye from a 170 dpi render. Reading uncertainty about +-0.0005 mL for 20 gtt/mL and +-0.0003 mL for 60 gtt/mL. Not exact.

## Comment
Drop volume of the three 20 gtt/mL sets is 2.4 to 5.0 percent above nominal on average, with up to about 8 percent above nominal at 50 mL/h (17 drops/min) in set no.1 (figure reading). One of three 60 gtt/mL sets was 13 percent above nominal. Both mean values and rate dependence come from only three sets per type and three rates.
