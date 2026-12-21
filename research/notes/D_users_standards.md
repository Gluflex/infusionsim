# Stream D: users, standards, and where delivery is measured (21.12.2026)

Research tool only. Nothing here suggests that a simulator is fit for clinical dosing decisions.
All files cited are local copies, not committed (marked `DL\` below).
Read status words: `full text`, `abstract only`, `search snippet`, `table of contents only`. All reading dates are 21.12.2026.

---

## (1) Answer in short

1. Who would use it: the only groups with a stated, sourced need are (a) metrologists and clinical physicists around EURAMET MeDD II, who say the dose "at the point of entry in the patient" is not known and who already built and validated a predictive line model, and (b) neonatal pharmacists and pharmacologists, who call for characterising the delay and variability of drug delivery from the line. Both concern syringe pump and multi-infusion lines, not gravity sets. For gravity infusion I found one niche with a published line model and a stated use: nuclear medicine physicists modelling 177Lu infusions through gravity lines (extravasation dose). I found no source that asks for a gravity-set line simulator for paediatric wards without pumps.
2. Prior art is real: Konings 2017 (analytical model: dead volume, compliance, Poiseuille flow, validated in vitro to 13 to 14 % standard deviation on delay time and error-bolus duration), a MeDD II extension (viscosity, air bubbles, check valves, CFD by NEL) and a bed-side prediction tool prototype (UMC Utrecht). None covers gravity sets, drop chambers, priming loss or sorption in what I read.
3. How accuracy is expressed: mean flow error, trumpet curves (max and min error over increasing observation windows, 2, 5, 11, 19, 31 min in IEC 60601-2-24 per secondary sources), start-up graph, measured gravimetrically at the set outlet. TIR101 (2021) widens the test conditions and adds a flow transition latency metric (read in a secondary full-text paper). IEC 60601-2-24 is described by MeDD II as outdated (2012 edition). ISO 28620 explicitly excludes gravity-only devices (read in the scope clause). ISO 8536-4 covers gravity sets; I could read only its table of contents.
4. Where it is measured: at the set outlet or catheter tip into a beaker on a balance at near-atmospheric pressure, in water or saline. MeDD II's own words: the lab has "very low back pressure" while real lines see more. Volume or mass of liquid is measured, not drug mass. Concentration appears only in the multi-infusion mixing work (dyes, spectrophotometry).
5. Regulators: FDA's 2023 credibility guidance is a general framework for first-principles models and does not mention infusion devices. FDA's 2014 infusion pump guidance asks for accuracy testing per configuration and says set length, diameter and flow restrictors matter, but it does not mention computational models. I found no statement that regulators accept in silico bench evidence for infusion devices.
6. Global health: the UNICEF/NEST360 neonatal target product profiles name a syringe pump only; I found no TPP or WHO specification for gravity flow controllers. The 2005 WHO Pocket Book tells staff to use a 60 drops/mL burette so that 1 drop per minute equals 1 mL per hour and to check the drip rate every hour.

### User table

| User group | Decision they would take with the tool | Evidence that the need exists | Confidence |
|---|---|---|---|
| Metrology institutes (EURAMET MeDD II partners) | What uncertainty to claim for dose at the patient end; which line components to include in a calibration setup | MeDD II final report p. 3 "reliable information on the actual dose at the point of entry in the patient"; D8 guide Section 6: "Metrologists can validate these models" | Stated need found (for models in general, syringe pump multi-infusion) |
| Clinical physicists in hospitals | Which set components and flow-rate changes keep dose error small; advising wards | D8 guide Section 6: physicists "construct models for estimating the actual doses"; Konings 2017 envisions a bed-side tool | Stated need found (syringe pumps, not gravity) |
| Neonatal pharmacists and pharmacologists | When a drug really reaches the baby; how to schedule changeovers and PK sampling | Sherwin 2014 review: "physical variables that affect the passage of drugs through neonatal lines need to be further explored"; Krysiak 2024: delivery time 18 to 337 min, delivered fraction 27.5 to 100 % | Stated need found (syringe pump multi-infusion) |
| Infusion device developers (pump and controller) | Which configurations to test, how to argue that tested configurations represent untested ones | FDA 2014 pump guidance: representative configurations allowed if relevance to untested ones is described; Butterfield 2025 used "numerical simulation" to choose catheter resistance and flow rates | Plausible but not stated (no source calls for a model) |
| Standards committees (IEC 60601-2-24 revision, AAMI TIR111, ISO TC 76/84) | Which test conditions and metrics to specify | MeDD II p. 27: IEC 60601-2-24 "outdated", revision stalled; consortium contributed to TIR101 and TIR111 | Plausible but not stated (need for test methods is stated, not for a simulator) |
| Developers of low-cost gravity monitors and controllers | Whether drop count at the chamber predicts what enters the patient; sensor placement; calibration | Atanda 2023 review: drip detector position to the injection site "increase error percentage by 25%"; Butterfield 2025: "Regulatory evaluation standards may require updating for this class"; DripOMeter and Tomobi 2024 validated at the outlet only | Plausible but not stated |
| Nuclear medicine physicists (177Lu infusion) | Infusion protocol (vial dilution, saline flow) to limit extravasation dose | Lienhardt 2026: extended analytical model, validated on 28 clinical infusions, mean deviation 16 % | Stated need found (they built their own model; narrow use) |
| Regulators (FDA, EU notified bodies) | Whether in silico evidence can support an infusion device file | FDA CM&S guidance Section III: first-principles models in scope; no infusion example; TPLC pump guidance silent on models | None found for infusion devices specifically |
| WHO, UNICEF, procurement bodies | Specification of devices for wards without pumps | Neonatal TPP lists syringe pump only (Kirby 2023); WHO Pocket Book 2005 gives drip-rate rules, no device specification | None found |

---

## (2) Source table

| # | Citation | DOI or URL | What I read | Local file |
|---|---|---|---|---|
| S1 | Batista E, Bissig H, Timmerman A, et al. Final publishable report MeDDII, EMPIR 18HLT08, 2023 | https://doi.org/10.5281/zenodo.7657953 | full text (30 pages) | `DL\medd2_final_report.pdf`, `.txt` |
| S2 | Timmerman A, Koomen E, Konings M, et al. MeDD II Deliverable D8, Best practice guide on multi-infusion set-ups | https://zenodo.org/record/7417890 | full text (30 pages) | `DL\medd2_D8_best_practice.pdf`, `medd2_D8.txt` |
| S3 | Graham E, Metaxiotou Z, Batista E. Good practice guide: Calibration of medical infusion pumps, 05.2021 | https://zenodo.org/records/5207956 | full text (5 pages) | `DL\medd2_calguide_infusion_pumps_2021.pdf` |
| S4 | Konings MK, Snijder RA, Radermacher JH, Timmerman AM. Analytical method for calculation of deviations from intended dosages during multi-infusion. Biomed Eng Online 2017;16:18 | https://doi.org/10.1186/s12938-016-0309-4 | full text via PMC (HTML) | `DL\konings2017.txt` |
| S5 | Snijder RA, Konings MK, Lucas P, Egberts TC, Timmerman AD. Flow variability and its physical causes in infusion technology: a systematic review. Biomed Tech 2015;60:277 | https://doi.org/10.1515/bmt-2014-0148 | abstract only (PubMed) | `DL\snijder_pubmed.txt` |
| S6 | FDA. Assessing the Credibility of Computational Modeling and Simulation in Medical Device Submissions, final guidance, 11.2023 | https://www.fda.gov/media/154985/download | full text (35 pages) | `DL\fda_cms_credibility_2023.pdf`, `fda_cms.txt` |
| S7 | FDA. Infusion Pumps Total Product Life Cycle, guidance issued 02.12.2014 | https://www.fda.gov/media/78369/download | full text | `DL\fda_infusion_pump_tplc_2014.pdf`, `.txt` |
| S8 | ISO 28620:2020 sample (iTeh preview, 6 pages incl. scope) | https://cdn.standards.iteh.ai/samples/74736/f3c0d0e41048411f9b6d739c92910b41/ISO-28620-2020.pdf | scope clause and contents only | `DL\iso28620_sample.pdf` |
| S9 | IEC 60601-2-24:2012 ed. 2.0 preview (VDE Verlag, 17 pages) | https://www.vde-verlag.de/iec-normen/preview-pdf/info_iec60601-2-24%7Bed2.0%7Db.pdf | scope, list of figures, list of tables only | `DL\iec60601_2_24_preview.pdf` |
| S10 | ISO 8536-4:2019 contents (DIN preview) | https://www.din.de/de/mitwirken/normenausschuesse/nagesutech/veroeffentlichungen/wdc-beuth:din21:314388731/toc-3113585/download | table of contents only | `DL\din_iso8536_4_toc.pdf` |
| S11 | Butterfield RD, Sims NM. Performance evaluation of a novel digital flow-imaging IV infusion device. IEEE OJEMB 2025 | https://doi.org/10.1109/OJEMB.2025.3641824 | full text main article (supplement not read) | `DL\PMC12885485.txt` |
| S12 | Atanda O, West J, et al. Flow rate accuracy of infusion devices within healthcare settings: a systematic review. Ther Adv Drug Saf 2023 | https://doi.org/10.1177/20420986231188602 | full text | `DL\PMC10363896.txt` |
| S13 | Venkatesh K, et al. DripOMeter. HardwareX 2022;12:e00345 | https://doi.org/10.1016/j.ohx.2022.e00345 | full text | `DL\PMC9418544.txt` |
| S14 | First author "Tomobi" per a search result only (author list not seen in the text I read). Comparative analysis of intravenous infusion methods for low-resource environments. Front Med 2024 | https://doi.org/10.3389/fmed.2024.1326144 | full text via PMC (HTML) | `DL\PMC10912611.txt` |
| S15 | Lienhardt O, et al. Gravity versus pump-driven infusion in targeted radionuclide therapy. EJNMMI Phys 2026;13:55 | https://doi.org/10.1186/s40658-026-00852-w | abstract, introduction, methods headings (full text HTML skimmed by keyword) | `DL\PMC13212839.txt` |
| S16 | Sherwin CMT, Medlicott NJ, Reith DM, Broadbent RS. Intravenous drug delivery in neonates: lessons learnt. Arch Dis Child 2014;99:590 | https://doi.org/10.1136/archdischild-2013-304887 | abstract only | `DL\pubmed_24482352.txt` |
| S17 | Krysiak K, Cleary B, McCallion N, O'Brien F. The effect of patient's body weight, infusion connection point, and infusion pump position on intravenous multi-infusion drug delivery at low infusion rates suitable for premature neonates. J Pharm Pharmacol 2024 (online 2023) | https://doi.org/10.1093/jpp/rgad108 | abstract only (PubMed) | `DL\pubmed_38041860.txt` |
| S18 | First author "Kirby" per a search result only. Target product profiles for neonatal care devices with NEST360 and UNICEF. BMC Pediatr 2023 | https://doi.org/10.1186/s12887-023-04342-1 (PMC10647088) | keyword grep of PMC HTML (syringe pump entry only) | `DL\PMC10647088.txt` |
| S19 | WHO. Pocket book of hospital care for children, 2005 edition (AFRO copy) | https://www.afro.who.int/sites/default/files/2017-06/pocket_booklet_hospital_care.pdf | keyword grep of full text | `DL\who_pocketbook_afro.pdf` |
| S20 | PMC5062807 AutoSyP, Am J Trop Med Hyg 2016 (trumpet windows); PMC8995673 PCA pump study 2022 (trumpet formula, IEC set-up); PMC12449876 neonatal syringe pump 2025 | https://doi.org/10.4269/ajtmh.16-0285 ; https://doi.org/10.17245/jdapm.2022.22.2.129 ; https://doi.org/10.2147/MDER.S489922 | methods sections (full text HTML) | `DL\PMC5062807.txt`, `PMC8995673.txt`, `PMC12449876.txt` |
| S21 | Commentary: Reporting insulin pump accuracy, trumpet curves according to IEC 60601-2-24 and beyond. J Diabetes Sci Technol 2019 | https://doi.org/10.1177/1932296818806509 | abstract only (Europe PMC) | `DL\em_6501542.json` |
| S22 | Catarci L. ETH Research Collection bachelor thesis 2025 (the project's own monitor) | https://www.research-collection.ethz.ch/items/62db6140-33c8-46ba-acbc-4132ef33fbe8 | catalogue page summary only | not downloaded |
| Snippets | AAMI TIR101 scope (ANSI webstore, globalspec, 1technation.com, citeline), IEC and ISO 8536-4 claims, UNICEF TPP flow range, Monidrop, DripAssist price | see Section 5 | search snippets or paywalled previews; treated as leads | none |

---

## (3) Findings per source with verbatim quotes

### S1 EURAMET MeDDII final publishable report (full text)

Need, p. 3 of 30:
- "However, in multi-infusion applications the actual dosing conditions beyond the mixing point in the infusion line were not known and might therefore deviate from the intended dose."
- "a well-defined metrological infrastructure was needed to allow drug delivery device manufacturers to get reliable information on the actual dose at the point of entry in the patient."

What laboratories measure, p. 16 (Objective 3, survey of manufacturers and hospital technicians):
- "They guarantee traceability only through the traceable calibration of the balance, but not through the validation of the entire gravimetric method with its measurement uncertainty."
- "Also based on the inputs it was stated that the typical clinically relevant flow rate ranges are within 1.0 L/min to 10.0 mL/min." (p. 17; as printed, the lower bound reads "1.0 L/min"; the unit is probably a text-extraction loss of the micro sign. I could not check the PDF glyph. Do not use this number without checking.)
- Drugs chosen for syringe pump tests (p. 17): "Dobutamine, Dopamine, Propofol, Gelaspan, and saline solution."

Measurement capability, Table 1, p. 5 (uncertainty k=2, range inverted with flow rate): METAS "1 % to 0.07 %" for 20 nL/min to 400 mL/min; RISE "5 % to 0.5 %" for 5 nL/min to 16667 nL/min. Summary p. 9: "The static calibration could be performed for flow rates down to 5 nL/min with an uncertainty of 3 %". So gravimetric flow calibration is a solved problem at the paediatric flow range (5 to 250 mL/h is far above these rates); the open uncertainty is the line, not the balance.

IDA (infusion device analyser) result, p. 18: "It can be shown that at measurement volumes of 2 mL or 3 mL the deviation (error) of the IDA is already stable for all flow rates."

Existing predictive model and tool, Objective 4, pp. 23 to 24:
- "The predictive model of multi-infusion was extended to multiple flows and different viscosities. The basics of the model are described by Konings et al and include the dead volume and push out effect, the effect of system mechanical compliance and resistance. Air bubbles and viscosity have been included in the model by UMC Utrecht."
- "Using the model, it was found that parts of the measurement system can influence the setup under investigation in such a way that the measurement cannot give an adequate representation of it anymore." (in-line sensors with high resistance were not clinically representative)
- "Nevertheless, it is important to point out that the quantitative effects of the extended predictive model are in clinically excellent agreement with the experiments preformed in the laboratory." (no numbers given in this report)
- "Obviously, such detailed investigations are possible in preclinical work or R&D activities, but the reality of clinical practice is not reproducible in the laboratory."
- "effort was made to provide physicians with a bed-side predictions tool (small computer attached to the multi-infusion set-up) that provides insight into the dosing errors that are to be expected after syringe exchange or changes in pump flow rate settings. A preliminary version of such a bed-side prediction tool was developed at UMC Utrecht."
- CFD by NEL: "the integration of a check valve into the infusion set-up causes a significant increase in the time needed for new medication to travel from syringe to patient."

Standards impact, pp. 27 to 28:
- "the current version of IEC 60601-2-24, which is used by manufacturers to develop drug delivery devices and by laboratories and hospital maintenance departments to verify and calibrate drug delivery devices is outdated as the edition is from 2012."
- "This standard entered the revision stage in 2020 and the partners followed its progress but the revision stopped due to the resignation of the chair." and "in November 2021 an AAMI TIR 101 - Fluid delivery performance testing for infusion pumps was developed and published with the cooperation of several MeDDII partners."
- "A new AAMI TIR 111 is now under development with the cooperation of the MeDDII consortium."
- Calibration guideline status, p. 20: "The guideline is intended as an official EURAMET guideline ... This approval is still pending."

Not in the report (keyword search of the text): "gravity", "drip", "sorption", "priming". The report does not mention gravity sets or drip chambers.

### S2 MeDD II D8 best practice guide (full text)

- Introduction: "We found that both manufacturers and users of infusion technology have incomplete understanding of the operation of the complete drug delivery system."
- "Bearing this in mind, we chose to focus on modelling and prediction of flowrates and dosing errors from typical medication schedules, and from there provide guidelines that take clinical practice into account."
- Section 2: "not all goals are directly met by using an infusion pump instead of using simple gravity infusion." (only passing mention of gravity infusion)
- Section 3, rule of thumb: "if the internal diameter of the catheter is smaller than 2 millimetres, then RC-effects need to be taken into account."
- Bed-side tool: "physicians may use a bed-side predictions tool (small computer attached to the multi-infusion set-up) that provides insight into the dosing errors that are to be expected after syringe exchange or changes in pump flow rate settings. Such a bed-side prediction tool is currently in development".
- Section 4 guideline 6: "Put the drugs with short half-time closer to the patient; more fixed on height (to prevent gravity-induced dosing variations); less filters or other resistance increasing materials".
- Section 6 Conclusions: "Physicists and medical engineers in hospitals can deliver a first line consultation ... and construct models for estimating the actual doses. Metrologists can validate these models and provide reliable quantitative actual data on drug dosage available for all delivered drugs simultaneously under well-defined lab conditions."
- Section 6: "When the device is installed in the clinical environment several characterization tests can be performed using inline sensors or even simulations." and "This will lead to a most real delivery accuracy before the entrance of the drug into the patient."
- Intro on prior review: Foinard et al "identified critical parameters influencing the drug mass flow rate of infusion delivery to patients during multidrug infusion" and noted "physicochemical interaction of drugs with the administration sets" as a risk (the Foinard review itself was not opened).

### S3 MeDD II good practice guide, calibration of infusion pumps (full text)

- Method: "This method uses a balance to weigh the mass of liquid (i.e. water ...) that is delivered by the pump into a weighing vessel on the balance. ... The volumetric flow rate is determined from the quotient of the total liquid volume and the time taken for the delivery of that liquid."
- Back pressure (page 4): "For the calibration of a single pump in the laboratory, there will be very low back pressure as the liquid flows into a beaker at atmospheric pressure. However, in infusion setups, the back pressure will be higher as the drugs are flowing into veins or arteries."
- Start-up: "there is a need to wait until the target infusion flow rate has been reached, as large errors will occur before this. The time taken before the required target flow rate is achieved is often referred to as the start-up delay or delayed onset".
- Compliance: "ISO 7886-2 provides information on measuring the compliance of a syringe; however, it does not take into account additional contributions such as the infusion lines, which can also expand."
- Error definitions conflict: "a different definition is used in medical standards, such as in IEC 60601-2-24".
- Accuracy numbers attributed in the guide to ISO 7886-2 (guide page 3): "a long-term accuracy of 2 % for the percentage flow rate error when measured over a one-hour time period, a short-term accuracy of 5 % for the maximum flow rate variation when measured over a two-minute time period, and an accuracy of 2 % when measured over a five-minute time period". Secondary statement; I did not read ISO 7886-2.
- Multi-infusion: "Advanced modelling and validation are currently being investigated by NMIs as part of a collaborative European research project on drug delivery metrology."

### S4 Konings et al. 2017 (full text via PMC)

- Abstract: "a new method is presented that combines mechanical compliance effects with Poiseuille flow and push-out effects ('dead volume') in one single mathematical framework for calculating dosing errors in multi-infusion set-ups."
- "The in-vitro experiments showed a standard deviation between theory and experiment of 14% for the delay time in the catheter, and of 13% for the time duration of the dosing error bolus."
- Envisioned use: "an interactive tool, running synchronized with the multi-infusion system on a smartphone device or on a bed-side display ... or even the consequence of changing the height of a pump during infusion. (ii) Another application of the method ... could be actual computer control of an infusion system."
- Limitation (Limitations section): the model assumes the pump flow has stabilised after the delay time and did not include non-return valves or filters in its first form.
- Keyword search: the word "gravity" does not occur in the paper. Syringe pump based, constant flow set by a pump.

### S5 Snijder et al. 2015 review (abstract only)
- The review included 53 studies, "six of which were theoretical models", two earlier reviews of infusion literature and 45 in vitro measurement studies. Mechanical compliance, flow resistance, and dead volume of infusion systems "were stated as the most important and frequently identified physical causes of flow rate variability." Mechanical compliance caused longer flow rate start-up times "(from several minutes up to approximately 70 min)" and delayed occlusion alarm times "(up to 117 min)." Special focus was syringe pump set-ups.

### S6 FDA CM&S credibility guidance (full text)

- Section III Scope: "This guidance document is applicable to first principles-based models (e.g., physics-based or mechanistic models), such as models commonly used in electromagnetics, optics, fluid dynamics, heat and mass transfer, solid mechanics, acoustics, and ultrasonics, as well as mechanistic models of physiological processes."
- Same section: "This guidance is not intended to apply to standalone statistical or data-driven models such as standalone regression, machine learning or artificial intelligence-based models."
- Definition (Section V): "Credibility: 'the trust, established through the collection of evidence, in the predictive capability of a computational model for a context of use'".
- Section VI.A.(2): "The COU statement should include a detailed description of what will be modeled and how model outputs will be used to answer the question of interest."
- No infusion pump example. Keyword search for "infusion" found nothing; "pump" occurs once, in "blood pump" as a benchmark example (Section on validation datasets).
- ASME V&V 40 itself is paywalled and was not read. The FDA text says it follows V&V 40.

### S7 FDA infusion pump total product life cycle guidance (full text, 02.12.2014)

- Section "Infusion Delivery Accuracy": "Infusion delivery accuracy specifications should be appropriate for the intended use of the device and the testing should reflect the conditions of use for the device."
- "Each available configuration of the system should be tested, though testing of representative configurations may also be acceptable. Where representative tests are provided, you should describe how the collected data are relevant to the untested configurations."
- Characteristics to consider: "Infusion sets: Length, diameter, number and type of flow restriction devices on the set, number and relative location of access points."
- Labelling section: "Describe any factors that may affect flow accuracy such as ambient temperature, fluid temperature, pressure (e.g., head-height, backpressure, atmospheric pressure), fluid viscosity, or changes in flow rate" and accuracy "Time to reach steady-state flow accuracy".
- No mention of computational models or in silico evidence (keyword search "computational", "modeling", "in silico": no hits). "simulated use" appears for human factors and verification set-ups.
- The first lines of the file say it was updated with a software guidance note in 2023. The guidance is about pumps (a drip-chamber clip-on controller may fall outside, not checked).

### S8 ISO 28620:2020 (scope clause, read in sample)
- The scope clause lists what the document does not apply to. Among the exclusions are electrically driven or electrically controlled infusion pumps covered by IEC 60601-2-24, and "devices where the energy for infusion is not provided by the device or through active intervention by the patient (e.g. devices only powered by gravity)."
- So ISO 28620 covers elastomeric and spring-type portable devices (continuous flow or bolus), and gravity-only devices are excluded. The flow rate test clause 6.2 and accuracy clause 5.1 exist per the contents; I did not read their numbers.

### S9 IEC 60601-2-24:2012 (preview only)
- Scope text (read): the standard "applies to ADMINISTRATION SETS insofar as their characteristics influence the BASIC SAFETY or ESSENTIAL PERFORMANCE of INFUSION PUMPS and VOLUMETRIC INFUSION CONTROLLERS. However this standard does not specify requirements or tests for other aspects of ADMINISTRATION SETS".
- List of figures (read): Figure 201.105 is a start-up graph "plotted from data gathered during the first 2 h", Figures 201.106 and 201.107 are trumpet curves from data gathered "during the second hour" and "during the last hour", Figure AA.105 is titled "Observation windows" and Figure AA.108 "The statistical trumpet graph".
- Method details (windows, sampling rate, balance specification) are not in the preview. From open papers that follow the standard:
  - AutoSyP, Am J Trop Med Hyg 2016 (Methods): "Observation windows were aligned with the time it took AutoSyP to complete 1, 2, 5, 11, 19, and 31 motor steps" over the second to sixth hour of a 5 mL/hour infusion.
  - PCA pump study 2022 (Methods): "Observation interval is P = 2 min, 5 min, 11 min, and 31 min", "The experimental environment was designed according to International Electrotechnical Commission (IEC) International Standard 60601-2-24. ... the IV bag was placed 30 cm (h = 30 cm) above the PCA pump ... The injection needle (18G 1.2 mm ISO 7864) was immersed in the water layer. This large-bore needle is effective in preventing resistance (back pressure) in the system".
  - Neonatal syringe pump paper 2025 (Methods): "IEC 60601-2-24:2012 does not have standards for flow rates greater than 5mL/hr or infusions less than 2 hours", so an ISO 28620 mean flow rate equation was used instead for other cases; trumpet curves used 418 overlapping observation windows between hours 2 and 6.
  - Commentary 2019 (abstract): "the horizontal axis of a trumpet curve shows increasingly long observation windows. In addition, trumpet curves display only extreme values".
- My own 2/5/11/19/31 min list is therefore a composite of what these papers say; the 19 min value I saw only in terms of motor steps. Treat the window list as unverified until the standard is read.

### S10 ISO 8536-4:2019 (table of contents only)
- Contents list "7.8 Drip chamber and drip tube", "7.9 Flow regulator", "7.10 Flow rate of infusion set", and "Annex A (normative) Physical tests". Test text not read.
- Secondary claim (Atanda 2023, Discussion): "Gravity administration sets must adhere to ISO8536-4, which states that 20 drops of distilled water must equal 1 mL at a rate of 50 drops per minute; this standard also gives a tolerance of ± 0.1 mL. Thus, gravity administration sets may only be accurate to within 10%. Drop size also varies with changes in flow rate, temperature and fluid viscosity." I could not check this against the standard. The 10 % is the review's own inference.

### S11 Butterfield and Sims 2025 (full text, main article)
- Device: "a novel, servo-controlled, gravity-driven infusion device with FDA regulatory clearance obtained 3/1/2024 (K242693)", flow sensing by video imaging of drops, "nominal 50 μL drop forming orifice". Funded by DEKA Research Corporation (conflict of interest, device manufacturer; the first author is a consultant).
- Test method: "Test methods adopted from AAMI TIR101 [1] combined with the 'stair-step' flow protocol ... tests which lasted from 20 to 23 hours." Gravimetric, "frequently-used adult and infant catheters across flow rates from 1-600 ml h−1".
- Result: "mean flow rate accuracy ... (95/95% confidence/reliability −4.3% to +4.5%)"; "the impact of varying head-height on mean flow accuracy was small at −0.85% for each 50 cm HH reduction" versus −3.2 % to 5.2 % for legacy pumps.
- Simulation: "Numerical simulation guided choice of catheter fluid resistance and flow rates for evaluation of flow accuracy and stability (SM Appendix A3)" (supplement not read).
- Flow transition latency "per AAMI TIR101-2021": "Initial flow following loading of a new SF administration set, produced a delivery advance of ~2 minutes at 1 ml h−1".
- Conclusion: "Regulatory evaluation standards may require updating for this class of infusion device."
- Relevance: closest commercial and regulatory analogue of a drop-counting, valve-controlled gravity device. It shows a feedback-controlled gravity device can be tested with the pump standards through a catheter. It measures volume of water or saline, not drug mass.

### S12 Atanda 2023 systematic review (full text)
- Included eight studies. "Two studies examined flow rate accuracy in recruited patients across 509 observations and 2387 drip hours." "No trials prospectively assessed the accuracy of infusion pumps in the clinical domain, and no studies were reported on patient safety outcomes."
- Gravity sets: "Less than 15% of observations were within ±10% of the desired drop rates. Additionally, only 21% of the observations fell within ±20%" (a study with 86 patients, 509 observations); "changes in patients' position" and "kinking of the tubing" influenced drop rates.
- Line effect: "the position of the drip detector to the injection site is reported to increase error percentage by 25%". The underlying study is not identified in the text I read.
- "giving sets that vary from the manufacturer's specifications are reported to increase error percent by 10–20%" (abstract).
- Drug level: "the concentration of amikacin serum ... was significantly lower in gravity-led pumps than in a specific electronic infusion pump (IVAC 589)".

### S13 DripOMeter (full text)
- Validation: "the drip being infused was collected in the graduated cylinder which was placed on an electronic weighing scale. Volume infused during a session as estimated by the DripOMeter is compared to the volume collected", test at 30 gtt/minute, 50 ml, 20 gtt/mL.
- Conclusion by the authors: "Prototype was tested in laboratory conditions." Trials were "without connecting the device to patients". No line model, outlet measurement only.
- Lists closest commercial analogues: DripO (Evelabs), Drip Infusion Rate Monitor (Shift Labs), Monidrop.

### S14 Tomobi 2024 (full text)
- Method: participants set 240, 120 and 60 mL/h and "the amount of fluid collected in 10 min was recorded"; "fluid was collected in a 250 mL graduated cylinder". Accuracy therefore means outlet volume over 10 min.
- "A portable device known as the DripAssist has been shown in 2 studies to be accurate" (not opened). Conclusion statement (abstract): "The DripAssist/Manual flow regulator combination increases accuracy, but this combination was the most difficult to operate."
- No patient end measurement and no line model.

### S15 Lienhardt 2026 (abstract and method headings)
- "A previously published analytical model for gravity-driven delivery was extended to pump-assisted infusion by incorporating method-specific dilution kinetics within the mixing compartment and laminar (Poiseuille) flow through the infusion line and venous system."
- "The model reproduced measured EDR kinetics with a mean deviation of 16 % during infusion." Validation on "28 consecutive Lu-PSMA cycles" (pump arm).
- Reference 18 in that paper: Mazzara C, et al. "177lu-DOTA-0-tyr3-octreotate infusion modeling for real-time detection and characterization of extravasation during PRRT", EJNMMI Phys 2022;9:33, doi 10.1186/s40658-022-00466-y (listed as a gravity-driven model; not opened). A companion 2026 paper in Pharmaceutics (PMC13415324, "Optimization of Gravity Infusion Protocols for 177Lu-DOTATATE") describes gravity protocols; only skimmed.
- Relevance: an existing line model for a gravity infusion of a drug (activity as mass proxy), with a real clinical user. The drug flows from a vial with saline displacement, which differs from a drug-in-bag paediatric set.

### S16 Sherwin 2014 and S17 Krysiak 2024 (abstracts only)
- S16: "an appreciation of the substantial delay and variability in the rate of drug delivery from the intravenous line is often lacking" and "The physical variables that affect the passage of drugs through neonatal lines need to be further explored".
- S17: "The longest time to drug delivery was observed for a 500 g neonate model with a distal infusion connection point and neutral pump position (337 ± 30 min ...)"; "The expected 100% of the drug was delivered only in two combinations"; "the least drug was delivered ... (27.5 ± 5.8%)". Measured spectrophotometrically in real time, i.e. delivered amount of a model drug is already a measured outcome in bench studies.

### S18 UNICEF and NEST360 neonatal TPPs (keyword grep)
- Only one infusion product category appears: "1. Syringe Pump. Syringe pumps deliver medication and small quantities of fluids continuously through an intravenous line". No gravity controller category. A search snippet attributed "0.1 to 60 mL/hr, optimal accuracy ±1 %, minimum ±3 %" to the TPP via another paper; I did not open the TPP table, so that number is a lead only.

### S19 WHO Pocket book 2005 (keyword grep of full text)
- Neonatal fluids: "Best to use a paediatric (100 ml) intravenous burette where 60 drops = 1 ml and therefore 1 drop per minute = 1 ml per hour."
- Monitoring: "Monitor the IV infusion very carefully. Use a monitoring sheet. Calculate drip rate. Check drip rate and volume infused every hour".
- Overload: "Babies who are suckling well but need an IV drip for antibiotics should be on minimal IV fluids to avoid fluid overload". This is the 2005 first edition (the AFRO copy); the 2013 second edition was not read. No device specification, no mention of flow controllers.

### S22 Project's own thesis (catalogue page)
- Benchtop validation: one drop of 1,430 differing over 15 minutes; a 10-minute gravimetric test underestimated flow by 10 % with the nominal drop factor; "Flow estimation remains sensitive to drop size." The page does not say where the gravimetric measurement was taken.

---

## (4) Answers to the task questions in detail

### Q1 Users and decisions (evidence)
See table in Section 1. Notes on what the evidence does and does not show:
- The MeDD II consortium states the need clearly, built the model, and wrote that metrologists "validate these models". So the strongest "user" is the same community that already has a model. A new simulator would be useful to them only where it covers something their model does not: gravity driven flow, drip chamber, drug sorption and priming loss, and a patient disturbance model. I found no source stating that they want those.
- The clinical need, per Sherwin 2014 and Krysiak 2024, is about low-flow neonatal lines; the delay and delivered fraction are measurable on a bench with spectrophotometry. A simulator that reproduces such measured delivered fractions with an uncertainty band would be checkable against published numbers. Whether a pharmacist would use it was not established.
- Device developers: the FDA pump guidance lets a developer test representative configurations if the relevance to untested configurations is explained. That is a point where a validated model could help, but no source says that regulators accept a model for it. The FDA CM&S guidance would apply in principle ("first principles-based models") and demands a context of use and credibility evidence proportional to model risk; I did not find an infusion pump precedent.
- Gravity monitor developers (DripOMeter, DripAssist, Monidrop, the project's own monitor): all validated against outlet volume. Atanda 2023 reports a 25 % error effect from detector position relative to the injection site, but I could not identify the underlying study. None had a line model.
- Global health: no sourced requirement for a gravity controller or a model. The burden numbers (for example Atanda: "Less than 15% of observations were within ±10% of the desired drop rates") support the problem size for manual drop counting, not the need for a simulator.

### Q2 How accuracy is expressed and tested (what I could and could not read)
- IEC 60601-2-24:2012: mean flow error over the test, start-up graph (first 2 h), trumpet curves (second hour and last hour), observation windows. Gravimetric with the administration set outlet into a collection vessel on a balance, bag about 30 cm above pump (secondary source, PCA study methods). Could not read: window lengths in the standard text, sampling rate, balance requirements, back pressure conditions. A 2025 paper says the 2012 edition has no tests for flow rates above 5 mL/h for the 2 h to 6 h trumpet protocol or for infusions shorter than 2 h (secondary statement). Paediatric gravity rates (5 to 250 mL/h) are therefore mostly outside the defined trumpet protocol, if that statement is right.
- AAMI TIR101:2021: not readable (ANSI webstore refused automated access; BSI page has no scope). From S11 (full text of a paper that applied it): it provides "test methods", a "flow transition latency" metric (delay in delivered volume when a programmed rate starts or changes, negative values meaning advance), mean and short-term accuracy. From search snippets and trade articles (not opened as primary): covers syringe, container and volumetric pumps; does not set clinical acceptability criteria; does not address measurement uncertainty; converts variability to clinically relevant metrics "based on pharmacokinetics" (1technation.com, secondary); FDA recognised it in 05.2022 per a UL page (unverified). Low flow and bolus content: not confirmed.
- ISO 8536-4:2019: gravity sets, flow rate test in Annex A (clause 7.10); drop chamber clause 7.8. Test text and the 20 gtt/mL tolerance not read.
- ISO 28620:2020: excludes gravity-only devices (read). Applies to elastomeric and similar portable devices.
- ISO 7886-2: syringes for power-driven pumps; compliance measurement and accuracy limits. Only seen through S3 (secondary). Not read.
- EURAMET: calibration capabilities in S1 Table 1; the formal EURAMET calibration guide "Guidelines for the Calibration of Drug Delivery Devices and Infusion Device Analysers" was still awaiting TC-Flow approval in the report (not found online in this session). Good practice guide S3 was read in full. MeDD II also lists a report "Measurement error: two opposite definitions" (not found online by search).
- Measurement uncertainty of gravimetric calibration at low flow: S1 Table 1 numbers above; S3: "the measurement uncertainty of this method increases substantially and evaporation becomes a critical error factor" below about 100 nL/min. For paediatric rates the balance is not the limiting uncertainty; evaporation traps, buoyancy of the needle, and syringe diameter ("5 % error in the syringe diameter can lead to a 10 % error in the delivered drug flow rate") matter.

### Q3 Outlet or patient end, and volume or drug mass
- Outlet. IEC style tests end in a beaker on a balance at atmospheric pressure (S3 p. 4, S20). Back pressure can be added (neonatal syringe pump paper used 0 and 100 mmHg). TIR101-style tests in S11 used catheters on the outlet, so line resistance is included, but the measured quantity is still collected water or saline mass at the outlet.
- The patient end is explicitly the unmet measurement need (S1 p. 3), and S2 Section 6 proposes "inline sensors or even simulations" to estimate it. In MeDD II the attempt to measure in the line failed because the sensor's resistance changed the system (S1 p. 24: "because of the high resistance, it was not clinically representative").
- Drug mass: none of the standards I could read (IEC scope, ISO 28620 scope, FDA guidances, S3) measures drug concentration or mass. MeDD II multi-infusion work used "laser dyes mimicking the drugs and a spectrometer" (S1 p. 23) and a Bronkhorst mass flow, pressure, density and viscosity chip sensor, which was not clinically representative. So drug mass delivered is addressed only in research set-ups, not in standards. Sorption, priming loss and filter retention: no source I read quantifies them; D8 only names "physicochemical interaction of drugs with the administration sets" as a known risk in a cited review.
- Implication for the simulator, stated as an observation not a recommendation: if a model predicts delivered drug mass at the cannula tip, the only existing experimental reference data in the sources I read are the spectrophotometric multi-infusion benches (S1, S2, S17) and the nuclear medicine activity-rate measurements (S15). For a gravity drug-in-bag case with a drop sensor, I found no reference dataset at the patient end.

---

## (5) Leads not opened

- ASME V&V 40-2018, paywalled; only seen via FDA text.
- AAMI TIR101:2021 and TIR111; IEC 60601-2-24:2012 and 2019 full text; ISO 8536-4:2019 full text; ISO 7886-2:2020; ISO 28620 clauses 5.1 and 6.2 numbers. Paywalled. ANSI and ISO webstore pages blocked automated access (HTTP 403 or Cloudflare challenge).
- EURAMET calibration guide for drug delivery devices (pending approval at the time of the report); MeDD II reports "Measurement error: two opposite definitions" (04.2021) and "Drug Delivery Devices safety and use - the role of the medical devices regulation" (on Zenodo per S1; not found by search).
- Timmerman et al. 2014/2015, "How physical infusion system parameters cause clinically relevant dose deviations after setpoint changes", Biomed Tech 60(4), doi 10.1515/bmt-2014-0139 (search snippet only). Snijder et al. 2017, Pharm Technol Hosp Pharm, doi 10.1515/pthp-2017-0002 (snippet only; the snippet said a fast pump case reached a "dosing error rate of 2400%").
- Konings et al. 2022 papers on air bubbles (doi 10.1515/bmt-2022-0056) and check valves (doi 10.1515/bmt-2022-0054), bed-side tool paper at UMC Utrecht (title seen only in a search result list).
- Foinard et al. review (cited in S2) on drug and administration set interactions and mass flow rate.
- Mazzara et al. 2022, EJNMMI Phys 9:33 (gravity infusion model for 177Lu).
- UNICEF/NEST360 TPP syringe pump table; 2013 WHO Pocket Book second edition; WHO and UNICEF technical specification for infusion devices (searched, not found).
- Butterfield and Sims supplementary material (Appendix A3 simulation, catheter resistance tables).
- Anesthesia and Analgesia 2017 in vitro study on lag times above 20 minutes with a computer-coordinated pump algorithm (seen only in a search summary; authors and exact title not verified).
- Digi-HTA assessment of Monidrop, CORDIS project 789539, Finnish economic study (doi 10.1007/s12325-022-02093-6), DripAssist crossover studies (all seen only in search summaries).
- Open-access Cochrane or other reviews on gravity infusion drop counting not searched.

## (6) What I looked for and did not find

- Any source that states a need for a simulator of gravity IV sets, drip chambers or drop-to-patient coupling: none found (searches: "gravity infusion model delivered dose", "gravity infusion flow rate accuracy drop counting", "open-source gravity IV flow controller pinch valve").
- Any regulator statement that in silico bench evidence is accepted for infusion devices: none found (FDA CM&S guidance and TPLC pump guidance read; neither contains it).
- Any peer-reviewed validation of Monidrop accuracy: none found (search summary only).
- A WHO or UNICEF technical specification or target product profile for gravity flow controllers or drip monitors: none found; neonatal TPP is syringe pump only.
- A standard or metrology method that measures drug mass or concentration at the patient end for a single-line infusion: none found.
- Quantified sorption, priming loss or filter retention figures in any source I read: none (outside the scope of this stream, left to the other streams).

Search terms used (web search tool and Europe PMC): "EMPIR 18HLT08 MeDD II final publishable report", "AAMI TIR101 fluid delivery performance testing", "FDA Assessing the Credibility of Computational Modeling and Simulation", "gravity infusion drip rate monitor low-resource validation", "ISO 8536-4 flow rate drop size scope", "IEC 60601-2-24 trumpet curve start-up observation windows", "ISO 28620 scope", "trumpet curve infusion pump", "AAMI TIR101" (Europe PMC), "gravity infusion flow rate accuracy drop counting", "WHO Pocket book IV fluid burette", "target product profile infusion pump neonatal", "neonatal infusion line dead volume delay", "Monidrop validation", "open-source gravity IV flow controller".

## Notes for the lead

- The report S1 states a quantitative model validation result only for the Konings 2017 paper (13 to 14 % SD on delay time and bolus duration). The extended model's "clinically excellent agreement" has no number in the final report.
- One apparent unit issue: the survey line in S1 p. 17 reads "1.0 L/min to 10.0 mL/min"; probably a lost micro sign; check the PDF before using.
- The 2024 and 2026 PMC pages were fetched as HTML and converted to text by a local script (not committed); some Unicode minus signs appear as printed in the sources.
