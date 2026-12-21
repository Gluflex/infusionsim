# E1 sub-job: realistic pediatric gravity IV prescriptions (21.12.2026)

Research only. Nothing here is a dosing recommendation or fit for clinical use. All "derived" values are my arithmetic
on the quoted source numbers, at 20 gtt/mL (gtt/min = mL/h x 20 / 60). Arithmetic script:
`derive.py`, a local helper, not committed. The source files (written `...\rx\<file>` below) are local copies, not committed.

## 1. Answer (short)

- Main source opened in full text: WHO Pocket Book of Hospital Care for Children, 2nd ed. 2013 (439 PDF pages). Page
  numbers below are the PRINTED page numbers (PDF page minus 24, checked on 12 pages).
- Maintenance: WHO states 100 ml/kg (first 10 kg), 50 (next 10 kg), 25 per kg after (p. 304). Note it is 25, not the
  20 of the classic Holliday-Segar rule. Derived: 5 kg 20.8 mL/h (6.9 gtt/min), 10 kg 41.7 mL/h (13.9), 20 kg 62.5 mL/h (20.8).
- Severe dehydration: 100 ml/kg Ringer's lactate, 30 ml/kg in 1 h (<12 months) or 30 min (>=12 months), then 70 ml/kg in
  5 h or 2.5 h (p. 129-130, Table 13). Derived 10 kg child >=12 months: 600 mL/h (200 gtt/min), then 280 mL/h (93 gtt/min).
- Shock: 20 ml/kg "as rapidly as possible" (p. 13); shock with severe malnutrition 15 ml/kg over 1 h (p. 14).
- Real gravity-set drug infusions in the Pocket Book are few: quinine (20 mg/kg in 10 ml/kg over 2-4 h, then 10 mg/kg over
  2 h q8h), aminophylline (5-6 mg/kg over 20 min to 1 h, no dilution volume given), ceftriaxone ("over 30 min as
  infusion", no volume given), phenytoin (over 60 min), blood (10 ml/kg packed cells or 20 ml/kg whole blood over 3-4 h).
- Internal inconsistency in the WHO text: quinine loading 20 mg/kg over 2 h would be 10 mg/kg/h, but the same text caps the
  rate at 5 mg/kg/h, which needs at least 4 h (derived).
- The Pocket Book has no IV vancomycin, no IV paracetamol, no IV ciprofloxacin (oral only), and no KCl concentration limit.
  Paracetamol IV, KCl and magnesium came from the Perth Children's Hospital monographs (a high-resource hospital, so
  only a stand-in for the low-resource setting) and one RCH page.
- Practical gravity-set facts from WHO: use a 100-150 ml volume-control chamber and avoid hanging 500 ml or 1 L bags on
  unsupervised children (p. 163); check the IV rate hourly; neonatal IV via in-line burette (p. 57).

## 2. Sources

| # | Citation | What I read | Date | Local file |
|---|---|---|---|---|
| S1 | WHO. Pocket book of hospital care for children: guidelines for the management of common childhood illnesses, 2nd ed. 2013. ISBN 9789241548373 | full text (pdftotext, all 439 pages searchable). Copy from the Ethiopian national digital library, because iris.who.int and apps.who.int reset the connection (curl, Python and WebFetch all failed). Not byte-compared with the WHO original. | 21.12.2026 | ...\rx\who_pocketbook_2013_ndl.pdf (text: who_pb_raw.txt in same folder) |
| S2 | Perth Children's Hospital, Medication Management Manual, monograph PARACETAMOL (first issued June 2017, last reviewed January 2024) | full text of the PDF | 21.12.2026 | ...\rx\pch_Paracetamol.pdf (text pch_para.txt) |
| S3 | Perth Children's Hospital monograph POTASSIUM (last reviewed Dec 2024) | full text of the PDF | 21.12.2026 | ...\rx\pch_potassium.pdf (text pch_k.txt) |
| S4 | Perth Children's Hospital monograph MAGNESIUM (last reviewed Jan 2025) | full text of the PDF | 21.12.2026 | ...\rx\pch_Magnesium.pdf (text pch_mg.txt) |
| S5 | Royal Children's Hospital Melbourne, Clinical Practice Guideline "Hypokalaemia", https://www.rch.org.au/clinicalguide/guideline_index/hypokalaemia/ | full text of the HTML page | 21.12.2026 | ...\rx\rch_hypokalaemia.html |
| S6 | Lee et al. Pediatric perioperative fluid management. Korean J Anesthesiol 2023, doi 10.4097/kja.23128 (PMC10718623) | full text XML via NCBI efetch (Table 1 body missing from the XML) | 21.12.2026 | ...\rx\PMC10718623.xml |
| S7 | Holliday MA, Segar WE. The maintenance need for water in parenteral fluid therapy. Pediatrics 1957;19:823-832 (PMID 13431307) | PubMed record only (bibliographic data, no abstract in the record). Paper itself NOT opened. | 21.12.2026 | none |

