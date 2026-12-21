# C2 validation_gravity: bench data on gravity IV infusion for validating a lumped hydraulic model

Stream C2, written 21.12.2026. The local files in the source table are local copies, not committed. Research tool only, nothing here supports clinical dosing decisions.
Quotation convention: quotes are verbatim except that plus-minus signs and typographic dashes are written as ASCII (+-, -).

## 1. Answer (at most 15 lines)

1. Usable bench data exist, but they are thin, mostly figure-only, from small runs, and almost none cover the pediatric corner (5 to 50 mL/h) with a cannula and back pressure. Nothing found is a complete "bag to vein" validation set.
2. Han and Lee 2023 (the lead from the earlier phase) is NOT a measurement. Its Tables 1 and 2 are Excel results of a Bernoulli and Darcy-Weisbach model with an implausible set geometry (1.3 and 1.8 mm tube diameters). Stored as a model cross-check only.
3. Best data found for the drift question: Donders 2021 (TU Delft MSc thesis, full text). Gravimetric, water, 1.87 m head, 3 mm PVC tube, roller clamp and pinchers at 21 mL/h (6 h) and 100 mL/h (50 min). Roller clamp flow fell from 18.99 to about 13.5 mL/h over 6 h after a 15 min settling period (my digitisation), and by about 37 to 65 percent in 50 min at 100 mL/h without settling. Figure-only time courses; polynomial smoothed; 1 to 4 runs.
4. Best data for drop volume: Leetang 2013 (IMEKO, gravimetric, 20 and 60 drops/mL sets at 10 to 250 mL/h) and Oh 2025 (mass of 100 drops versus dial setting and bag fill level, 3 sets, supplementary tables transcribed). Drops from 20 gtt/mL sets are 2 to 9 percent heavier than the nominal 0.05 mL in 2 of 3 products in Oh and in all three in Leetang. One 60 gtt/mL set was 13 percent off nominal.
5. Viscosity: Ko 2022 (open, full table transcribed). Hetastarch at 2.6 times the viscosity of saline gave 40 percent of the preset flow, matching 1/viscosity at 20 and 100 mL/h but not at 250 mL/h (111.8 measured versus 95.5 predicted).
6. Simon 2011 (the best match: bag emptying plus tube creep, flow fell up to 28.5 percent in 1 h, model r = 0.987) is paywalled. Only the abstract could be read. No open copy found (a Lille thesis that may contain it is behind a bot check, not opened).
7. Not found as measured data: tubing or drip chamber compliance of a gravity set, 24G cannula pressure versus flow at low flow, 0.2 micrometre filter pressure drop, needle-free connector resistance at low flow, back pressure and posture effects with numbers (only abstracts), any open raw time series from a gravity line.
8. Temperature effect on a gravity line: only a Poiseuille calculation of viscosity (Fonseca 2011, irrigation fluids, abstract only). No bench data on a drip set.
9. Gravity controller accuracy: one clinical study (Park 2025, closed loop drop sensor plus servo valve, 4.75 percent mean error in infusion TIME, high rates). No gravimetric versus counted-drop comparison for a controller.
10. Ranking for validating a lumped gravity-line model at 5 to 250 mL/h is in section 4.

## 2. Source table

Read status: `full text` = whole paper read; `abstract only` = PubMed abstract; `snippet` = search result text, a lead not a source. Date of all reading: 21.12.2026.

