# Stream S (software_sweep): existing software for IV infusion line simulation

Date of work: 21.12.2026. Stream: S. Scope: code repositories, software catalogues, datasets, MATLAB, Modelica, COMSOL/OpenFOAM, web calculators and commercial test benches, for software that simulates the hydraulics of an IV infusion line and, ideally, drug transport along it to the patient.

Reading key: "full page" = page text opened with WebFetch; "README" = repository README or About text opened; "API" = metadata from a public catalogue API (GitHub, GitLab, Zenodo, Figshare, OSF, Dryad, npm, PyPI) without opening the page; "snippet" = search snippet only. WebFetch returns model-summarised text, so quotes marked "as returned" must be re-checked against the live page before anyone cites them. Two files were read directly from the downloaded copy (see section 3, Aldred model).

---

## 1. Answer

1. No open software was found that simulates a gravity IV line end to end: bag, drip chamber, tubing, clamp, cannula, dead volume and drug transport. The search covered GitHub, GitLab, PyPI, npm, CRAN, Zenodo, Figshare, OSF, Dryad, MathWorks File Exchange, Modelica, COMSOL, OpenFOAM and ANSYS, plus web calculators and commercial sellers.
2. The closest software is a single-author, self-published, simulated-only lumped model: Aldred, Zenodo 10.5281/zenodo.24108822 (CC BY 4.0, 10.11.2026). Its compute.py models the bag head, saline viscosity, venous pressure and posture through one laminar resistance, and adds an assumed drop-factor volume band. It has no drip chamber dynamics, no tubing or syringe compliance, no dead volume or transport lag, and no drug. The paper states "simulated, not measured". It has no validation.
3. The closest non-software prior art for the line physics is US patent US9764087B2 (granted 19.09.2017, General Hospital Corp per Google Patents). Its description models mixed drug and carrier flow in the line with a Taylor dispersion equation and includes dead volume in tubing and catheters. I read only the first 100,000 characters. This belongs to the literature and patent stream to assess properly.
4. A Swiss group (ZHAW) has a stated project to model the fluid dynamics of a peristaltic pump and infusion system with CFD, validated "by means of specific experiments". The project page shows no results, no dates and no code. Treat it as planned work, not a tool.
5. Pump-side and drip-side open tools exist but do not model the line. These are the MathWorks Infusion-Pump model (syringe pump motor, controller and occlusion logic, no fluid flow), a Python discrete-event pump logic model, and several Arduino or ESP32 drop counters and IoT monitors. The open drop-counting hardware DripOMeter (HardwareX 2022, OSF, CERN-OHL-W) reports only qualitative agreement with weighing and cylinder volumes.
6. Pharmacokinetic (PK) simulators are plentiful (opentiva, PyTCI, linpk, Pharmacolibrary, simtiva, DMEPUMP and others). They are outside the boundary, since they have no line model. They are relevant only if the pharmacokinetic stage is ever added.
7. Measurement data: the only relevant open dataset is the Figshare supplement to Spigner et al. (gravity-driven infusion accuracy, 55 paramedics, simulated lab). It contains aggregate tables only (mean drips and quantization error per targeted rate). No raw drop-volume, gravimetric or line-pressure data was found. The IEEE DataPort record is an image set for drop detection, not flow ground truth.
8. Teaching tools and UI mock-ups are common (drip-rate calculators, a paced virtual drip chamber, commercial pump trainers). None models physics.
9. For the scope decision: the drop-to-volume question and the line lag are not covered by any open software found. The reusable starting points are the equations in the Aldred compute.py (with its assumptions flagged) and the patent's lag model, neither validated.
10. Excluded from prior art: the project's own public repositories (the Dripito GitHub repositories and the iv-drip-chamber-cad CAD repository, both found by search). The iv-drip-chamber-cad folder is read-only under the research rules of the build and was not opened.

---

## 2. Source table

Date of access for every row: 21.12.2026.

