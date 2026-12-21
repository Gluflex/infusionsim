# Stream A: existing models of drug delivery through IV infusion lines

Author: research stream A ("existing_models"). Date of all reading: 21.12.2026. Final version (about 01:20).
Scope: published literature, project reports, patents and vendor or paper-linked tools. Code repositories are
swept by stream S; where a paper pointed to code I followed the link and report what I saw.

## (1) Answer to the task question

No published model or tool covers our chain. Validated line-transport models exist, but all start from a pump and
cover only dead volume, compliance and manifold. None couples gravity hydraulics (bag head, drip chamber, roller
clamp, venous back pressure) with drug transport, gives an uncertainty band or cause ranking, or models patient
disturbances beyond a pump moved up or down. Strongest prior work: (a) SMART (Chandran Suja et al. 2025, MGH and
Harvard): 1D advection-dispersion network of manifold plus catheter, checked against bench dye data and OpenFOAM,
pumps only, code not released, patent pending; (b) Konings et al. 2017 plus EURAMET MeDD II (UMC Utrecht): analytical
push-out plus syringe compliance plus Poiseuille model, delay time SD 14% against bench, later extended to air bubbles
and check valves, bedside tool not published; (c) MGH dead-volume and Taylor dispersion work 2005 to 2026 and US
patent 9,764,087 (listed active to 2032); (d) Palazzo et al. 2026 NICU advection model with GUI, checked only against
an analytical solution, Zenodo files restricted. Gravity: Simon et al. 2011 (bag head plus tube creep, flow only, bench
r = 0.987); Han and Lee 2023 (steady Bernoulli, not validated); radiopharmacy models (Mazzara 2022, Lienhardt 2026)
are the only gravity drug-transport models, validated in patients but with the drip rate as input.
Verdict: nothing found makes the project redundant. A gravity-to-vein simulator with uncertainty and disturbances
would be new; its transport core should reuse the published SMART and Konings physics.

### Coverage table

Legend: Y = covered in the model; P = partial or only as an input; N = not covered; ? = cannot tell from what I
read (abstract only). "Validated" means compared with measurements. "Code" means the code can be downloaded.

| Model (read level) | Source | Drip chamber | Dead volume / front | Compliance | Multi-infusion | Sorption | Start-up | Flush | Gravity parts (clamp, head, venous P) | Validated | Code | Uncertainty | Gravity | Pediatric low flow |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| MGH dead-volume models, Lovich 2005/2006, Ma 2011, Tsao 2013 (abstracts) | carrier plus drug, pump in experiments | N | Y, lag = V/Q; plug flow or mixing variants per Ma 2011 | N | Y (carrier plus 1 or 2 drugs) | N | N in model (measured in Bartels 2009, Gibson 2022) | Y (carrier stop/restart) | N | Y, bench dye | N | N | N | Y (Ma 2011, Bartels 2009) |
| MGH Taylor-dispersion control, Parker 2015/2017, US 9,764,087 (abstracts, patent text in part) | syringe pumps | N | Y, Taylor dispersion, forward difference | N (patent mentions "limited compliance") | Y | N | N | P | P (patent: carrier pressure "can also be maintained by gravity") | Y, bench and swine | N | N | N | Y (4 Fr, 2 mL/h) |
| SMART, Chandran Suja 2025 (full text) | syringe and peristaltic pumps | N | Y, 1D ADE (Gill-Sankarasubramanian), network of cylinders | N | Y | N | N | Y (motorized flush, syringe change) | N | Y, bench spectro plus OpenFOAM (numbers in supplement, not opened) | N, patent application | N | N | Y (Table S1 pediatric case) |
| Konings 2017, MeDD II extensions, Gevers 2024 tool (full text, report) | syringe pumps | N | Y, push-out plus Poiseuille profile convolution | Y (syringes; catheter neglected) | Y | N | Y (via compliance) | Y (syringe exchange) | N (check valve, air bubble added in MeDD II) | Y, SD 14% delay, 13% bolus duration | N (Mathematica, MATLAB/LabVIEW, not published) | N | N | P (model is generic; NICU bench data from the same group, Snijder 2016) |
| Murphy and Wilcox 2009/2010 (abstracts) | pumps | N | ? | Y | Y | N | ? | N | P (pump height change, venous pressure) | P ("verified" for pump height change) | N | N | N | ? |
| Palazzo 2026 NICU GUI (full text) | syringe pumps | N | Y, pure advection with Poiseuille profile, upwind FD in MATLAB | N (FSI planned) | Y | N | N | P | N | N (only vs analytical solution; in vitro "underway") | P (Zenodo record, files restricted, "upon request") | N | N | Y |
| Mazzara 2022, Lienhardt 2026, 177Lu (full text) | gravity (vial diluted by saline drip); pump in 2026 | N (drip rate is an input) | Y, Poiseuille advection, vial as mixing chamber | N | P (mixing cassette, 2026) | N | N | P | N ("influence of blood pressure ... was not modeled") | Y, in patients (EDR mean deviation 16%) | N (Python, data on request) | P (parameter ranges only) | P | N |
| Simon 2011 gravity outflow (abstract) | gravity bag | ? | N | N | N | N | N | N | Y (liquid height in bag, tube creep) | Y, bench r = 0.987 | N | N | Y | ? |
| Han and Lee 2023 Bernoulli (full text) | gravity bag | P (point 1 of Bernoulli) | N | N | N | N | N | N | P (head height, catheter, fixed venous pressure; no clamp) | N | N | N | Y | N |
| Knopp 2019 insulin adsorption (abstract) | ICU infusion set | N | P (N sub-volumes along line) | N | N | Y | N | N | N | P (fit to literature data) | ? | N | N | P (NICU motivation) |
| Konings 2023 non-return valve CFD, air bubble model (abstracts) | syringe pumps | N | Y (valve delay = 11.2 cm line) | Y (bubble) | N | N | Y | N | N | Y (bubble: theory and experiment) | N | N | N | ? |

