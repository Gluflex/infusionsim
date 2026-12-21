# F_pump: large-volume peristaltic infusion pump, sourced numbers

Date of research: 21.12.2026. All local files are local copies, not committed. Helper scripts, text extractions and digitized curves are local as well and not committed.
pypdf was not in the venv at the start. `pip install pypdf` into `.venv` only was run (7.4.2). The first call hit a file lock; pypdf was present on the second check (another process installed it at the same time). No other installs.

## How to read this note

- "Read" = full text of the PDF through pypdf, unless stated.
- "Figure reading (vector)": the manufacturer plots are vector graphics inside the PDF. I extracted the path coordinates with pypdf and converted them with the axis ticks of the same plot. This is not an eyeball reading. Uncertainty is stated per case. Where a number is printed in the manual itself, it is marked "printed".
- Three of the five manuals are copies hosted on a Shopify CDN (third-party mirror, not the manufacturer site). BD and B. Braun manufacturer URLs were not downloadable (BD 403, bbraun.ch 404). Treat edition and date as the PDF states them, not as "current".
- Quotes are verbatim (Fresenius quotes are German, with my English meaning in brackets).
- Page numbers: S1, S3, S4 printed page = PDF page. S2 (Alaris DFU) uses the printed page, which is the PDF page minus 1 (for example DFU p. 37 = PDF p. 38). S5 uses the PDF page.

## (a) Source table

| # | Document | URL | Local file | What was read | Date (from PDF) |
|---|---|---|---|---|---|
| S1 | B. Braun Infusomat Space and Accessories, Instructions for Use, US, valid for software 586U (86 pp) | https://cdn.shopify.com/s/files/1/1046/1086/files/B-Braun-Infusomat-Space-Pump-Instructions-For-Use.pdf (mirror) | `bbraun_space_ifu_shopify.pdf` | Full text; pp. 12, 19, 44, 48, 52, 66-69 in detail; plots p. 66 as vector data | PDF created 28.08.2015 |
| S2 | Alaris GP Volumetric Pump, Directions For Use, 1000DF00152 Issue 1 (44 pp) | https://cdn.shopify.com/s/files/1/0579/5374/7139/files/Alaris_GP_-_User_manual.pdf (mirror) | `alaris_gp_user_manual_shopify.pdf` | Full text; DFU pp. 8, 13, 17, 21, 25, 28, 34-37; plots on DFU p. 37 (PDF p. 38) as vector data | PDF created 20.12.2006 (old edition, not current) |
| S3 | Fresenius Kabi Agilia VP, Gebrauchsanweisung 4.3 DE (144 pp) | https://www.fresenius-kabi.com/content/dam/fresenius-kabi/ch/documents/Gebrauchsanweisungen/agilia-vp/ifu-agilia-vp-4-3-de.pdf | `fk_ifu_agilia_vp_4_3_de.pdf` | Full text; pp. 8, 38, 42, 46, 90, 92-96, 107-110; plots pp. 108-109 as vector data | PDF created 07.11.2024 |
| S4 | Fresenius Kabi Agilia VP MC, Gebrauchsanweisung 4.3 DE (184 pp) | https://www.fresenius-kabi.com/content/dam/fresenius-kabi/ch/documents/Gebrauchsanweisungen/agilia-vp-mc/ifu-agilia-vp-mc-4-3-de.pdf | `fk_ifu_agilia_vp_mc_4_3_de.pdf` | Only section 15.10 (pp. 130-131) and the start of 18.10; same numbers as S3 | PDF created 07.11.2024 |
| S5 | Volumat MC Agilia, Instructions for use, 3387-2 INT (70 pp) | https://cdn.shopify.com/s/files/1/0579/5374/7139/files/Agilia_Volumat_MC.pdf (mirror) | `agilia_volumat_mc_shopify.pdf` | Full text; pp. 13, 39-41, 51-54, 57 | PDF created 22.07.2010 (old edition) |
| S6 | Fresenius Kabi Agilia VP MC Connect data sheet IFT264 (2 pp) | https://fresenius-kabi.com/content/dam/fresenius-kabi/gb/products/product-documents/medtech/agilia-connect-vp/IFT264%20Agilia%20VPMC%20Connect%20Data%20Sheet.pdf.coredownload.inline.pdf | `fk_agilia_vpmc_connect_datasheet.pdf` | Full text | PDF created 24.10.2017 |
| S7 | Rosa, Silva, Nunes, Nascimento, Zanuzzio, Moriya: Accuracy of Control of Infusion Pumps in the Post-Market, J Global Clinical Engineering 8(1) 2026, pp. 66-72 (CC BY, independent) | https://globalce.org/index.php/GlobalCE/article/download/346/194/3072 | `globalce_2026_346.pdf` | Full text (7 pp). Trumpet figures not digitized | accepted 21.12.2025, online first 04.03.2026 |
| S8 | Atanda et al., Flow rate accuracy of infusion devices within healthcare settings: a systematic review, Ther Adv Drug Saf 2023 | https://pmc.ncbi.nlm.nih.gov/articles/PMC10363896/ | `pmc10363896_atanda_2023.html` | Full text HTML. Review only; no new numbers used | 2023 |
| S9 | Silva et al., Precision and reliability study of hospital infusion pumps: a systematic review | https://pmc.ncbi.nlm.nih.gov/articles/PMC10023007/ | `pmc10023007_silva_precision_review.html` | Full text HTML. Review only; no numbers used | 2023 |
| S10 | A Study for Regulating Flow Fluctuation and Preventing Backflow of Peristaltic Pump (Korean journal, rotary 3-roller pump, not an infusion pump) | https://koreascience.kr/article/JAKO201608259727563.page?lang=en | `koreascience_JAKO201608259727563.html` | Abstract only. Not used | 2016 |

