# Han and Lee 2023: flow versus bag height and catheter gauge (MODEL OUTPUT, not a measurement)

Read: full text (PMC10684996, NCBI efetch XML), 21.12.2026. Local copy, which is not part of the repository: `research/downloads/C2_validation_gravity/hanlee.txt`

## Citation
Han J, Lee H. "Control Volume Analysis of the Infusion Rate in Cephalic and Median Cubital Veins Based on Infusion Bag Height and Peripheral Venous Catheter Inner Diameter: Application of Bernoulli's Equation and Consideration of Frictional Forces." J Multidiscip Healthc 2023;16:3609-3618. doi:10.2147/JMDH.S409050. PMID 38034878.

## Licence status
Open access, CC BY-NC 3.0 Unported through the Dove Medical Press terms (PMC10684996 XML, checked 21.12.2026; Europe PMC licence field "cc by-nc"). Attribute the source.

## Important
The numbers in Tables 1 and 2 are NOT bench measurements. The paper says "Data analysis was performed using Microsoft Excel, considering the friction loss with the Darcy-Weisbach equation, and calculating the infusion rate ... using the Bernoulli equation and law of conservation of mass, with the flow assumed to be laminar." The data sharing statement says "available from the corresponding author on reasonable request". Use them only as a cross-check of another model with the same inputs, not as validation data.

## Model inputs given in the paper
- 0.9 % saline at 22 degC, density 1004.6 kg/m3, viscosity "0.00102 Pa/s" (Pa s).
- Height h: "the value from the patient's bed to the midpoint of the drip chamber", 0.8 to 1.5 m in 0.1 m steps.
- Drip chamber length 4 cm, set length 150 cm. Two inner diameters 1.81 mm and 1.30 mm, given in contradictory order: the Methods say "we set the drip chamber and tube inner diameters ... to 1.81 and 1.30 mm, respectively", while the Data Analysis section says the "drip chamber (d1) and drip tube (d2) ... recorded as 0.130 and 0.181 cm, respectively". Both are far below the roughly 3 mm inner diameter of real PVC infusion tubing (3 mm in the Donders thesis, see [../donders_2021_tudelft/README.md](../donders_2021_tudelft/README.md)). Treat the set geometry as unreliable.
- Catheters (GST Corporation): 14G to 26G, inner diameter 0.45 to 1.74 mm and length 19 to 45 mm per manufacturer. The per gauge values are NOT listed in the paper text.
- Vein pressure P3: cephalic 951.2 Pa, median cubital 1010 Pa. Kinetic energy factor alpha = 2.0. Minor losses (contractions) neglected. No roller clamp, no drip nozzle, no filter, no connectors.
- Equation: (1/g)(d3^4/d1^4 - 1) V3^2 - k V3 + (h - P3/(rho g)) = 0, with k = 32 mu Li/(rho d2^2 g) * d3^2/d2^2 + 32 mu Lc/(rho d3^2 g).

## File
`han_lee_2023_table1_table2_model_output.csv`: columns `height_m`, `catheter` (14G, 16G, 17G, 18G with 45 mm and 32 mm catheter length, 20G, 22G, 24G, 26G), `q_cephalic_mL_per_s` (Table 1), `q_median_cubital_mL_per_s` (Table 2), and the same two converted to mL/h (x 3600, my arithmetic). Parsed by script from the paper tables, 72 rows.

## Comment
Flows here are 970 to 4500 mL/h for 24G to 14G with the clamp fully open, far above the 5 to 250 mL/h of interest. For a 24G cannula the table gives 0.270 mL/s (972 mL/h) at 0.8 m and 0.455 mL/s (1638 mL/h) at 1.5 m. It does not model roller clamp, so it says nothing about drift at pediatric rates.
