# Ko 2022: fluid viscosity versus flow through a dial-type gravity flow regulator

Read: full text (PMC8901879, NCBI efetch XML), 21.12.2026. The table was checked against a second independent read of the same page. Local copy, which is not part of the repository: `research/downloads/C2_validation_gravity/pmc8901879.txt`

## Citation
Ko E, Song YJ, Choe K, Park Y, Yang S, Lim CH. "The Effects of Intravenous Fluid Viscosity on the Accuracy of Intravenous Infusion Flow Regulators." J Korean Med Sci 2022;37(9):e71. doi:10.3346/jkms.2022.37.e71. PMID 35257526.

## Licence status
Open access, CC BY-NC 4.0 (PMC8901879 XML, checked 21.12.2026). Attribute the source.

## Setup (verbatim parts)
- "Viscosity (mPa s) of each fluid was measured using a rotational viscometer (HAAKE MARS II ...) at a shear rate of 200/s at 20 degC."
- One IIFR type, Infu-Green Plus Kit (Medi Line Active Korea), "connected to the IV fluid container suspended 100 cm above the distal end of tubing".
- "The tip of tubing was placed horizontally and into a 100 mL beaker. The IV tubing roller clamp was opened and the fluid was run for exactly 6 minutes. Trials were repeated five times in total for each type of fluid at three preset infusion rates (20, 100, or 250 mL/hr)." Volume from weight on an electronic scale using relative density at 20 degC.
- "Prior to the trials, Each IIFR was tested to be within +-5% of the preset infusion rate when using 0.9% normal saline."
- Room temperature of the flow test is not stated; the viscosity was measured at 20 degC.

## File
`ko2022_table1_viscosity_vs_flow.csv`: columns `fluid`, `viscosity_mPa_s_at_20C_shear200_per_s`, `iifr_preset_mL_per_h`, `measured_median_mL_per_h`, `measured_mean_mL_per_h`, `measured_sd_mL_per_h` (n = 5 per row), `poiseuille_prediction_from_saline_mL_per_h` (the authors' prediction from saline viscosity and saline flow, scaling with 1/viscosity; blank where the authors gave none).

## Comment
Useful as a viscosity test of a lumped resistance model. At 250 mL/h hetastarch (2.59 times the viscosity of saline) flowed at 111.8 mL/h whereas 1/viscosity scaling from saline predicts 95.5 mL/h, so the regulator is not purely a linear laminar resistor at the higher flow, or the dial itself behaves differently. At 20 mL/h and 100 mL/h the measured flows agree with the 1/viscosity prediction within about 5 percent.