Pump types: Space, Agilia VP and Agilia Volumat MC are linear finger peristaltic pumps (Agilia VP says so explicitly, S3 p. 8). S7 says its three pumps have "linear peristaltic mechanisms" and does not name the model.

---

## 1. Claimed flow rate accuracy and conditions

| Pump (source) | Claim | Conditions | Quote | Where |
|---|---|---|---|---|
| Infusomat Space (S1) | +-5 % of set rate | IEC/EN 60601-2-24; data "determined with the Infusomat Space line (870 0036 SP)"; can change with other sets | "Accuracy of set delivery rate +- 5 % according to IEC/EN 60601-2-24" | S1 p. 68, technical data |
| Alaris GP (S2) | +-5.0 % (95 % confidence / 80 % population) | Nominal: rate 1-1200 mL/h, set 60593, 18 G x 40 mm needle, de-ionised degassed water, 23 +-2 C, head height +300 +-30 mm, back pressure 0 +-10 mmHg | "Rate Accuracy is +-5.0% [95% Confidence Interval / 80% Population], achieved under nominal conditions" | S2 DFU p. 36 (PDF p. 37) |
| Agilia VP and VP MC (S3, S4) | +-5 % cumulative over 96 h, max. 10 L | back pressure 0 mmHg, container height 50 cm; IEC 60601-2-24 | "+- 5 % bei 96 Stunden und einem maximalen Infusionsvolumen von 10 Litern" [+-5 % at 96 hours and max. 10 litres] | S3 p. 95; S4 p. 130 |
| Volumat MC Agilia (S5) | +-5 % on 96 h, 10 L; manual bolus +-5 % or +-0.2 mL | IEC 60601-2-24 | "+- 5% on 96h with an infusion of 10 liters maximum" | S5 p. 53 |
| Agilia VP MC Connect (S6) | +-5 %, "even better in most clinical situations" (data sheet wording) | not given | see file | S6 |

Bolus volume accuracy (S2 p. 36): 1 mL at 10 mL/h typical -4.1 % (max -3.2, min -5.5); 100 mL at 1200 mL/h typical -1.3 %. Direct bolus Agilia VP: <= 10 mL +-0.5 mL, > 10 mL +-5 % (S3 p. 96).

Low-rate warning (S3 p. 94, S4 p. 130): "Die Genauigkeit kann reduziert sein, wenn die Infusions-Förderrate unter 1mL/h liegt." [accuracy may be reduced below 1 mL/h]. S3 p. 107: starting below 5 mL/h can delay drug delivery because of a longer start-up phase, and a syringe pump is recommended for critical drugs below 5 mL/h.

Note for the model: the +-5 % claims are mean-rate claims over a long period. The short-window numbers in item 4 are much wider at 1 mL/h.

## 2. Influence of height, back pressure, temperature, viscosity, set wear

**Alaris GP (S2 DFU p. 36, note 4; all conditions "5-40 C, head height -0.5 to +0.5 m", values are changes in system accuracy):**
- Head height (bag relative to pump): -3.4 (+-1.3) % at -0.5 m; 0.0 (+-1.1) % at +0.5 m. The nominal height is +300 mm. Set must hang at least 300 mm above the pump (DFU p. 13).
- Back pressure: +2.0 (+-1.3) % at -100 mmHg; -13.4 (+-1.8) % at +800 mmHg. Quote: "Back Pressure: nominally +2.0 (+-1.3)% at -100 mmHg, -13.4 (+-1.8)% at +800 mmHg respectively". Note 3: tested for all fluids, 24 h, back pressure -100 to +800 mmHg.
- Temperature: -5.7 (+-1.5) % at 5 C; +0.3 (+-1.7) % at 40 C (reference 23 C).
- Duration: "nominally -1.1 [+-0.2] % over 24 hours of continuous use". Set change interval: "The set change interval is 24 hours." (DFU p. 20).
- Viscosity: note 3 says tests used distilled water, 20 % lipid, 50 % glucose, 0.9 % saline and 5 % alcohol. No separate viscosity coefficient is given.
- Container: open the air vent for glass or semi-rigid containers, otherwise a partial vacuum affects accuracy (DFU p. 8).

