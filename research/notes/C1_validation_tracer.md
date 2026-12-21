# C1 validation_tracer: published bench data on drug and tracer transport in IV lines

Written 21.12.2026 by research stream C1. All "read" statements refer to 21.12.2026.
Data folders: research/data/ (subfolders listed in section 2). Downloaded sources are local copies, not committed (written below as `...\<file>`).

## 1. Answer (at most 15 lines)

1. There is no open dataset with raw concentration-versus-time series of an IV line that I could find or download. In every paper I opened, the curves exist only as figures,
   and the raw data are "available on request" (Krysiak 2024, Detry 2025) or in a supplement I could not download (Doesburg 2020, bot protection).
2. The famous Lovich and Peterfreund papers (2005, 2006, 2007, 2009, 2011, 2013, 2015), Parker 2015 and 2017, Tsao 2013, Snijder 2016, Timmerman 2015, Lannoy 2010,
   Decaudin 2009, Gibson 2022, Hutton 1986 and Sherwin 2009 are all paywalled and not in PubMed Central. I read only their abstracts (and the abstract of the Maiguy-Foinard review).
   Their full texts would hold the dead volumes and the curves. They are the best candidates for a validation set and need library access or a request to the authors.
3. Open and readable in full: Konings 2017, Krysiak 2024 (two papers, publisher open access but blocked to scripts; one read through a summarising tool), Doesburg 2020 (separator fluid),
   Madson 2020 (syringe size with carrier), Detry 2025, Chandran Suja 2025, Palazzo 2026, Gevers 2024, Barzel 2022 (bag mixing).
4. Best numbers I could extract in usable form: (a) Doesburg 2020 flush volume to 2 percent for a 2 m, 2 mL line at 50, 100, 200 mL/h and for 4 mL line profiles (tables, exact),
   (b) Krysiak 2024 time to steady state and delivered fraction at 2.1 and 7.5 mL/h total flow with dead volumes 0.43 and 1.09 mL (tables, secondary read),
   (c) a handful of abstract-only numbers (Lovich 2013, Sherwin 2009, Decaudin 2009, Hutton 1986).
5. No measured data at all for a gravity line with drug in the bag. The only gravity-related items are Hutton 1986 (abstract: extension set with drip chamber, up to almost 3 min for 90 percent
   of an injected bolus) and Barzel 2022 (concentration of antibiotics in pump-driven bags that were not mixed, three time points).
6. Prior art that matters for the scope decision: a validated reduced-order 1D advection-diffusion model with Taylor-type (Gill-Sankarasubramanian) closure for catheters and stopcocks already exists
   (Chandran Suja 2025, with a public MATLAB repository whose licence I could not see, and patent documents that mention a Taylor dispersion equation), an analytic Z-transform model with compliance (Konings 2017, bedside tool Gevers 2024), and a 2026 numerical tool
   for neonatal multi-infusion with a GUI (Palazzo 2026). All are pump-driven multi-infusion at the manifold and catheter level. None covers gravity drip chambers, drug sorption or the patient side.
7. A quick check I did by hand (not in any paper, unverified): pure Poiseuille advection without radial diffusion washes a tube out as C = (V0/(2V))^2, which reaches 2 percent at V = 3.5 V0.
   Doesburg's 2 mL line needed 3.6 to 3.9 mL including 0.52 mL of stopcock volume, about 1.8 V0 and independent of rate (50 to 200 mL/h). So a plain parabolic-advection model without radial
   mixing overpredicts the tail by about a factor of two at these conditions. This is a ready-made test case for the 1D transport module, with the caveat that the paper gives no inner diameter.

## 2. Ranking of datasets for validating a 1D transport model of a single line at low flow

Rank 1 to 3 are numeric today. Rank 4 and below need figure digitizing or paywalled full texts.