| # | Name | URL | How read | Language | Last update (as shown) | Licence | Validation | Class |
|---|---|---|---|---|---|---|---|---|
| 1 | Aldred gravity-fed error model (compute.py, results.json) | https://zenodo.org/records/24108822 | full record plus code read from downloaded copy | Python | v1, 10.11.2026 | CC BY 4.0 | none ("simulated, not measured") | Serious-looking analytical model, unvalidated, single author |
| 2 | Aldred Mariotte insert blueprint | https://zenodo.org/records/24110894 | full record | document | v1, 10.11.2026 | CC BY 4.0 | none | Design note, not software |
| 3 | US9764087B2, "Prediction, visualization, and control of drug delivery by infusion pumps" | https://patents.google.com/patent/US9764087B2/en | full text read, first 100,000 of 266,033 characters | n/a | granted 19.09.2017 | patent | n/a | Patent with a Taylor dispersion line model including dead volume |
| 4 | ZHAW "Simulation-Based Calibration of Infusion Systems" | https://www.zhaw.ch/de/engineering/institute-zentren/icp/multiphysik-modellierung/openfoam/simulation-based-calibration-of-infusion-systems | full page (project body short) | n/a | no date | none | none, planned | Planned CFD project, no release |
| 5 | Duan and Tang 2021, CFD of 250 mL infusion bag (Fluid Dynamics and Materials Processing, vol 17, no 6) | https://www.techscience.com/fdmp/v17n6/44455/html | full page | FLUENT, MATLAB (commercial) | 2021 | none | "does not present a direct comparison" | CFD study, bag and drip rate, no code |
| 6 | MathWorks Infusion-Pump (GitHub) | https://github.com/mathworks/Infusion-Pump | README | MATLAB/Simulink/Stateflow/Simscape | 24 commits, no date shown | file in repo (not read) | none reported | MBD example of a syringe pump, not a line model |
| 7 | MathWorks File Exchange 121303 | https://au.mathworks.com/matlabcentral/fileexchange/121303-infusion-pump | full page | MATLAB | Version 1.0.0 shown as published 14.10.2026; copyright 2022 in README (inconsistent) | GitHub link | none | Same as 6 |
| 8 | Infusion Profiler (Federal University of Pelotas) | https://wp.ufpel.edu.br/iddop/ | full page (download page not opened) | Python | not stated (image paths suggest 2019) | not stated | none reported | Profile generator for gravity and electromechanical infusion, no line model |
| 9 | opentiva | https://github.com/opentiva/opentiva ; https://pypi.org/project/opentiva/ | README; PyPI API | Python | GitHub pushed 22.09.2023 (API); PyPI 1.1.2 | MIT | none ("models are all obtained from medical literature") | PK/PD target-controlled infusion, out of boundary |
| 10 | PyTCI | https://pypi.org/project/PyTCI/ | PyPI API | Python | PyPI 1.2.0 | none in metadata | not checked | Propofol TCI, PK, out of boundary |
| 11 | python-anesthesia-simulator (PAS) | https://github.com/BobAubouin/Python_Anesthesia_Simulator ; https://pypi.org/project/python-anesthesia-simulator/ | README; PyPI API | Python | PyPI 1.0.0; README says "no more maintained" | GPL-3.0 | none stated | PD/PK physiological simulator, no line, out of boundary |
| 12 | Python discrete-event infusion pump logic (camiastrada) | https://github.com/camiastrada/Simulacion-bomba-de-infusion | README | Python (xdevs), Spanish docs | no date shown | none | none | Logic model with sensors as inputs, no fluid, a teaching or course-type model |
| 13 | Infusion pump test-rig subsystem SOP (chortingg) | https://github.com/chortingg/Simulation-of-Subsystem-Testing-of-Infusion-Pumps | README | C (Arduino) | 2022 (API) | none | none | Physical bench rig for a B. Braun pump, not a model |
| 14 | francisconatale infusion_pump_simulation | https://github.com/francisconatale/infusion_pump_simulation | README (thin) | Python (PythonDEVS), Docker | no date shown | none | none | Unclear, no physics stated |
| 15 | DripSense (bistaparas11-dotcom drip-chamber-analyzer) | https://github.com/bistaparas11-dotcom/drip-chamber-analyzer | README | Python (Django per file layout, inferred) | no date | none | none | Video drop counter web app, UI |
| 16 | Fluid Cadence (AstraCogni) | https://github.com/AstraCogni/fluid-cadence | README | TypeScript | no date (1 commit) | AGPL-3.0 (software), CC BY-SA 4.0 (docs) | none; states it is a training aid | Drip-rate calculator and paced virtual chamber, teaching and UI |
| 17 | simfus (fn-code) | https://github.com/fn-code/simfus | README | JavaScript (inferred) | no date | MIT | none | Hospital app that counts drips with Arduino, no model |
| 18 | e21-3yp-Smart-IV (cepdnaclk) | https://github.com/cepdnaclk/e21-3yp-Smart-IV | README | C++, Rust, TypeScript | no date (184 commits) | MIT (badge; LICENSE not in listing) | quantitative results absent; "Validated" labels without numbers | Closed-loop clamp retrofit for gravity sets, PID on drop rate, no fluid model |
| 19 | Simulated Smart IV Drip (AksharaSiddharthan) | https://github.com/AksharaSiddharthan/Smart_IV_Drip_IoT-system-ML-simulation | README (page showed title only) | Python (inferred) | no date | none | none | Not determined, one file |
| 20 | DripOMeter (HardwareX 2022; OSF) | https://doi.org/10.1016/j.ohx.2022.e00345 ; https://doi.org/10.17605/OSF.IO/DYCMS | full article via PMC (PMC9418544) | C/firmware, CAD | published 09.08.2022; OSF modified 01.06.2025 (API) | CERN-OHL-W | qualitative only ("in close match") | Open drop counter hardware, not a simulator |
| 21 | Open-Drip-Sensor (GitLab Ultra_Mej) | https://gitlab.com/Ultra_Mej/The_open_drip_sensor | project summary | not stated | created 29.09.2022 | not stated | none | Open drop-rate counter prototype |
| 22 | Spigner et al., "The Accuracy and Precision of Gravity-Driven Infusions" (figshare record) | https://tandf.figshare.com/articles/journal_contribution/The_Accuracy_and_Precision_of_Gravity-Driven_Infusions/34904954 ; DOI 10.6084/m9.figshare.34904954.v2 | abstract via figshare API; supplementary docx read in full | n/a | 17.11.2026 | CC BY 4.0 | this is the measurement study itself (lab, 55 paramedics) | Measurement data (aggregate only) |
| 23 | IEEE DataPort, IV drop detection image dataset | https://ieee-dataport.org/documents/image-dataset-intravenous-iv-drop-detection-dual-annotations-bounding-box-and-heatmap | full page | n/a | not shown | not shown | n/a | Image dataset for drop detection, no flow ground truth |
| 24 | Pharmacolibrary (Modelica, Kulhanek et al.) | Modelica proceedings: https://ecp.ep.liu.se/index.php/modelica/article/download/1292/1106/1555 (PDF downloaded and read) | full paper (pdftotext) | Modelica | conference paper, year per search snippet 2025 (not confirmed in text read) | free library (per abstract) | "showcased with gentamicin, midazolam, and fentanyl case studies" | PK/PD/PBPK library, no infusion line |
| 25 | COMSOL "Drug Delivery System" (application 10278) | https://www.comsol.com/model/drug-delivery-system-10278 | full page | COMSOL | © 2026 footer, no model date | download (not inspected) | none stated | Droplet moving in a capillary with membrane drug release, not gravity drip |
| 26 | SimScale project "Drop formation" (ajavadi) | https://www.simscale.com/projects/ajavadi/drop_formation/ | full page | SimScale | no dates | none stated | none | Public two-phase project, not documented, toy-level |
| 28 | iv-drip-rate (MayurVirkar) | https://github.com/MayurVirkar/iv-drip-rate | API description only | TypeScript | pushed 01.09.2026 | none | none | Camera-based drops/min app, UI |
| 29 | Real-Time IV Drop Chamber Monitor (HadeedJalani) | https://github.com/HadeedJalani/Real-Time-IV-Drop-Chamber-Monitor | API description only | Python | pushed 26.08.2026 | MIT | none in description | Vision drop counter, UI |
| 30 | GitHub Gluflex/iv-drip-chamber-cad | https://github.com/Gluflex/iv-drip-chamber-cad | API description only | GLSL/CAD | pushed 13.10.2026 | CC0 | n/a | Project's own CAD, excluded from prior art |