**Agilia VP (S3 p. 95; same in S4 p. 131, S5 p. 53):**
- Back pressure (test: container height 50 cm): +39.9 kPa (= 300 mmHg) about -3 %; +13.33 kPa (= 100 mmHg) about -1.5 %; -13.33 kPa about +1.5 %. Values "aus Mittelwerten" [from mean values].
- Container height wrong (test: back pressure 0): -0.5 m gives -10 %; +0.2 to +0.8 m gives +-3 %. ("Behälterhöhe -0,5 m: -10 %", "+0,2 -> 0,8 m: +-3 %".) The sign convention, "-0.5 m" = 0.5 m below the pump, is my reading of the table.
- Viscosity and temperature: S3 p. 94 states accuracy "may be influenced" by the infusion set type, fluid viscosity and temperature. No coefficients.
- Set wear: S3 p. 90, "Die mechanischen Merkmale des Infusionssets zusammen mit der Infusionspumpe sind für eine Pumpenleistung von maximal 10 Litern über einen Zeitraum von 96 Stunden ausgelegt." [set plus pump designed for max. 10 L over 96 h].
- Drift 96 h, my reading of printed numbers in S3 pp. 110: at 25 mL/h, the 31 min window error is -4.3 / -4.5 % (max/min) in the first 2 h and -0.8 / -1.2 % in the last 2 h of the 96 h run, a drift of about +3.5 % of rate. At 1 mL/h, 31 min window: first 2 h +0.6 / -4.2 %, last 2 h +3.6 / -1.2 %, drift roughly +3 %.

**Infusomat Space (S1):**
- Height: "Changes in position of pump height in relation to patient during infusion may lead to minor changes in flow accuracy." (p. 12). No number.
- Set wear: "Pumping accuracy is maintained for a minimum of 96 hours." (p. 68).
- Back pressure, temperature, viscosity: no accuracy coefficients in this IFU (searched for: height, back pressure, viscos, temperature).
- Technical data apply to the Space line 870 0036 SP only (p. 69).

**Independent (S7, section 4 of this note):** at 25 mL/h with +100 mmHg and -100 mmHg ambient pressure on the balance, mean errors changed by up to about 5 percentage points between conditions, and signs did not follow the manufacturer's trend. See item 7.

## 3. Occlusion

**Downstream pressure thresholds.**
- Space: 9 levels, 225 to 900 mmHg (S1 p. 69, "9 levels from 225mmHg to 900 mmHg"). Mechanical limit under fault 1575 mmHg.
- Alaris GP: L2 about 230 (+-135) mmHg, L5 about 460 (+-185), L8 about 725 (+-200) for rate <= 200 mL/h; L8 about 950 (+-300) for > 200 mL/h; max. alarm pressure 1250 mmHg (S2 DFU p. 36). Rate above 200 mL/h forces L8 (DFU p. 16).
- Agilia VP: variable mode 50 to 750 mmHg in steps of 25 (50-250) and 50 (250-750), or 3 levels (low 50-300, middle 150-600, high 250-750); pressure accuracy "< 500 mmHg: +-75 mmHg, > 500 mmHg: +-15 %" (S3 pp. 93-96).
- Volumat MC Agilia: 50 to 750 mmHg; 3-level example 100 / 400 / 750 mmHg (S5 p. 53).

**Time to downstream alarm (the most useful table for the model):**

Space (S1 p. 69, table "Time to occlusion alarm [min]", read from a layout extraction; times are mm:ss; "typ." pressure):

| Level (pressure) | 1 mL/h | 25 mL/h | 100 mL/h | Max post-occlusion bolus |
|---|---|---|---|---|
| 1 (typ. 226 mmHg) | 9:07 | 0:33 | 0:07 | 0.0347 mL |
| 5 (typ. 563 mmHg) | 25:53 | 1:14 | 0:15 | 0.0987 mL |
| 9 (typ. 900 mmHg) | 46:50 | 2:06 | 0:24 | 0.1787 mL |

Alaris GP (S2 DFU p. 36), pressure setting minimum / maximum:
- 1.0 mL/h: "At Minimum Pressure, time to alarm at 1.0ml/h is nominally 16 [+-2] minutes (Maximum <28 min)"; at maximum pressure 65 [+-4] min (max < 95 min).
- 25 mL/h: minimum pressure 29 [+-3] s (max < 50 s); maximum pressure 119 [+-7] s (max < 3 min).
- Condition: nominal conditions of note 2 (18 G needle, 260 cm set 60593).