| # | Citation | DOI or URL | Read | Local file |
|---|---|---|---|---|
| 1 | Han J, Lee H. J Multidiscip Healthc 2023;16:3609-3618 | doi:10.2147/JMDH.S409050 (PMC10684996) | full text | ...\hanlee.txt |
| 2 | Donders WEC. DropAdjust MSc thesis, TU Delft, 2021 | https://repository.tudelft.nl/record/uuid:7a00a60f-ed0b-4576-9fba-b5b72b414d32 | full text (94 p) | ...\C2_validation_gravity\tudelft\tud.pdf, tud.txt |
| 3 | Oh D et al. Anesth Pain Med 2025;20:230-241 | doi:10.17085/apm.25207 (PMC12340695) | full text + 9 suppl. tables | ...\pmc12340695.txt, ...\oh2025\st1.pdf to st9.pdf |
| 4 | Ko E et al. J Korean Med Sci 2022;37:e71 | doi:10.3346/jkms.2022.37.e71 (PMC8901879) | full text | ...\pmc8901879.txt |
| 5 | Leetang K et al. IMEKO TC9 2013, paper 041 | https://imeko.org/publications/tc9-2013/IMEKO-TC9-2013-041.pdf | full text | ...\imeko\imeko2013_041.pdf |
| 6 | Park YG et al. Med Devices 2025;18:271-280 | doi:10.2147/MDER.S495996 (PMC12054547) | full text | ...\pmc12054547.txt |
| 7 | Kim N, Lee H, Han J. Healthcare 2024;12:2445 | doi:10.3390/healthcare12232445 (PMC11641750) | full text, skimmed (model paper, no experiment) | ...\pmc11641750.txt |
| 8 | Simon N et al. Eur J Drug Metab Pharmacokinet 2011;36:197-203 | doi:10.1007/s13318-011-0062-9, PMID 21842319 | abstract only (paywalled, Springer) | ...\abstracts1.txt |
| 9 | Flack FC, Whyte TD. Br Med J 1974;3:439-43 | doi:10.1136/bmj.3.5928.439, PMC1611448 | abstract only (PMC page is scanned page images; PDF sits behind a JavaScript challenge, not circumvented) | ...\abstracts2.txt |
| 10 | Hillman MR. J Med Eng Technol 1989;13:166-76 | doi:10.3109/03091908909044341 | abstract only | ...\abstracts1.txt |
| 11 | La Cour D. Acta Anaesthesiol Scand 1965;9:145-54 and Suppl 1966;24:35-41; Ferenchak P et al. Surgery 1971;70:674-7 | doi:10.1111/j.1399-6576.1965.tb00501.x ; 10.1111/j.1399-6576.1966.tb01099.x | titles only, PubMed has no abstract | |
| 12 | Pierce ET et al. Anesth Analg 2013;116:614-8 | doi:10.1213/ANE.0b013e31827bc235 | abstract only | ...\abstracts2.txt |
| 13 | Loner C et al. Prehosp Emerg Care 2018;22:645-9 | doi:10.1080/10903127.2018.1436208 | abstract only (paywalled) | ...\abstracts2.txt |
| 14 | Carleton BC et al. Am J Hosp Pharm 1991;48:2422-6 | PMID 1746576 | abstract only (truncated by PubMed at 250 words) | ...\abstracts2.txt |
| 15 | McPherson D et al. Anesth Analg 2009;108:1198-202; Stoneham MD. Br J Anaesth 1995;75:361-5; Khoyratty SI et al. J Clin Anesth 2016;31:101-5; Goodie DB, Philip JH. J Clin Monit 1994;10:222-8 | PMIDs 19299786, 7547060, 27185686, 7931451 | abstract only | ...\abstracts2.txt, abstracts3.txt |
| 16 | Weiss M et al. Paediatr Anaesth 2000;10:595-9; Intensive Care Med 2000;26:776-9; Snijder RA et al. Biomed Tech 2015;60:277-300 | PMIDs 11186873, 10945397, 26352348 | abstract only | ...\abstracts2.txt, abstracts3.txt |
| 17 | Clarke 1979 (PMID 519961), Crass 1985 (3976679), Caruba 2009 (19939620), Owen-Falkenberg 1984 (6496019), Ziser 1979 (158310), Laufer 1977 (831674) | see PMIDs | abstract only (Ziser: none) | ...\abstracts4.txt |
| 18 | DripOMeter, HardwareX 2022 (Venkatesh K et al.) | doi:10.1016/j.ohx.2022.e00345 (PMC9418544) | full text, skimmed | ...\pmc9418544.txt |
| 19 | Lienhardt O et al. EJNMMI Phys 2026 (PMC13212839); Grasso S et al. Pharmaceutics 2026 (PMC13415324) | doi:10.1186/s40658-026-00852-w ; 10.3390/pharmaceutics18070889 | skimmed abstract paragraphs only | ...\pmc13212839.txt, pmc13415324.txt |