| Rank | Dataset | Folder | Why | Gravity with drug in bag? |
|---|---|---|---|---|
| 1 | Doesburg 2020, flush volume to 2 percent, 2 and 4 mL lines, 50 to 200 mL/h | data\separator_fluid_2020 | Exact tables, single line, no pump interaction, three repeats, rate independence test, wash-out of a dye-filled line (the end-of-infusion left-in-line balance). Missing: inner diameter, full curve (in supplement S1-S6). | No (syringe pump), but wash-out of a line with a drug plug is the same transport problem as the tail of a gravity infusion. |
| 2 | Krysiak 2024 (JPP), neonatal multi-infusion, 2.1 and 7.5 mL/h, DV 0.43 and 1.09 mL | data\krysiak_2024_jpp | Lowest flows, dead volumes stated, observed versus plug-flow time, delivered AUC, wash-out at 30 min. Secondary read, full curves in Figure 4 (digitize). Multi-infusion with five other pumps and one catheter. | No |
| 3 | Lovich 2013 and other MGH papers (abstract numbers) | data\abstract_values_C1 | T50 and T90 for four-stopcock manifold versus coaxial manifold at 13 mL/h total. Full texts needed for dead volumes. | No |
| 4 | Madson 2020, dye at 0.2 mL/h into 5 mL/h carrier, 3, 10, 60 mL syringes, burette-fed carrier | none (figure only, Figure 3A-C) | Real time inline spectrometry, 60 inch extension set (0.4 mL priming volume) with burette set carrier. The measured differences come from the syringe pump and air, not from transport. | Partly: the carrier comes from a volume-control burette set, but pump-driven. |
| 5 | Konings 2017 Figure 10 and 11, Detry 2025 Figure 6, Chandran Suja 2025 Figure 2 and 4 | data\konings_2017_fig11, data\detry_2025_design | Good setups (Detry and Chandran Suja use a Z-flow cell at the catheter tip), but the open text lacks dead volumes (Detry) or the figures cannot be downloaded by script (all three except Konings). Konings figure 11 digitized (weak for transport). | No |
| 6 | Sherwin 2009 (gentamicin, HPLC, 5 min fractions), Hutton 1986, Gibson 2022, Snijder 2016, Timmerman 2015, Decaudin 2009, Lannoy 2010 | abstract only | Strong designs, paywalled. | Hutton 1986 is the only drip chamber study. |

Gravity with drug in the bag: no dataset found. The nearest are Hutton 1986 (drip chamber in an extension set, bolus washout), Barzel 2022 (bag mixing and line concentrations at three time points, 30 and 120 min
infusions, pump-driven; text read, no extraction made because the concentrations are only reported as medians relative to the declared value) and the 2011 gravity-flow-rate study (below, lead only).
A validation of the gravity case will need a new bench experiment (dye in a bag, drip chamber, 1.5 m line, 24 G cannula, outlet spectrophotometer or fraction collector) or the Hutton and Lovich 2005 full texts.

## 3. Source table

| Source | DOI or URL | What I read | Local file |
|---|---|---|---|
| Konings MK et al., BioMed Eng OnLine 2017;16:18 | 10.1186/s12938-016-0309-4 | full text (PMC XML and PDF) | ...\PMC5240402.xml, konings2017.pdf |
| Palazzo G et al., Sci Rep 2026 (NICU multi-infusion mass transport, GUI) | 10.1038/s41598-026-58667-9 | full text (PMC13575159) | ...\PMC13575159.xml |
| Chandran Suja V et al., Bioeng Transl Med 2025 (SMART) | 10.1002/btm2.70013 | full text (PMC12478332) | ...\PMC12478332.xml |
| Detry ALHS et al., IEEE OJEMB 2025;6:442 | 10.1109/OJEMB.2025.3555807 | full text (PMC12251075) | ...\PMC12251075.xml |
| Doesburg F et al., J Vasc Access 2020 | 10.1177/1129729820917262 | full text main article (PMC7675775), supplement NOT obtained | ...\PMC7675775.xml |
| Madson ZC et al., World J Clin Pediatr 2020;9:17 | 10.5409/wjcp.v9.i2.17 | full text (PMC7515749) | ...\PMC7515749.xml |
| Krysiak K et al., J Pharm Pharmacol 2024;76:34 | 10.1093/jpp/rgad108 | PubMed abstract (verbatim) plus a model-written summary of the publisher page (two fetches). Not verbatim. | none |
| Krysiak K et al., Eur J Pharm Biopharm 2024;202:114391 | 10.1016/j.ejpb.2024.114391 | abstract only (PubMed, first lines) | none |
| Gevers RJF et al., J Vasc Access 2024 | PMC11308313 | full text (no new bench data; clinician prediction tool, 4 cases) | ...\PMC11308313.xml |
| Barzel I et al., BMC Pharmacol Toxicol 2022 | 10.1186/s40360-022-00562-w | full text (mixing of antibiotic bags, 3 time points) | ...\PMC8994353.xml |
| "Understanding IV antimicrobial drug losses: the importance of flushing infusion administration sets" (authors and journal not captured) | PMC8210093 | abstract and first lines of the PMC text; it is a calculation from measured residual volumes, not a transport measurement | ...\PMC8210093.xml |
| Eravacycline residual volume (RIPE) | PMC10142521 | abstract and first lines; retrospective clinical audit of residual bag volume | ...\PMC10142521.xml |
| Lovich 2005, 2006, 2007, Moss 2009, Ma 2011, Tsao 2013, Lovich 2013, 2015, Parker 2015 | PMIDs 15781520, 16551914, 18074479, 19843791, 21155930, 22712626, 24257380, 25811259, 25419684 | abstract only (PubMed) | local text copy only, not committed |
| Snijder 2016 (27497614), Timmerman 2015 (26146091), Lannoy 2010 (21106966), Decaudin 2009 (19762742), Maiguy-Foinard 2017 (27338523, review), Tsao 2022 (35227840), Gibson 2022 (34878612), Hutton 1986 (3768227), Sherwin 2009 (19298693) | PMIDs in brackets | abstract only (PubMed) | local text copy only, not committed |