Agilia VP / VP MC (S3 p. 95, upper limits only, "Okklusionsalarm-Reaktionszeit", 20 C, set VLST00, 270 cm):

| Rate | threshold 50 mmHg | threshold 750 mmHg |
|---|---|---|
| 0.1 mL/h | < 3 h | < 24 h |
| 1 mL/h | < 15 min | < 2 h |
| 25 mL/h | < 30 s | < 4 min |

Volumat MC Agilia (S5 p. 53, typical, "can vary by +-20 % depending on the device and the infusion set"):

| Rate | 100 mmHg | 300 mmHg | 400 mmHg | 750 mmHg |
|---|---|---|---|---|
| 1 mL/h | 7 min | 22 min | 34 min | 58 min |
| 25 mL/h | 15 s | 45 s | 56 s | 1 min 52 s |
| 100 mL/h | 2 s | 9 s | 12 s | 27 s |

Derived by me (not in any manual): volume pumped until alarm = rate x time. Space L9 (900 mmHg): 1 mL/h 0.78 mL, 25 mL/h 0.88 mL, 100 mL/h 0.67 mL. Space L1 (226 mmHg): 0.15 mL, 0.23 mL, 0.20 mL. Volumat MC 750 mmHg: 0.97 mL, 0.78 mL, 0.75 mL. Volumat MC 100 mmHg: 0.12 mL (1 mL/h), 0.10 mL (25 mL/h). That gives an effective set compliance of roughly 0.7 to 1.3 microlitre per mmHg for these sets. It is not constant between rates, so the alarm time includes sensor delay or relaxation. This is an estimate from alarm times, not a measured compliance.

**Bolus released after the occlusion clears.**
- Space: table above, max 0.0347 / 0.0987 / 0.1787 mL at levels 1/5/9 (S1 p. 69). "Post occlusion bolus reduction is automatically initiated by the pump." (S1 p. 52). "Maximum posts occlusion bolus volume 2ml" appears as a fault-condition limit (p. 69).
- Alaris GP at 25 mL/h: "<0.45 ml" at minimum alarm threshold, "<0.95 ml" at maximum threshold (S2 DFU p. 36).
- Agilia VP at 25 mL/h, both 50 and 750 mmHg: "-0,05 <= X <= 0,35 mL" (S3 p. 96). "Die Infusionspumpe läuft kontrolliert rückwärts, um das Bolusvolumen beim Okklusionsabbau zu reduzieren." [pump runs backwards in a controlled way to reduce the bolus]. Data sheet S6: "Anti-bolus system ... (0,35 mL max.)".
- Volumat MC Agilia: "< 0.2 ml" below 100 mL/h, "< 0.3 ml" above (S5 p. 54).

**Upstream occlusion.**
- Space: upstream pressure sensor between container and pump, 9 levels from -90 to -160 mmHg (pressure reduction) (S1 pp. 44, 69).
- Agilia VP: limit for detecting an occlusion before the pumping mechanism, "<= 1,0 mL (ohne Tropfensensor)", "<= 0,7 mL (mit Tropfensensor)" (S3 p. 96). The Volumat MC upstream alarm is "Only without drop sensor" (S5 p. 40), i.e. with a drop sensor the upstream pressure check is replaced by drop-rate control.
- Alaris GP: UPSTREAM OCCLUSION alarm exists (DFU pp. 24, 34); the DFU gives no threshold or time. The optional flow sensor (drop counter) alarms NO FLOW and FLOW ERROR.

## 4. Start-up and trumpet curves

All trumpet windows are 2, 5, 11, 19, 31 min (IEC 60601-2-24), second hour of the run unless stated. Values in %: maximum error / minimum error of the mean flow in the window, relative to the set rate.

### 4a. Printed numbers (Agilia VP, S3 pp. 108-110, test set VLST00, distilled water, 10 s sampling)

Mapping of labels to windows is by the order in the page text and by the x positions of the labels (monotone, left to right). Which of two plots on a page is "first 2 h" versus "last 2 h" follows the figure captions (Abb. 13, 14, 16, 17). Cross-check: the 25 mL/h first-2-hours mean error of about -4.5 % matches my reading of the start-up curve (item 4c).

