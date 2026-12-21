# konings_2017_fig11: measured versus predicted delay time of a dye front in a 2 m, 1 mm line (digitized)

Created 21.12.2026. DIGITIZED values, not exact.

## Source

Konings MK, Snijder RA, Radermacher JH, Timmerman AM. "Analytical method for calculation of deviations from intended dosages during multi-infusion."
BioMed Eng OnLine 2017;16:18, DOI 10.1186/s12938-016-0309-4, PubMed 28095851, PMC5240402. Open access. Full text and PDF read 21.12.2026.
Licence of the source (checked 21.12.2026): Creative Commons Attribution 4.0 (link creativecommons.org/licenses/by/4.0/ found in the PMC XML
of the article), plus a CC0 waiver for "the data made available in this article" (PMC5240402 XML).
Only numbers read from Figure 11 are given here. Local copies, which are not part of the repository: the PDF,
research/downloads/C1_validation_tracer/konings2017.pdf, and the rendered page,
research/downloads/C1_validation_tracer/konings_fig10_p21.png (page 21 holds Figures 10 and 11).

## Setup (verbatim)

"Two Perfusor B. Braun syringe pumps ... and 50-ml syringes ... The syringes contained Tartrazine (TT) and Indigo Carmine (IC) solution, solved in distilled water.
Each syringe was connected to an infusion line (d = 1 mm) of 200 cm (Cair LGL, France) and subsequently combined using ... a 3-needle-free Y-connector ...
The Y-connector outflow was connected to a flowcell (... 10-mm pathlength ...) ... a spectrometer QE65000 ... Sample time of all the measurements was 1 s."
Standard values (Table 1): R_cath 1145 Pa/(ml/h), C1 = C2 = 1.5e-5 ml/Pa, red pump 0.5 ml/h, green pump 12 ml/h stepped down to 6 ml/h.
Fig. 11 caption: "measured tDelay (red dots and blue triangles) are plotted as function of the corresponding theoretical value. Red dots using a syringe of 50, 25 or 10 cc.
Blue triangles using various resistances ... Pearson's R was 0.95; standard deviation between theory and experiment was 16.2 s".

## Method of digitizing

Page 21 of the PDF rendered at 2.5x. Axis ticks read from pixel positions (x: 730 s at px 540, 850 s at px 938; y: 850 s at px 749, 730 s at px 1091),
marker centres read by eye on the rendered image and converted linearly. Reading uncertainty about 3 s on each axis (marker diameter about 10 px = 3 s).
The Cq and Rq labels are the figure's own (relative compliance and relative resistance, with 1.00 the reference).

## Columns

label, condition, tdelay_theory_s (x-axis, theory), tdelay_measured_s (y-axis, in vitro), reading_uncertainty_s.

## Use

Weak for transport validation: the delay is a flow-rate-transient quantity dominated by syringe compliance and line resistance, not by dye dispersion, and the
paper's own scatter (16 s SD, about 2 percent of the 800 s delay) is larger than most transport differences of interest. Useful only to check a model that couples
syringe compliance, line resistance and plug transport. Figure 10 (flow rate step response, compliance relaxation) is also figure-only.