(The abstracts are saved as local text copies, not committed: abs_*.txt and abs2.txt.)

## 4. Findings per source with verbatim quotes

### 4.1 Doesburg 2020 (rank 1)
- Quote: "An intravenous tube (2-m, 2-mL, 6-French) containing methylene blue dye was flushed with separator fluid until a methylene blue concentration <=2% from initial was reached." (Abstract; the paper prints the symbol as a less-than-or-equal sign.)
- Quote: "Neither administration rate nor solvent affected the separator fluid volume (p = 0.24 and p = 0.12, respectively)." Rates 50, 100, 200 mL/h.
- Quote: "In profiles with 2 or 4 mL tubing, the SIV is 2.52 or 4.52 mL, respectively."
- Tables 1 and 3 extracted exactly (see the README in the data folder). Flush volumes 3.57 to 3.93 mL for the 2 mL line (mean 3.64 for glucose and 3.82 for saline as separator).
- Quote (data): "the time courses of concentrations of the six administration profiles can be found in Supplemental Figures S1-S6". Not obtained.
- Licence: CC BY-NC 4.0 (PMC record). Fraction collector 0.67 mL samples, plate reader, 668 nm (MB) and 524 nm (EY).

### 4.2 Krysiak 2024 JPP (rank 2)
- Quote (abstract): "The longest time to drug delivery was observed for a 500 g neonate model with a distal infusion connection point and neutral pump position (337 ± 30 min, P < 0.001). The shortest time was observed for a 1000 g neonate model in the combination of proximal infusion connection point and neutral pump position (18 ± 12 min, P < 0.05)."
- Quote (abstract): "The expected 100% of the drug was delivered only in two combinations ... (100.4 ± 4.7%, P = 0.819 and 100.2 ± 2.7%, P = 0.874, respectively)."
- Quote (page excerpt, via the summariser): "The DV of the IV infusion set-up was 0.43 ml and 1.09 ml from the PICP"; "the total hourly fluid intake equalled 2.1 ml/h" (500 g) and 7.5 ml/h (1000 g); methylene blue 0.1 and 0.5 ml/h; "An 80 μl micro-volume flow-through absorption cell".
- 12 rows of time and delivered-fraction values in the data folder; only 5 numbers are confirmed against the abstract. Wash-out values (for example 14.7 percent remaining at 30 min, 500 g, proximal) were also reported by the summariser and are not put in a CSV because they are unconfirmed.
- Surprise: with the distal connection the delivered fraction is only 27 to 31 percent (500 g) of the expected amount in the observation window, so at 2 mL/h a drug that enters through the far end of a manifold is barely delivered in 6 h.

### 4.3 Konings 2017
- Setup quote in data README. Abstract quote: "The in-vitro experiments showed a standard deviation between theory and experiment of 14% for the delay time in the catheter, and of 13% for the time duration of the dosing error bolus."
- The experiments measure dosing-error delays and the flow-rate step (syringe compliance), not a dispersion curve. Poiseuille spreading is included in the theory but, per the authors, "the parabolic flow profile ... does not come into existence instantaneously"; they list filters, valves and high viscosity as not included.
- Figure 11 digitized (6 points). Figure 10 (compliance step 12 to 6 mL/h, time constant roughly 40 to 50 s read by eye) not digitized.