| Rate, run time | | 2 min | 5 min | 11 min | 19 min | 31 min |
|---|---|---|---|---|---|---|
| 1 mL/h, first 2 h of 96 h (Abb. 13, p. 108) | max | +25.1 | +12.9 | +4.3 | +1.7 | +0.6 |
| | min | -43.2 | -11.7 | -7.7 | -3.7 | -4.2 |
| 1 mL/h, last 2 h of 96 h (Abb. 14, p. 109) | max | +31.7 | +15.2 | +9.0 | +5.2 | +3.6 |
| | min | -47.4 | -10.2 | -4.7 | -2.0 | -1.2 |
| 25 mL/h, first 2 h (Abb. 16, p. 110) | max | -2.5 | -3.5 | -4.1 | -4.2 | -4.3 |
| | min | -6.3 | -5.3 | -4.7 | -4.7 | -4.5 |
| 25 mL/h, last 2 h of 96 h (Abb. 17, p. 110) | max | +1.1 | 0.0 | -0.5 | -0.7 | -0.8 |
| | min | -3.0 | -1.9 | -1.3 | -1.3 | -1.2 |

Note that at 25 mL/h in the first two hours both the max and min curves are below zero, so this set and pump delivered about 4.5 % too little although the manual claims +-5 %.

### 4b. Figure reading (vector) from the manuals, trumpet

Method: path coordinates of marker symbols (rectangle = max, diamond = min, triangle = overall mean, identified from the legend) and tick marks of the axes. Fit residual of the axis calibration is 0.04 to 0.08 pt, which is below 0.05 % (25 mL/h) and 0.1 % (1 mL/h). The marker symbols are 2 pt wide, so the reading uncertainty from marker centring is about +-0.4 % (25 mL/h) and +-0.8 % (1 mL/h). The triangle values reproduce the printed "Overall Mean Error" labels (0.7, 0.7, 0.6, -0.4 %) within 0.1 %, which supports the calibration.

**Alaris GP (S2 DFU p. 37, PDF p. 38). The plot also has a 1 min window.**

| Rate, period | | 1 min | 2 min | 5 min | 11 min | 19 min | 31 min | printed mean |
|---|---|---|---|---|---|---|---|---|
| 1 mL/h initial (2nd hour) | max | +20.3 | +12.7 | +6.4 | +3.9 | +2.3 | +1.7 | +0.7 |
| | min | -22.0 | -8.0 | -5.0 | -1.5 | -0.6 | +0.5 | |
| 1 mL/h after 24 h | max | +17.9 | +12.4 | +5.0 | +2.8 | +2.0 | +1.7 | +0.7 |
| | min | -24.7 | -7.8 | -2.5 | -1.7 | -0.6 | +0.2 | |
| 25 mL/h initial | max | +2.1 | +1.4 | +1.1 | +1.0 | +1.0 | +1.0 | +0.6 |
| | min | -0.7 | -0.3 | +0.1 | +0.2 | +0.2 | +0.4 | |
| 25 mL/h after 24 h | max | +1.0 | +0.2 | -0.1 | -0.2 | -0.2 | -0.2 | -0.4 |
| | min | -1.7 | -1.1 | -0.7 | -0.5 | -0.5 | -0.5 | |

(The 2 min rectangle is plotted at x = 1.9 min; I treated it as 2 min.)

**Infusomat Space (S1 p. 66, "Measured values for second hour", measurement interval 0.5 min).** The glyphs of the axis labels are outlined shapes, not text. I rebuilt the page from the path data and read the labels from my own render, so the label reading carries some risk: the 1 mL/h panel axis is read as +-100 % (grid lines +-50 %), the 25 and 100 mL/h panels as +-10 % (grid lines +-5 %). The windows are the x categories 2, 5, 11, 19, 31 (box edges at 2 and 31).

| Rate | | 2 min | 5 min | 11 min | 19 min | 31 min |
|---|---|---|---|---|---|---|
| 1 mL/h | Ep max | +32.8 | +23.4 | +13.3 | +3.8 | +3.2 |
| | Ep min | -37.8 | -25.8 | -16.3 | -6.3 | -6.9 |
| 25 mL/h | Ep max | +2.1 | +0.6 | +0.3 | +0.1 | +0.1 |
| | Ep min | -1.8 | -1.0 | -0.5 | -0.2 | -0.3 |
| 100 mL/h | Ep max | +0.3 | 0.0 | -0.1 | -0.2 | -0.2 |
| | Ep min | -0.6 | -0.4 | -0.4 | -0.4 | -0.3 |

Reading uncertainty: 25 and 100 mL/h about +-0.1 %. 1 mL/h about +-0.5 % absolute from the path data, plus the label risk above.

**Volumat MC Agilia (S5 p. 57):** plots only (axis +-50 % for 1 mL/h, +-15 % for 25 mL/h). Not digitized.

**Independent (S7):** only mean errors per period printed (Table 1, 2). Trumpet figures 2 and 3 not digitized.

### 4c. Start-up curves (figure reading, vector coordinates)