## (2) Source table

The local files are local copies of the sources, not committed (written below
as `...\A_existing_models\<file>`).

| # | Citation | DOI or URL | What was read | Date | Local file |
|---|---|---|---|---|---|
| 1 | Lovich MA, Doles J, Peterfreund RA. Anesth Analg 2005;100:1048-55 | 10.1213/01.ane.0000146942.51020.88 | abstract only | 21.12.2026 | ...\A_existing_models\abs_mgh.txt |
| 2 | Lovich MA, Kinnealley ME, Sims NM, Peterfreund RA. Anesth Analg 2006;102:1147-53 | 10.1213/01.ane.0000198670.02481.6b | abstract only (LWW free html returned HTTP 402) | 21.12.2026 | ...\A_existing_models\abs_mgh.txt |
| 3 | Lovich MA et al. Crit Care Med 2007;35:2792-8 | 10.1097/01.ccm.0000295587.04882.4f | abstract only | 21.12.2026 | ...\A_existing_models\abs_mgh.txt |
| 4 | Moss DR et al. Anesth Analg 2009;109:1524-9 | 10.1213/ane.0b013e3181b7c359 | abstract only | 21.12.2026 | ...\A_existing_models\abs_mgh.txt |
| 5 | Bartels K, Moss DR, Peterfreund RA. Anesth Analg 2009;109:1156-61 | 10.1213/ane.0b013e3181b220c9 | abstract only | 21.12.2026 | ...\A_existing_models\abs_mgh2.txt |
| 6 | Ma H, Lovich MA, Peterfreund RA. Paediatr Anaesth 2011;21:78-86 | 10.1111/j.1460-9592.2010.03475.x | abstract only | 21.12.2026 | ...\A_existing_models\abs_mgh.txt |
| 7 | Tsao AC et al. Paediatr Anaesth 2013;23:33-9 | 10.1111/j.1460-9592.2012.03898.x | abstract only | 21.12.2026 | ...\A_existing_models\abs_mgh.txt |
| 8 | Lovich MA et al. Anesth Analg 2013;117:1313-8 | 10.1213/ane.0b013e3182a76f3b | abstract only | 21.12.2026 | ...\A_existing_models\abs_mgh.txt |
| 9 | Pierce ET, Kumar V, Zheng H, Peterfreund RA. Anesth Analg 2013;116:614-8 | 10.1213/ane.0b013e31827bc235 | abstract only (LWW HTTP 402) | 21.12.2026 | ...\A_existing_models\abs_mgh2.txt |
| 10 | Parker MJ et al. Anesthesiology 2015;122:647-58 | 10.1097/aln.0000000000000519 | abstract only | 21.12.2026 | ...\A_existing_models\abs_mgh.txt |
| 11 | Lovich MA et al. Anesth Analg 2015;120:1255-63 | 10.1213/ane.0000000000000654 | abstract only | 21.12.2026 | ...\A_existing_models\abs_mgh.txt |
| 12 | Parker MJ et al. Anesth Analg 2017;124:1129-34 | 10.1213/ane.0000000000001706 | abstract only | 21.12.2026 | ...\A_existing_models\pubmed_abs_4.txt |
| 13 | Kim UR, Peterfreund RA, Lovich MA. Anesth Analg 2017;124:1493-505 (review) | 10.1213/ane.0000000000001707 | abstract only | 21.12.2026 | ...\A_existing_models\abs_mgh.txt |
| 14 | Gibson LE et al. J Clin Monit Comput 2022;36:1489-98 | 10.1007/s10877-021-00790-1 | abstract only | 21.12.2026 | ...\A_existing_models\abs_mgh2.txt |
| 15 | Tsao AC et al. Eur J Pharm Sci 2022;172:106154 (emulsion, flow direction) | 10.1016/j.ejps.2022.106154 | abstract only | 21.12.2026 | ...\A_existing_models\abs_mgh.txt |
| 16 | Chandran Suja V et al. Bioeng Transl Med 2025;10:e70013 (SMART) | 10.1002/btm2.70013 | full text (PMC12478332 via NCBI efetch, CC BY 4.0); supplement not opened | 21.12.2026 | ...\A_existing_models\PMC12478332_SMART.xml and .txt |
| 17 | Knudsen AS et al. J Clin Monit Comput 2025;39:217-32 (PK-CV) | 10.1007/s10877-024-01200-y | abstract only | 21.12.2026 | ...\A_existing_models\abs_mgh2.txt |
| 18 | Adam AM et al. Anesth Analg 2026 (titration simulation) | 10.1213/ane.0000000000008356 | abstract only | 21.12.2026 | ...\A_existing_models\abs_mgh2.txt |
| 19 | US patent 9,764,087 B2, "Prediction, visualization, and control of drug delivery by infusion pumps" | https://patents.google.com/patent/US9764087B2/en | Google Patents page, characters 0 to 200000 of 266033 read via WebFetch | 21.12.2026 | none |
| 20 | Konings MK, Snijder RA, Radermacher JH, Timmerman AM. Biomed Eng Online 2017;16:18 | 10.1186/s12938-016-0309-4 | full text (PMC5240402) | 21.12.2026 | ...\A_existing_models\PMC5240402.xml and .txt |
| 21 | Timmerman AM et al. Biomed Tech 2015;60:365-76 | 10.1515/bmt-2014-0139 | abstract only | 21.12.2026 | ...\A_existing_models\abs_utrecht.txt |
| 22 | Snijder RA et al. Biomed Tech 2015;60:277-300 (systematic review) | 10.1515/bmt-2014-0148 | abstract only (publisher returned 405) | 21.12.2026 | ...\A_existing_models\abs_utrecht.txt |
| 23 | Snijder RA et al. Eur J Pharm Sci 2016;93:56-63 (preterm multi-infusion) | 10.1016/j.ejps.2016.07.019 | abstract only | 21.12.2026 | ...\A_existing_models\abs_utrecht.txt |
| 24 | Konings MK et al. Biomed Tech 2023;68:109-16 (air bubbles) | 10.1515/bmt-2022-0056 | abstract only | 21.12.2026 | ...\A_existing_models\abs_utrecht.txt |
| 25 | Konings MK et al. Biomed Tech 2023;68:91-6 (non-return valve CFD) | 10.1515/bmt-2022-0054 | abstract only | 21.12.2026 | ...\A_existing_models\abs_utrecht.txt |
| 26 | Gevers RJ, Konings MK, van den Hoogen A, Timmerman AM. J Vasc Access 2024;25:1121-8 | 10.1177/11297298221146327 | full text (PMC11308313) | 21.12.2026 | ...\A_existing_models\PMC11308313.xml and .txt |
| 27 | EURAMET 18HLT08 MeDDII Final Publishable Report | euramet.org project page "metrology-for-drug-delivery", file 18HLT08_Final_Publishable_Report.pdf | full text (30 pages) | 21.12.2026 | ...\A_existing_models\18HLT08_Final_Publishable_Report.pdf and .txt |
| 28 | EURAMET HLT07 MeDD Final Publishable JRP Report (issued February 2017) | euramet.org project page "metrology-for-drug-delivery-1" | full text, searched for model content | 21.12.2026 | ...\A_existing_models\HLT07_Final_Publishable_JRP_Report.pdf and .txt |
| 29 | Zenodo 10.5281/zenodo.7417890 (MeDDII D8 best practice guide) | 10.5281/zenodo.7417890 | record page only | 21.12.2026 | none |
| 30 | Wolfram Library Archive item 9635 (Konings 2017 listing) | https://library.wolfram.com/infocenter/Articles/9635/ | page read: no files | 21.12.2026 | none |
| 31 | Murphy RS, Wilcox SJ. J Med Eng Technol 2009;33:470-4 | 10.1080/03091900902952659 | abstract only | 21.12.2026 | ...\A_existing_models\abs_batch3.txt |
| 32 | Murphy RS, Wilcox SJ. Anesth Analg 2010;110:1297-302 | 10.1213/ane.0b013e3181d56758 | abstract only | 21.12.2026 | ...\A_existing_models\pubmed_abs_4.txt |
| 33 | Palazzo G et al. Sci Rep 2026;16:28657 (NICU) | 10.1038/s41598-026-58667-9 | full text (PMC13575159) | 21.12.2026 | ...\A_existing_models\PMC13575159.xml and .txt |
| 34 | Zenodo 10.5281/zenodo.20644622 (Palazzo software record) | 10.5281/zenodo.20644622 | record page only | 21.12.2026 | none |
| 35 | Mazzara C et al. EJNMMI Phys 2022;9:33 | 10.1186/s40658-022-00466-y | full text (PMC9065226) | 21.12.2026 | ...\A_existing_models\PMC9065226.xml and .txt |
| 36 | Lienhardt O et al. EJNMMI Phys 2026;13:55 | 10.1186/s40658-026-00852-w | full text (PMC13212839) | 21.12.2026 | ...\A_existing_models\PMC13212839.xml and .txt |
| 37 | Simon N, Décaudin B, Lannoy D, Barthélémy C, Lemdani M, Odou P. Eur J Drug Metab Pharmacokinet 2011;36:197-203 | 10.1007/s13318-011-0062-9 | abstract only | 21.12.2026 | ...\A_existing_models\pubmed_abs_4.txt |
| 38 | Han J, Lee H. J Multidiscip Healthc 2023;16:3609-18 | 10.2147/jmdh.s409050 | full text (PMC10684996) | 21.12.2026 | ...\A_existing_models\PMC10684996_HanLee.xml and .txt |
| 39 | Knopp JL, Bishop K, Chase JG. IEEE EMBC 2019:1682-5 | 10.1109/embc.2019.8856797 | abstract only | 21.12.2026 | ...\A_existing_models\abs_batch3.txt |
| 40 | Butterfield RD, Sims NM. IEEE OJEMB 2026;7:43-6 (SAFEflow) | 10.1109/ojemb.2025.3641824 | full text (PMC12885485), supplement not opened | 21.12.2026 | ...\A_existing_models\PMC12885485.xml and .txt |
| 41 | Oh EJ et al. Anesth Analg 2022;134:59-68 | 10.1213/ane.0000000000005736 | abstract only | 21.12.2026 | ...\A_existing_models\abs_batch3.txt |
| 42 | Sherwin CM et al. J Pharm Pharmacol 2009;61:465-71 | 10.1211/jpp/61.04.0008 | abstract only | 21.12.2026 | ...\A_existing_models\abs_otago2.txt |
| 43 | Medlicott NJ et al. J Pharm Pharmacol 2013;65:370-8 | 10.1111/jphp.12000 | abstract only | 21.12.2026 | ...\A_existing_models\abs_otago2.txt |
| 44 | Sherwin CM et al. Arch Dis Child 2014;99:590-4 | 10.1136/archdischild-2013-304887 | abstract only | 21.12.2026 | ...\A_existing_models\abs_otago2.txt |
| 45 | Krysiak K et al. J Pharm Pharmacol 2024;76:34-43 | 10.1093/jpp/rgad108 | abstract only | 21.12.2026 | ...\A_existing_models\abs_batch3.txt |
| 46 | Leissing NC, Story KO, Zaske D. Am J Hosp Pharm 1989;46:89-97 | 10.1093/ajhp/46.1.89 | abstract only | 21.12.2026 | ...\A_existing_models\pubmed_abs_old.txt |
| 47 | Nahata MC et al. J Pediatr 1981;99:463-6 | 10.1016/s0022-3476(81)80351-4 | abstract only | 21.12.2026 | ...\A_existing_models\pubmed_abs_old.txt |
| 48 | Geater RE, Leff RD, Roberts RJ. Am J Hosp Pharm 1985;42:2510-3 | PMID 4073070 | abstract only (truncated at 250 words) | 21.12.2026 | ...\A_existing_models\pubmed_abs_old.txt |
| 49 | Hinricher N, Pawelzik L, Backhaus C. Med Eng Phys 2021;92:33-9 (physical infusion simulator) | 10.1016/j.medengphy.2021.04.002 | abstract only | 21.12.2026 | ...\A_existing_models\pubmed_abs_old.txt |
| 50 | Li J et al. Med Phys 2026;53:e70528 (CFD flushing of tubing) | 10.1002/mp.70528 | abstract only | 21.12.2026 | ...\A_existing_models\abs_batch3.txt |
| 51 | Bolla B et al. JAC Antimicrob Resist 2020;2:dlaa061 (residual drug in line) | 10.1093/jacamr/dlaa061 | abstract only | 21.12.2026 | ...\A_existing_models\abs_resid.txt |
| 52 | Spigner MF et al. Prehosp Emerg Care 2026 (gravity accuracy) | 10.1080/10903127.2026.2757796 | abstract only | 21.12.2026 | ...\A_existing_models\abs_grav2.txt |
| 53 | Oh D et al. Anesth Pain Med 2025;20:230-41 (drop weights) | 10.17085/apm.25207 | abstract only | 21.12.2026 | ...\A_existing_models\abs_grav2.txt |
| 54 | DripTwin repository (hackathon, October 2026) | https://github.com/nbishal-sum/DripTwin | repository front page via WebFetch | 21.12.2026 | none |
| 55 | Detry ALHS et al. IEEE OJEMB 2025;6:442-9 (inline dual-dye spectrometer) | 10.1109/ojemb.2025.3555807 | abstract only | 21.12.2026 | ...\A_existing_models\abs_mgh2.txt |
| 56 | Tomobi O et al. Front Med 2024;11:1326144 (low-resource infusion methods) | 10.3389/fmed.2024.1326144 | abstract only | 21.12.2026 | ...\A_existing_models\abs_grav2.txt |
| 57 | Kubajak CA, Leff RD, Roberts RJ. Dev Pharmacol Ther 1988;11:189-95 | 10.1159/000457689 | abstract only | 21.12.2026 | ...\A_existing_models\pubmed_abs_old.txt |
| 58 | Rajchgot P, Radde IC, MacLeod SM. J Pediatr 1981;99:658-61 | 10.1016/s0022-3476(81)80287-9 | title only (no abstract in PubMed) | 21.12.2026 | ...\A_existing_models\pubmed_abs_old.txt |

