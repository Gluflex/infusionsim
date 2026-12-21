# G_load_cell: sensor and disturbance numbers for a hook load cell on a gravity IV line

Date of work: 21.12.2026. All local files are local copies, not committed (marked `DL\` below). Text extractions and helper scripts are local as well and not committed.

Label key for "read": FT = full text opened, ABS = abstract only, SN = search snippet only (do not use the number), DS = one-page datasheet, read in full.

Rules followed: every quote is at most 25 words and copied from the extracted text of the downloaded file. Values I computed myself are marked "DERIVED" and have no source quote. Nothing in this file is for clinical dosing decisions.

Note on pypdf: it was not installed in the venv. I ran `.venv\Scripts\python.exe -m pip install pypdf` (version 7.4.2), venv only, nothing system-wide. The pip log is a local file, not committed (`pip.log`).

## (a) Source table

| ID | Document | URL | Local file | What was read | Date |
|---|---|---|---|---|---|
| S1 | HTC-Sensor TAL220F datasheet (300 g to 3 kg), 1 page | https://cdn.shopify.com/s/files/1/0761/6561/1847/files/TAL220F.pdf (retailer CDN copy, header says WWW.HTC-SENSOR.COM) | `DL\TAL220F_shopify.pdf` | DS | 21.12.2026 |
| S2 | HTC-Sensor TAL221 datasheet (100 g to 1.5 kg), 1 page | https://cdn.components.ru/media/PDF/2459570.pdf (distributor mirror) | `DL\components_ru_2459570.pdf` | DS | 21.12.2026 |
| S3 | HTC-Sensor TAL220B datasheet (2 to 50 kg), 1 page | https://gotron.be/media/files/Downloads/SEN14729.pdf (distributor mirror) | `DL\TAL220B_gotron_SEN14729.pdf` | DS | 21.12.2026 |
| S4 | Phidgets 3133 datasheet, Micro Load Cell 0-5 kg CZL635, dated 13.05.2011 | https://cdn.robotshop.com/media/p/phi/rb-phi-118/pdf/datasheet-3133.pdf | `DL\CZL635_phidgets_3133.pdf` | FT | 21.12.2026 |
| S5 | HTC-Sensor TAL201 datasheet (3 to 120 kg), 1 page. Opened, not in the requested capacity range, used only as a comparison | https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/73/TAL201.pdf | `DL\TAL201_ti.pdf` | DS | 21.12.2026 |
| S6 | Avia Semiconductor HX711 datasheet V2.0 (copy hosted on TI E2E forum, not Avia's site) | https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/73/HX711.pdf | `DL\HX711_ti.pdf` | FT of pp. 1-4 (spec tables) | 21.12.2026 |
| S7 | Nuvoton NAU7802 datasheet Rev 1.7 (SparkFun CDN copy) | https://cdn.sparkfun.com/assets/e/c/8/7/6/NAU7802_Data_Sheet_V1.7.pdf | `DL\NAU7802_v1.7_sparkfun.pdf` | FT of the text; the "Noise Performance" section 7.5.2 on p. 11 is an image and could not be read | 21.12.2026 |
| S8 | TI ADS123x (ADS1232/ADS1234) datasheet SBAS350H, revised June 2025 | https://www.ti.com/lit/ds/symlink/ads1232.pdf | `DL\ADS1232_ti.pdf` | FT of the text (features, electrical table, section 6.1) | 21.12.2026 |
| S9 | Smith, Cameron, Shaw, Chase, Pretty (author list as in the PMC XML), "Low cost circulatory pressure acquisition and fluid infusion rate measurement system for clinical research", HardwareX 11, e00318, 2022, doi 10.1016/j.ohx.2022.e00318 | PMC9144005 (NCBI efetch) | `DL\PMC9144005.xml` | FT | 21.12.2026 |
| S10 | Same group, HardwareX 2025, "A novel clinical data acquisition device: Towards real time cardiovascular modelling in the ICU", doi 10.1016/j.ohx.2025.e00696 | PMC12466293 | `DL\PMC12466293.xml` | FT, no flow-rate accuracy found in it | 21.12.2026 |
| S11 | "Development of an Al-load-cell-based wireless ringer's solution monitoring and alarm system: insight into vibrational error correction", Biomed Eng Lett 2019, doi 10.1007/s13534-019-00107-x | PMC6520426 | `DL\PMC6520426.xml` | ABS only (PMC holds the abstract only) | 21.12.2026 |
| S12 | Firdaus and Irianto, "IoT-Based Intravenous (IV) Therapy Monitoring System for Elderly Care", EngrXiv preprint | https://engrxiv.org/preprint/download/4035/7096 | `DL\engrxiv_4035_IoT_IV_elderly.pdf` | FT | 21.12.2026 |
| S13 | Aqthobirrobbany et al., "Low-Cost IoT-Based Intravenous Fluid Monitoring System Using Load Cell Sensor and ESP8266", COMPLETE 7(1), 2026, doi 10.52435/complete.v7i1.10921 | https://journals.telkomuniversity.ac.id/complete/article/download/10921/3509/40003 | `DL\complete_telkom_10921.pdf` | FT | 21.12.2026 |
| S14 | Vasundara et al., "Design and Development of a Low-Cost IOT-Based IV Fluid Monitoring and Alert System", IJIEE 16(1), 2026, doi 10.48047/ijiee.2026.16.1.5 | https://ijiee.org/index.php/ijiee/article/download/1087/1066/2207 | `DL\ijiee_1087.pdf` | FT | 21.12.2026 |
| S15 | Fokmare et al., "IoT Based Smart Saline Monitoring System", IRJMETS 07(04), April 2025 | https://www.irjmets.com/uploadedfiles/paper//issue_4_april_2025/73202/final/fin_irjmets1745247884.pdf | `DL\irjmets_73202.pdf` | FT (3 pages) | 21.12.2026 |
| S16 | "BMIVPOT, a Fully Automated Version of the Intravenous Pole", J Healthc Eng 2020, doi 10.1155/2020/7963497 | PMC7439179 | `DL\PMC7439179.xml` | FT | 21.12.2026 |
| S17 | US patent 12,599,720 B2 (CareFusion 303 Inc), "Real time detection and monitoring of fluid volume and flow rate", granted 14.04.2026, priority 26.10.2020 | https://patents.google.com/patent/US12599720 | `DL\US12599720.html` | FT (Google Patents page) | 21.12.2026 |
| S18 | US patent 7,758,562 B2 (Renalguard Solutions, orig. PLC Medical Systems), "Patient hydration system with a redundant monitoring of hydration fluid infusion", published 20.07.2010 | https://patents.google.com/patent/US7758562 | `DL\US7758562.html` | FT (Google Patents page) | 21.12.2026 |
| S19 | US patent 6,690,280 B2, "Apparatus and process for infusion monitoring" | https://patents.google.com/patent/US6690280 | `DL\US6690280.html` | Text searched for vibration, filter, accuracy; only design statements found | 21.12.2026 |
| S20 | US patent 11,623,041 B2 (General Hospital Corp), "Flow rate measurement and control of infusion devices", granted 11.04.2023 | https://patents.google.com/patent/US11623041 | `DL\US11623041.html` | First 100,000 characters via summary tool, plus keyword search of the saved HTML; no numeric accuracy found | 21.12.2026 |
| S21 | Strbova, Siller, Urbanek, Poruba, "Residual volumes and final weights in different types of plastic infusion containers", Int J Pharm Pharm Sci 2016 | https://journals.innovareacademics.in/index.php/ijpps/article/download/9274/4857 (served as HTML) | `DL\Strbova_ijpps.html` | FT (figure 3 bar values not in text) | 21.12.2026 |
| S22 | Erglobal Group, flow regulator I.V. infusion set product page | https://erglobalgroup.com/en/product/akis-duzenleyicili-i-v-infuzyon-seti-2/ | `DL\erglobal_flow_regulator_set.html` | FT of page | 21.12.2026 |
| S23 | Saint-Gobain Tygon ND 100-80 datasheet (medical PVC with TOTM plasticiser), 2 pages | https://darwin-microfluidics.com/content/pdfs/tygon-nd-100-80-datasheet-f-22-1.pdf | `DL\Tygon_ND100-80.pdf` | FT | 21.12.2026 |
| S24 | Thermo Fisher Nalgene tubing selection guide (lab use, not medical) | https://assets.thermofisher.com/TFS-Assets/LPD/Product-Guides/Nalgene-Tubing-Selection-Guide-EN.pdf | `DL\Nalgene_tubing_guide.pdf` | FT of the property table | 21.12.2026 |
| S25 | Patel et al., Can J Anaesth 1994;41:738-741, PubMed 7923524 | NCBI efetch | `DL\pm_7923524.xml` | ABS only | 21.12.2026 |
| S26 | Evaluation of peripheral IV line securement devices under clinically relevant loading and perspiratory conditions, PLoS One 2026, doi 10.1371/journal.pone.0341618 | PMC12952575 | `DL\PMC12952575.xml` | FT (peak forces are only in figures 5 and 6, not in the text) | 21.12.2026 |
| S27 | A New Force-Activated Separation Device for the Prevention of Peripheral Intravenous Restarts, J Infus Nurs, doi 10.1097/NAN.0000000000000455 | PMC8920013 | `DL\PMC8920013.xml` | FT | 21.12.2026 |
| S28 | Dislodgement Forces and Cost Effectiveness of Dressings and Securement for PIVC, J Clin Med 2020, doi 10.3390/jcm9103192 | PMC7601033 | `DL\PMC7601033.xml` | FT, forces only in a box plot | 21.12.2026 |
| S29 | Sensors 2025, "A Novel Adaptive Flexible Capacitive Sensor for Accurate Intravenous Fluid Monitoring", doi 10.3390/s25144524 | PMC12299985 | `DL\PMC12299985.xml` | FT, not a weighing paper; only its comparison table mentions a load-cell approach | 21.12.2026 |

Opened but not relied on (no usable number): `DL\PMC7038782.xml` (carryable IV drip frame, Sensors 2020, uses a weight sensor only as a controller input), `DL\PMC4549365.xml` (catheter securement in pigs), `DL\baxter_ecatalog_821820.html`, `DL\icumed_empty_container.html`, `DL\bioteq_PVC_IV_bag.html` (product pages with no bag mass), the catheter-force check pages above.

## (b) Findings

### Item 1: bar-type single-point strain gauge load cells

All four datasheets are manufacturer sheets, but I got them from mirrors, not from htc-sensor.com or the CZL maker. Check against the maker before relying on them. Percent of full scale is written %FS. All are 1 page except S4.

| Parameter | TAL220F (S1), 0.3 to 3 kg | TAL221 (S2), 0.1 to 1.5 kg | TAL220B (S3), 2 to 50 kg (incl. 5 kg) | CZL635 (S4), 5 kg |
|---|---|---|---|---|
| Rated output | 0.7, 0.8, 1.0 ± 0.15 mV/V (by capacity; 1 kg and up: 1.0) | 0.6, 0.7, 1.0 ± 0.15 mV/V | 1.0 ± 0.1 mV/V | 1.0 ± 0.15 mV/V |
| Non-linearity | ± 0.05 %FS | ± 0.05 %FS | ± 0.05 %FS | 0.05 %FS |
| Hysteresis | ± 0.05 %FS | ± 0.05 %FS | ± 0.05 %FS | 0.05 %FS |
| Repeatability | ± 0.05 %FS | ± 0.05 %FS | ± 0.05 %FS | 0.05 %FS ("Non-Repeatability") |
| Combined error | not listed | 0.05 %FS | 0.05 %FS | "Precision 0.05%" |
| Creep | ± 0.1 %FS in 30 min | ± 0.05 %FS in 3 min | ± 0.1 %FS in 3 min | 0.1 %FS per 30 min |
| Temp effect on zero | ± 0.20 %FS/10 degC | ± 0.1 %FS/10 degC | ± 0.05 %FS/10 degC | 0.05 %FS per 10 degC |
| Temp effect on span (output) | ± 0.05 %FS/10 degC | ± 0.1 %FS/10 degC | ± 0.05 %FS/10 degC | 0.05 %FS per 10 degC |
| Zero balance | ± 0.1 %FS | ± 0.1 %FS | ± 0.1 %FS | ± 1.5 %FS |
| Excitation | 3 to 10 Vdc | up to 6 Vdc | 3 to 10 Vdc | 5 VDC |
| Compensated range | not listed | -20 to +60 degC | -10 to +40 degC | -10 to +40 degC |
| Safe / ultimate overload | 120 / 150 %FS | 150 / 200 %FS | 120 / 150 %FS | 120 / 150 % |

Verbatim quotes (all with the file name in the "Document" column of the source table):
- S1 p. 1, "Technical Specification": "Creep(30min): ± 0.1%FS" and "Temp Effect on Zero: ± 0.20%FS/10℃". The sheet has no "combined error" line.
- S2 p. 1: "creep %FS/3min ± 0.05" and "temperature coefficient of ZERO %FS/10℃ ± 0.1".
- S3 p. 1: "creep %FS/3min ± 0.1" and "temperature coefficient of ZERO %FS/10℃ ± 0.05".
- S4 p. 2, "Product Specifications": "Creep (per 30 minutes) 0.1% FS" and "Temperature Effect on Zero (per 10°C) 0.05% FS". S4 p. 3 defines creep as "The change in sensor output occurring over 30 minutes, while under load at or near capacity".
- S4 p. 3 defines FS: "FULL SCALE is the change in output when the sensor is fully loaded." and says the error "doesn't have to only occur at the maximum load", so these errors are fixed amounts in grams, not proportional to the actual load.

Caveats that matter for the model:
- Creep is specified for a constant load at or near capacity (S4 p. 3). The sheets do not say how creep scales at 5 to 20 % of capacity, and they give a bound within a window, not a rate afterwards. The TAL220B and TAL221 windows are 3 minutes, the TAL220F and CZL635 windows are 30 minutes. The datasheets are inconsistent on the window, so the same "0.1 %FS" is not comparable across them.
- DERIVED, for a 5 kg cell: 0.1 %FS = 5 g. 0.05 %FS/10 degC zero = 2.5 g per 10 degC = 0.25 g/degC. For a 1.5 kg cell at 0.1 %FS/10 degC: 1.5 g per 10 degC = 0.15 g/degC. For comparison, 25 mL/h is 25 g/h (about 7 mg/s) of weight loss, so 0.25 g/degC is 1 % of one hour of flow per kelvin of cell temperature change, and a 5 g creep over 30 min is the same size as 10 mL/h of apparent flow if it appeared as a slope.
- DERIVED: 1.0 mV/V at 5 V excitation gives 5 mV at full scale, so a 5 kg cell gives 1 uV per gram and a 1 kg cell 5 uV per gram. A 500 mL bag plus set is roughly 0.55 to 0.6 kg (see item 4), so a 1 kg cell fits and a 5 kg cell works at about 11 % of range.
- Non-linearity, hysteresis and repeatability for these cells (0.05 %FS = 2.5 g on 5 kg, 0.5 g on 1 kg) are all larger than the weight change over minutes at low flow rates, so the model should treat them as slowly varying offset/gain errors that mostly cancel in a short difference measurement, not as noise. The sheets do not state this; it is my reading.
- The TAL221 sheet lists "operating temperature range -10 ~ +40" and "compensated temperature range -20 ~ +60", which looks swapped (compensated range wider than operating range); the table above copies the sheet as printed.
- S3 and S2 are TAL220B and TAL221, the 5 kg and 1 kg class cells; I did not find a datasheet for CZL611 that I could download (see not found).
- Safe overload on a 1 kg cell is 120 %FS, i.e. 1.2 kg: relevant if a 500 mL bag is lifted by hand onto the hook.

### Item 2: amplifiers and converters

HX711 (S6, V2.0, TI forum copy), page 3 "Key Electrical Characteristics". The table text extracts with misaligned columns. The values below are the ones that appear in the extracted rows in this order, so check them against the PDF before use.
- Input noise, gain 128, RATE = 0 (10 SPS): 50 nV(rms). Gain 128, RATE = DVDD (80 SPS): 90 nV(rms).
- Temperature drift: input offset (gain 128) ±6 nV/degC. Gain (gain 128) ±5 ppm/degC.
- A row labelled "Input offset drift" lists 0.2 mV (gain 128) and 0.4 mV (gain 64). The unit mV for a "drift" is odd and I could not confirm the label, so I do not use this row.
- Data rate: "Selectable 10SPS or 80SPS output data rate" (p. 1). Settling: 400 ms at 10 SPS, 50 ms at 80 SPS. Full scale: ±20 mV at gain 128 with a 5 V supply (p. 1, p. 4).
- Quote p. 3: "Input noise Gain = 128, RATE = 0 50 nV(rms)". The datasheet gives no noise-free-bits figure.

NAU7802 (S7, Rev 1.7):
- p. 5 (features): "50nV in 10 SPS data output rate and PGA gain = 128" and "150nV in 80 SPS data output rate and PGA gain = 128" (RMS noise). Same page: "up to 23-bit ENOB".
- p. 8 (system performance, conditions "with calibration"): "Offset error drift 0.02 ppm of FS/C", "Gain error drift 1 ppm/C", "Integral nonlinearity ± 0.0015 % of FS". The noise performance chart (section 7.5.2, p. 11) is an image and was not read.
- Rev 1.7 is old (the search showed a Rev 2.6 of December 2023 exists) and I did not open Rev 2.6. The numbers may differ.

ADS1232 (S8, SBAS350H, PDF page numbers):
- p. 1: "RMS noise: 17nV at 10SPS at gain = 128" and "44nV at 80SPS at gain = 128".
- p. 14, Table 6-1 (AVDD = 5 V, VREF = 5 V, 10 SPS), gain 128: RMS 17 nV, peak-to-peak 110 nV, effective resolution 21.1 bits, noise-free resolution 18.4 bits. Gain 64: 19 nV, 125 nV, 22.0 bits, 19.2 bits. At 80 SPS (Table 6-2) gain 128: 44 nV rms, 247 nV peak-to-peak, noise-free 17.2 bits. The noise is measured with inputs shorted externally (p. 14).
- p. 7: "Input offset drift Gain = 128 ±10 nV/°C", "Gain drift Gain = 128 ±2.5" ppm/degC. "Gain error ... Gain = 128 -0.1 ±0.01 0.1" %.
- DERIVED: converter noise in grams is 50 nV / (1 uV/g) = 0.05 g rms for HX711 or NAU7802 on a 5 kg cell at 5 V and 1 mV/V, 0.01 g on a 1 kg cell; ADS1232 is 0.017 g and 0.0034 g. This counts converter noise only, not load cell thermal noise, excitation noise, or mechanics. The HX711 offset drift of 6 nV/degC is 0.006 g/degC on the 5 kg cell, much smaller than the cell's own zero drift in the table above.

### Item 3: published weight-based IV monitors

None of these papers measures flow rate at 1 to 100 mL/h against a reference. Most are student or low-tier prototypes. The most useful one for the signal processing is S9.

S9, HardwareX 2022 (FT, section "Validation and characterization", PMC9144005).
- Built: Arduino Nano 10-bit ADC, INA828 amplifier, a 3 kg load cell in a printed housing as a hanging scale, 500 Hz sampling, about 87 USD for the whole device. Quote: "The operational range ... for the load cell is 0–2 kg" and "resolution ... 6 g for the load cell".
- Method: "The HeartView DAQ load cell signal was filtered with a 5th order Butterworth low-pass filter with an 0.15 Hz cut-off frequency." Rate = derivative of that, then a 20 s moving average.
- Accuracy against reference: "ten times using a range of fluid bag heights", reference was the manual time to drain 100 mL increments. Result: "−0.08 [-0.89, 0.73] ml/s", described as Bland-Altman mean bias and limits of agreement. The text does not give the actual rates, only that they varied with bag height. The unit mL/s means the rates were far above the 1 to 100 mL/h range of the model (1 mL/s is 3600 mL/h), and the limits of agreement of about ±0.8 mL/s are therefore not applicable to the case of this project. n = 10 drains. Test bags 100 mL steps, bag volume not stated.
- Disturbances: the paper does not discuss swing or tubing pulls.

S11, Biomed Eng Lett 2019 (abstract only): aluminium load cell for a small Ringer's solution bag. Quote: "random vibrations generated by the movement of the WRMA system on various surfaces severely increase the standard deviation of the measured solution weight by ± 10 g or more." After a vibration correction algorithm: "reduced to ± 3 g or less". The bag content at alarm is "30–40 g". The abstract also says the "vibrational frequencies of the hospital environment do not seriously interfere with the output voltage" from modal and harmonic analysis. Algorithm details, sample rate and n are not in the abstract. This is the only source I found that quantifies vibration error on a weighed IV bag; it is a small portable device, not a hook on a pole.

S12 EngrXiv (FT, pp. 6 to 8): ESP32, load cell and HX711, bag 100 to 500 g. Table 2: load cell against a "very accurate digital scale" at 9 steps from 500 g down to 100 g: mean absolute difference 2.66 g, mean error 0.84 %, with each point a single reading. Table 3: flow measured as "gram/minute": low 5.53, moderate 25.13, high 45.17 g/min, three runs each, set by a roller clamp. No reference flow rate was used, and these rates (330 to 2700 g/h) are far above the model range. Load cell capacity and sample rate are not stated. No filtering or disturbance discussion found.

S13 COMPLETE 2026 (FT, section 3.1 and 4.1): Arduino, HX711, 10-sample average, load cell capacity not stated (galvanised hook rated at least 2 kg). Eight trials at 0 kg and at 0.5 kg. Quote: "average error of 0.2%" at zero and about 5 % at 0.5 kg, with single trials from -14 % to +13 % (Table 1: readings 0.436 to 0.570 kg for a 0.5 kg reference). The authors attribute it to "creep and elastic hysteresis" and a two-point calibration. Section 4.4 states the lab test excluded "vibration from staff movement" and "the dynamic load variation caused by a continuous drip". This is a useful warning on what a naive two-point calibration gives, not a benchmark of a good system.

S14 IJIEE 2026 (FT, p. 43, section 4.1): HX711 and load cell on a bag from 1000 mL down to 50 mL. Quote: "maximum deviation of ±2 grams", "less than 0.2% for typical IV bags", with response "within 2–3 seconds". Disturbance handling: "Noise filtering techniques, such as moving average filters, are applied" (p. 41). No n, no flow-rate test, no reference stated.

S15 IRJMETS 2025 (FT): "average deviation of ±2 mL when compared to manual measurements". No n, rates or duration.

S16 BMIVPOT (FT): load cell with HX711 under the bag hook. The test is described only as "applying a series of known-weight stuff"; no numeric accuracy for volume or flow is reported in the text I extracted.

S29 (Sensors 2025): its comparison table cites a mechanical-optical multi-sensor system (laser, photoresistor and load cell) with "Monitoring Accuracy Rate" 88 % for dynamic drop monitoring. I did not open that original paper. Lead only.

Patents (design statements, no accuracy numbers except where stated):
- S17 US12599720B2 (CareFusion), hanger with a load cell on the bag hook: "weight measurement resolution may be as high as 0.2 grams" (so that the fill per pump cam revolution can be measured). Vibration: "elastomer isolator ... to minimize vibration influences by isolating the weighing system from the supporting structure". Shock: "Shock inputs can be caused by sudden movements of the pole, or impacts during movement." Processing: "low pass filtering to remove some of the vibrations, together with averaging, and comparison of pre-shock and post-shock signals to remove shock inputs." Also a swivel so that "no side or twist loads" reach the cell, and that the bag must hang "freely from the load cell". Test curves for pump flow at 1, 10, 25 and 750 mL/h exist as figures 4A to 4D; no numeric error in the text ("an average flow volume deviation can be harder to detect at lower flow rates"). It also says flow-rate alarm limits of "more than ±20 % ... critical volume of greater than 0.60 mL" as example thresholds.
- S18 US7758562B2: the hydration bag weight is read from a strain gauge, and the patent lists the failure modes: "IV Pole 84 and/or hydration fluid bag 24 could be jostled affecting the strain gauge measurement" and the bag "may not be hanging freely from hook". Weight is sampled "every 100 milliseconds", the urine bag signal is "filtered with a 60 second moving average filter" and counted stable if "within ±100 g" (that is for a large urine bag scale, not a 1 mL/h flow). When a jostle is detected the controller keeps the pre-jostle rate. It also cross-checks bag weight against pump history, for example "50 cc of saline has been injected in the last 10 minutes but the pump operation history indicates only 20 cc".
- S19 US6690280 and S20 US11623041: design descriptions only; S20 mentions that a weight sensor spring is stiff enough that oscillation is "sufficiently minimized"; no numbers.

Products with technical sheets: none found (see not found).

### Item 4: masses

Empty bag (S21, FT, section "Results", text of figure 3; n = 10 per group, KERN scale, accuracy 0.1 g):
- Viaflo (polyethylene, polyamide, polypropylene co-extrusion, PVC-free), after gravity drainage and including the residual: "12.3±0.2 g for containers with the declared volume of 250 ml and 16.4±0.3 g for 500 ml containers". Residual volume 1.3 ± 0.2 mL (250 mL) and 1.4 ± 0.3 mL (500 mL), "11% and 9% of the measured total weight".
- Freeflex (PVC-free flexible): the paper gives only ratios: residual 2.0 times (250 mL) and 2.8 times (500 mL) the Viaflo values; residual is "20% for 250 ml containers and 23% of the final total weight for 500 ml". DERIVED: residual about 2.6 mL and 3.9 mL, so final weights about 13 g (250 mL) and about 17 g (500 mL). Weights are said not to differ significantly from Viaflo.
- Dry (no residual) mass is about 1 to 4 g lower than these final weights: DERIVED.
- Semi-rigid KabiPac and Ecoflac Plus are heavier (KabiPac 4.7 times and 3.5 times Viaflo) but they are not flexible hanging bags.
- 100 mL bag and PVC (DEHP or non-DEHP) bag mass: not found. The paper does not test 50 or 100 mL ("we did not test them"). I saw a candidate "40" column in a Bioteq product table (`DL\bioteq_PVC_IV_bag.html`) but the column has no label in the extracted text, so I do not use it.
- Fluid density is not given in this paper. Saline and dextrose densities are in `research/notes/E2_hardware_parameters.md` (other agent's notes, not re-checked here).

Gravity administration set:
- Tubing size, S22 (Erglobal product page, a manufacturer's page; this is an Erglobal flow regulator set, not a generic standard): "Standard tube length: 150 cm" and "Tube diameter: I Ø 3.0 mm, O Ø 4.1 mm", "Soft and kink resistant PVC tubing", "About 20 drops / ml", "15 micron liquid filter in drip chamber". The search snippets said Marg Pharma and Vivan Meditech list the same 3.0/4.1 mm; I did not open those pages. The PLoS One paper S26 uses an "Intrafix Primeline; B. Braun" line of "4.1 mm in outer diameter", which agrees on the outer diameter.
- DERIVED: wall area = pi/4 (4.1^2 - 3.0^2) mm^2 = 6.13 mm^2; bore area = pi/4 (3.0)^2 = 7.07 mm^2. Filled with water, 7.07 g per metre. Empty PVC tubing wall: 6.13 mm^2 times 1.19 to 1.22 g/cm^3 = 7.3 to 7.5 g per metre. For 1.5 m: about 11 g tubing plus about 10.6 g of fluid.
- Mass of a complete set (spike, drip chamber with filter, roller clamp, connector): not found. BD gives length and priming volume only (264 cm, 17 mL) in `research/notes/E2_hardware_parameters.md`, not re-opened. I did not find a set mass on any manufacturer sheet.
- Density of plasticised PVC: S23 (Tygon ND 100-80, medical grade, TOTM plasticiser, Shore A 80): "Specific Gravity D792 1.22" (p. 2). S24 (Nalgene 180 PVC, DEHP, lab tubing "Not intended for medical or medical device use"): "Specific Gravity ASTM D792 1.19" (first column, the property table; the column header row lists "180" first). Typical gravity-set tubing is softer than ND 100-80, so the range 1.19 to 1.22 is the best I have; no sheet for an actual infusion-set tubing.

### Item 5: mechanical disturbance magnitudes

Pulls on the line (all are dislodgement or breakaway forces, which are upper bounds on forces that matter; none measures the routine tug on a line during patient movement):
- S25, Patel 1994, ABS: "forces required to dislodge catheters were (means +/- SEM) 46 +/- 2, 37 +/- 2 and 38 +/- 2 Newtons" for three tapes with no pretreatment; 52 to 64 N with mastisol (adult volunteer forearms, n = 180 pull-outs on two volunteers, piezoelectric transducer on the tubing).
- S27, J Infus Nurs, FT, introduction: "PIVC securements completely pull off when approximately 8 lb of force is placed on the IV catheter" (about 36 N, my conversion) and a breakaway device "separated at 4 ± 1 pounds of force" (about 18 N, my conversion).
- S26, PLoS One 2026, FT: pull-out test of securement devices at 8 mm/s "or until a maximum force of 20 N was reached", n = 10 volunteers. The peak forces per device are only in figures, which I could not read as numbers; the paper's data are on Zenodo (doi 10.5281/zenodo.16317677), which refused my request (HTTP 403). The paper contains no measurement of the force on the line during ordinary movement either.
- S28 (J Clin Med 2020, n = 209, truncated 18 G cannulas): forces only in a box plot. Not extracted.
- Conclusion for the model: no source gives the size or rate of accidental tugs or patient-movement forces on an IV line in newtons. The values above are failure thresholds (4 lb to 64 N). A pull that reaches the hook comes through the tubing and the drip chamber; no source gives that transmission.

Bag swing and pendulum motion:
- No source with an amplitude, frequency or decay of a hanging IV bag after a bump. Search results gave only US 9119909 ("IV holder", snippet only, not opened), which describes a bag swinging on its hook and a damper without any numbers, and general pendulum papers unrelated to IV bags. A simple pendulum estimate f = (1/2 pi) sqrt(g/L) gives about 0.5 to 0.9 Hz for L = 0.3 to 1 m; this is my own physics, not a source, and the bag plus tubing is not a point mass.
- S11 abstract gives the only measured size of the error from vibration: ±10 g or more standard deviation without correction, ±3 g with correction, on a 30 to 40 g bag content.
- S17 says shocks come from "sudden movements of the pole, or impacts during movement" and lists the countermeasures above, but gives no amplitude.

Air currents: no source found.

## (c) Not found

- A datasheet for CZL611 (only retailer snippets: a 5 kg CZL611CD listing with "Creep: 50 g / hr"; I did not open and do not use it) and for TAL220 itself (10 kg and up; the Proto-Pic copy of the TAL220 sheet refused download). Nothing for CZL635 from the manufacturer, only the Phidgets sheet from 2011.
- Any datasheet directly from htc-sensor.com or the CZL manufacturer; all sheets are mirrors.
- HX711 datasheet from Avia's own site; noise-free bits for HX711 and NAU7802 (noise chart in NAU7802 Rev 1.7 is an image; NAU7802 Rev 2.6 not opened).
- Any published weight-based IV monitor that measures flow rate in the 1 to 100 mL/h range against a reference with a stated n and duration. S9 is the only paper with a flow-rate reference and it is at mL/s rates.
- Any published weight-based IV monitor that describes swing, tubing pulls or patient movement and a quantified fix, except the abstract of S11 and the patent text in S17 and S18.
- A product technical sheet for a hospital infusion weight monitor with an accuracy statement. Searches gave only patents.
- Empty-bag mass for 100 mL bags and for PVC (Baxter Intravia, Viaflex, B. Braun Ecobag) bags; mass of a complete gravity set; mass of the drip chamber alone.
- Force on an IV line during routine patient movement; accidental-pull force in newtons from tubing measured in use; pendulum amplitude and decay of a hanging bag; air-current effects.
- ISO 8536-4 text for tubing dimensions (paywalled; I did not attempt to buy or open it).

Leads not opened (do not use their numbers):
- MediDrip, Zenodo record 19552685 (search snippet said mean absolute weight error 1.8 g on 100 mL bags, 30 cycles, alert time 1.2 s); Zenodo returned 403.
- DripControl+ app paper, ResearchGate 374344918 (snippet said a load cell reached "99.61% accuracy" at 100 mL/h against a drop counter); ResearchGate blocked.
- GitHub project CHITTIZONE/IV_version2 (snippet, claims accuracy).
- "Automated intravenous fluid monitoring and alerting system", ResearchGate 311979541.
- Marg Pharma and Vivan Meditech infusion set pages (same 3.0/4.1 mm tubing per snippet).
- US 9119909 (IV holder with damper).
- Odou et al. 2012 and Lannoy et al. 2012 (residual volume of containers, Eur J Hosp Pharm; cited in S21).

## Searches run (generic terms only)

Web: "TAL220 load cell datasheet", "HX711 datasheet pdf", "CZL635 load cell datasheet pdf", "NAU7802 datasheet noise", "TAL220B miniature load cell datasheet", "CZL611 load cell datasheet", "IoT load cell IV bag monitoring infusion flow rate", "weight-based infusion flow rate estimation load cell hook swinging", "gravimetric infusion monitoring bag weight", "infusion bag weight monitor product technical specification", "freeflex bag 250 ml empty bag weight", "Viaflex plastic container empty weight", "gravity IV administration set tubing 3.0 4.1 mm", "Intrafix SafeSet technical data", "tare weight empty IV bag", "PVC medical tubing density", "force to dislodge peripheral intravenous catheter", "IV pole hanging bag oscillation amplitude damping".
Europe PMC (via a local script, `epmc.py`, not committed): combinations of "load cell", "weight sensor", "IV bag", "infusion", "intravenous", "drip", "flow rate", "gravimetric", "weighing", "HX711". Some queries returned HTTP 503 and were not repeated.