Not opened in full (see section 4): SimVS, IvDrop, Sartorius pump-testing, Infusion Advisor and the other vendor trainers, OSF infusion-pump projects, and the Zenodo drip and pump records listed below.

---

## 3. Findings per source, with quotes

### 3.1 Aldred gravity-fed model (row 1), read directly from the downloaded files

Files (local copies, not committed): `zenodo_24108822/compute.py` (9,052 bytes) and `results.json`. Record: https://zenodo.org/records/24108822. Title: "Gravity-Fed Intravenous Infusion Without Pumps, Made Accurate: An Error Budget for the Standard Drip Set and a Constant-Head Mariotte Insert Design". Author on record: William Alexander Aldred. Published 10.11.2026, version v1, CC BY 4.0, DOI 10.5281/zenodo.24108822. The record says "Computations and drafting were performed with 'Dave, an AI research system.'" and the abstract says "simulated, not measured".

What the code does (read from compute.py, lines 1 to 10): "Physics: laminar resistance model. Flow Q = (rho*g*h - P_ven) / R, where R lumps tubing, drip orifice, clamp and cannula (Hagen-Poiseuille scaling: R proportional to viscosity mu). The clamp is set once, at the start, to the prescribed rate under nominal conditions; thereafter Q drifts with head h(t), mu(T) and P_ven."