## (3) Findings per source

### 3.1 MGH group (Lovich, Peterfreund, Sims and colleagues), 2005 to 2026

- Lovich 2005 (abstract): mathematical models were derived and then tested by experimental simulation with
  methylene blue infusions. "The models predict a lag in response time to changes in carrier or drug flow, which
  is proportional to the dead-volume and inversely related to the total flow rate." Also: a temporary reduction
  or stop of the carrier flow lowers the rate of drug delivery, possibly for a prolonged period, and "a drug
  bolus results from restoration of the carrier flow." The equations are not
  in the abstract; full text not accessible (LWW paywall).
- Lovich 2006 (abstract): "We computed the steady-state mass of drug stored in the infusion set dead volume, using
  phenylephrine as a model compound." Conclusion, in short: (a) the dead volume can hold a large drug mass
  "available for inadvertent bolus", (b) stopping the carrier flow can strongly reduce drug delivery, and (c) after
  a change in carrier flow or drug dosing "a significant lag is possible before drug delivery achieves steady state."
- Ma 2011 (abstract), pediatric: "For infants, this drug mass could exceed 100% of commonly used loading doses.
  Predicted lag times to steady state depend on patient size, fluid flow rates, and the mixing behavior of the drug
  entering the main fluid pathway." This suggests more than one mixing assumption was used, but I did not see the
  equations.
