# detry_2025_design: flow schedules of the inline-spectroscopy validation experiments (design only, no time series)

Created 21.12.2026. This folder holds the experimental design only. The measured curves (Figure 6a to c of the paper) are figure-only.

## Source

Detry ALHS, Chandran Suja V, Sims NM, Peterfreund RA, Arney DE. "A Method for Temporally Resolved Continuous Inline Measurement of Multiple Solute Concentrations
With Microfluidic Spectroscopy." IEEE Open Journal of Engineering in Medicine and Biology 2025;6:442-449, DOI 10.1109/OJEMB.2025.3555807, PMC12251075.
Licence of the source (checked 21.12.2026): CC BY 4.0 (PMC12251075 XML and Crossref). Full text read 21.12.2026. "Data will be made available on request."
Code (no licence shown on the page, no data files seen at top level): https://github.com/andrea199/MatlabSpectroscopy (page read 21.12.2026, not cloned).

## Setup

Three pumps (saline carrier, erioglaucine EG, tartrazine TZ) into "a clinical manifold and a single lumen of a clinical intravascular catheter" (abstract);
manifold "of 4 standard stopcocks arranged linearly" connected to a central venous catheter; Z-flow cell 26 uL internal volume, 10 mm path; balance for total mass.
Three repeats per experiment, mean and SEM plotted. The paper text I read does not give the manifold or catheter dead volume or tubing lengths. The units of the
flow rates in Table I were lost in the XML (the column headings show only the symbols). mL/h is my reading, based on 0.5 to 7 mL/h being typical and on the caption of
the related paper (Chandran Suja 2025, carrier 1.5 mL/h pediatric); confirm in the PDF.
Table I of the paper: expected normalized steady-state concentrations are the dye flow divided by the total flow (for example experiment a: 0.5/3 = 0.167, 1/3 = 0.33).

## Use

Time series would be needed (digitize Figure 6, or ask the authors for the data). The step-up/step-down design (b, c) and the sampling (first 15 min at 7/3/3, then a switch) is a good
validation template for a manifold-plus-catheter model, but the dead volumes needed to run it are missing from the text.