Inputs, all hard-coded with no source in the file: 1000 mL bag, 125 mL/h, 20 degrees C, venous 10 mmHg, head 1.00 m, bag level fall 0.18 m over 1000 mL, Mariotte constant-head fraction 93%, drop-factor volume band 7% (macro) and 4% (micro), and a parts-cost list in USD.

Checks I made by hand from the code's formulas (not by running it): the head sensitivity at 0.82 m gives -20.8%; venous 15 mmHg gives -7.8%; the standard-set RSS of the five terms (10.8, 12.5, 7.8, 11.6, 7.0) gives 22.7%. These match results.json. The code arithmetic is internally consistent.

Limitations that matter for our question:
- One lumped resistance R. There is no drip chamber dynamics (drop formation, drop volume as a function of rate and surface tension), no tubing or syringe compliance, no transient, and no transport lag or dead volume. The model's delivered rate is instantaneous.
- The drop-factor band (7% and 4%) is an assumed input from the code comment ("Modelled band"), with no citation.
- The temperature term scales all of R with viscosity. This is plausible for laminar flow (Reynolds number about 14 at 125 mL/h in 3 mm tubing, as the code reports), but it assumes that the clamp and cannula are viscous in the same way.
- The bag level fall (0.18 m) and the venous pressure are inputs, not measured values.
- The error budget adds terms as RSS and as a worst-case sum. The independence assumption behind the RSS is not tested.
- No validation against measurements. The paper's own text says so.

Use: the equations are a clear, short reference for head decay plus viscosity effects. They are not evidence of the size of the error in a real set.

### 3.2 US9764087B2 (row 3), patent

Source: https://patents.google.com/patent/US9764087B2/en (read through WebFetch, first 100,000 of 266,033 characters). Title "Prediction, visualization, and control of drug delivery by infusion pumps". Priority 23.11.2011, filed 20.11.2012, granted 19.09.2017. Google Patents lists General Hospital Corp (with St. Elizabeth's Medical Center) as assignee, noting the data may be inaccurate. Abstract and claims were not in the text read.

Relevant as returned: "the mixed flow is modeled using a Taylor dispersion equation that includes parameters for radial diffusion, axial diffusion, and laminar flow." The description covers dead volume in the fluid path, including tubing and catheters. A drip chamber is not mentioned in the part read.

This is a patent. It has no code. It is the most direct prior art found for the drug-transport-in-line part of the problem, and it should be read in full by the literature and patent stream.

### 3.3 ZHAW project (row 4)

Source: https://www.zhaw.ch/de/engineering/institute-zentren/icp/multiphysik-modellierung/openfoam/simulation-based-calibration-of-infusion-systems (full page read; the body is short and the rest is navigation). As returned: "By means of a simulation model, the fluid dynamic behavior of the pump and infusion system shall be modeled." The text mentions "detailed CFD simulations including fluid-structure coupling" and a flow model "validated by means of specific experiments". It names no code, release, dates or results. Breadcrumb mentions OpenFOAM. Status: planned.

### 3.4 Duan and Tang 2021 CFD of infusion bag (row 5)

Source: https://www.techscience.com/fdmp/v17n6/44455/html (full page read). Title "Experimental and Numerical Analysis of the Relationship between Pressure and Drip Rate in a Vertical Polypropylene Infusion Bag". Authors Weiwei Duan and Lingfeng Tang, Anhui Polytechnic University. Received 20.04.2021, accepted 13.07.2021. The CFD is a steady, laminar VOF gas-liquid model of a 250 mL bag built in FLUENT. As returned: "Numerical simulations have been performed to determine the best gas-liquid volume ratio." The paper says the aim is "to compare with the experimental data and to verify the reliability of the simulation", but the text read contains no such comparison. No code or repository is given. Relevant to bag-side gas and head behaviour only.

### 3.5 MathWorks Infusion-Pump (rows 6 and 7)

README at https://github.com/mathworks/Infusion-Pump and File Exchange page https://au.mathworks.com/matlabcentral/fileexchange/121303-infusion-pump (both read through WebFetch). README opening, as returned: "Infusion pump is a medical device used to deliver fluids (medication or nutrients) into a patient's body" (continuing "in a controlled manner"). Model: a syringe as reservoir, a DC motor moving the plunger, a plant model (motor and drive), a controller model (motor control, occlusion detection on line resistance, supervisory logic) and a top-level command generator. Products named: Simulink, Stateflow, Simscape, Model Advisor, Simulink Test and Simulink Coverage. Simscape Fluids is not named. No fluid flow model is described. Tests described (unit, baseline, SIL/PIL) but no results. The File Exchange page shows version 1.0.0 published 14.10.2026, while the README copyright line reads 2022. README file name is inconsistent (InfusionPump.prj versus InfusionPumpProject.prj). Class: MBD example. Not a line model.