- Tsao 2013 (abstract), two co-infused dyes, 4-stopcock manifold: starting the second infusion upstream "caused a
  transient tartrazine bolus (duration 10 min, peak drug delivery 20% higher than target levels)" and "Measured
  delivery profiles were comparable to prediction models."
- Bartels 2009 (abstract), pediatric 4 F catheter, 0.5 mL/h drug: "Onset of delivery with a low total flow was much
  slower (t(50) = 23.5 +/- 2.1 min) than with the high flow rate (t(50) = 15.7 +/- 2.9 min)" and "Drug pump system
  start-up performance contributed to onset delay." (experiment, not a model)
- Lovich 2013 (abstract): in vitro "50% and 90% of steady state in 1.4 ± 0.12 and 2.2 ± 0.42 minutes with the
  low-dead-volume manifold and in 7.1 ± 0.58 and 9.8 ± 1.6 minutes with the high-dead-volume manifold".
- Parker 2015 (abstract): "Novel computer control algorithms were developed based on mathematical models of fluid
  flow" and "Regulation by algorithm 1 reduced delivery delay in vitro during infusion initiation by 69% (low dead
  volume) and 78% (high dead volume)."
- Parker 2017 (abstract): an algorithm "based on Taylor Dispersion Theory of fluid flow through tubes" and
  run on a computer generated flow patterns that controlled and coordinated drug and carrier delivery by
  syringe pumps. "At 2 mL/h total system flow, application of the algorithm reduced ... (T50) from 17 minutes
  [17, 18] to 3 minutes [3, 3]".
- Gibson 2022 (abstract): "At least 3 factors contribute to these time lags: (1) dead volume size, (2) the ratio
  between total system flow and dead volume, and (3) startup delay." "Delivery curves were modeled and compared".