Instantaneous or short-interval flow versus time, first 120 min. Digitized series are in local files, not committed, named `digitized_startup_*.csv` (columns t_min, flow_mL_per_h). Time axis uncertainty about +-0.06 min; flow uncertainty +-0.02 mL/h (1 mL/h plots) and +-0.2 mL/h (25 mL/h plots). Sample interval: Space 30 s (printed), Alaris about 30 s (240 points over 120 min), Agilia printed "Abtastzeit 10 s" but the plot holds 616 points, so I treat its spacing as about 12 s. The Alaris 25 mL/h series has one gap (about 1.5 min near t = 2 to 3.4 min). Volume deficits below are computed from the digitized series, assuming the flow before the first sample equals the first sample.

| Pump and rate | Mean flow 0-2 min | 2-5 min | 5-11 min | 60-120 min | Volume 0-5 min vs ideal | Volume 0-31 min vs ideal | 0-120 min |
|---|---|---|---|---|---|---|---|
| Alaris GP 1 mL/h | 0.60 | 1.06 | 0.99 | 1.01 | -17 % (-0.014 mL) | -4 % | -0.3 % |
| Agilia VP 1 mL/h | 0.61 | 1.12 | 0.90 | 1.00 | -11 % (-0.009 mL) | -6 % | -1.8 % |
| Space 1 mL/h | 1.47 | 1.30 | 1.06 | 0.99 | +37 % (+0.028 mL) | +6 % | +0.9 % |
| Alaris GP 25 mL/h | 25.3 | 25.3 | 25.3 | 25.1 | +1 % | +1 % | +0.7 % |
| Agilia VP 25 mL/h | 21.0 | 24.1 | 23.7 | 23.9 | -10 % (-0.21 mL) | -5.6 % | -4.8 % |
| Space 25 mL/h | 25.4 | 25.0 | 24.9 | 25.0 | +0.7 % | 0.0 % | 0.0 % |

Shape: Alaris GP and Agilia VP at 1 mL/h start with near-zero flow for about 1 min (first samples 0.1 and 0.0 mL/h; Agilia VP shows a 3.7 mL/h spike at 1.4 min), reach nominal in about 2 min. The Space start-up at 1 mL/h shows an initial overshoot (1.71 mL/h at 0.5 min, falling to about 1.1 by 5 min). Alaris DFU p. 37: the start-up curve "exhibit[s] the delay in onset of delivery due to mechanical compliance".

## 5. Short-term flow pattern

Not found as a stated per-stroke volume, pulsation frequency or backflow volume in any of the manuals or the independent papers I opened. What exists:

- Alaris DFU p. 37: "the action of the pumping mechanism and variations cause short-term fluctuations in rate accuracy". No numbers beyond the trumpet curves.
- Agilia VP: pump "verwendet eine Fingerpumpe" [uses a finger pump] (S3 p. 8). The pump runs backwards at occlusion release (S3 p. 96). No stroke volume.
- Digitized start-up curves (item 4c) give the short-term pattern at the plot sampling interval (30 s Space, 10 s nominal Agilia), which is slower than a pump cycle, so they show the sampled-average flow, not the stroke ripple. Standard deviation of the individual samples in the steady state (60-120 min), my computation from the vectors:
  - Alaris GP: 1 mL/h sd 0.15 mL/h (15 %); 25 mL/h sd 0.34 mL/h (1.4 %).
  - Agilia VP: 1 mL/h sd 0.40 mL/h (40 %, includes isolated spikes up to 3.5 mL/h and dips below 0); 25 mL/h sd 2.1 mL/h (8.5 %, range 19 to 30 mL/h).
  - Space: 1 mL/h sd 0.23 mL/h (23 %, range 0.15 to 1.58); 25 mL/h sd 1.27 mL/h (5 %, range 22.7 to 27.2).
- Rotary 3-roller pump paper (S10, abstract only): flow fluctuation and backflow come from the rollers disengaging. Not an infusion pump finger mechanism; not used.
- Patents on linear peristaltic pumps turned up in search snippets (claims about backflow and trapped-fluid surges). They were not downloaded (outside the allowed source types), so I give no numbers from them.

## 6. Other behaviour