### 4.4 Chandran Suja 2025 (SMART)
- Quote: "approximation to the advection-diffusion equation, which we validate utilizing a benchtop experimental platform and through fully resolved numerical simulations."
- Quote: "the Gill-Sankarasubramanian approximation is accurate at arbitrarily small time scales" (versus Taylor, "only accurate for time scales tau = Dt/a^2 > 0.2").
- Quote: "provides a 10,000-fold enhancement in computational time on a per-core physical basis" (reduced model versus OpenFOAM).
- Quote (Table S1 caption): "Carrier flow rate: adult 10 mL/h and pediatric 1.5 mL/h, dead volume: adult 1.2 mL and pediatric 0.7."
- The catheter and stopcock assembly was micro-CT scanned for the volume model. No numeric data table in the text; figures only; no data statement found in the XML. Conflict of interest: the authors hold a patent application on the technology.
- Consequence for scope: this is the closest existing thing to a validated 1D line model, at the manifold level.

### 4.5 Detry 2025
- Quote: "The experimental setup consisted of two clinical infusion pumps delivering distinct marker dyes through a common fluid pathway composed of a clinical manifold and a single lumen of a clinical intravascular catheter, while a third pump delivered an inert carrier fluid."
- Quote: "Data will be made available on request."; code at github.com/andrea199/MatlabSpectroscopy (no licence shown, not cloned).
- Table I (flow schedule) in data\detry_2025_design. Accuracy and repeatability are tabulated in Table II, but the units were lost in the XML I read, so I give no values; see the PDF.

### 4.6 Palazzo 2026
- Quote: "Numerical solutions were obtained using a custom Upwind finite-difference scheme in MATLAB"; "An analytical solution was used to validate the numerical model for Setup A". The model is checked against its own analytical solution (MAE 3.55 mOsm/L) and not against new bench data. The authors write "the mathematical framework is optimized and validated for the low-flow range typical of neonatal micro-infusions" without presenting experimental validation in the text I read. Setup: Poiseuille advection, perfect mixing at junctions, "Reynolds numbers Re<13", "Pe>10^4", fluids glucose-water and saline at 25 C. Supplementary files (geometry C, discretization F) not read.
- Cited experimental trend source: "Krysiak et al." (their ref 7) for transit time and washout, and Snijder 2016 and Ma 2011.

### 4.7 Madson 2020
- Quote: "We assessed concentrations of orange 'drug' in a 0.2 mL/h low flow clinical model with blue dyed carrier fluid at 5 mL/h, using 3-, 10-, or 60-mL syringes."
- Quote: "Mean time to target concentration was 30, 21, and 46 min in 3-, 10-, and 60-mL syringes, respectively (P = 0.42)." Tubing: 60 inch extension set, 0.4 mL priming volume; 18.5 cm mixing length to the spectrometer; 5 mL/h carrier through a Buretrol.
- Food dyes with a non-ideal calibration (power law, R2 = 0.94). Curves only in Figure 3A-C. Flow-source variability dominates, not transport.

### 4.8 Others
- Gevers 2024: "Respectively 0%, 41%, 47% and 0% were able to correctly predict the dosing errors in these four cases." A bedside tool from the Konings model exists and was tested with clinicians, not validated against new bench data.
- Barzel 2022: "The median concentrations of the four antibiotics were comparable to the declared concentration at all three time points" (unmixed bags, pump-driven, 30 and 120 min infusions). Useful as evidence that a well-mixed bag is a reasonable initial condition for the drug in the bag.
- Understanding IV antimicrobial drug losses (PMC8210093): "ranging from 2% to 33%" calculated loss when the line is not flushed (theoretical; residual volumes measured); not a transport measurement.
- Hutton and Thornberry 1986 (abstract): "A theoretical laminar flow model of drug delivery via extension sets (1250 mm long) was developed and tested experimentally by tracer studies." Closest to a gravity set with drip chamber (15 drops per mL). Not open.

## 5. Which famous papers are paywalled (abstract only)

Lovich 2005 (Anesth Analg 100:1048), 2006 (102:1147), 2007 (Crit Care Med 35:2792), Moss 2009 (Anesth Analg 109:1524), Ma 2011 (Paediatr Anaesth 21:78), Tsao 2013 (Paediatr Anaesth 23:33), Lovich 2013 (Anesth Analg 117:1313), Lovich 2015 (Anesth Analg 120:1255),
Parker 2015 (Anesthesiology 122:647), Parker 2017 (Anesth Analg, PMID 28181934, abstract not retrieved because of an API rate limit), Tsao 2022 (Eur J Pharm Sci 172:106154), Gibson 2022 (J Clin Monit Comput 36:1489; the publisher login redirect was not followed),
Snijder 2016 (Eur J Pharm Sci 93:56), Timmerman 2015 (Biomed Tech 60:365), Maiguy-Foinard 2017 (Anaesth Crit Care Pain Med 36:53), Lannoy 2010 (Anesth Analg 111:1427), Decaudin 2009 (Anesth Analg 109:1147),
Hutton 1986, Sherwin 2009. None has a PubMed Central copy (Europe PMC reports no PMCID and no open-access flag).
Authors' manuscripts via author repositories were not searched in depth.