## 3. Findings table

Page = printed page in S1 unless stated. "Weight" column: dose basis per kg. "Derived" = my arithmetic, not in the source.
Read status is full text for every row unless stated.

| Item | Weight basis | Dose | Volume | Duration | Source, page | Verbatim quote |
|---|---|---|---|---|---|---|
| Maintenance fluid, daily | per kg | 100/50/25 ml/kg/day | by weight | 24 h | S1 p. 304 | "100 ml/kg for the first 10 kg, then 50 ml/kg for the next 10 kg, thereafter 25 ml/kg for each subsequent kg." Table 32: 10 kg = 1000 ml/day, 20 kg = 1500 ml/day. |
| Maintenance, fever | | +10% per 1 C | | | S1 p. 304 | "increase by 10% for every 1 C of fever" |
| Maintenance IV fluid type | | | | | S1 p. 305 | "Possible IV maintenance fluids include half-normal saline plus 5% or 10% glucose. Do not give 5% glucose alone as this can lead to hyponatraemia." |
| Maintenance, neonate IV | per kg | Day 1 60, Day 2 90, Day 3 120 ml/kg/day | | | S1 p. 57 | "Do not exceed 100 ml/kg per day of IV fluids, unless the infant is dehydrated or under phototherapy or a radiant heater." |
| Holliday-Segar 4-2-1 rule | per kg per h | 4/2/1 ml/kg/h | | | S6 (secondary, Introduction/Table 1 text) | "If a child's body weight is 5 kg, the amount of fluid calculated using the "4-2-1" rule is 4 (cc/h/kg) x 5 (kg) x 24 (h/day) = 480 ml/day." Original 1957 paper not opened. |
| Severe dehydration, total | per kg | 100 ml/kg Ringer's lactate or saline | | split below | S1 p. 129 | "Give 100 ml/kg of the chosen solution, divided as shown in Table 13." Also "Do not use 5% glucose (dextrose) solution or 0.18% saline with 5% dextrose solution". |
| Severe dehydration, Table 13 | per kg | first 30 ml/kg, then 70 ml/kg | | <12 months: 1 h then 5 h; >=12 months: 30 min then 2.5 h | S1 p. 130, Table 13 | "First, give 30 ml/kg in: ... < 12 1 h ... >= 12 30 min ... Then, give 70 ml/kg in: 5 h ... 2.5 h" (table, text extracted in cells; layout read from the PDF page) |
| Severe dehydration after shock, Chart 11 | per kg | 70 ml/kg | e.g. 6-10 kg: 550 ml; 10-14 kg: 850 ml | infants 5 h, 12 mo-5 y 2.5 h | S1 p. 17 | "Give 70 ml/kg of Ringer's lactate (Hartmann's) solution ... over 5 h to infants (aged < 12 months) and over 2.5 h to children (aged 12 months to 5 years)." Table row: "10-14 kg 850 ml (170 ml/h) 850 ml (340 ml/h)"; "14-19 kg 1200 ml (480 ml/h)". |
| Shock, no malnutrition | per kg | 20 ml/kg RL or saline | 100 ml (4-<6 kg), 150 ml (6-<10 kg), 250 ml (10-<14 kg), 350 ml (14-19 kg) | no time given | S1 p. 13, Chart 7 | "Infuse 20 ml/kg as rapidly as possible." Bleeding: "give blood at 20 ml/kg over 30 min". |
| Shock with severe malnutrition | per kg | 15 ml/kg RL + 5% glucose (or half-strength Darrow + 5% glucose, or 0.45% NaCl + 5% glucose) | 10 kg = 150 ml | 1 h | S1 p. 14, Chart 8 | "Give IV fluid at 15 ml/kg over 1 h." Then "give maintenance IV fluid (4 ml/kg per h) while waiting for blood; ... transfuse fresh whole blood at 10 ml/kg slowly over 3 h". |
| Severe malnutrition, dehydration without shock | | no IV | | | S1 p. 204 | "Do not use the IV route for rehydration, except in cases of shock". Use ReSoMal 5-10 ml/kg per h orally or by NG tube. |
| Quinine IV loading | 20 mg salt/kg | 20 mg/kg quinine dihydrochloride | 10 ml/kg of IV fluid | 2-4 h | S1 p. 158 and p. 368 | "Give a loading dose of quinine dihydrochloride salt at 20 mg/kg by infusion in 10 ml/kg of IV fluid over 2-4 h." Fluid type not specified (no 5% or 10% dextrose named). |
| Quinine IV maintenance | 10 mg/kg | 10 mg/kg every 8 h from start of load | "after dilution" (p. 368 table; 10 ml/kg is stated explicitly only for the load) | 2 h | S1 p. 158, 369 | "8 h after the start of the loading dose, give 10 mg/kg quinine salt in IV fluid over 2 h, and repeat every 8 h". Rate cap: "The infusion rate should not exceed a total of 5 mg/kg per h of quinine dihydrochloride salt." "IV quinine should never be given as a bolus injection". |
| Artesunate | 2.4 mg/kg | 0, 12, 24 h then daily | 0.8-5.0 ml final volume (60 mg in 3.4 ml glucose + 0.6 ml bicarbonate) | IV push or IM (bolus) | S1 p. 158, 357 | "Give artesunate at 2.4 mg/kg IV or IM on admission, then at 12 h and 24 h". Not an infusion. |
| Aminophylline loading (asthma) | 5-6 mg/kg (max 300 mg) | | no dilution volume given | 20 min, "preferably over 1 h" | S1 p. 100; p. 355 | "initial loading dose of 5-6 mg/kg (up to a maximum of 300 mg) over at least 20 min but preferably over 1 h"; "IV aminophylline can be dangerous at an overdose or when given too rapidly." |
| Aminophylline maintenance | 5 mg/kg q6h or 0.9 mg/kg/h | | no volume given | q6h or continuous | S1 p. 100; p. 356 | "followed by a maintenance dose of 5 mg/kg every 6 h"; formulary: "or by continuous infusion at 0.9 mg/ kg per h". |
| Aminophylline, neonate apnoea | 6 mg/kg load, 2.5 mg/kg q12h | | | | S1 p. 61 | "give a loading dose of aminophylline at 6 mg/kg IV over 20 min, followed by a maintenance dose of 2.5 mg/kg every 12 h" |
| Ceftriaxone | 80 mg/kg/day (meningitis 50 mg/kg q12h or 100 mg/kg) | | volume not stated (vial 1 g in 9.6 ml for injection) | 30 min infusion or 3 min injection | S1 p. 358; also p. 84, 180 | "IV: 80 mg/kg per day as a single dose given over 30 min as infusion or 3 min as IV injection". p. 180: "ceftriaxone at 80-100 mg/kg IV once daily over 30-60 min". |
| Gentamicin | 7.5 mg/kg once a day | | undiluted vial 40 mg/ml (0.5-5.4 ml by weight band) | injection | S1 p. 363-364 | "IM/IV: vial containing 80 mg (2 ml at 40 mg/ ml) undiluted"; "it is preferable to avoid use of undiluted 40 mg/ml gentamicin". |
| Ampicillin | 50 mg/kg q6h | | 500 mg vial in 2.5 ml | IM/IV injection | S1 p. 356 | "Ampicillin IM/IV: 50 mg/kg every 6 h Vial of 500 mg mixed with 2.1 ml sterile water to give 500 mg/2.5 ml" |
| Cefotaxime | 50 mg/kg q6h | | vial 1 g in 4 ml | injection | S1 p. 358 | "IV: 50 mg/kg every 6 h" |
| Ciprofloxacin | 10-20 mg/kg bd | | | oral only in this book | S1 p. 360 | "Oral: 10-20 mg/kg per dose given twice a day for 5 days (max, 500 mg per dose)". No IV dose given. |
| Vancomycin | | | | | S1 | Not in the book (searched). |
| Amphotericin B | 0.25 to 1 mg/kg/day | | | 6 h | S1 p. 356 | "by IV infusion over 6 h/day for 10-14 days" |
| Paracetamol IV | 15 mg/kg (max 1000 mg) q6h | | undiluted 1 g/100 ml, or diluted to 1 mg/ml | 15 min | S2 Dosage, Administration (pp. 2-3 of 7) | "Use undiluted, or dilute to 1 mg/mL with a compatible fluid and infuse over 15 minutes."; "15 mg/kg (up to 1000 mg) every 6 hours". Also "For part-vial or part-bag doses: draw up dose in a suitably sized syringe (do not hang vial or bag)." Pocket Book S1 p. 305 gives oral paracetamol only. |
| Potassium chloride in IV fluid | per kg per day | WHO: "Potassium Chloride 2-4 mmol/kg per day" (S1 p. 368, no concentration limit stated) | | | S3, S5 | S3 (about pp. 4-5 of 8): "Maximum 40 mmol/L potassium when administering via peripheral IV cannula"; "at a rate not exceeding 0.2 mmol/kg/hour (to a maximum of 10 mmol/hour) via peripheral IV cannula". S5: "Usual maximum 40 mmol/L (discuss with senior clinician if giving 40-60 mmol/L)"; "Only administer potassium chloride IV by infusion." |
| Magnesium sulfate, asthma | 50 mg/kg (WHO) or 0.1-0.2 mmol/kg (PCH) | | 0.1 ml/kg of 50% (WHO) | 20 min | S1 p. 100; S4 p. 3 of 9 | S1: "Give 50% magnesium sulfate as a bolus of 0.1 ml/kg (50 mg/kg) IV over 20 min." S4: "> 2 years: IV / Intraosseous: 0.1 - 0.2 mmol/kg (maximum 8 mmol/dose) over 20 minutes". Labelled "bolus" but run over 20 min. |
| Phenobarbital (status epilepticus) | 15 mg/kg | | not given | 15 min | S1 p. 15, Chart 9 | "Give phenobarbital IM or IV at 15 mg/kg over 15 min" |
| Phenytoin | 15-18 mg/kg | | not given | 60 min | S1 p. 15, Chart 9 | "Phenytoin at 15-18 mg/kg IV (through a different line from diazepam) over 60 min." |
| Blood, severe anaemia | per kg | 10 ml/kg packed cells or 20 ml/kg whole blood | | 3-4 h | S1 p. 308 | "If packed cells are available, give 10 ml/kg over 3-4 h in preference to whole blood. If not available, give fresh whole blood (20 ml/kg) over 3-4 h." |
| Blood, severe malaria anaemia | per kg | 10 ml/kg packed cells or 20 ml/kg whole blood | | 3-4 h | S1 p. 161 | "Give 10 ml/kg packed cells or 20 ml/kg whole blood over 3-4 h." |
| Blood, malnutrition | 10 ml/kg whole blood | | | 3 h | S1 p. 218 | "whole blood, 10 ml/kg, slowly over 3 h" |
| Gravity-set practice | | | 100-150 ml chamber | | S1 p. 163 | "Check the IV infusion rate regularly. If available, use a chamber with a volume of 100-150 ml. Avoid over-infusion of fluids from a 500-ml or 1-litre bottles or bags, especially if the child is not supervised all the time." |
| Gravity-set practice, neonate | | | | | S1 p. 57 | "Monitor the IV infusion very carefully (ideally through an in-line burette)." |