| Item | Space (S1) | Alaris GP (S2) | Agilia VP (S3) / Volumat MC (S5) |
|---|---|---|---|
| KVO | Service-configured. Delivery rate >= 10 mL/h: KVO 3 mL/h; < 10 mL/h: KVO 1 mL/h; < 1 mL/h: KVO = programmed rate (default 0.1) (p. 68) | "KVO rate (5ml/h)"; if the set rate is lower, the pump keeps the set rate; beeps every 5 s (p. 16) | VP: 1 to 20 mL/h, default 1; if programmed rate is lower, programmed rate kept; KVO off means the pump stops and the lights flash red (S3 pp. 46, 92). Volumat MC: "KVO Rate: 1 ml/h or set flow rate (flow rate below 1 ml/h)" (S5 p. 51) |
| When VTBI is reached | Alarm "VTBI infused", then KVO if enabled (pp. 48, 52) | "VTBI DONE / INFUSING KVO", continues at KVO (p. 16) | "Alarm Stop/KVO": VTBI complete, KVO per configuration (S5 p. 39) |
| Air in line | Ultrasonic. Accumulation limit 1 mL per 15 min of bubbles >= 0.01 mL, configurable 0.5-3.8 mL/h; single bubble configurable 0.02-0.3 mL (pp. 68-69) | Ultrasonic. Single bubble configurable: 50 / 100 / 250 / 500 uL settings, measured nominal 54 / 108 / 262 / 514 uL; accumulation 1 mL over 15 min; default data set limit 100 uL (pp. 23, 36) | VP: total air volume over 15 min 10-2000 uL, single bubble ("Luftfilter") 0-250 uL (S3 p. 93) |
| Priming volume of the set | Printed on each set label, not in the IFU (p. 19) | Not stated in the DFU | VP: "Füllvolumen des Infusionssets (ca. 26 mL)" (S3 p. 42). Volumat MC: "~ 25 ml" (S5 p. 13). Prime rate 1200 mL/h (VP) or 1500 mL/h (MC) |
| Drop sensor | None in this IFU. Uses the upstream pressure sensor and downstream pressure sensor | Optional IVAC Model 180 flow sensor clipped to the drip chamber. It monitors the drop rate and alarms NO FLOW and FLOW ERROR, detects empty containers (DFU p. 27). No stated accuracy | Optional Agilia Drop Sensor: container-empty detection, "Einfache Rate" mode, limit on flow deviation "-70 % <= X <= +250 %" (VP, S3 p. 96); Volumat MC "flow rate is controlled at -50%, +100%" (S5 p. 41). With the sensor the upstream occlusion alarm is not used |
| Pump mechanism | Peristaltic fingers and membrane (p. 77, cleaning text) | Not described | Finger pump (S3 p. 8) |

Fault-condition volumes: Space 1.4 mL (p. 68); Alaris < 10 mL/h +-0.25 mL, < 100 mL/h +-0.5 mL, >= 100 mL/h +-2 mL (p. 36); Volumat MC 1 mL (S5 p. 41).

## 7. Independent bench studies

**S7: Rosa et al. 2026, J Global Clinical Engineering (opened, full text).**
- Setup: analytical balance Sartorius BP221S, 18 G needle, pump set and recommended container height from the manufacturer, water for medical use, 23 +-2 C, 65 +-15 % RH, oil layer against evaporation, evaporation correction, IEC 60601-2-24:2012 test method. Pressure tests in an acrylic chamber around the balance (+100 mmHg, -100 mmHg).
- Pumps: three pumps of the same (unnamed) model with "linear peristaltic mechanisms" from a paediatric ICU, new and unopened, manufacturer claim +-5 %. n = 3 pumps; number of repeats per pump not stated.
- 1 mL/h, 24 h, ambient pressure: overall mean error from the trumpet analysis, second hour (T1) and last hour (T2):

| Pump | T1 (2nd hour) | T2 (last hour) |
|---|---|---|
| 1 | -3.78 % | +3.46 % |
| 2 | -11.36 % | -1.64 % |
| 3 | -8.75 % | +0.94 % |

- 25 mL/h, 2 h, T2 (last hour):

| Pump | ambient | +100 mmHg | -100 mmHg |
|---|---|---|---|
| 1 | -6.04 % | -4.29 % | -7.84 % |
| 2 | -6.49 % | -5.81 % | -12.57 % |
| 3 | -6.83 % | -6.79 % | -6.73 % |

- Further statements (abstract and p. 70): all pumps "consistent delay of approximately 11 min in completing the 24 h infusion period"; two of three failed +-5 % at 1 mL/h; all deviated at 25 mL/h; Pump 1 trumpet curve at 1 mL/h "reveals significant amplitude variability in flow".
- Limits: model and mechanism name not given, no n of repeats, no viscosity, no height change. Pressure was applied to the balance chamber, not through a downstream resistance. Possible link to the Agilia VP result: Agilia VP 25 mL/h gives about -4.5 % in the first 2 h in the manufacturer plot. S7's -6 % at 25 mL/h is of similar sign and size, but the models are not stated to match.

**Reviews opened (no new primary numbers):**
- S8 Atanda 2023: 8 studies; cites Hobbs 2019 for "significant effect of height, back pressure and pump brand on the mean flow rate". Hobbs 2019 covers ambulatory elastomeric and electronic pumps; I did not open it (snippet only), so I use no number from it.
- S9 Silva et al.: review of 15 studies, includes studies on gravimetric testing of syringe and peristaltic pumps; no per-pump numbers used.