### 3.6 Infusion Profiler, Pelotas (row 8)

Source: https://wp.ufpel.edu.br/iddop/ (full page read). As returned: "a software developed in Python to generate operational profiles of gravitational and electromechanical intravenous drug delivery." Input is flow rate and infusion volume; output is one sample per second in CSV. No drip chamber, tubing or dead volume is mentioned. No licence, no validation, no update date. The page says the tool avoids "the high time required for actual infusion measurements". Download page not opened. Class: profile generator, no physics stated.

### 3.7 DripOMeter (row 20)

Source: PMC9418544, read through https://pmc.ncbi.nlm.nih.gov/articles/PMC9418544/. HardwareX 12:e00345, received 29.04.2022, published 09.08.2022. Optical drop detector (LED and LDR across the drip chamber) with an Arduino Pro Mini. Design files on OSF (DOI 10.17605/OSF.IO/DYCMS), bill of materials at https://osf.io/bnwex/. Licence CERN-OHL-W. Validation reported only qualitatively: "in close match with the DripOMeter estimated volume" (weight-based and graduated cylinder volumes, 30 gtt/min, 50 mL, 20 gtt/mL). In a preliminary clinical report, a set rate of 25 gtt/min gave "the rate measured from DripOMeter was in the range of 22–26 gtt/min". The article also cites a commercial device claim of 99% accuracy, which is for another product. This is a device, not a simulator, but it is the cheapest open instrument for building a drop-count reference.

### 3.8 Spigner et al. gravity-driven infusion accuracy (row 22)

Source: https://tandf.figshare.com/articles/journal_contribution/The_Accuracy_and_Precision_of_Gravity-Driven_Infusions/34904954 (figshare API metadata and abstract; the HTML page returned 403). DOI 10.6084/m9.figshare.34904954.v2, published 17.11.2026, CC BY 4.0. Authors: Michael F. Spigner, Christopher Shank, Michael Horowitz, Mikko Sayre, Michael Lohmeier, Craig Tschautscher, Manish N. Shah, Megan Gussick. Design (abstract as returned): 55 paramedics each set nine drip rates on a standardised gravity set in a controlled laboratory. Volumetric measurements (delivered fluid) and visual measurements (drip rate) were compared. Quotes from the abstract: "Overall inaccuracy ranged from −45.3% (95%CI, −52.7% to −36.8%) to 5.8% (95%CI, −8.5% to 22.3%)." and "Human inaccuracy ranged from −38.8% (95%CI, −46.0% to −30.8%) to 44.1% (95%CI, 27.1% to 63.4%)."

Attached: one supplementary file, ipec_a_2757796_sm1400.docx (123,645 bytes, local copy `ipec_supplement_sm1400.docx`, not committed). It contains aggregate tables only: mean drips and mean estimated quantization error per targeted rate, for example "1 gtt/3 s: 126 (115 to 138) drips; 0.83 (0.76 to 0.90) %" and "3 gtt/1 s: 549 (483 to 624); 0.21 (0.16 to 0.25) %". Supplementary File A describes outlier exclusion ("a 3.5-fold difference between log visual and log volumetric error"). No raw per-trial volumes. Usable as a published benchmark of human-driven and gravimetric error, not as a line-model validation set.

### 3.9 Pharmacolibrary, Modelica (row 24)

Source: https://ecp.ep.liu.se/index.php/modelica/article/download/1292/1106/1555, PDF downloaded as a local copy (`modelica2025_liu_1292.pdf`, not committed), text extracted to `modelica_1292.txt` (local, not committed). Paper title "Pharmacolibrary - Free Library to Model Pharmacology" (Kulhanek and co-authors). Abstract: "We introduce Pharmacolibrary, a free Modelica library offering standardized acausal components for pharmacokinetics, pharmacodynamics, toxicokinetics/toxicodynamics and pharmacogenomics". Case studies are gentamicin, midazolam and fentanyl. The paper does not describe an infusion line, catheter or tubing component. The paper names Physiolibrary, Biochem and Chemical only as related libraries; the search snippet that called the paper a Physiolibrary paper was wrong. Physiolibrary itself was not opened.

### 3.10 COMSOL and SimScale (rows 25 and 26)

