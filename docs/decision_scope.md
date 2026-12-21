# Scope decision

Taken 21.12.2026 at about 01:15 by the agent that led the build, without the project owner, as the brief asked. Evidence: the research
notes in `research/notes/` (streams A, B, C1, C2, D, E1, E2, L, S), summarised
in `research/prior_art.md`. Read levels (full text, abstract only, search
snippet) are stated there per source. The note of stream A calls itself final at about 01:20, so the decision may
have used an earlier version of it. The wording below was corrected on 21.12.2026 after the check in
a check of every statement against the notes (see the last section; summarised in `docs/review_findings.md`,
check X).

## The decision in one paragraph

Build the gravity line as a whole, from bag to vein, with drug transport, sourced uncertainty, a virtual patient
and a device plug-in. Do not build a multi-infusion pump model: published models for that part exist, partly validated on the bench
(Konings 2017 against bench; SMART qualitatively, error metrics in a supplement that was not opened; Palazzo 2026
so far only against an analytical solution, a bench campaign is underway), and other groups are working on it. Reuse the published transport physics instead of inventing new physics, and
keep one minimal pump source (an ideal flow source) only because the transport validation data that exists is
pump-driven. This is the second option of the brief ("partial models exist in papers but no usable whole"), cut
down to where the gap is.

## Why (each point with its evidence)

1. **No tool covers the gravity chain.** The literature stream (A) and the repository sweep (S) found no model or
   software that couples gravity hydraulics (bag head, drip chamber, roller clamp, venous pressure) with drug
   transport to the cannula. The closest items:
   - Simon et al. 2011: gravity flow with bag head and tube creep, bench r = 0.987, flow only, paywalled
     (abstract only).
   - Mazzara 2022 (full text): 177Lu-DOTATATE infusion by the gravity method; the model residual activity
     differed by 29 % from 33 procedures. The drip rate is an input, and the authors state that the influence of
     blood pressure "was not modeled".
   - Lienhardt 2026: the gravity model extended to pump-assisted infusion, validated on 28 patients (pump arm
     per stream D), mean deviation 16 %. The 16 % is therefore not a gravity-line figure. Stream A lists this
     paper as full text, streams D and C2 as abstract and method headings. The notes do not say whether it has a
     venous pressure term. No clamp model was found in either paper.
   - A Zenodo record of 10.11.2026 (Aldred): one laminar resistance, no drip chamber, no dead volume, no drug,
     "simulated, not measured" (code read in full).
   - Han and Lee 2023: steady Bernoulli calculation, no measurements (see point 6).
2. **The pump and multi-infusion side is covered.** SMART (Chandran Suja et al. 2025, full text): 1D
   advection-dispersion network model, checked against bench spectrophotometry and OpenFOAM. Konings et al. 2017
   and EURAMET MeDD II (full text): analytic model with dead volume, syringe compliance and Poiseuille profile;
   the delay time scatter against bench is 16.2 s SD, which Konings gives as 14 % of the total range of
   variations (about 2 % of the 800 s delay per
   `research/data/konings_2017_fig11/README.md`; the abstract calls it a
   14 % standard deviation). MeDD II includes air bubbles and viscosity; the Konings 2023 air bubble and
   non-return valve papers were read as abstracts only, and the valve work is CFD, so no validated check valve
   extension of the analytic model is shown. A bedside tool exists (Gevers 2024). Palazzo et al. 2026: neonatal
   multi-infusion tool with a GUI. None of the three had usable code in what was read (SMART: no code
   statement and a patent application; Konings and Gevers tools not published; Palazzo Zenodo files restricted).
   Stream C1 mentions a public MATLAB repository once for SMART and once for the related Detry 2025 work; this
   conflict is unresolved, and "no code statement" is not proof that no code exists. Rebuilding them tonight would
   add little. For some of them the validation papers (Lovich, Peterfreund) were paywalled and read as abstracts
   only; the SMART data are said to be in a supplement and the MeDD II data on Zenodo, neither opened (the Zenodo
   API returned HTTP 403), and Konings 2017 and Doesburg 2020 are open access.