- Tsao 2022 (abstract): emulsion entering an upward carrier flow gave "a rapid initial emulsion delivery exceeding
  predictions of delivery models" while "Methylene blue delivery was unaffected by carrier flow orientation." This is
  a documented case where density or buoyancy breaks the standard 1D models.
- Kim 2017 review (abstract): "Advantages and disadvantages of gravity-dependent drug infusion are described and
  compared with electromechanical approaches". Review only, no model of gravity found in the abstract.
- Adam 2026 (abstract): "We implemented a one-compartment model for infusions of drug surrogates." This is a
  pharmacokinetic titration model, it does not model the line. Out of our boundary.
- Knudsen 2025 (abstract): pump comparison with "Precise, gravimetric, flow rate measurement" and a "pharmacokinetic
  coefficient of short-term variation (PK-CV)". Experimental plus PK computation; no line model.
- US 9,764,087 B2 (Google Patents text, read in part; the quotes below were extracted by the WebFetch tool from
  the page and were not saved locally, so a second reader should re-check them on the page). Inventors listed: Peterfreund, Parker, Sims, Lovich, DeMonaco.
  Priority 23.11.2011, granted 19.09.2017; Google lists status "Active" with anticipated expiration 20.11.2032 (Google
  marks this as an assumption, not a legal conclusion). Model: "the mixed flow is modeled using a Taylor dispersion
  equation that includes parameters for radial diffusion"; "the equations can be solved using approximation methods
  such as a forward difference numerical approximation"; "the value of D can vary from one drug to another".
  Gravity appears only as a way to keep carrier pressure: "the constant pressure can also be maintained by gravity
  flow, intravenous pump flow, or other mechanisms". No drip chamber, sorption or patient movement found in the part
  read. A related family member on multiple pumps (US 10,758,672) was named in a search result and not opened.
  Note for the lead: this matters if a device controller copies the method; it is not a legal opinion.

### 3.2 SMART (Chandran Suja, Detry, Sims, Arney, Mitragotri, Peterfreund), Bioeng Transl Med 2025

Full text read (PMC12478332). This is the most complete line-transport model found.
- Model, section 2.3: "We realize such an approximation following Gill and Sankarasubramanian, which holds for fully
  developed Poiseuille flows with constant and isotropic species diffusivity (D). Unlike the Taylor diffusion
  approximation, which is only accurate for time scales τ = Dt / a^2 ⪆ 0.2, the Gill-Sankarasubramanian approximation
  is accurate at arbitrarily small time scales". "Variations in the radial extent of the stopcock-catheter assembly
  are captured through a network model with piece-wise continuous cylindrical units with matched outlet-inlet
  boundary conditions." Numerics: "solved numerically using the second order accurate Crank-Nicholson finite
  difference scheme".
- Speed: "provides a 10,000-fold enhancement in computational time on a per-core physical basis (Figure S8)"
  compared with the OpenFOAM model (section 2.3).
- Validation: OpenFOAM on a microCT-scanned stopcock-catheter assembly ("A catheter-stopcock assembly identical to
  that used in the experiments (Figure 1d.i) was microCT scanned", section 2.2) and bench spectrophotometry with two
  dyes at the catheter tip. Agreement is stated qualitatively in the main text: "Analytical delivery profiles expected
  from the deterministic control algorithm agree well with those obtained from experiments and fully resolved
  numerical simulations" (section 2.4). Quantitative error metrics are in Figures S7 to S9 (supplement, not opened).
- Pediatric relevance: "situations common in pediatric settings requiring over 30 min to reach the desired delivery
  rates at the catheter tip" (section 2.3). Table S1 caption (main text): "Carrier flow rate: adult-10 mL/h and
  pediatric-1.5 mL/h, dead volume: adult-1.2 mL and pediatric-0.7."
- Bench comparison of manual practice: "t 90 as large as 40 min ... overshoots as large as 200 % ... as compared to
  SMART ( t 90 ≈ 7.5 min and negligible overshoots)" (section 2.6).
- Simulator: "we report an OpenAI gym-compatible 'infusion gym'" (section 1); "The infusion gym consists of a 24 × 1
  observation space and a 4 × 1 action space" (section 4.4).
- Coverage limits: pumps only ("across both syringe pumps and peristaltic pumps", section 1); no gravity, no compliance term in
  the model description, no uncertainty analysis, no patient disturbance. The authors list as future work
  "preclinical investigations with a broad range of simple and complex (emulsion-based) drugs" and note that
  "additional modifications will be necessary for modeling the flow of less-common non-Newtonian drug formulations"
  (section 3).
- Availability: "The data that supports the findings of this study are available in the supplementary material of
  this article." No code statement. Conflict of interest: "inventors on a patent application related to the
  technology described in this manuscript (owned and managed by Mass General Hospital & Harvard University)."
- Related instrument paper: Detry et al. 2025 (PMC12251075, abstract only) describe a dual-dye inline Z-flow-cell
  spectrometer for "continuous, real-time monitoring of multiple solutes in dynamic flow conditions". Useful as a
  bench validation method.

### 3.3 UMC Utrecht and EURAMET MeDD / MeDD II

- Konings 2017 (full text). Abstract: "a new method is presented that combines mechanical compliance effects with
  Poiseuille flow and push-out effects ("dead volume") in one single mathematical framework". Method section:
  "we use an electric circuit model that is analogous to the infusion set-up, in which current sources (the infusion
  pumps), resistances (infusion lines and catheter), and capacitors (mechanical compliance of the syringes) are
  present, and in which Kirchhoff's laws are applied". Catheter compliance: "the mechanical compliance of the catheter
  is neglected in our model". Software: "Mathematica 10, Wolfram Inc., USA".