Paywalled, read as abstract only: Simon 2011, Hillman 1989, Pierce 2013, Loner 2018, Carleton 1991, McPherson 2009, Stoneham 1995, Khoyratty 2016, Goodie and Philip 1994, Weiss 2000 (two papers), Snijder 2015, Clarke 1979, Crass 1985, Caruba 2009, Owen-Falkenberg 1984, Fonseca 2011, and Flack and Whyte 1974 (abstract only because the full text is scanned page images that I could not retrieve without a bot challenge).

## 3. Findings per source

### 3.1 Han and Lee 2023 (full text): a model, not a bench study
- Method, verbatim: "Data analysis was performed using Microsoft Excel, considering the friction loss with the Darcy-Weisbach equation, and calculating the infusion rate flowing into the designated vein using the Bernoulli equation and law of conservation of mass, with the flow assumed to be laminar." (Data Analysis section.)
- Height definition, verbatim: "We set the height (h) of the infusion bag as the value from the patient's bed to the midpoint of the drip chamber, which ranges from 0.8 to 1.5 m, increasing by increments of 0.1 m." (Methods, Composition of the Control Volume Analysis, item 2.)
- Fluid: "0.9% normal saline ... 22 degC", "density ... 1004.6 kg/m3, and the viscosity was measured at 0.00102 Pa/s" (Data Analysis).
- Equation (12): (1/g)(d3^4/d1^4 - 1) V3^2 - k V3 + (h - P3/(rho g)) = 0, with k from Poiseuille friction in the tube and the catheter. Minor losses neglected: "we did not consider the head loss in these segments".
- Results (Table 1, cephalic vein, mL/s): 24G 0.270 at 0.8 m, 0.328 at 1.0 m, 0.455 at 1.5 m; 22G 0.440, 0.536, 0.746; 26G 0.207, 0.252, 0.353. Text: "24G, 0.270 cc/s (16.20 cc/min) to 0.455 cc/s (27.30 cc/min)". Full tables in the CSV.
- Geometry: the paper gives two diameters in contradictory order (see README) and both are far below the 3 mm of real tubing. Treat the set model as unreliable. The paper also compares with an experimental 16G study: "when the fluid height was fixed at 100 cm, the flow rate under gravity was 70 mL/min, which is similar to our result (76.20 mL/min)".
- Data: "available from the corresponding author on reasonable request". No raw data. Licence CC BY-NC.
- Use: cross-check only. A model with the same inputs should reproduce Table 1 to the digit, which tests the code, not the physics. The flows (970 to 4500 mL/h for 24G to 14G) are out of the pediatric range because no clamp is modelled.
- Same group, follow-up: Kim, Lee, Han 2024 (item 7) is again "a control volume analysis using numerical methods". It gives more realistic set dimensions: "drip chamber featured a length of 64.5 mm and an inner diameter of 12.6 mm. The infusion-set tubing featured a length of 1700 mm and an inner diameter ranging from 2.6 to 2.8 mm (median 2.7 mm). An additional 900 mm extension tube". Still no experiment.

### 3.2 Donders 2021, TU Delft MSc thesis (full text), best drift data
Setup (verbatim where marked):
- "purified water was used as infusion fluid because the dynamic viscosity and density is comparable to 0.9% NaCl" (Appendix E). Water at 21 degC, density 998.02 kg/m3, viscosity 0.0009775 Pa s (Table 6).
- "A wide water reservoir (A) was chosen to keep the bag-cannula height difference as constant as possible." Head: "Bag-cannula height, z 1.87 m" (Table 6). "the relative decrease in pressure ... = 0.6 %" over 250 mL (Appendix E). So bag emptying is removed from the experiment on purpose: it isolates creep.
- Set: Arcomed "Volumed Set, DEHP-Free PVC, 235cm, Robson Clamp and Male Luer Lock", "Priming Volume 16 ml" (Appendix B data sheet, read from the page image). Tubing 3 x 4.1 mm ("150mm long 3x4.1 mm PVC tubing model"); "Inner diameter, Di 3 mm" (Table 6). No cannula: the tube end drips into a measuring cup on a load cell. The tubing was cut "so the total height of the tubing setup is 1.87m".
- Measurement: "The Monidrop was consulted for the initial flow rate setting"; the cup load cell gives the volume. "Because the flow was dripping into the measuring cup, this data consisted of repeatedly high peaks that settled afterwards ... A tenth-order polynomial was fitted to obtain this trendline." Flow rate is the derivative of the polynomial. So the curves in the figures are smoothed and the first and last minutes are unreliable. Monidrop accuracy "+-1.8%", load cell scale uncertainty "0.0045N (=0.46 mL/h)".
- N = 4 per pincher in the 100 mL/h experiments; N = 1 each (roller clamp and DropAdjust) in the 6 h pilot ("only one run").