COMSOL application 10278 (https://www.comsol.com/model/drug-delivery-system-10278): a fixed-volume droplet moving along a capillary past a membrane that releases drug, with contact angle change and a constant drug flux on the wall (paraphrase of the page). Not gravity drip, not drop detachment, not a line. Downloadable; file contents not inspected. No validation.

SimScale "Drop formation" by ajavadi (https://www.simscale.com/projects/ajavadi/drop_formation/): description "Two Phase Flow, Water Drop Formation in Air". No solver, no nozzle or gravity detail, no date, no validation.

### 3.11 Python and JavaScript apps and models (rows 9 to 19, 28 to 29)

- opentiva (row 9): PK/PD target-controlled infusion. README (as returned): "simulates target controlled infusions by using mathematical models". The page does not mention tubing, dead volume or drip chambers. 62 commits, 6 stars, MIT. Out of boundary.
- PyTCI and python-anesthesia-simulator (rows 10 and 11): PK/PD only.
- Camiastrada discrete-event pump logic (row 12): "This project implements a discrete-event simulation environment based on the formal DEVS methodology, using the xDEVS engine." Logic and alarm model with flow sensors as inputs. No fluid. No licence.
- chortingg test rig (row 13): physical Arduino bench rig, not a model.
- francisconatale (row 14): repo "About" text only: "a repository dedicated to a continuous system simulation". No physics described.
- DripSense (row 15): "DripSense is a web app for watching an IV drip." It counts drops from video and plays a sound per drop. No volume model.
- Fluid Cadence (row 16): "A free training aid for IV drip-rate practice in EMS and nursing education". Calculates gtt/min and shows a paced virtual chamber. It says it does not sense fluid or detect occlusion. AGPL-3.0 software.
- simfus (row 17): "this application is a hospital application to detect infusion drip of patient, which integrate with Arduino microcontroller". MIT. No model.
- e21-3yp-Smart-IV (row 18): "Automates standard gravity IVs with precise closed-loop stepper motor control." An IR sensor counts drops and a PID controller drives a stepper that squeezes the clamp. The page summary (WebFetch) says no explicit fluid model is described. "Predictive" volume is subtraction. The testing table marks sensor accuracy and stepper precision "Validated" without numbers. Nearest open system to a plug-in device model for our project, by function (clip-on drop sensor plus clamp control), though it is not a simulator.
- AksharaSiddharthan (row 19): one Python file, contents not shown.
- MayurVirkar, HadeedJalani (rows 28 and 29): camera-based drops-per-minute apps; API descriptions only.

### 3.12 Datasets and catalogues (APIs)

- Zenodo drip and pump records (API): several device or clinical papers (for example "IV DRIP MONITORING AND ALARM SYSTEM", record 23279166; "Real-Time IV Bag Monitoring Using ESP32", record 20793839; "Development of a Syringe Infusion Pump", record 10401078). Not opened; they are device papers by title.
- Zenodo "Reproducibility Package for: Analysis of Infusion Pump Failure Modes..." (record 24891464): failure-mode statistics, not hydraulic.
- Dryad "infusion pump" search: five unrelated datasets (none on infusion hydraulics).
- OSF "infusion" title search: 50 results, mostly clinical; device projects such as "Design Of Infusion Device Analyzer Displaying TFT Chart" (osf.io/an8f2) and "Open-source closed-loop liquid drug infusion pump for long-term therapies" (osf.io/q4sp3, page showed only "OSF" when fetched, so not read).
- npm: 6,487 hits for "infusion simulator" and 2,123 for "iv drip infusion", all unrelated (UI frameworks, Apple simulators, crypto). No infusion line package.
- PyPI: opentiva, PyTCI, infupy (syringe pump control, "for testing and simulation purposes only" per snippet, ISC licence, 2022.1.11), python-anesthesia-simulator. No line model.
- GitLab: 39 "infusion" hits, none relevant except The_open_drip_sensor. A "SecPump" wireless infusion-pump security workbench (2021) is a security test bench.
- GitHub (API, 6 queries): the only relevant hits are those in section 2. The "gravity infusion" query surfaced several Arduino or ESP32 adaptive gravity infusion monitor projects (for example Lasan-Perera/adaptive-gravity-based-infusion-pump, C++, no licence, pushed 29.12.2025; wnguyen36/IIIV, MIT, a hackathon failure-mode classifier). None was opened.

---

## 4. Leads not opened

Not reached or only a snippet or API title:
- Europe PMC full text of Konings, Snijder, Radermacher, Timmerman 2017, multi-infusion dead-volume paper (PMC5240402; metadata read via Europe PMC search; fullTextXML returned HTTP 503 twice). The DOI 10.1186/s12938-016-0309-4 (BioMedical Engineering OnLine, cited in search results as a Snijder et al. dead-volume paper) resolves in Europe PMC to Konings, Snijder, Radermacher and Timmerman (2017), PMC5240402, "Analytical method for calculation of deviations from intended dosages during multi-infusion". Springer returned an identity-provider redirect and the full text was not read, so the code availability statement is not checked. Literature stream should check.
- Sartorius pump-testing page (https://www.sartorius.com/en/applications/applied-industries/medical-devices/pump-testing-solutions): HTTP 429 then 403. Vendor claim for gravimetric balance software (AAMI TIR 101) is snippet only.
- SimVS IV pump simulator (https://www.healthysimulation.com/simvs-iv-pump-simulator/): HTTP 403. Snippet: a commercial web-based virtual pump for learners, teaching, not free.
- IvDrop app (appadvice.com page): host did not resolve. Snippet: free calculator with a virtual drip chamber.
- Noosim IV pump simulator (https://noosim-site.pages.dev/ivpump.html) and UPenn Generic Infusion Pump (https://rtg.cis.upenn.edu/gip-UPenn): hosts did not resolve.
- MeDD II calibration guide (https://zenodo.org/records/5207956/files/MeDD_II_Calibration-Guide-Infusion-Pumps_05_2021.pdf): snippet says it covers gravimetric pump calibration; a guide, not data.
- Newcastle weighing-sensor peristaltic pump paper (Figshare, 10.05.2025, closed-loop infusion monitoring): title only.
- Zenodo "Intravenous (IV) Drip Rate Controlling and Monitoring for Risk-Free IV Delivery" (record 18660074) and "Gravity-Fed..." related records: title only.
- Zenodo "IV DRIP MONITORING AND ALARM SYSTEM" (23279166), "Real-Time IV Bag Monitoring Using ESP32" (20793839), "Development of a Syringe Infusion Pump" (10401078): titles only.
- CRAN linpk (PK linear models, v1.1.2, last published 04.12.2022 per snippet): PK only, out of boundary. CRAN page not opened.
- GitHub PK tools with API metadata only: simtiva (TCI/TIVA web app, GPL-3.0, pushed 16.09.2026), DMEPUMP (xeonfusion, TCI algorithm), Annie-freitas PKPD-IV-Infusion-Simulation (MATLAB), JFrusher/Medtech (anaesthesia PK/PD optimiser), Semicon-Amsha/QNX-HIL-infusion-pump (MIT, HIL, STM32), dosekeeper, twinlane, SafeDose, infusionguard (QNX software-safety teaching projects, API descriptions only; SafeDose states "Engineering simulation, not a medical device").
- Bhargav12-surya Smart-Biomedical-Infusion-of-Control-System (MATLAB, API description says it "monitors flow and pressure and safely controls a pump" and "includes simulation"): not opened; worth one look.
- madhwan23/smart-infusion-device (Arduino and Python simulation of bottle replacement): API only.
- Gravity-based infusion monitor papers and tools in the Figshare and Zenodo lists (for example "A Novel and Self-Calibrating Weighing Sensor with Intelligent Peristaltic Pump Control for Real-Time Closed-Loop Infusion Monitoring in IoT-Enabled Sustainable Medical Devices", Figshare 29016566): titles only.
- IEEE DataPort "design fabrication and testing internet connected intravenous drip monitoring platform": title only.
- Physiolibrary (Modelica library): not opened.
- Modelica Standard Library Fluid, and any Dymola infusion library: not searched directly.
- COMSOL application gallery index for drip or drop-formation models: searched only through the web search engine.
- The Wolfram Library Archive item 9635 (surfaced in a search for gravity-infusion models) and the Simon 2011 gravity-fed flow model: not opened (second is literature stream).
- The Physiolibrary and Pharmacolibrary GitHub mirrors: not checked.
- The Infusion Profiler download page (https://wp.ufpel.edu.br/iddop/donwload/): not opened.
- The OSF DripOMeter bill-of-materials page (https://osf.io/bnwex/): not opened.
- Dripito project's own repositories (excluded, see section 1).

---

## 5. What I looked for and did not find

Search terms and sources (all 21.12.2026, public, no logins, no personal data in queries):

Web search (standard mode): "github infusion simulator IV infusion line simulation drip chamber model"; "gravity infusion model drip chamber simulation dead volume software"; "Modelica intravenous infusion line model Physiolibrary drug delivery tubing"; "MathWorks File Exchange infusion pump simulink model IV drip"; "zenodo dataset infusion flow rate gravimetric drip chamber drop counting measurements"; "infusion line dead volume calculator drug delivery lag time tool"; "site:github.com infusion pump simulation model python"; "site:github.com syringe pump compliance tubing simulation model"; "site:github.com drip chamber drop formation simulation"; "site:pypi.org infusion simulation"; "COMSOL application gallery intravenous infusion drop formation"; "OpenFOAM or ANSYS tutorial intravenous drip chamber two-phase flow drop"; "infusion pump digital twin simulation test bench hardware-in-the-loop commercial"; "IV pump test bench simulator infusion set flow accuracy tester gravimetric product"; "Simscape infusion set fluid network syringe pump example MathWorks"; "OpenModelica or Dymola library infusion catheter fluid model drug transport"; "nursing education IV drip rate simulator web app gtt/min calculator university hosted"; "figshare OR osf OR dryad dataset intravenous infusion pump flow measurement compliance tubing"; "DripOMeter open-source opto-electronic IV infusion monitoring github repository"; "CRAN R package infusion pharmacokinetic simulation intravenous line"; "npm OR julia package intravenous infusion simulator drug delivery dead volume"; "Mendeley Data dataset drip chamber drops per mL infusion set measurement"; "gitlab infusion line hydraulic model open source medical device simulation"; "virtual IV pump simulation software training app infusion pump simulator download".

Catalogue APIs (local scripts `catalogue_query.py` and `catalogue_query2.py`, not committed; raw JSON among the local downloads, not committed): GitHub repository search for "infusion simulation", "intravenous infusion model", "drip chamber", "infusion pump simulation", "infusion line tubing", "syringe pump compliance", "gravity infusion", "infusion dead volume", "IV drip simulation", "drop counter infusion", "iv line flow model" (last one hit the rate limit); GitLab project search for "infusion" and "drip chamber"; Zenodo search for "infusion pump flow", "drip chamber", "intravenous infusion simulation", "IV drip", "gravity infusion", "infusion pump" (size limited to 25); Figshare article search for "infusion pump flow" and "drip chamber"; OSF node title search for "infusion"; Dryad search for "infusion pump"; npm search for "infusion simulator" and "iv drip infusion"; PyPI JSON for opentiva, infupy, PyTCI, python-anesthesia-simulator, and two guessed names (infusion-simulator, drip-chamber), both 404.

Not found, or not searched:
- No GitHub or GitLab repository for a drip-chamber or gravity-line hydraulic simulator that includes drop formation, tubing or dead volume. "dead volume" GitHub search returned zero results; "syringe pump compliance" returned zero results; "iv line flow model" hit the rate limit.
- No Zenodo, Figshare, OSF or Dryad dataset with gravimetric or drop-volume ground truth for gravity sets. The one human-factors measurement study (row 22) has aggregate supplements only.
- No MathWorks File Exchange or Simscape Fluids model of a gravity IV set. The File Exchange search page returned HTTP 404 and could not be read. The one infusion model (row 7) is a syringe pump.
- No Modelica or Dymola infusion-line library found in searches. Physiolibrary and Modelica Standard Library Fluid were not checked in depth.
- No COMSOL gallery model of a drip chamber or gravity drop. The closest COMSOL models are a droplet in a capillary (row 25) and a T-junction droplet breakup example (named in search results, not opened).
- No OpenFOAM or ANSYS case for an IV drip chamber. Search hits were generic VOF tutorials (Fluent droplet in air chamber; OpenFOAM damBreak variant) and were not opened.
- No Julia package search was run beyond one combined query, and no Julia General registry search. Treat Julia as not searched.
- No hosted university calculator or simulator for gtt/min found beyond tutorials, a Michigan State dissertation on computer-assisted instruction (snippet only) and the Fluid Cadence app.
- No commercial infusion-line or drip-chamber simulator. Commercial items found: SimVS (teaching, web), ambIT and Invia Liberty pump trainers (vendor apps), Infusion Advisor IQ (vendor app), Siemens and Ansys marketing white papers (claims not verified), Sartorius gravimetric balances (page not read).
- Siemens claim of up to 80% reduction in prototyping (snippet, not verified, marketing).

Verification done in this stream: the Aldred code and results were read in full; the head and venous sensitivities and the RSS value were recomputed by hand from the formulas and match results.json; the Pharmacolibrary PDF was extracted and grepped for infusion, catheter, tubing and drip terms (none found in the body except the word "intravenous" in drug case studies); the figshare supplement was extracted in full. Nothing was run from the downloads folder.

Downloaded files (local copies, not committed): `zenodo_24108822/compute.py`, `zenodo_24108822/results.json`, `ipec_supplement_sm1400.docx`, `modelica2025_liu_1292.pdf`, `api_figshare_34904954.json`, plus the catalogue JSON responses (`api_*.json`, `api2_*.json`). These are untrusted data.

No git commands were run. No write to the project owner's private notes, the private Dripito project folder (`dripito-v3/`), the Rev-B repository or the read-only iv-drip-chamber-cad folder. No account, form or outbound message. No personal data in any query: the search and API strings use only generic terms.