- Konings 2017 validation (Results): "t delay showed a standard deviation between theory and experiment of 16.2 s,
  which is 14% of the total range of variations"; "Δ t central ... standard deviation between theory and experiment
  was 8.4 s, which is 13%"; Fig. 11 caption "Pearson's R was 0.95"; Fig. 12 caption "Pearson's R was 0.89".
- Konings 2017 limitations: "we did not examine other elements (other than just syringes, infusion lines, catheters,
  and pumps) that may be present in an infusion set-up, such as a non-return valve".
- Timmerman 2015 (abstract): "computer simulations were used to study the compliance effect separately. We found a
  start-up time of more than 1 h" and "the dead volume inside the tubes and syringe compliance produce opposite
  deviations from the setpoint values in the actual drug output concentrations".
- Snijder 2015 review (abstract): "We included 53 studies, six of which were theoretical models" and "The syringe was
  indicated as the most important source of mechanical compliance in syringe pump setups (9.0×10-9 to 2.1×10-8 l/Pa)".
  The six models are not named in the abstract; full text blocked.
- Konings 2023 air bubble (abstract): "both theory and experiment yield an additional increase of at least 600% in
  delay time if a naive estimate (based on the size of the bubble alone) is replaced by a more realistic estimate
  incorporating compressibility."
- Konings 2023 non-return valve (abstract, CFD): "the additional delay in time-of-arrival of new medication, caused by
  the non-return valve alone, corresponds to the delay that would be caused by 11.2 cm of extra infusion line".
- MeDDII final report (full text): "The predictive model of multi-infusion was extended to multiple flows and
  different viscosities. The basics of the model are described by Konings et al31 and include the dead volume and
  push out effect, the effect of system mechanical compliance and resistance. Air bubbles and viscosity have been
  included in the model" (page 23). Validation claim: "the quantitative effects of the extended predictive model are
  in clinically excellent agreement with the experiments preformed in the laboratory" (page 24, no number given in
  the report). Bedside tool: "A preliminary version ... of the prediction tool was developed at UMC Utrecht".
  Data: "All data and relevant publications are available on the Zenodo repository under the Metrology for Drug
  delivery community (MeDD2)." A Zenodo item "Mathematica code for the reading & displaying of the CFD data for
  Deliverable D7 MeDDII" (10.5281/zenodo.7560728) was seen only as a search result title; it is about CFD data
  display, not the predictive model. Zenodo API returned HTTP 403 to curl.
- Gevers 2024 (full text, section "Software used"): "The original model [17] that was used for this prediction tool
  was written in Mathematica" and "In this research a combination of Matlab and Labview [version 20.0.1, National
  Instruments, Austin, Texas, USA] has been used"; "the tool is only suited for a two
  pump system, whereas the model behind the tool does not restrict the number of pumps simulated"; "As these
  validations have been performed previously, there was no necessity to replicate the validation". No download link.