3. **The problem is real, and much of it may be handling.** Residual drug in unflushed lines: 2 % to 33 % of the
   dose for 39 antimicrobials (Bolla 2020, calculated from measured residual volumes for adult dose scenarios),
   74 % of sets found unflushed (Cooper 2018, abstract only). Gravity rate error: for the majority of flow rates
   and set types, fewer than 15 % of 509 observations in 86 adult ward patients were within 10 % of the intended
   drop rate (Crass 1985, abstract only); nurses re-adjusted, so the error in cumulative volume was smaller than
   the error in rate. Drop volume differs
   from nominal by -5 % to +8 % for 20 gtt/mL sets and down to -17 % for 60 gtt/mL sets depending on rate
   (Horiuchi 2020). Roller clamp flow falls 14 % to 20 % between minute 5 and minute 50 and keeps falling for
   hours (Donders 2021, curves extracted). Consequence for the build: handling steps (flush or not, how the rate
   is set and rechecked, priming, bag overfill) are model inputs with their own uncertainty, and the ranking of
   causes must be allowed to show whether practice dominates physics. That handling dominates is stream B's own
   reading; no paper reports the share of total dose error that is human or organisational rather than physical
   (nearest items, abstracts only: "Imprecision was primarily driven by human factors", and a policy change cut
   line residue from 85 % to 27 %). This weakens the claim that most of the problem is handling, but not the
   reason to model the handling steps as inputs.