## 4. Derived flow rates (arithmetic, label: DERIVED), 20 gtt/mL

Weights 5, 10, 20 kg. Format: volume, time, mL/h, gtt/min. Time for shock bolus is my assumption because WHO says only
"as rapidly as possible".

| Prescription | 5 kg | 10 kg | 20 kg |
|---|---|---|---|
| WHO maintenance 100/50/25 (500, 1000, 1500 mL/day) | 20.8 mL/h, 6.9 gtt/min | 41.7 mL/h, 13.9 gtt/min | 62.5 mL/h, 20.8 gtt/min |
| 4-2-1 rule (20, 40, 60 mL/h) | 20 mL/h, 6.7 gtt/min | 40 mL/h, 13.3 gtt/min | 60 mL/h, 20.0 gtt/min |
| Shock 20 mL/kg over 30 min (assumed) | 100 mL: 200 mL/h, 66.7 gtt/min | 200 mL: 400 mL/h, 133 gtt/min | 400 mL: 800 mL/h, 267 gtt/min |
| Severe dehydration, <12 months: 30 mL/kg in 1 h | 150 mL/h, 50 gtt/min | 300 mL/h, 100 gtt/min | (outside age) |
| then 70 mL/kg in 5 h | 70 mL/h, 23.3 gtt/min | 140 mL/h, 46.7 gtt/min | (outside age) |
| Severe dehydration, >=12 months: 30 mL/kg in 30 min | 300 mL/h, 100 gtt/min | 600 mL/h, 200 gtt/min | 1200 mL/h, 400 gtt/min |
| then 70 mL/kg in 2.5 h | 140 mL/h, 46.7 gtt/min | 280 mL/h, 93.3 gtt/min | 560 mL/h, 186.7 gtt/min |
| Malnutrition shock 15 mL/kg in 1 h | 75 mL/h, 25 gtt/min | 150 mL/h, 50 gtt/min | 300 mL/h, 100 gtt/min |
| Malnutrition IV maintenance 4 mL/kg/h | 20 mL/h, 6.7 gtt/min | 40 mL/h, 13.3 gtt/min | 80 mL/h, 26.7 gtt/min |
| Blood 10 mL/kg over 3 to 4 h (packed cells) | 12.5-16.7 mL/h, 4.2-5.6 gtt/min | 25-33.3 mL/h, 8.3-11.1 gtt/min | 50-66.7 mL/h, 16.7-22.2 gtt/min |
| Blood 20 mL/kg over 3 to 4 h (whole blood) | 25-33.3 mL/h, 8.3-11.1 gtt/min | 50-66.7 mL/h, 16.7-22.2 gtt/min | 100-133 mL/h, 33.3-44.4 gtt/min |
| Quinine load, 10 mL/kg diluent over 4 h (5 mg/kg/h) | 50 mL: 12.5 mL/h, 4.2 gtt/min | 100 mL: 25 mL/h, 8.3 gtt/min | 200 mL: 50 mL/h, 16.7 gtt/min |
| Quinine load, same volume over 2 h (10 mg/kg/h, above the WHO cap) | 25 mL/h, 8.3 gtt/min | 50 mL/h, 16.7 gtt/min | 100 mL/h, 33.3 gtt/min |
| Quinine maintenance, 10 mL/kg (assumed same dilution) over 2 h | 25 mL/h, 8.3 gtt/min | 50 mL/h, 16.7 gtt/min | 100 mL/h, 33.3 gtt/min |
| Paracetamol IV 15 mg/kg, undiluted 10 mg/mL over 15 min | 7.5 mL: 30 mL/h, 10 gtt/min | 15 mL: 60 mL/h, 20 gtt/min | 30 mL: 120 mL/h, 40 gtt/min |
| Paracetamol IV, diluted to 1 mg/mL over 15 min | 75 mL: 300 mL/h, 100 gtt/min | 150 mL: 600 mL/h, 200 gtt/min | 300 mL: 1200 mL/h, 400 gtt/min |
| Aminophylline load 5-6 mg/kg over 1 h | 25-30 mg/h | 50-60 mg/h | 100-120 mg/h |
| Aminophylline maintenance 0.9 mg/kg/h | 4.5 mg/h | 9 mg/h | 18 mg/h |
| Ceftriaxone 80 mg/kg over 30 min | 400 mg | 800 mg | 1600 mg |
| Phenytoin 15-18 mg/kg over 60 min | 75-90 mg/h | 150-180 mg/h | 300-360 mg/h |