- HLT07 MeDD final report (full text, searched): compliance of complete pump setups measured ("Table 8. Compliance
  (`flexibility') of a drug delivery system including accessories and two different syringe volumes"), and "the
  start-up delay scaled with the compliance and was in the order of half a minute to a few minutes" (page 25).
  Numerical work there concerned flow generators and pump interaction, not a public simulator.

### 3.4 Other pump-side models

- Murphy and Wilcox 2009 (abstract): the article presents a simple mathematical model of an infusion pump
  system and names system mechanical compliance as a major contributor to flow error. "The model is
  verified as correctly predicting flow variation caused by pump height change" and "the current design of syringe
  infusion devices makes them susceptible to flow error caused by change in patient venous pressure."
- Murphy and Wilcox 2010 (abstract): "We describe a mathematical model of a simple infusion system used to
  investigate and verify results reported from a simple experimental multiple pump fault scenario."
- Palazzo 2026 (full text), Politecnico di Milano and NICU partners. Methods: "The actual transport mechanisms,
  dominated by advection due to the absence of significant diffusion, are described by the advection equation";
  "Numerical solutions were obtained using a custom Upwind finite-difference scheme in MATLAB". Validation: "a formal
  validation was conducted by comparing the computational results against the analytical solution for the mass
  transport equation in Setup A" and "Currently, an in vitro experimental validation campaign is underway".
  Limits: "the mathematical framework is optimized and validated for the low-flow range typical of neonatal
  micro-infusions"; compliance is future work ("integrating these solver improvements with Fluid Structure
  Interaction (FSI) to account for catheter compliance"). Availability: "The code used in this study is available
  upon request and is archived on Zenodo: https://doi.org/10.5281/zenodo.20644622." The Zenodo record page (opened)
  shows resource type Software, CC BY 4.0, files restricted.
- Knopp 2019 (abstract): "a two state model with adsorptive loss described as a predator-prey term with parameters
  Ki and Beq. This model is discretized to N sub volumes along the length of an infusion set." "The model was fit to
  literature data". The only line-sorption model found.
- Oh 2022 (abstract, bench, not a model despite the title "Simulation Analysis"): pumps "moved up and down by 60 cm
  during microinfusions at 0.5 mL·h-1 and 2 mL·h-1" gave "repetitive patterns of temporary flow increases when the
  pump was displaced upward and flow decreases when the pump was displaced downward".
- Li 2026 (abstract): CFD of pulsed flushing in IV tubing: "high frequency, small-volume pulsed flushing strategy
  generates a greater number of vortices at abrupt cross-section changes in the tubing".
- Leissing 1989 (abstract): piggyback versus manifold mixing data "fitted to a Weibull mathematical model";
  "With the piggyback system, the total mixing volume was 13.5 mL". Empirical curve fit only.

### 3.5 Gravity-specific models and data

- Simon 2011, Lille (abstract): the model takes pressure loss and infusion device creep as the main
  variation factors. "The experimental infusion flow-rate decreased by as much as 28.5% over 1 h. Simulated and
  experimental data are well correlated (r = 0.987; P < 0.0001)." The maximum creep effect falls in the "first
  15 min of infusion". Liquid height in the bag and tube creep "were found to be the main variation factors".
  Flow only; no drug transport. Full text paywalled.
- Han and Lee 2023 (full text): Bernoulli with Darcy-Weisbach friction from the drip chamber mid-point to the end of
  the catheter, laminar friction factors. Inputs: bag height "ranges from 0.8 to 1.5 m"; venous pressures "cephalic
  vein, 951.2 Pa; median cubital vein, 1010 Pa"; drip chamber pressure set to P1 ≈ 0 with the text "because the drip
  chamber is isolated from ambient air and is close to a vacuum state". No roller clamp, no measurements; the paper
  calls itself a pilot study and lists as a limitation "not accounting for both the material and roughness of the
  infusion set". I flag the "vacuum" statement as doubtful physics for the hydraulics stream to check.
- Pierce 2013, MGH (abstract), gravity micro-drip "wide open": "The volume of fluid delivered ... varied 2.9-fold
  (95% confidence interval, 2.84-2.96) depending on catheter size and fluid column height." Total model resistance of
  the micro-drip with stopcock and catheter varied with flow rate. "The variable resistance implies nonlaminar flow in
  the micro-drip model that cannot be easily predicted mathematically." Note: at the 5 to 250 mL/h range of our
  target the drip chamber shows drops, not the continuous column studied here.
- Mazzara 2022 (full text), 177Lu-DOTATATE by gravity method: "Nonextravasated infusion was modeled by assuming
  constant volume dilution of 177 Lu activity concentration in the vial and Poiseuille-like laminar flow through the
  tubing and patient vein." The drip rate is imposed: "In the first ten minutes, the flow rate was fixed at 0.25 drop
  s −1 (~ 50 mL h −1 ) followed by 0.5 drops s −1 from 10 to 20 min and finally at 1 drop s −1". Residual activity:
  model "184 MBq at the end of the infusion" against "experimental measures from 33 PRRT procedures (143 MBq) with a
  relative difference of 29%". Transit: "a delay of approximately 5 min corresponding to the transit time in the
  tubing and the vein". Limitation: "the influence of blood pressure and the variation of this pressure in case of
  extravasation was not modeled". Implementation: "These calculations were performed using Python 3.6". Data: "available
  from the corresponding author on reasonable request".
- Lienhardt 2026 (full text): "A previously published analytical model for gravity-driven delivery was extended to
  pump-assisted infusion by incorporating method-specific dilution kinetics within the mixing compartment and laminar
  (Poiseuille) flow through the infusion line and venous system." Validation in 28 patients: "The model reproduced
  measured EDR kinetics with a mean deviation of 16 % during infusion." Assumptions: "Flow was assumed laminar and
  mixing idealized". Gravity flow set by: "The flow rate depends on drip rate and vial height relative to the
  patient." (description of practice; the model does not compute flow from height in the parts I read).
- Butterfield and Sims 2026 (full text), SAFEflow (DEKA), a servo-controlled gravity device cleared by FDA
  ("K242693"): "employs video-imaging-based flow-sensing"; "nominal 50 μL drop forming orifice"; "the impact of
  varying head-height on mean flow accuracy was small at −0.85% for each 50 cm HH reduction". The "computational
  simulations" are hydraulic resistance calculations ("catheter dimensions ... and vascular resistance were used to
  calculate fluid resistance and maximum available flow at controller head heights ... from 50 to 150 cm"). Not a drug
  transport model, but direct device-side prior art for a drop-imaging gravity controller.
- DripTwin (GitHub front page via WebFetch extraction, not saved locally; hackathon October 2026): physics "flow = (bag height − vein pressure) / (tubing + valve
  resistance)" and a fitted drop-rate to flow curve; README: "Hackathon prototype. Not a medical device". Flow only, no
  drug transport, no licence shown. Passed to stream S as a lead.
- Gravity accuracy data (useful for validation, not models): Spigner 2026 (abstract): "Non-human inaccuracy ranged
  from -26.7% (95%CI, -30.1% to -23.2%) to -6.8% (95%CI -11.1% to -2.3%)." Oh D 2025 (abstract): drop counting with a
  pulse oximeter plus "single-drop weight assessment improve the accuracy". Tomobi 2024 compares drop counting,
  manual flow regulator, pump and DripAssist at 60 to 240 mL/h (abstract).

### 3.6 Neonatal and pharmacy literature (experiments that expose unmodelled physics)

- Sherwin 2009 (abstract): "neonates weighing 2.5 kg would receive only 80% of the drug at 60 min" and in 0.5 kg
  neonates "At 60 min only 60% of the intended gentamicin dose had been delivered".
- Medlicott 2013 (abstract): "Low dose volumes (<0.4 ml) infused into slow-flowing glucose (dextrose) lines (3.8-4
  ml/h) did not mix well at the T-connection. Coloured solutions formed an upper layer that moved in a retrograde
  direction towards the primary infusion bag." "Gentamicin did not adsorb onto Posidyne Neo filters." Density
  stratification is not in any model found.
- Geater 1985 (abstract): variables included "tubing position (vertical or horizontal), and density of the drug
  solution". Rajchgot 1981 "Influence of specific gravity on intravenous drug delivery" (no abstract in PubMed).
- Krysiak 2024 (abstract): "The longest time to drug delivery was observed for a 500 g neonate model with a distal
  infusion connection point and neutral pump position (337 ± 30 min" and "the least drug was delivered ... (27.5 ±
  5.8%".
- Nahata 1981 (abstract), pediatric gravity set with Buretrol: "the actual times required for 95% delivery of CAPS
  from the infusion set were two- to fourfold longer than the predicted infusion times".
- Bolla 2020 (abstract), drug left in unflushed lines: "antimicrobial drug losses where infusion lines were not
  flushed as ranging from 2% to 33%". Volume arithmetic, not a dynamic model.
- Hinricher 2021 (abstract): a physical bench "simulator that simulates infusions and extravasations" with adjustable
  "blood pressure, blood flow, blood density, blood viscosity, vein diameter, venous wall thickness, and tissue modulus
  of elasticity". Hardware patient simulator, relevant to the virtual-patient idea.

## (4) Leads not opened (or only seen as search snippets)

- Full texts of Lovich 2005 and 2006 (equations of the plug-flow and mixing models). LWW returned HTTP 402.
- SMART supplementary information (Figures S5 to S17, error metrics, Appendix S1). PMC, Europe PMC and Wiley all
  returned HTML or errors.
- Snijder 2015 systematic review full text (names of the six theoretical models); Snijder RA, PhD thesis 2016, UMC
  Utrecht, "Physical causes of dosing errors in patients receiving multi-infusion therapy" (seen as a repository
  listing in search results only).
- MeDDII deliverable D7 (validation report) and Zenodo 10.5281/zenodo.7560728 (Mathematica CFD display code): title
  seen in search results only.
- US 10,758,672 (MGH, multiple pumps): number from a search result, not opened.
- Simon 2011 full text (gravity outflow equations, creep law). Springer paywall.
- Murphy and Wilcox 2009 and 2010 full texts (compliance model equations).
- Pierce 2013 full text (resistance data); a search snippet attributed to an infusion hydraulics paper the relation
  "P = RLF + RTF2" (nonlinear pressure-flow); source paper not identified or opened (possibly "Hydrodynamic evaluation
  of intravenous infusion systems", Ann Emerg Med 1994, PMID 8135419, title seen in Europe PMC list only).
- Rajchgot 1981 J Pediatr (specific gravity and drug delivery) full text; Roberts and Leff pediatric reviews 1981
  (titles only). Kubajak 1988 abstract was read: "complex fluid dynamics resulting from the combined influences of
  tubing diameter, tubing length and infusion rate appears to have a significant influence on drug delivery time".
- Pharm Technol Hosp Pharm 2017 (10.1515/pthp-2017-0002), seen as a search snippet: "analytical simulation" of
  syringe exchange giving "a dosing error rate of 2400 %". Not opened.
- Drop formation: Thami, Fretigny, Verneuil (HAL hal-04080114), growing-drop model; US 11,623,041 (drop volume rises
  nonlinearly with flow through the drop former). Search snippets only; relevant to the drop-to-patient question, for
  the drip chamber stream.
- Lille 2026 Int J Obstet Anesth (10.1016/j.ijoa.2026.105296), in vitro norepinephrine co-loading through one
  peripheral catheter. Title only.
- Kim 2017 review and Peterfreund and Philip 2013 review full texts.

## (5) What I looked for and did not find

Not found in any source opened:
- A model coupling gravity hydraulics (bag head, drip chamber, roller clamp, venous back pressure) with drug transport
  to the cannula tip.
- Any infusion-line model with Monte Carlo uncertainty propagation or a sensitivity ranking of causes.
- Any line model with patient disturbances (arm movement, venous pressure change) beyond pump height change (Murphy
  and Wilcox 2009, Oh 2022 bench).
- Any model of roller clamp behaviour over time beyond the creep term in Simon 2011.
- Any model including density or buoyancy driven stratification at junctions (documented experimentally by Medlicott
  2013, Tsao 2022, Geater 1985).
- Any downloadable, licensed simulator of drug delivery through an infusion line from a paper or project. The closest
  are the Palazzo Zenodo record (restricted files) and the MeDDII Zenodo community (data, not the predictive model).
- PK simulators (tci R package, SimTIVA, seen in a search result list) do not model the line.

Search terms and channels used (Europe PMC REST, PubMed E-utilities, WebSearch, WebFetch, Google Patents, EURAMET):
AUTH "Lovich MA"; AUTH "Peterfreund RA" AND infusion; AUTH Konings, Snijder, Timmerman; AUTH Decaudin, Lannoy, Foinard,
Simon AND model; AUTH Medlicott, Reith, Sherwin AND neonatal infusion; AUTH Butterfield RD, Sims NM; AUTH Murphy RS AND
Wilcox SJ; DOI 10.2147/JMDH.S409050; gravity OR drip chamber OR roller clamp AND infusion AND model; gravity infusion
AND flow rate OR control; multi-infusion OR co-infusion AND model OR simulation; infusion AND mechanical compliance OR
start-up AND syringe AND model; Taylor dispersion OR axial dispersion OR advection-diffusion AND infusion OR catheter;
digital twin OR in silico AND infusion line OR infusion pump; dead volume OR common volume AND infusion AND model;
sorption OR adsorption AND infusion set OR PVC tubing AND model; Monte Carlo OR uncertainty AND infusion line OR
infusion set OR drip; lag time AND intravenous infusion AND model; residual volume OR line flush AND administration
set; drip OR gravity AND closed-loop OR PID OR fuzzy controller; venous pressure OR vertical displacement AND infusion
AND flow rate; drop volume OR drop size OR drip chamber AND infusion; in-line filter AND dead volume OR drug loss;
roller clamp OR flow regulator OR creep; CFD AND peripheral intravenous catheter OR stopcock; burette OR Buretrol AND
drug delivery; secondary infusion OR piggyback AND gravity OR model; density OR buoyancy OR stratification AND
infusion line; EURAMET MeDD and MeDDII reports and Zenodo community; "Peterfreund Lovich patent dead volume";
"pharmacokinetic simulator infusion line dead space"; "intravenous drip rate controller pinch valve plant model".
Gaps in the search: no Chinese, Japanese or Korean language literature; IEEE Xplore and Scopus not queried
directly (only via Europe PMC and web search); paywalled full texts not read.