4. **Users.** A stated need for better knowledge of the dose in the line exists among metrologists (EURAMET MeDD
   II, full text: a metrological infrastructure was needed to give device manufacturers "reliable information on
   the actual dose at the point of entry in the patient"; stream D reads this as a need for models in general),
   clinical physicists and neonatal researchers (Sherwin 2014, Krysiak 2024, abstracts only), all for pump setups. For gravity sets no source asks for a simulator. The plausible users
   are developers and evaluators of gravity drip monitors and controllers: the studies read for such devices
   measured outlet volume (DripOMeter; Tomobi 2024, which tested the DripAssist, whose two earlier accuracy
   studies were not opened), except Park 2025, which measured infusion time of a full bag in 59 patients, at
   rates mostly above 150 mL/h. ISO 28620 excludes gravity-only devices. The authors of a FDA-cleared
   drop-imaging gravity controller (K242693, cleared 01.03.2024 per the authors, funded by the manufacturer; no
   note searched for other cleared devices) write that "Regulatory evaluation standards may require updating for
   this class of infusion device" (Butterfield and Sims, dated 2026 in stream A and 2025 in stream D). That is a
   plausible need, not a stated one, and the report says so.
5. **Validation data decides the first configurations.**
   - Gravity hydraulics and creep: Donders 2021 (TU Delft thesis, curves extracted from the PDF vector graphics).
   - Drop volume against rate: Horiuchi 2020 (full text, water only, 25 to 500 mL/h, two nozzle brands; the values
     exist only as typed numbers in stream B, no extracted data file yet), Leetang 2013, Oh 2025.
   - Drops counted at the chamber against mass at the line outlet: the Rev-B bench data. They are the only paired
     per-drop data found; other studies pair drop rate and volume only as summaries (Oh 2025 Table 2, Sakai 2024).
     Rev-B has an unknown clock offset of tens of seconds between the two records, a tare error in run V_50_02 and
     UART gaps in three runs, so the corrected files in
     `research/data/revb_bench/` must be used.
   - Viscosity: Ko 2022.
   - Drug transport and flushing: Doesburg 2020 (flush volume to clear a 2 m line, table values), pump-driven.
   - Not found in this search: a measured drug time course for a gravity line with drug in the bag (abstract-level
     studies of gravity sets exist: Hutton and Thornberry 1986, Nahata 1981, Ford 2003, but their data were not
     accessible), measured compliance of a gravity set, 24G pressure-flow at low flow, numbers for posture and
     back pressure effects (studies exist, Carleton 1991 and Pierce 2013, but the numbers were not obtained).
   So the hydraulic and drop parts can be validated against measurements, the transport part only against a
   pump-driven flush dataset and analytic limits, and the virtual patient mostly not at all. The report states
   this split.
6. **Corrections to earlier material that came out of the search.** Han and Lee 2023, cited in
   `dripito-v3/research/hydraulics_findings.md` section 3.3 as "Measured with a set and a bag",
   is model output, not a measurement. It is not used as validation data here.

## Configurations

1. **Dripito case (first, must work):** flexible bag 100 to 500 mL with drug, 20 gtt/mL set (tubing inner
   diameter not found for any gravity set in the notes; 3.0 mm is the inner diameter of the Volumed set in the
   Donders thesis, to be treated as an estimate), roller clamp or pinch valve, 24G cannula, child, 5 to 250 mL/h.
2. **Thesis bench (for validation):** Volumed set, 1.87 m head, water, free outlet, roller clamp or pincher
   (Donders 2021).
3. **Rev-B bench (for validation):** 20 gtt/mL set, water, free-drip outlet on a balance.
4. **Ideal flow source into a single tube (for transport validation only):** Doesburg 2020 flush experiment.

## What was dropped, and why

- Multi-infusion manifolds, syringe compliance, pump start-up: covered by SMART, Konings and MeDD II, Palazzo.
- Pharmacokinetics: outside the boundary set by the brief.
- 3D drop formation: the drop model is empirical (measured drop volume against rate), because data exist for
  water at 25 to 500 mL/h (Horiuchi 2020) and 10 to 250 mL/h (Leetang 2013); none were found below 10 mL/h, and
  none with numbers for drug solutions (Owen-Falkenberg 1984, abstract: up to 37 % drop volume error with one
  drug solution). That a CFD drop would not change the delivered dose is an assumption that no note supports.
  This weakens the reason, not the choice.
- A detailed infiltration model: in-line pressure did not separate infiltrated (n=20) from non-infiltrated (n=22)
  infants under 12 months (Phelps 1990, abstract only; the abstract as read does not state how the infusions were
  driven), so only a simple tissue back-pressure event is offered, labelled estimate.

## What survives from the brief by name

- Virtual patient disturbances (arm and patient movement, venous pressure events, cuff, bag and stand events,
  temperature), each with a source or the label estimate. Most magnitudes for children are estimates, because the
  search found no measured venous pressure during crying or cough in children. Studies of posture and gravity drip
  rate exist (Carleton 1991 in 20 adult volunteers, abstract only; the Atanda 2023 review, full text), but no
  numbers were obtained and no measurement in children was found.
- The device plug-in with at least two devices (none, closed-loop drop-rate controller), and the adapter for the
  Dripito v3 firmware if time allows.

## A better gap?

The brief allows a change of direction if a better gap shows up. Two candidates were considered and folded in
without changing the plan:

- **A standard test for gravity monitors and controllers.** No standard that covers them was found in this
  search, but only scope clauses and tables of contents could be read. ISO 28620 excludes gravity-only devices;
  IEC 60601-2-24:2012 scope covers volumetric infusion controllers (preview only); Leetang 2013 followed its
  clause 50.103 for drip-rate controllers; Butterfield and Sims tested a gravity device with AAMI TIR101 methods;
  ISO 8536-4 covers gravity sets (contents only). The full texts of TIR101 and IEC 60601-2-24 and the test text of
  ISO 8536-4 were not readable. This weakens the claim of a gap. The scenario set of the virtual patient, run with
  and without a device, is a first draft of such a test. This is kept as a framing of the device plug-in, not a
  new project.
- **Flush guidance for gravity sets.** The residual-volume literature read gives fractions lost but no dynamic
  model for a gravity set with a drip chamber. Related abstract-level work exists: Hutton and Thornberry 1986
  (laminar flow model of drug delivery via extension sets, tested by tracer studies, set with a drip chamber),
  Nahata 1981 (predicted against actual infusion times for a pediatric gravity set), and the mixing compartment
  models of Mazzara and Lienhardt. The simulator answers "how much flush recovers how much dose" as one of its
  outputs.

## Open risk

US 9,764,087 ("Prediction, visualization, and control of drug delivery by infusion pumps"; Google Patents lists
General Hospital Corp with St. Elizabeth's Medical Center as assignee and notes the data may be inaccurate;
status "Active" and expiry 20.11.2032 are a Google assumption, not verified by a lawyer). Its description, read
only in part, uses a Taylor dispersion line model. The abstract and claims were not read, so what the claims
cover is not known. A simulator is not a pump controller, but if a later Dripito controller used a line transport
model to steer delivery, this should be looked at by someone qualified. This is a flag, not an assessment.

## Corrections after the check (21.12.2026)

Source of the check: a working paper that is summarised in `docs/review_findings.md` (check X). Note keys A, B, C1,
C2, D, E1, E2, S, L are the files in `research/notes/` named
`A_existing_models.md`, `B_problem_size.md`, `C1_validation_tracer.md`, `C2_validation_gravity.md`,
`D_users_standards.md`, `E1_patient_disturbances.md`, `E2_hardware_parameters.md`, `S_software_sweep.md`,
`L_local_data.md`. The decision itself is unchanged. Corrections that weaken a stated reason are marked "weakens".

1. Header: timing and prior_art.md; old "taken at 01:15, evidence summarised in prior_art.md"; new: A may have been an earlier version, wording corrected after the check (A).
2. Decision paragraph: old "pump side exists in validated form, developed by better-equipped groups"; new "published models, partly bench-validated, other groups working on it" (A, C1, D).
3. Lienhardt: old "16 % mean deviation, gravity line, validated in patients" for both papers; new 16 % belongs to Lienhardt (pump arm), Mazzara reports 29 % residual activity difference over 33 procedures (A, D).
4. Mazzara and Lienhardt: old "no clamp, no venous pressure"; new Mazzara states blood pressure was not modeled, venous term in Lienhardt unknown, no clamp model found (A, D).
5. Konings: old "delay time within 14 % SD of bench"; new 16.2 s SD, 14 % of the total range of variations, about 2 % of the 800 s delay (A, `research/data/konings_2017_fig11/README.md`).
6. Air bubbles and check valves: old "extended to air bubbles and check valves"; new MeDD II has air bubbles and viscosity, the 2023 papers are abstract only, valve work is CFD (A, D).
7. Code: old "none of the three publishes usable code"; new none found in what was read, C1 conflict on a MATLAB repository unresolved (A, C1).
8. Paywall: old "validation data mostly paywalled"; new only some papers paywalled, SMART supplement and MeDD II Zenodo not opened; weakens the "mostly paywalled" part of the reason (A, C1).
9. Cooper: old "74 % of sets found unflushed"; new same figure marked abstract only (B).
10. Crass: old "fewer than 15 % within 10 %"; new adds "majority of flow rates and set types", 509 observations, 86 adult patients, nurses re-adjusted so volume error was smaller (B).
11. Handling: old "most of it is handling", "practice dominates physics"; new "much of it may be handling", B's own reading, no paper gives the share; weakens the claim, not the modelling of handling steps (B).
12. Needs: old "neonatal pharmacists", MeDD II quote as a need for line models; new neonatal researchers (abstracts only), the quote is a need of device manufacturers, read by D as a need for models in general (D).
13. Gravity monitors: old "validated at the set outlet only (DripOMeter, DripAssist study, Park 2025)"; new outlet volume for DripOMeter and Tomobi 2024, Park 2025 measured infusion time in 59 patients, rates mostly above 150 mL/h (D, C2).
14. FDA-cleared controller: old "the one FDA-cleared drop-imaging gravity controller", truncated quote; new "a" controller, no search for others, full quote "for this class of infusion device", year 2026 in A and 2025 in D (A, D).
15. Rev-B: old "the only paired data"; new only paired per-drop data found, other summary-level pairs exist, clock offset, tare error and UART gaps stated (L, C2, E1).
16. Horiuchi: old listed without caveat; new full text read, water only, 25 to 500 mL/h, values only typed in B, no extracted file (B).
17. Missing data: old "Not available anywhere: drug time course for gravity line"; new "Not found in this search", with Hutton and Thornberry 1986, Nahata 1981, Ford 2003 as abstract-level studies (C1, A, B).
18. Posture data: old "numbers for posture and back pressure effects" not available anywhere; new studies exist (Carleton 1991, Pierce 2013), numbers not obtained (C2, B).
19. Tubing: old "20 gtt/mL set (3.0 mm tubing)"; new inner diameter not found for a gravity set, 3.0 mm is the Volumed set in the Donders thesis, an estimate (E2, C2).
20. Drop model: old "because the data exist and a CFD drop would not change the delivered dose"; new data are water, 25 to 500 mL/h and 10 to 250 mL/h, none for drug solutions with numbers, CFD clause unsupported; weakens the reason, not the choice (B, C2).
21. Phelps: old "at gravity head"; new "infants under 12 months", abstract only, infusion method not stated in the abstract as read (E1).
22. Posture in children: old "no measured effect of posture on gravity flow"; new studies exist (Carleton 1991, Atanda 2023), no numbers obtained, none in children (C2, B, E1).
23. Standards: old "No standard covers them"; new none found, only scope clauses and contents readable, IEC 60601-2-24 scope includes volumetric infusion controllers; weakens the claim of a gap (D, `research/data/leetang_2013_imeko_drop_volume/README.md`).
24. Flush guidance: old "no dynamic model for a gravity set with a drip chamber"; new none in the papers read, related abstract-level models exist (Hutton and Thornberry 1986, Nahata 1981, Mazzara, Lienhardt) (C1, A).
25. Patent: old "patent family of Massachusetts General Hospital covers prediction and control of drug delivery by infusion pumps"; new assignee per Google Patents, title only, claims not read, flag not assessment (S, A).

Not changed: "the second option of the brief" (line 14 of the original), because the brief is not in the notes and the check could not test it.