For aminophylline, ceftriaxone, phenytoin and phenobarbital the sources give mg and time but no dilution volume, so mL/h
cannot be derived without an assumed concentration (mL/h = mg/h divided by mg/mL). I did not assume one.

Derived checks worth knowing:
- Quinine loading over 2 h gives 10 mg/kg/h, above the quoted 5 mg/kg/h cap. Only 4 h (5 mg/kg/h) meets the cap.
- Potassium at the WHO maintenance fraction: 2-4 mmol/kg/day in 100 mL/kg/day gives 20-40 mmol/L for children up to 10 kg
  (at or below the 40 mmol/L peripheral limit of S3 and S5). For 20 kg (1500 mL/day) it gives 26.7-53.3 mmol/L, so the
  upper end exceeds 40 mmol/L. Derived, not stated by any source.
- Gravity-set Pocket Book flow range: about 4 mL/h (blood, 5 kg) to about 1200 mL/h (rapid dehydration bolus, 20 kg). Typical
  maintenance and drug infusions sit at 5 to 100 mL/h, which is 2 to 33 gtt/min at 20 gtt/mL.
- WHO text itself uses weights up to 19 kg in the shock and dehydration charts. 20 kg values are extrapolation.

## 5. Leads not opened / could not open

- Holliday and Segar, Pediatrics 1957;19:823-832: paywalled, not on PMC, PubMed record has no abstract. Rule taken from WHO
  p. 304 (100/50/25) and S6 (4-2-1, secondary).