## 6. Leads not opened (do not cite as read)

- Eur J Drug Metab Pharmacokinet 2011 (DOI 10.1007/s13318-011-0062-9): in vitro outflow of gravity-fed infusions of 250 mL dextrose 5 percent with a flow-rate-over-time model. Seen only as a search-result snippet. Directly relevant to gravity infusion flow, not tracer transport.
- Krysiak 2024 EJPB (10.1016/j.ejpb.2024.114391): second paper from the same set-up with standard-concentration adrenaline and dopamine; abstract says CC BY; full text not read (publisher blocks scripts).
- A pediatric tobramycin flush study (flush of 2 to 3 times the dead space delivers more than 95 percent, Soluset) mentioned in a search snippet; citation unknown.
- UK study of 24 administration sets residual volumes, and an Indiana "pinch versus backflush" comparison: snippet only.
- EURAMET Metrology for Drug Delivery material (drugmetrology.com best practice guide and multi-infusion e-learning), cited in Palazzo 2026 references 13 and 14: not opened.
- Doesburg 2020 supplementary figures S1-S6 (raw time courses, figshare).
- Chandran Suja 2025 Appendix S1 (figures S5 to S9: mesh independence, accuracy of the reduced model); Wiley, not obtained.
- Rodriguez-Perez, Romitti group Supplementary C (geometry of the NICU lines) of Palazzo 2026.
- A bioRxiv preprint (10.1101/2022.03.22.485353) on intrathecal infusion tracer dispersion, seen as a snippet: not IV, might help for dispersion in catheters.
- Otago group (Medlicott, Reith, Sherwin) full papers on neonatal gentamicin delivery; Sherwin 2014 ADC review (10.1136/archdischild-2013-304887, cited in Palazzo 2026).
- Patent documents (US 9764087 and family, MGH/Arney) on prediction and control of drug delivery by infusion pumps mention a Taylor dispersion equation; not opened.

## 7. What I looked for and did not find

- Open datasets (Zenodo, Figshare, Dryad): Zenodo API returned 403 to scripts; a web search for dead-volume dye datasets found none. No raw time series in any paper's data statement.
- Gravity infusion with drug in the bag, concentration at the outlet versus time: nothing (queries: gravity infusion drug delivery tubing concentration in vitro; drip chamber mixing dye; volume-control burette drug mixing).
- Taylor dispersion measurements in IV tubing at IV flow rates: nothing peer-reviewed; only patents and fluid mechanics theory. The Doesburg rate-independence result and Hutton 1986 are the nearest.
- Sorption of drugs to tubing is out of the scope of this stream (another stream presumably covers it).
- Search terms used: Europe PMC and PubMed queries on "carrier flow rate infusion set dead volume", "Lovich Peterfreund", "Konings Snijder Timmerman", "Krysiak multi-infusion", "Maiguy-Foinard", "Lannoy Decaudin", "Tsao Lovich", "Taylor dispersion intravenous", "infusion set flush volume residual", "gravity infusion drug delivery tubing concentration", "Hutton Thornberry extension tubing", "Medlicott Sherwin gentamicin"; web searches on datasets, residual volume, gravity infusion mixing, Taylor dispersion.

## 8. Notes on method and reliability

- Several publisher sites (Oxford Academic, Wiley, IEEE, Springer, SAGE, PMC PDF and image paths, Zenodo, Europe PMC render) block scripted downloads. I did not try to get around the checks. Only the BioMed Central PDF and PMC/Europe PMC XML text could be fetched.
- Because the images of Detry 2025, Chandran Suja 2025 and Doesburg 2020 could not be downloaded, no curve of those was digitized. A person can open the open-access PDFs in a browser (all three are free to read) and export Figure 6 (Detry), Figure 2 and 4 (Chandran Suja), Figure 4 and 6 (Krysiak) for digitizing.
- The Krysiak table values come through a summarising tool; see the data README for which are confirmed.
- Nothing in this note is a statement about clinical use.