## (c) What was searched for and not found

- Manufacturer-site manuals for B. Braun (bbraun.ch link 404), BD Alaris (bd.com 403). The B. Braun, Alaris and Volumat MC manuals used are mirrors; the Alaris GP DFU is a 2006 PDF and the Volumat MC manual a 2010 PDF, so numbers may not match the current products.
- Baxter Sigma Spectrum / Novum IQ and ICU Medical Plum 360 manuals: not searched. Reason: three pumps with downloadable manuals were found; time. These are gaps in coverage.
- Alaris 8100 LVP module manual: not searched.
- Per-stroke or per-cycle volume, pulsation frequency, ripple amplitude and backflow volume of a commercial linear-finger infusion pump: not found in any manual or independent paper I could open. Search snippets pointed to patents, hemodialysis and bioprinting peristaltic papers and a Korean rotary pump paper. Lee, Kang, Chun 2018 (Flow Meas Instrum 62:105) on dynamic gravimetric analysis of pulsating flow was identified through a bibliography entry only; not opened, not downloadable in my search. Snijder et al. 2015 (Biomed Tech 60:277) review of flow variability was identified but not opened (no open PDF found).
- Numeric viscosity or temperature coefficients for Space and Agilia: not given. Alaris gives temperature, head height, back pressure and duration coefficients; viscosity only as a list of fluids tested.
- Printed numeric trumpet values for Space, Alaris GP and Volumat MC: not printed, plots only (my vector readings are in item 4b). Volumat MC plots (S5 p. 57) not digitized.
- Time to alarm at 25 mL/h and 1 mL/h for Agilia VP at intermediate thresholds: only the two extremes (50 and 750 mmHg) are given, as upper limits.
- Independent gravimetric studies of named large-volume pumps (Infusomat, Alaris, Volumat, Spectrum) with changed bag height or back pressure: only S7 found, model unnamed. Older studies appeared as search snippets only and were not opened (Crit Care Med 1989 on Abbott 4P, IVAC 560, Travenol 6200: publisher page 403; Anaesth Intensive Care 1995;23:605: publisher page 403). No numbers are taken from them.
- Bag height effect on Space: qualitative only.
- Set priming volume for the Alaris GP and Space sets: not stated in the manuals.
- Drop sensor accuracy (drops per mL for the Alaris and Fresenius flow sensors): not stated.

## Ten numbers most useful for the model

1. Agilia VP, 25 mL/h, first 2 h: mean error about -4.5 %, trumpet at 2 min -2.5 / -6.3 % (S3 p. 110, printed).
2. Agilia VP, 1 mL/h trumpet 2 min window: +25.1 / -43.2 % (first 2 h), +31.7 / -47.4 % (last 2 h) (S3 pp. 108-109, printed).
3. Alaris GP, 1 mL/h trumpet 2 min: +12.7 / -8.0 %, 31 min +1.7 / +0.5 % (S2 p. 37, figure reading).
4. Space, 1 mL/h trumpet 2 min: +32.8 / -37.8 %, 31 min +3.2 / -6.9 %; 25 mL/h 2 min +2.1 / -1.8 % (S1 p. 66, figure reading, axis-label risk).
5. Start-up at 1 mL/h: Alaris and Agilia deliver about 0.6 mL/h mean over the first 2 min, volume deficit -0.009 to -0.014 mL at 5 min; Space overshoots +0.028 mL (figure reading, S1/S2/S3).
6. Occlusion time to alarm, Space level 9 (900 mmHg): 46:50 at 1 mL/h, 2:06 at 25 mL/h; level 1 (226 mmHg): 9:07 and 0:33 (S1 p. 69).
7. Post-occlusion bolus: Space 0.035 to 0.18 mL (level 1 to 9); Alaris < 0.45 / < 0.95 mL at 25 mL/h; Agilia -0.05 to +0.35 mL (S1 p. 69, S2 p. 36, S3 p. 96).
8. Back pressure and bag height: Alaris -13.4 % at +800 mmHg, +2.0 % at -100 mmHg, -3.4 % at -0.5 m; Agilia -3 % at 300 mmHg, -10 % at -0.5 m (S2 p. 36, S3 p. 95).
9. Set life and drift: Space accuracy kept 96 h; Alaris -1.1 % over 24 h, set change 24 h; Agilia design 10 L / 96 h with about +3 % drift in the 31 min window rate between hour 2 and hour 96 (S1 p. 68, S2 p. 36, S3 pp. 90, 110).
10. Independent: three same-model peristaltic pumps at 25 mL/h gave -6.0 to -6.8 % (T2) and at 1 mL/h -3.8 to -11.4 % in the second hour; pressure of +-100 mmHg moved mean error by -12.6 to -4.3 % (S7 pp. 69-70).