- WHO IRIS (iris.who.int, apps.who.int/iris): connection reset for every client tried, so the WHO original PDF and the WHO
  malaria treatment guidelines were not opened. NCBI Bookshelf (NBK154447) and Europe PMC books returned bot-check pages;
  I did not try to bypass them.
- WHO Guidelines for malaria (quinine section): not opened. Quinine numbers are from the Pocket Book only.
- Vancomycin, IV ciprofloxacin: no source opened. PCH vancomycin, ceftriaxone and gentamicin monograph URLs returned an
  HTML error page, not a PDF.
- Other pump-free low-resource formularies (e.g. MSF guidelines, national standard treatment guidelines) for dilution volumes
  of ceftriaxone, ampicillin, gentamicin as slow infusions: not opened.
- Europe PMC REST returned 503 for a while; PMC full text for PMC8477784 (Saudi J Anaesth 2021) opened only partly and not cited.
- Search-snippet-only leads (not cited as evidence): NSW Clinical Excellence Commission potassium page (reported a 60 mmol/L
  paediatric peripheral limit, which conflicts with S3 and S5); not opened.

## 6. Searches used

WHO pocket book pdf (several mirrors), "pocket book of hospital care for children" Europe PMC, Holliday Segar PubMed and
Europe PMC, paediatric potassium chloride peripheral concentration guideline, PCH monographs by URL pattern.