Results:
- Free flow of six sets: 19,186; 19,198; 19,345; 18,883; 18,975; 18,771 mL/h (Appendix C). The thesis uses "19,000 mL/h".
- 6 h at 21 mL/h after 15 min settling (Figure 44 bar labels): roller clamp mean accuracy error per hour 15.2, 22.7, 22.7, 25.9, 25.9, 27.0 percent, overall 23.2 percent. Text: "The accuracy error of the roller clamp increases every hour, and the mean flow rate accuracy error over six hours was 23.2%."
- Figure 43 (my digitisation, +-0.15 mL/h, +-3 min, after the thesis' own smoothing): roller clamp 18.99 mL/h at t = 0 (printed label, "within 9.6% of the desired 21 mL/h"), 15.5 at 30 min, 14.6 at 2 h, 14.1 at 3.5 h, 13.5 at 6 h. Decline is about 29 percent over 6 h, with about 70 percent of it in the first hour (15.1 mL/h at 60 min).
- Independent cross-check: another stream (L) extracted the same thesis figures from the PDF vector graphics into `research/data/dropadjust_thesis/`. At t = 15, 30, 60, 120, 240 min its roller clamp values are 16.20, 15.54, 15.10, 14.60, 14.18 mL/h against my raster readings 16.28, 15.53, 15.12, 14.61, 14.19, and its steel run 2 of Figure 27 is 80.43 and 74.01 mL/h at 5 and 10 min against my 80 and 74. The bar labels (Figures 28 and 44) and the six free-flow values are identical. Use the vector extraction from that folder for fitting (it is more precise); my CSVs are an independent check. That stream also reports that the 50 min bar charts do not reproduce from the plotted curves (8 to 18 points higher), which I did not test.
- "a settling time of 15 minutes was not enough for the roller clamp, as it was still decreasing drastically for 25 minutes." Against the 15 minutes suggested by Simon et al. [45], the thesis advises "a minimum settling time of 40 minutes" for the conventional roller clamp.
- 100 mL/h, no settling: roller clamp "around 23.5%" over 60 min (Section 5.2.2, short-term experiment), but Section 4.2.2 gives "the roller clamp provides an error of 35%" after 50 min for the same kind of test (the thesis does not reconcile the two; likely different windows or runs); plastic wheel 14 mm: 52.0, 59.5, 60.9, 56.3 percent mean error per run (Figure 28), steel wheel 45.1, 40.7, 47.4, 47.0 percent. "the steel pincher performed better (45.1%) than the plastic pincher (57.2%)". Quote on cause: "Since steel was considered creep-resistant and the mean accuracy error was still around 45% after 50 minutes, the rest of the accuracy error was related to the PVC tubing." So the PVC tube itself creeps even under a steel pincher.
- Figure 27, read by eye (+-2 mL/h): plastic runs fall from about 90 to 95 at t = 0 to 32 to 39 mL/h at 50 min; steel runs to 44.5 to 56 mL/h.
- Sensitivity of the clamp: thesis cites Flack and Whyte (second hand): "for a range of 0-30 drops/min (90mL/h), a change in obstruction diameter of only 0.0076 cm". Not verified at the source.
- "Mean flow rate accuracy error" is not defined by a formula in the thesis. A mean of |Q(t) - Qset| / Qset fits Figures 27 and 28 by eye. This must be confirmed before using the percent values as targets.
- Quality notes: unpublished thesis, no peer review, tiny N, one 21 mL/h run per device, the DropAdjust curve rises by about 3 mL/h in the first 15 min for an "unexplained" reason (thesis wording: "No explanation was found"). The thesis' Reynolds number for free flow is printed as 229. From the thesis' own parameters (19,000 mL/h through 3 mm) I get about 2290 (my arithmetic), so free flow is near transition; irrelevant for 5 to 250 mL/h where Re in a 3 mm tube is about 0.6 to 30.
- My own arithmetic on the free flow: a 3 mm tube alone with 1.87 m of head would pass about 72 L/h (L = 1.87 m) or 57 L/h (L = 2.35 m) by Poiseuille, versus the measured 19 L/h. So the rest of the set (spike, drip nozzle, connectors, clamp housing) holds about two thirds of the open-clamp resistance. A lumped model should not put all resistance in the tube.
- Licence: no open licence (see data README). Only derived numbers stored.

### 3.3 Oh 2025 (full text plus supplement): drop mass versus rate and bag fill
- Setup: see the README. Height "100 cm" from "the air-fluid level in the drip chamber to the outlet". Fluid 0.9 % saline, 24 degC. Three dial-type flow regulator sets, nominal 20 drops/mL. Mass of 100 drops weighed at each dial setting (80 to 300 mL/h) for 900, 500 and 100 mL residual bag volume, 2 trials.
- Quote, drop size: "All tested products exhibited a droplet weight error range of < 10% for 20 drops of 1 ml at a flow rate of 150 ml/h (50 drops/min), which meets the ISO 8536-4 requirement. However, for certain products, deviations exceeding the 10% error range were observed at flow rates other than 150 ml/h."
- Supplementary Tables 7 to 9 (transcribed): mass of 100 drops in g, product A 4.6 (80 mL/h) to 5.1 (300 mL/h); product B 5.0 to 5.6; product C 5.3 to 5.6. Means: A 4.91 g (-1.8 % versus 5.0 g), B 5.37 g (+7.3 %), C 5.47 g (+9.3 %). Resolution is 0.1 g per 100 drops, i.e. 2 % of a drop.
- Table 2 (all products pooled): MAPE of the 10 min volume predicted from measured drop rate and nominal 0.05 mL per drop: "5.90 +- 3.32" percent overall, against "1.49 +- 1.29" when the measured drop mass is used. Table 4: dial setting versus actual volume "12.58 +- 7.72" percent overall (range 7.2 percent at 80 mL/h to 18.7 percent at 104 mL/h). These are absolute errors, so bias direction is not recoverable from the tables.
- Bag emptying: "The residual volume strongly correlated with the drop rate (r > 0.9)" (Abstract; scatter plots in Figure 3 only). Drop rate falls as the bag empties at a fixed dial setting.
- Limits: dial regulators, not roller clamps; lowest rate 80 mL/h (27 drops/min); "at lower IIFR flow rates (80 and 83 ml/h), multiple drop rate values were observed"; averaging over 100 drops; no raw drop-by-drop data ("available from the corresponding author on reasonable request").

### 3.4 Ko 2022 (full text): viscosity
Verbatim setup and the full numeric table are in the README and the CSV (checked against the paper's Table 1). Key: "The flow rate of 6% hetastarch was approximately 60% slower than the preset flow rate, and 5% albumin was approximately 20% slower." Pearson r between viscosity and flow -0.993, -0.998, -0.998 at 20, 100, 250 mL/h. Limits: one regulator type, room temperature of the flow test not stated, a roller clamp was opened fully ("The IV tubing roller clamp was opened") so the regulator dial sets the rate. The 250 mL/h hetastarch point departs from 1/viscosity scaling, a place where the resistance is not purely laminar.

### 3.5 Leetang 2013 IMEKO (full text): gravimetric drop volume
Setup and numbers in the README. Quotes: "the height, h, was set at about 1.5 metres"; "uncertainty of measurement is 0.752% of reading (k=2)"; "IV Set 60 no.2 did not pass the standard of ISO8536-4 ... IV Set 20 no.2 [sic] had as much average drop volume from the balance as 0.0189 ml". Table 2 (20 gtt/mL, balance): 0.0524, 0.0525, 0.0512 mL per drop. Table 3 (60 gtt/mL, balance): 0.0169, 0.0189, 0.0168 mL. Rate dependence from Figure 3 (read by eye): set 20 no.1 0.0540 mL at 50 mL/h versus 0.0521 at 250 mL/h. Text on trumpet curves: for a 20 gtt/mL set the error "was less than 5% for flowrate 150 ml/h and 250 ml/h but error value was more than 10% at flowrate 50 ml/h". The paper does not define the sign of this error in the text I read.
Typo-level problems: the paper writes "IV Set 20 no.2" where it means 60 no.2. Roller clamp or other regulator type not stated beyond the schematic.

### 3.6 Park 2025 (full text): closed-loop gravity controller, clinical
Quote: "Comparing the theoretical and actual administration rates using Accudrip confirmed that it can be injected with an average error rate of 4.75%". Mean error by rate (Table 2): 2.17 percent below 100 mL/h (n = 7), 2.14 percent at 100 to 200, 3.38 at 200 to 300, 4.98 at 300 to 400, 6.12 above 400. Maximum deviation 14.7 percent, attributed by the authors to patient movement ("The high maximum deviation was likely due to frequent or excessive patient movements, which affected the feedback system of the device"). It uses a drop sensor on the drip chamber and a servo-driven long channel regulator, so it is the nearest published relative of the device in this project. No raw data, error in time not volume, "we could only measure the accuracy in the high-flow range (>150 mL/h)".

### 3.7 Simon 2011 (abstract only), the key unreadable paper
From the abstract, partly verbatim: the model takes pressure loss and infusion device creep as the main variation factors. Two experiments were run alongside it: the flow-rate evolution of an in vitro infusion of 250 mL of dextrose 5%, and the creep of an infusion device in a stress relaxation experiment. "The experimental infusion flow-rate decreased by as much as 28.5% over 1 h. Simulated and experimental data are well correlated (r = 0.987; P < 0.0001)." The maximum creep effect falls in the "first 15 min of infusion". Not available: equations, parameters, height, set, clamp setting, curves. A web search suggested that a 2010 Lille thesis (notice 2010LIL2S022) may contain the same model; its PDF host returned a bot-check page and I did not pass it. Worth a human check by opening https://pepite-depot.univ-lille.fr/LIBRE/EDBSL/2010/2010LIL2S022.pdf in a browser. The thesis author is unconfirmed.

### 3.8 Other abstract-level findings that bear on model structure
(See `research/data/abstract_only_facts/abstract_only_facts.csv` for quotes.)
- Flack and Whyte 1974: main cause of drip-rate variation is venous pressure, creep "though present, is shown to be unimportant". This conflicts with Simon 2011 and with Donders 2021, who both find creep large (Donders notes this conflict and says Flack and Whyte gave "lack of detailed experiment setup and experimental data").
- Carleton 1991 (20 volunteers, drip rate preset 40 drops/min): changing position from supine to sitting to standing significantly lowered the drip rate for roller clamp, Dial-A-Flo and Exacdrop, and returning to supine raised it. Numbers are cut off in the PubMed abstract.
- Pierce 2013: wide-open micro-drip flow "varied 2.9-fold" with catheter size 14 to 22G and height 60 to 120 cm; "The variable resistance implies nonlaminar flow".
- McPherson 2009: "Flow through cannulae is not laminar at the upper range of clinically used flows, therefore Poiseuille's law is not useful in predicting flow" (14 to 20G, high flow; below 250 mL/h this does not apply).
- Owen-Falkenberg 1984 (paediatric microdrip set, drug solutions): "The largest error (37%) occurred with a solution containing althesin 20% (v/v)". Drop volume depends on the drug formulation, which matters for a drop-counting device when the drug is in the bag.
- Snijder 2015 (review of 53 in vitro studies): syringe compliance "9.0x10-9 to 2.1x10-8 l/Pa"; compliance, flow resistance and dead volume are "the most important and frequently identified physical causes of flow rate variability". The abstract gives no number for gravity-set tubing compliance.
- Weiss 2000: line loop formation gave "zero drug delivery time from 5.1 +/- 1.5 to 44.0 +/- 6.8 s at flow rates of 0.5 ml/h". Syringe pump set-ups, so compliance matters there; gravity lines are driven by a constant head, so the effect is smaller but not measured here.
- Crass 1985 (509 observations, 86 inpatients): "less than 15% of observations were within +/- 10% of desired drop rates". Clinical, not bench.

### 3.9 Not useful for validation but relevant for prior art or scope
- Lienhardt 2026 (PMC13212839): "A previously published analytical model for gravity-driven delivery was extended to pump-assisted infusion ..." for radiopharmaceutical extravasation, validated against "in vivo measurements from 28 clinical" cases. A model of infusion line plus vein exists for that niche. Not read beyond the abstract paragraphs.
- DripOMeter 2022 (HardwareX, open source drop monitor): in its three non-patient trials the rate readout was only compared by gtt/min, no gravimetric reference ("the rate measured from DripOMeter was in the range of 22-26 gtt/min" for a nominal 25 gtt/min). Not a validation source.
- A public page for the Dripito project itself appeared in one search result. It reports a 2026-05-13 bench campaign with "K required to fit gravimetric truth ranged 0.42-1.98 across 11 runs at four mount positions" and a data link. I read only a summary of that page and did not use it. It is the project's own data, not a published source.

## 4. Ranking for validating a lumped hydraulic model of a gravity line at 5 to 250 mL/h

1. Donders 2021 (flow drift at fixed clamp, 21 and 100 mL/h, gravimetric, constant head). Matches the pediatric flow range and the creep question. Weaknesses: figure-only, smoothed, N = 1 to 4, no cannula, no back pressure, restrictive licence, accuracy-error formula undefined.
2. Leetang 2013 (drop volume at 10 to 250 mL/h, 20 and 60 gtt/mL, gravimetric, 1.5 m head). The only data that reach the 10 to 50 mL/h microdrip range. Weaknesses: three sets per type, figure-read rate dependence, three flow rates.
3. Oh 2025 (drop mass versus dial rate and bag fill, 80 to 300 mL/h). Table-level numbers, bag-emptying effect. Weaknesses: dial regulators, lowest rate 80 mL/h, 100-drop averages, MAPE sign lost.
4. Ko 2022 (viscosity, 20, 100, 250 mL/h, 5 repeats). Clean table, includes 20 mL/h. One regulator type, no temperature series.
5. Simon 2011 (would rank first if readable; abstract only).
6. Park 2025 (closed-loop controller error, clinical, high rates). Useful to define what a device model must beat, not to validate hydraulics.
7. Han and Lee 2023 and Kim 2024 (models, not measurements).
8. Abstract-only studies (Pierce, Carleton, Loner, Caruba, Stoneham, McPherson, Khoyratty): leads for experiments; not usable as data until full texts are obtained.

## 5. Leads not opened

Listed because I remember them or found them as snippets, but did not open the source text:
- Choi GJ et al. Open Anesthesiol J 2015;9:23-8, doi:10.2174/1874321801509010023 (AutoClamp controller accuracy). PDF fetch from Bentham returned an HTML redirect page, not the paper.
- Khoyratty 2016, McPherson 2009, Stoneham 1995 full texts (cannula flow versus gauge, needle-free valve effect). Only abstracts read.
- BMJ Emerg Med 2011;28:201 (search snippet only, 403 on fetch): a needle-free connector "reduced flow by as much as 41.4%", largest for short, wide-bore cannulae.
- Berman DJ et al. Transfusion 2020;60:1410-7 (factors that influence flow through intravascular catheters, Poiseuille), cited in Ko 2022 reference 7. Not searched.
- Snijder RA et al. 2015 review (53 studies): full text would list compliance and resistance values per component. De Gruyter, not open.
- Lille thesis 2010LIL2S022 (bot check page).
- Ther Adv Drug Saf 2023;14:20420986231188602, PMC10363896, "Flow rate accuracy of infusion devices within healthcare settings: A systematic review", cited in Kim 2024 reference 11. Not opened. Probably the best map of the literature for another stream.
- Hobbs 2019 (Expert Rev Med Devices), Fiedorova 2020 (Lekar a Technika), Hada 2023, Couperus 2019 and Buonora 2019 (DripAssist), Golden 2023: titles only, found through citations or searches.
- Steenhoek A, Pharm Weekblad 1981 and 1982 (flow regulators, in vitro): cited in the Donders thesis, Dutch, not searched.
- Flack and Whyte second paper "Variations of drop size in disposable administration sets" (named in the task): not found in PubMed with a title or author search.
- Jonckers 2014 (Neonatal Network, 0.2 micrometre filter in a syringe-pump setup) and manufacturer filter data (B. Braun Sterifix "20 ml/min", ICU Medical connector "165 mL/min"): search snippets only; single water flow figures with unknown head.
- Wraight WJ, Cox DJ. BMJ 1980;280:904 (Althesin and drop size, PMC1601078): publisher does not allow XML full text; title only.

## 6. What I looked for and did not find

Search terms and tools: Europe PMC REST search (title and abstract field queries) and PubMed E-utilities esearch, plus general web search.
- Gravity infusion flow, roller clamp, creep: `TITLE:"gravity infusion"`, `TITLE:"roller clamp" AND (flow OR infusion)`, `TITLE:"flow regulator" AND (intravenous OR infusion)`, web queries on roller clamp flow drift over hours. Found Simon 2011, Donders 2021, Flack and Whyte 1974, Clarke 1979. No gravimetric time series longer than 6 h.
- Drop size: `(TITLE:"drop size" OR "drop volume" OR "drop factor") AND (infusion OR intravenous)`, PubMed author queries for La Cour, Ferenchak, Hillman, Flack. Found abstracts without data for La Cour and Ferenchak, Hillman (abstract only, "results are presented in an easy-to-use graphical form"), Leetang 2013, Oh 2025, Owen-Falkenberg 1984.
- Drop counter validation: `TITLE:"DripAssist" OR "Monidrop"`, `drop counter ... accuracy`. Found only paywalled DripAssist usability papers (Couperus, Buonora, Golden) and DripOMeter. No gravimetric volume per drop versus rate for a commercial drop counter.
- Back pressure and posture: `TITLE:"venous resistance"`, `TITLE:"back pressure" ... infusion`, web query on venous pressure by posture. Found Goodie and Philip 1994 and Carleton 1991 (abstracts), Pierce 2013. No open table of flow versus imposed back pressure for a pediatric flow range.
- Cannula resistance at low flow: `(TITLE:"peripheral" OR "intravenous") AND (TITLE:"catheter" OR "cannula") AND TITLE:"flow rate"`, web query on 24G pressure drop. Found only high-flow studies (14 to 20G). Nothing for 24G at 5 to 250 mL/h.
- Needle-free connectors, filters: `TITLE:"needleless" OR "needle-free" ... flow`, `TITLE:"in-line filter" ... flow OR pressure`. Found infection and occlusion papers, one abstract on a 36 percent flow cut at 14G, manufacturer single-figure flows. No pressure versus flow curves.
- Compliance of tubing and drip chambers: `TITLE:"compliance" AND (TITLE:"infusion" OR "intravenous") AND (TITLE:"tubing" OR "line" OR "set")`, web query. Found syringe-pump line compliance papers (Weiss, Hong 2023, Snijder 2015 review) with no gravity set tubing value in the abstracts.
- Temperature: `(TITLE:"temperature" OR "viscosity") AND TITLE:"flow rate" AND ...` returned nothing; Fonseca 2011 (irrigation fluids, calculated) and Ko 2022 viscosity were found by citation.
- Open datasets: web query on Zenodo and raw time series. Found a pump calibration guide (Zenodo MeDD II, a method document, not a dataset) and an IEEE DataPort computer vision drip dataset (not opened). No open raw gravimetric time series of a gravity line.
- Controllers: `TITLE:"AutoClamp"` returned nothing in Europe PMC; Park 2025 found instead. Patschke 1982 (electronic gravity regulator, German) and Bivins 1980 (clinical, abstract only) appeared in searches; no bench numbers read.

## 7. Things that surprised me

1. The most-cited-looking lead (Han and Lee) contains no measurements.
2. The roller clamp keeps drifting for at least 25 min, and the PVC tube itself creeps even under a steel pincher (Donders). The creep time constant is therefore not set by the clamp material alone.
3. Drop volume is not a constant between brands: Oh found the heavier drops 7 to 9 percent above nominal for two of three products, Leetang found one 60 gtt/mL set 13 percent above nominal.
4. In Donders' own set, the tube is not the main resistance at free flow (about two thirds of the resistance is elsewhere, my arithmetic from his stated numbers).
5. A formulation with surfactant or solvent (Althesin 20 percent) shrank microdrops by up to 37 percent (1984 abstract), so a drop counter is formulation dependent. No modern bench data on this.
