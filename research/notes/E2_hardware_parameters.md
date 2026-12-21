# E2 hardware parameters for a gravity IV infusion (stream E2)

Date of work: 21.12.2026. Stream: E2 "hardware_parameters". Notes written by the research agent under the research rules of the build (each source listed with its read level; downloads are untrusted and not committed).
Downloads: local copies, not committed (file names in section 2).
Helper scripts: local, not committed.

Nothing in these notes is a clinical dosing input. Values are for a research model only.

## 1. Answer to the task question (short)

- IV bags: the best sourced numbers are the Baxter Viaflex overfill and maximum-addition table and the Fresenius freeflex+ overfill table, both reproduced in a 2022 Canadian hospital volume table (CCMB). They trace to a Baxter document (VIAFLEX Maximum Additive Volume, undated) that I did not open. B. Braun Excel, Ecoflac and the Baxter package insert were not found. Bag dimensions and the residual volume of an empty bag were not found.
- Gravity sets: BD 20 drops/mL (42000) and BD 60 drops/mL (42434E) product pages give length (264 cm), priming volume (17 mL and 23 mL), tubing type and Y-site count. No gravity-set tubing inner diameter, drip chamber volume or Y-site dead volume was found. No 15 micrometre or 0.2 micrometre filter hold-up value was found for a gravity set.
- Cannulas: BD Insyte Autoguard 24G (381512) gives inner diameter 0.521 mm, outer diameter 0.699 mm, length 19 mm and gravity flow 20 mL/min. Priming volume was not found for any cannula. 22G BD gives 0.648 mm and 35 mL/min (snippet only). 26G not found. Terumo Surflo 24G numbers came from search snippets only.
- Flow test head: ISO 10555-5:1996 Annex B (full text of the sample PDF read) uses a constant-level tank with a hydrostatic head of 1000 mm (plus or minus 5 mm), water at 22 C plus or minus 2 C, and a target flow of 525 mL/min plus or minus 25 mL/min. The 2013 edition could not be opened (publisher preview blocked), so I cannot say whether the 2013 edition keeps this test. The gravity infusion set is not what this annex tests (it tests a catheter).
- Fluid properties: water density and viscosity at 20, 30, 40 C, NaCl and glucose solution density and viscosity at 0, 0.5 and 1.0 mol/kg, from the NIST ThermoML record of Comesana et al. (2003), which I parsed from the raw XML. Derived values for 0.9 % NaCl and for 5 % and 10 % dextrose are in section 5. Surface tension values, Ringer lactate, and any density for dextrose and Ringer lactate were not found.
- Diffusion: glucose at infinite dilution in water, Taylor dispersion (Mogi et al. 2007, ThermoML XML read): 6.05e-10 m2/s at 20 C, 6.76e-10 m2/s at 25 C, 9.97e-10 m2/s at 40 C. No NaCl or gentamicin value was found in an opened source.
- PVC tubing: Shore A hardness of DEHP plasticised PVC compounds is 80 to 82 in a Danish EPA report (read). Tensile values of two DEHP compounds were read. No Young's modulus, creep compliance or stress relaxation data for plasticised PVC tubing were found.
- Sorption (the most useful numbers for a loss model): diazepam in PVC tubing at 1 mL/h lost 85.58 % to 93.91 % (Sci Rep 2019, raw text checked); insulin in PVC at 1 mL/h lost 32.56 % to 43.53 % (same paper, raw text checked); nitroglycerin in PVC lost 39.7 % (SD 12.7) at the distal end (secondary summary of a 1989 study). Diazepam and isosorbide dinitrate egress from a PVC-containing double-lumen extension tube at 2.5 mL/h were read from a 2016 full-text paper (raw text checked for the ranges). For ampicillin, gentamicin, ceftriaxone, quinine and aminophylline I found no direct sorption number. One snippet says gentamicin does not sorb to PVC bags and tubing (not verified in full text).
- Surprises: the search snippet that said a paper described a cannula gravity flow test with an adjustable table was wrong. The paper (PMC10540045) is a syringe pump study (see section 8).
- Overall: the hardware numbers are thin for gravity sets and cannulas below the level the model needs (drip chamber, tubing bore, Y-site dead volume, cannula priming). They must be supplied by the bench or by the manufacturer instructions for use, which were not reachable.

## 2. Source table

Read status: FT = full text read (fetch or local file, see column "How read"); AB = abstract or catalogue abstract; SN = search snippet only (lead, not a source); FAIL = could not open.

| # | Citation | URL or DOI | Date checked | What was read | Local file |
|---|---|---|---|---|---|
| S1 | CCMB IV Bag and Syringe Volume Table, Canadian hospital, 09.09.2022 | https://staffnet.southernhealth.ca/wp-content/uploads/CCMB-IV-Bag-and-Syringe-Volume-Table.pdf | 21.12.2026 | FT (pdftotext, raw text) | `ccmb_iv_bag_volume_table.pdf` and `.txt` |
| S2 | Southern Health overfill poster | https://staffnet.southernhealth.ca/wp-content/uploads/Overfill-Poster.pdf | 21.12.2026 | FAIL (404 page) | `overfill_poster_page.html` (404 text only) |
| S3 | BD product page, Gravity set 42000 | https://www.bd.com/en-us/products-and-solutions/products/product-page.42000 | 21.12.2026 | FT via WebFetch summary | none |
| S4 | BD product page, Gravity administration set 42434E | https://www.bd.com/en-us/products-and-solutions/products/product-page.42434e | 21.12.2026 | FT via WebFetch summary | none |
| S5 | BD product page, Insyte Autoguard 24G 381512 | https://www.bd.com/en-us/products-and-solutions/products/product-page.381512 | 21.12.2026 | FT via WebFetch summary | none |
| S6 | ISO 10555-5:1996 sample pages (iTeh), Annex B | https://cdn.standards.iteh.ai/samples/23063/2825b939df2e473f96d2abeda9fc8299/ISO-10555-5-1996.pdf | 21.12.2026 | FT (pdftotext, OCR-quality text; clauses partly garbled) | `iso10555-5-1996-sample.pdf` and `.txt` |
| S7 | ISO 10555-5:2013 preview (ANSI webstore) | https://webstore.ansi.org/preview-pages/ISO/preview_ISO+10555-5-2013.pdf | 21.12.2026 | FAIL (HTTP 403 and a bot-check page) | `ansi_preview_iso10555-5-2013.html` (bot-check page, not content) |
| S8 | Terumo Surflo winged infusion set leaflet (PS7GB-0616VIN-II 07.17) | https://www.cphi-online.com/46/product/103/08/82/Surflo_Leaflet_2017.pdf | 21.12.2026 | FT (pdftotext; some glyphs missing, e.g. micrometre sign) | `surflo_leaflet_2017.pdf` and `.txt` |
| S9 | Terumo Europe SURFLO I.V. catheter page | https://www.terumo-europe.com/en-emea/products/surflo%E2%84%A2-i-v-catheter | 21.12.2026 | FT via WebFetch; table not in the page text | none |
| S10 | Tokhadze et al. 2019, Sci Rep 9:18917, "Impact of alternative materials to plasticized PVC infusion tubings on drug sorption and plasticizer release" (PMC6908714) | https://pmc.ncbi.nlm.nih.gov/articles/PMC6908714/ | 21.12.2026 | FT (raw HTML downloaded and converted, plus WebFetch summary) | `pmc_6908714.html`, `pmc_6908714.txt` |
| S11 | Maiguy-Foinard et al. 2016, PLoS One 11(5):e0154917, "Influence of a Double-Lumen Extension Tube on Drug Delivery: Examples of Isosorbide Dinitrate and Diazepam" (PMC4859544) | https://pmc.ncbi.nlm.nih.gov/articles/PMC4859544/ | 21.12.2026 | FT (raw HTML downloaded and converted, plus WebFetch summary) | `pmc_4859544.html`, `pmc_4859544.txt` |
| S12 | PubMed 27091292, diazepam sorption to PVC and non-PVC tubes (2016 per search snippet) | https://pubmed.ncbi.nlm.nih.gov/27091292/ | 21.12.2026 | AB (abstract, from E-utilities efetch XML) | `pubmed_27091292.xml` |
| S13 | UMEM Educational Pearls, nitroglycerin and administration sets (secondary summary of Tracy et al. 1989) | https://medschool.umaryland.edu/em/cme/umem-educational-pearls/?id=4196 | 21.12.2026 | FT via WebFetch summary (secondary source) | none |
| S14 | Kowaluk, Roberts, Polack 1984, J Pharm Sci 73(1):43-47, "Dynamics of Clomethiazole Edisylate Interaction with Plastic Infusion Systems" | catalogue record https://katalog.lib.cas.cz/KNAV/EdsRecord/edo,ejs53636481 | 21.12.2026 | AB (library catalogue abstract, paraphrased) | none |
| S15 | Comesana, Otero, Garcia, Correa 2003, J Chem Eng Data 48(2):362-366, "Densities and Viscosities of Ternary Systems of Water + Glucose + Sodium Chloride at Several Temperatures" (ThermoML record) | https://trc.nist.gov/ThermoML/10.1021/je020153x.html (XML: https://trc.nist.gov/ThermoML/10.1021/je020153x.xml) | 21.12.2026 | FT (XML downloaded and parsed with a script; values taken from the XML) | `thermoml_je020153x.xml`, `thermoml_je020153x_page.html`; parsed table `je020153x_points.tsv` (local, not committed) |
| S16 | Mogi, Sugai, Fuse, Funazukuri 2007, J Chem Eng Data 52:40-43, "Infinite Dilution Binary Diffusion Coefficients for Six Sugars at 0.1 MPa and Temperatures from (273.2 to 353.2) K" (ThermoML record) | https://trc.nist.gov/ThermoML/10.1021/je0601816.html (XML: https://trc.nist.gov/ThermoML/10.1021/je0601816.xml) | 21.12.2026 | FT (XML parsed; sugar order inferred, see section 6) | `thermoml_je0601816.xml` |
| S17 | Kestin, Sokolov, Wakeham 1978, J Phys Chem Ref Data 7:941, "Viscosity of liquid water in the range -8 C to 150 C" | https://doi.org/10.1063/1.555581 (PDF https://srd.nist.gov/jpcrdreprint/1.555581.pdf) | 21.12.2026 | FT (pdftotext, OCR-quality; water rows readable) | `nist_jpcrd_1.555581.pdf` and `.txt` |
| S18 | Kestin, Khalifa, Correia 1981, J Phys Chem Ref Data 10:71, "Tables of the dynamic and kinematic viscosity of aqueous NaCl solutions in the temperature range 20-150 C and the pressure range 0.1-35 MPa" | https://doi.org/10.1063/1.555641 (PDF https://srd.nist.gov/jpcrdreprint/1.555641.pdf) | 21.12.2026 | FT (pdftotext, OCR-quality; NaCl tables only partly legible, not used for numbers) | `nist_jpcrd_1.555641.pdf` and `.txt` |
| S19 | NIST Chemistry WebBook, water thermophysical properties | https://webbook.nist.gov/cgi/fluid.cgi?ID=C7732185&Action=Page | 21.12.2026 | FT via WebFetch (no property values on the page) | none |
| S20 | BioNumbers 109504, glucose diffusion coefficient 25 C (cites Koch 1996 review) | https://bionumbers.hms.harvard.edu/bionumber.aspx?id=109504 | 21.12.2026 | FT via WebFetch (secondary database) | none |
| S21 | Danish EPA report (mst.dk, publication 87-7972-398-5, dated 2003 per the URL path) "Evaluation of Plasticisers for PVC for Medical Devices", sections 6.1.1, 6.2.1, 6.2.3, 6.2.5 | https://www2.mst.dk/udgiv/publications/2003/87-7972-398-5/html/kap06_eng.htm | 21.12.2026 | FT via WebFetch (tables read as text) | none |
| S22 | Fresenius Kabi / Baxter / other tubing and bag pages: none opened | n/a | n/a | not opened | none |
| S23 | BD Insyte Autoguard BC gravity flow white paper (BD-0694) | https://www.bd.com/content/dam/bd-assets/na/medication-delivery-solutions/documents/white-paper/BD-0694_BD_Insyte_Autoguard_BC_Gravity_Based_Flow_Rates_and_Infusion_Time_White_Paper1.pdf | 21.12.2026 | FAIL (HTTP 403, Access Denied). Used only as a search snippet | none |
| S24 | Pooke et al. 2023, HardwareX, low-cost programmable syringe pump (PMC10540045), tested to IEC 60601-2-24 | https://pmc.ncbi.nlm.nih.gov/articles/PMC10540045/ | 21.12.2026 | FT via WebFetch. Not relevant to gravity or cannula flow (see section 8) | none |
| S25 | Europe PMC REST full-text endpoint for PMC4859544 and PMC6908714 | n/a | 21.12.2026 | FAIL (returned HTML, not XML). Replaced by PMC article HTML | none |

Other opened pages that gave nothing usable: BD product page 381412 family (not opened, only snippets), B. Braun catalog section E (`bbraun_catalog_sectionE_page.html`, a 404 page), Solutran tube datasheet (https://www.cphi-online.com/datasheet/solutran-tubes/solutranc2ae-tubes.pdf, returned HTTP 404 to WebFetch).

## 3. Findings per parameter group

### 3.1 IV bags (nominal volume, overfill, maximum addition, residual volume, dimensions)

| Parameter | Value (unit) | Source | Verbatim quote | What was read | Label |
|---|---|---|---|---|---|
| Viaflex, labelled 25 mL: overfill, nominal fill, fill range, max addition, max total | 5 mL, 30 mL, 28 to 34 mL, 10 mL, 40 mL | S1, file ccmb_iv_bag_volume_table.txt | "25 mL 5 mL 30 mL 28 - 34 mL 10 mL 40 mL" (table row "Viaflex bags supplied by Baxter") | FT, raw pdftotext | Manufacturer data, cited by a secondary table |
| Viaflex, labelled 50 mL | overfill 8 mL, nominal fill 58 mL, range 53 to 63 mL, max addition 37 mL, max total 95 mL | S1 | "50 mL 8 mL 58 mL 53 - 63 mL 37mL 95 mL" | FT | Same |
| Viaflex, labelled 100 mL | overfill 10 mL, nominal fill 110 mL, range 105 to 115 mL, max addition 54 mL, max total 164 mL | S1 | "100 mL 10 mL 110 mL 105 - 115 mL 54 mL 164 mL" | FT | Same |
| Viaflex, labelled 250 mL | overfill 25 mL, nominal fill 275 mL, range 265 to 285 mL, max addition 66 mL, max total 341 mL | S1 | "250 mL 25 mL 275 mL 265 - 285 mL 66 mL 341 mL" | FT | Same |
| Viaflex, labelled 500 mL | overfill 48 mL, nominal fill 548 mL, range 530 to 565 mL, max addition 76 mL, max total 624 mL | S1 | "500 mL 48 mL 548 mL 530 - 565 mL 76 mL 624 mL" | FT | Same |
| Viaflex, labelled 1000 mL | overfill 50 mL, nominal fill 1050 mL, range 1030 to 1070 mL, max addition 128 mL, max total 1178 mL | S1 | "1,000 mL 50 mL 1050 mL 1030 - 1070 mL 128 mL 1178 mL" | FT | Same |
| Source line for the Viaflex rows | Baxter document | S1 | "Source: VIAFLEX Maximum Additive Volume (5.0), Baxter, Undated, uploaded from Baxter Medical Information Portal 14th October 2021; Letter from Baxter Medical Information dated 15th October 2021" | FT | Secondary citation of a Baxter document. The Baxter document itself was not opened |
| freeflex+ (Fresenius Kabi), labelled 50 mL | overfill 5 mL, nominal fill 55 mL, range 53 to 57 mL | S1 | "50 mL 5 mL 55 mL 53 - 57 mL" | FT, raw | Manufacturer website (accessed Feb 2021), cited by S1 |
| freeflex+, labelled 100 mL | overfill 9 mL, nominal fill 109 mL, range 104 to 114 mL | S1 | "100 mL 9 mL 109 mL 104 - 114 mL" | FT, raw | Same |
| freeflex+, labelled 250 mL | overfill 16 mL, nominal fill 266 mL, range 261 to 271 mL | S1 | "250 mL 16 mL 266 mL 261 - 271 mL" | FT, raw | Same |
| freeflex+, labelled 500 mL | overfill 28 mL, nominal fill 528 mL, range 520 to 535 mL | S1 | "500 mL 28 mL 528 mL 520 - 535 mL" | FT, raw | Same |
| freeflex+, labelled 1000 mL | overfill 42 mL, nominal fill 1042 mL, range 1032 to 1053 mL | S1 | "1000 mL 42 mL 1042 mL 1032 - 1053 mL" | FT, raw | Same. The max addition column for freeflex+ is not reliably parsed from the layout, so it is not given |
| Viaflex 100 mL, alternative figure | average 111 mL, max addition 77 mL (Viaflo, not Viaflex) | Children's Health Ireland SOP 2020 (https://childrenshealthireland.ie/documents/902/Medication-Work-instruction-for-preparing-SCIs-in-IV-fluid-bags-SOP-2020.pdf) | "an average of 111 mL in a labeled 100 mL Baxter Viaflo bag, with a maximum addition of 77 mL" | SN only (search snippet) | Disagreement with S1 (110 mL nominal, 54 mL max addition). Viaflo and Viaflex may differ. Not opened |
| 250 mL Baxter MINI-BAG Plus fill range | 265 to 285 mL | catalog.baxter.ca (cited in a search snippet) | "fill range of 265–285 mL" | SN only | Agrees with S1 |
| B. Braun E3 1000 mL nominal fill | 1027 mL, range 1022 to 1032 mL | B. Braun FAQ (URL in search results, not opened) | "Nominal Fill Volume 1027 mL, Fill Range 1022 – 1032 mL" | SN only | Manufacturer FAQ via snippet. Not the Excel or Ecoflac product |
| B. Braun PAB 100 mL fill | 109 mL nominal, range 105 to 113 mL | B. Braun PAB FAQ (snippet, not opened) | "100 mL fill 109 + 4 mL (105 – 113 mL)" | SN only | Manufacturer FAQ via snippet. PAB, not Excel |
| B. Braun Excel and Ecoflac plus overfill | not found | B. Braun catalog page returned 404 | n/a | FAIL | n/a |
| Residual volume in an "empty" bag | not found as a number | B. Braun FAQ snippet (not opened) | "allow for water vapor transmission loss over the shelf life of the products and volume remaining in the container after drainage" | SN only | Manufacturer statement that the fill includes residual volume; no number |
| Maximum additive volume (general) | 128 mL (1000 mL Viaflex), 76 mL (500 mL Viaflex) | S1 | as in the Viaflex rows above | FT | Manufacturer data via S1 |
| Bag dimensions and fluid column height when hanging | not found | none | n/a | none | n/a |

Note on the Viaflex 1000 mL row: S1 gives "Maximum Addition to Bag" 128 mL and "Maximum Total Volume in Bag" 1178 mL, which equals 1050 plus 128. The table layout is consistent with that.

Overfill poster (S2) is a 404 page. It is not a source.

### 3.2 Gravity administration sets (20 and 60 drops/mL)

| Parameter | Value (unit) | Source | Verbatim quote | What was read | Label |
|---|---|---|---|---|---|
| BD 42000 "Gravity set", 20 drops/mL, roller clamp, standardbore, no filter | length 264 cm; priming volume 17 mL; drop factor 20 | S3 | "Approximate length": "264 cm"; "Approximate priming volume": "17 mL"; "Drop factor": "20"; "Tubing size": "Standardbore"; "Filter": "None" | FT via WebFetch summary | Manufacturer statement (product page) |
| BD 42434E "Gravity administration set", 60 drops/mL, 3 SmartSite Y-sites, standardbore, no filter | length 264 cm; priming volume 23 mL; drop factor 60 | S4 | "Approximate length": "264 cm"; "Approximate priming volume": "23 mL"; "Drop factor": "60"; "Number of Y-sites": "3" (port type SmartSite) | FT via WebFetch summary | Manufacturer statement (product page) |
| BD 42233E, 60 drops/mL | length 264 cm; priming 17 mL; two Y-sites; standardbore | search snippet, BD product page (not opened) | "approximate length 264 cm and approximate priming volume 17 mL, with two Y-sites and standardbore tubing" | SN only | Manufacturer, via snippet |
| BD 47233E, 60 drops/mL | 104 in; priming 18 mL | search snippet (not opened) | "approximate length 104 in and approximate priming volume 18 mL, with drop factor 60" | SN only | Manufacturer, via snippet |
| BD 20 drops/mL 104 in set (1NFC-VS) | priming 17 mL | search snippet (not opened) | "Approximate Priming Volume 17 mL" | SN only | Manufacturer, via snippet |
| BD microbore 20 drops/mL extra-long set with 0.2 micron filter | length 274 cm; priming 14 mL; filter 0.2 micron | search snippet (not opened) | "Approximate Length 274 cm, Approximate Priming Volume 14 mL, Tubing Size Microbore, Filter 0.2 micron" | SN only | Manufacturer, via snippet. This is the nearest source for a 0.2 micron set hold-up, and it is a total priming volume, not a filter hold-up |
| Exel 60-drop set | priming 23.0 mL | search snippet (fishersci listing, not opened) | "Description 23.0mL Priming Vol." | SN only | Retailer listing of a manufacturer product |
| Romsons micro infusion set 60 drops/mL | no priming volume or length | retail listing (1mg, snippet) | "rated at 60 drops per ml" | SN only | Retailer. No manufacturer data found |
| Polymed gravity set | not found | none | n/a | none | n/a |
| Gravity set tubing inner and outer diameter | not found | none | n/a | none | n/a |
| Drip chamber volume and dimensions | not found | none | n/a | none | n/a |
| Y-site (injection port) dead volume | not found. BD 42434E has 3 SmartSite Y-sites (no volume) | S4 | "Number of Y-sites": "3" | FT | n/a |
| 15 micrometre fluid filter in the drip chamber (gravity set) | not found | none | n/a | none | n/a |
| 0.2 micrometre filter hold-up volume | not found as a gravity-set value | S8 gives a winged set figure only (below) | n/a | n/a | n/a |
| Terumo winged set, standard tubing (opened leaflet) | dead space 0.40 mL (23G, 25G); 0.45 mL (19G); 0.41 mL (21G, 22G); tubing length 300 mm | S8 | "SV*23NL30B Light blue 23 0.6 19 0.40 5.0 300" (columns: gauge, mm, needle length, dead space mL, minimum flow rate ml/min, tubing length mm) | FT, raw pdftotext | Manufacturer leaflet, 07.17 |
| Terumo winged set with filter and microbore tubing (opened leaflet) | dead space 0.20 mL; tubing length 350 mm; filter size not legible | S8 | "SV-S23FL35 Blue 23 0.6 19 0.20 1.7 350" and the text "bore tubing to guarantee the lowest possible dead space (0.20 ml)" | FT, raw; the micrometre glyph did not extract, so the filter size reads "20 [glyph] filter" | Manufacturer leaflet. The filter pore size is probably 20 micrometre, not 15. Unresolved conflict with the brief |

Note: the Terumo winged set is not a gravity set with a drip chamber. It is useful only as a dead-space and tubing reference.

### 3.3 Peripheral IV cannulas (24G, 22G, 26G), inner diameter, length, priming, gravity flow

| Parameter | Value (unit) | Source | Verbatim quote | What was read | Label |
|---|---|---|---|---|---|
| BD Insyte Autoguard 24G x 0.75 in (SKU 381512): length | 19 mm (0.75 in) | S5 | "Catheter length": "0.75 in.; 19 mm" | FT via WebFetch summary | Manufacturer statement |
| BD Insyte Autoguard 24G: inner diameter | 0.521 mm | S5 | "Catheter inner diameter": "0.521 mm" | FT via WebFetch summary | Manufacturer statement |
| BD Insyte Autoguard 24G: outer diameter | 0.699 mm | S5 | "Catheter outer diameter": "0.699 mm" | FT via WebFetch summary | Manufacturer statement |
| BD Insyte Autoguard 24G: gravity flow rate | 20 mL/min | S5 | "Gravity flow rate": "20 mL/min" | FT via WebFetch summary | Manufacturer statement. Gravity test method not described on the page |
| BD Insyte Autoguard 24G: priming or dead volume | not listed | S5 | "The page has no priming or dead volume field." (WebFetch) | FT | n/a |
| BD Insyte Autoguard 22G (SKU 381423, 1 in): inner diameter and gravity flow | 0.648 mm; 35 mL/min | BD product page 381423 (search snippet, not opened) | "Gravity Flow Rate 35 mL/min" and "Catheter Inner Diameter (I.D.) Size 0.648 mm" | SN only | Manufacturer, via snippet |
| BD Insyte Autoguard BC 22G x 1.00 in: gravity flow | 37 mL/min (vs 35 mL/min standard) | BD white paper BD-0694 (403, snippet only) | "22 G x 1.00 in. 37 35 13:31 14:17" (snippet table) | SN only | Manufacturer white paper, via snippet |
| BD Insyte water height during gravity test (white paper, paraphrase) | constant water height in the test; saline height falls in use, so real rates are lower | BD-0694 (snippet paraphrase, not verbatim) | paraphrase only: "the water height is kept at a constant level to determine the flow rate" | SN only | Paraphrase, not a quote |
| Terumo Surflo 24G (yellow, ref SR+OX2419C1): outer diameter, inner diameter, length, flow rate | OD 0.67 mm; ID 0.47 mm; 19 mm; 15 mL/min | Terumo Europe table, Avantor catalogue, FDA GUDID (SN only) | "outer diameter of 0.67 mm, an inner diameter of 0.47 mm, a length of 19 mm, and a flow rate of 15 mL/min" (snippet paraphrase) | SN only (Terumo page fetch showed no table) | Manufacturer via listings. Disagrees with BD 24G (ID 0.521 mm, 20 mL/min). Not opened in full |
| Terumo Surflo 24G thin-wall variant | OD 0.74 mm; ID 0.55 mm; 19 mm; 29 mL/min | Terumo Europe table (snippet, garbled layout) | not quotable | SN only | Inferred row mapping. Not verified |
| Priming or dead volume of any 24G, 22G or 26G cannula | not found | Terumo Hangzhou 510(k) K221411 (snippet) gives no number for a priming volume | n/a | none | n/a |
| 26G BD Insyte | not found | none | n/a | none | n/a |
| ISO 10555-5:1996 gravity-type flow test, Annex B, head height | constant-level tank, hydrostatic head (1 000 plus or minus 5) mm | S6 | "B.3.1 Constant-level tank" with a delivery tube and a male 6 % Luer taper fitting to ISO 594-1, "capable, when no test catheter is attached, of providing a flowrate of (525 + 25) mL/min and having a hydrostatic head of (1 000 + 5) mm." (OCR; the plus-minus sign reads as "+", and the unit read from "ImSIO/m1in") | FT, raw pdftotext, OCR-quality. Reading uncertainty: the flow value and head are legible but the OCR is noisy | Standard (1996 edition). Superseded by 2013 edition per a snippet |
| ISO 10555-5:1996 water temperature | (22 plus or minus 2) C | S6 | "B.4.1 Supply the constant-level tank (B.3.1) with water at (22 + 2) OC." | FT, raw OCR | Standard (1996) |
| ISO 10555-5:1996 reagent | distilled or deionised water | S6 | "B.2 Reagent: Distilled or deionized water." | FT | Standard (1996) |
| ISO 10555-5:1996 acceptance band for flow | 80 % to 125 % of the manufacturer value (catheter clause, read from OCR) | S6 | Not a verbatim quote. The OCR text is garbled. Two fragments read "when tested in accordance with annex B, the flow-" and "of that stated by the manufacturer" next to "80 %" and "125 %". The clause number is not legible | FT, OCR-garbled. Wording reconstructed, reading uncertainty high | Standard (1996). A search snippet gives the same band: "to fall between 80% and 125% of the value the manufacturer states" (snippet, not opened) |
| ISO 10555-5:1996 test replicates and reporting | three determinations per lumen; average rounded to nearest mL/min | S6 | OCR reads "8.4.3 Perform three determinations on each catheter lumen" (the sense indicates clause B.4.3, OCR misreads the digit). Report: "b) average flowrate, expressed in millilitres per minute, for each lumen" | FT, OCR | Standard (1996) |
| ISO 10555-5:2013 (current) flow test | not confirmed | S7 blocked; a search snippet says the table of contents lists annexes A (hub union), B (hub colours), C (needle points) and no flow annex | n/a | SN only | Unverified. The flow test may have moved or been removed. Needs the full 2013 text |
| Vendor claim for a catheter flow tester | hydrostatic head 1000 plus or minus 10 mm, water 23 C | vendor page (search snippet, not opened) | "a hydrostatic head of 1000 ± 10 mm, with a water temperature of 23 °C" | SN only | Vendor claim |

Head height conclusion: the standard catheter gravity flow test in ISO 10555-5:1996 uses a 1000 mm head (read from OCR). The 2013 edition is unverified. The gravity infusion set itself has no standard head test in these sources. The head that a patient sees is the bag height, which is a model input.

### 3.4 Extension sets and needle-free connectors (priming volumes)

| Parameter | Value (unit) | Source | Verbatim quote | What was read | Label |
|---|---|---|---|---|---|
| Double-lumen extension tube, PVC smallbore 011-MC33165 | diameter 1.2 x 2.1 mm, length 9 cm, volume 0.43 mL | S11 (Table 1, raw text) | "Ø = 1.2 x 2.1 mm, L = 9 cm, Vol. = 0.43 mL" | FT, raw text checked | Measured by the study authors (manufacturer product, measured volume not stated) |
| Double-lumen extension tube, PVC MaxPlus Clear MFX2502MP | diameter 1.0 x 0.55 mm (as printed), length 5 cm, volume more than 0.50 mL | S11 (Table 1, raw) | "Ø = 1.0 x 0.55 mm, L = 5 cm, Vol. > 0.50 mL" | FT, raw | Same. Diameter printed as in the table; not checked |
| Double-lumen PE/PVC Edelvaiss-CW2+ | 0.7 x 1.7 mm, 12 cm, 0.05 mL | S11 (Table 1, raw) | "Ø = 0.7 x 1.7 mm, L = 12 cm, Vol. = 0.05 mL" | FT, raw | Same |
| PUR double-lumen tubes (Octopus, Spider, smallbore PUR) | 0.34 to 0.51 mL depending on tube | S11 (Table 1, raw) | e.g. "Ø = 1.2 x 2.1 mm, L = 12 cm, Vol. = 0.51 mL" | FT, raw | Same |
| PE extension line used in the study (100 cm) | 1.1 mL | S11 (raw) | "extension lines in PE (Lectro-cath, réf. 1155.10, Vygon, L. 100 cm, Ø 1.0 x 2.0 mm, Vol. 1.1 mL)" | FT, raw | Study authors, product named |
| Winged set dead space (Terumo, standard, 19 mm needle, 300 mm tubing) | 0.40 to 0.45 mL | S8 | see section 3.2 | FT | Leaflet |
| Needle-free connector priming volume | not found | BD Nexiva brochure appeared in a search (not opened) | n/a | none | n/a |

### 3.5 Fluid properties at 20 to 40 C (density, viscosity, surface tension)

Source for the water rows: Kestin, Sokolov, Wakeham 1978 (S17), NIST evaluated table 2, read from OCR text. Source for NaCl and glucose: Comesana et al. 2003 (S15), read from the ThermoML XML (values exact as stored in the file; the XML numbers are the source's own values).

| Parameter | Value (unit) | Source | Verbatim quote | What was read | Label |
|---|---|---|---|---|---|
| Water density at 20 C | 998.2336 kg/m3 | S17 Table 2 | "20 998.2336 1002.0" (row: temp C, density, viscosity) | FT, OCR | Standard (evaluated reference) |
| Water dynamic viscosity at 20 C | 1002.0 uPa s (1.0020 mPa s) | S17 Table 2 | same row | FT, OCR | Standard |
| Water density and viscosity at 25 C | 997.0751 kg/m3; 890.3 uPa s | S17 Table 2 | "25 997.0751 890.3" | FT, OCR | Standard |
| Water at 30 C | 995.6783 kg/m3; 797.5 uPa s | S17 Table 2 | "30 995.6783 797.5" | FT, OCR | Standard |
| Water at 35 C | 994.0635 kg/m3; 719.5 uPa s | S17 Table 2 | "35 994.0635 719.5" | FT, OCR | Standard |
| Water at 40 C | 992.2473 kg/m3; 653.5 uPa s | S17 Table 2 | "40 992.2473 653.5" | FT, OCR | Standard |
| Water at 20, 30, 40 C (ThermoML, zero molality) | 0.001002 Pa s, 998.2 kg/m3 (20 C); 0.000797 Pa s, 995.6 (30 C); 0.000653 Pa s, 992.2 (40 C) | S15 (XML) | ThermoML values, block 1 and 2 at molality 0 | FT, parsed XML | Measured (capillary, Ubbelohde, density by vibrating tube, per the source's method fields) |
| NaCl 0.5 mol/kg (about 2.9 % w/w), 20 C | density 1018.6 kg/m3; viscosity 1.041 mPa s | S15 (XML) | "nPropValue 1018.6" and "0.001041" at molality 0.5, 293.15 K | FT, parsed XML | Measured (source data) |
| NaCl 1.0 mol/kg, 20, 30, 40 C | density 1037.8, 1034.4, 1030.4 kg/m3; viscosity 1.087, 0.873, 0.722 mPa s | S15 | molality 1, 293.15, 303.15, 313.15 K | FT, parsed XML | Measured |
| NaCl 0.5 mol/kg, 30 and 40 C | density 1015.7, 1011.9 kg/m3; viscosity 0.835, 0.688 mPa s | S15 | molality 0.5, 303.15 and 313.15 K | FT, parsed XML | Measured |
| Glucose 0.5 mol/kg, 20, 30, 40 C | density 1030.7, 1027.7, 1024.0 kg/m3; viscosity 1.256, 0.988, 0.801 mPa s | S15 | molality 0.5 at 293.15, 303.15, 313.15 K (glucose block) | FT, parsed XML | Measured. Block assignment water + glucose: see section 6 note |
| Glucose 1.0 mol/kg, 20, 30, 40 C | density 1059.7, 1056.4, 1052.4 kg/m3; viscosity 1.587, 1.231, 0.985 mPa s | S15 | molality 1 at 293.15, 303.15, 313.15 K | FT, parsed XML | Measured |
| Dextrose 5 % w/w (0.292 mol/kg), 20 C: derived | density about 1017.2 kg/m3; viscosity about 1.150 mPa s | derived by this agent from S15 by linear interpolation between 0 and 0.5 mol/kg | n/a | derived | Derived. Assumes 5 % w/w. Clinical 5 % is usually w/v, which gives a slightly different molality |
| Dextrose 10 % w/w (0.617 mol/kg), 20 C: derived | density about 1037.5 kg/m3; viscosity about 1.333 mPa s | derived from S15 by linear interpolation between 0.5 and 1.0 mol/kg | n/a | derived | Derived. Linear interpolation, not checked against a fit. Treat as approximate |
| 0.9 % NaCl w/w (0.154 mol/kg), 20 C: derived | density about 1004.5 kg/m3; viscosity about 1.014 mPa s | derived from S15 by linear interpolation between 0 and 0.5 mol/kg | n/a | derived | Derived. Approximate |
| Density and viscosity at 37 C for any of these | not in S15 (grid is 20, 30, 40 C) | n/a | n/a | n/a | Gap |
| Ringer lactate density, viscosity | not found | none | n/a | none | Gap |
| Water surface tension at 20 C | 72.8 mN/m (one source, unidentified) | search snippet only | "72.8 millinewtons (mN) per meter at 20 °C" | SN only | Not verified |
| NIST WebBook water surface tension table | not extracted. WebBook says surface tension is only along the saturation curve | S19 | "Surface tension values are only available along the saturation curve." | FT (no values on page) | Source is correct, values not obtained |
| 0.9 % saline surface tension | not found as a measured value. Patent quality window "between 71 [mN/m] to 75 [mN/m]" at 20 C (patent QC window, not a property) | patent (search snippet, not opened) | snippet only | SN only | Not a measured property |
| 5 % and 10 % dextrose: surface tension | not found | none | n/a | none | Gap |
| Dextrose 5 % specific gravity 1.017 (value in the brief) | not confirmed | DailyMed label search (Fresenius, snippet) gives osmolarity, not specific gravity | n/a | none | Not confirmed; the brief's figure is unsupported by any opened source |

### 3.6 Molecular diffusion coefficients in water (25 C or 37 C, drugs and tracers)

| Parameter | Value (unit) | Source | Verbatim quote | What was read | Label |
|---|---|---|---|---|---|
| Glucose, infinite dilution, 20 C (293.2 K), Taylor dispersion | 6.05e-10 m2/s | S16 (XML), block 3 | ThermoML "Binary diffusion coefficient, m2/s", "Taylor dispersion method", 293.2 K, value 6.05e-10 | FT, parsed XML | Measured. Block-to-sugar mapping inferred from sugar order in the abstract (see section 6) |
| Glucose, infinite dilution, 25 C (298.2 K) | 6.76e-10 m2/s | S16 (XML), block 3 | value 6.76e-10 at 298.2 K | FT, parsed XML | Measured. Agrees with the BioNumbers value below |
| Glucose, infinite dilution, 40 C (313.2 K) | 9.97e-10 m2/s | S16 (XML), block 3 | value 9.97e-10 at 313.2 K | FT, parsed XML | Measured |
| Glucose, infinite dilution, 60 C (333.2 K) | 1.49e-9 m2/s | S16 (XML), block 3 | value 1.49e-9 at 333.2 K | FT, parsed XML | Measured |
| Glucose at 25 C (BioNumbers) | 673 um2/s (6.73e-10 m2/s) | S20 | "673 μm^2/sec" at 25 C; reference given as Koch AL 1996 review | FT via WebFetch | Secondary database value, citing a review. Not a primary measurement |
| Sucrose, infinite dilution (block 6 by inferred order) | 5.46e-10 m2/s at 25 C | S16 (XML) | value 5.46e-10 at 298.2 K | FT, parsed XML | Measured. Mapping inferred |
| Other sugars in S16 (arabinose, xylose, mannose, galactose) | 7.7, 7.7, 7.0, 7.1 e-10 m2/s at 25 C (blocks 1, 2, 4, 5) | S16 (XML) | values in ThermoML | FT, parsed XML | Measured. Mapping inferred |
| Sodium chloride, binary diffusion, 25 C | not found in an opened source | search snippet points to a Springer paper DOI 10.1007/BF00503678 (Taylor dispersion of alkali chlorides, 298.15 to 318.15 K), not opened | n/a | none | Gap (lead, see section 4) |
| Methylene blue, water, 25 C | 8.4e-10 m2/s (cited in an arXiv paper, from a 2013 study) | search snippet only | "D=8.4×10^-10 m^2 s^-1 in pure water at 25°C" (snippet) | SN only | Not verified. A Springer review warns that reported methylene blue properties are often wrong |
| Gentamicin, ampicillin, ceftriaxone diffusion | not found | none | n/a | none | Gap |
| Generic 300 to 500 g/mol drug | not found | none | n/a | none | Gap. The glucose values can serve as a 180 g/mol surrogate |
| Longsworth 1953 NaCl or glucose values | not verified. Not used | none | n/a | none | Not cited |

### 3.7 Mechanical properties of plasticised PVC infusion tubing

| Parameter | Value (unit) | Source | Verbatim quote | What was read | Label |
|---|---|---|---|---|---|
| DEHP PVC reference compound, Shore A hardness | 80 (reference compound, nominal) | S21, section 6.1.1 | "As a reference compound a standard DEHP plasticised PVC compound with a Shore A hardness of 80 was chosen" | FT via WebFetch | Regulatory study reference compound |
| DEHP PVC compound 036, Shore A hardness | 82 | S21, Table 7 (section 6.2.3) | "036 | DEHP | 82" | FT via WebFetch (table as text) | Measured (plaques, per the report) |
| DEHP PVC, injection-moulded tensile strength and strain at break | 14.7 MPa (sd 0.193); strain at break 234 % (sd 9.31) | S21, Table 5 (section 6.2.1) | "036 DEHP 9.97 3.97 14.7 0.193 234 9.31" | FT via WebFetch | Measured. Plaques, not tubing |
| DEHP PVC roll-milled film, tensile strength and strain at break (250 um) | 20.08 MPa (sd 0.36); strain 415 % (sd 7) | S21, Table 9 (section 6.2.5) | "036 DEHP 250 20.08 0.36 415 7" | FT via WebFetch | Measured. Film, not tubing |
| Medical DEHP PVC tube datasheet hardness range | 60 to 80 Shore A (ISO 868) | Solutran datasheet (search snippet; the PDF returned 404 to WebFetch) | "Hardness Value 60 Shore A up to 80 Shore A" | SN only | Manufacturer, via snippet |
| Medical DEHP PVC tube tensile and elongation | 135 to 170 kg/cm2; elongation 270 % to 340 % | Solutran datasheet (snippet only) | snippet | SN only | Manufacturer, via snippet |
| Young's modulus of DEHP plasticised PVC tubing | not found | none | n/a | none | Gap |
| Creep compliance versus time, DEHP PVC tubing | not found | none. Leads: Kocsis, "Creep and Quasi-Relaxation Examination of Artificially Aged Plasticized PVC" (ASTM J Test Eval, title from snippet, not opened) | n/a | none | Gap |
| Stress relaxation data, DEHP PVC | not found | none. A 1986 Hungarian methods paper (snippet) on creep and relaxation of plasticised PVC, not opened | n/a | none | Gap |
| Tygon MPF-100 (non-PVC, no DEHP) tensile modulus at 100 % elongation | 5.9 MPa (secant at 100 %, not Young's) | Saint-Gobain datasheet (search snippet, not opened) | "tensile modulus at 100% elongation of 5.9 MPa (ASTM D412)" | SN only | Manufacturer, via snippet. Not PVC |
| Multilayer IV tubing flexible layer modulus | about 2 to 60 MPa (patent preferred range) | US patent (snippet, not opened) | snippet | SN only | Patent claim, not a measurement |

### 3.8 Drug sorption to PVC bags and tubing (loss-model inputs)

Numbers in this section are losses or residual percentages as stated in each source. Conditions are given in each row because they matter for a loss model.

| Drug | Material | Flow or condition | Result | Source | Verbatim quote | What was read | Label |
|---|---|---|---|---|---|---|---|
| Diazepam | PVC tubing (1 m) | 1 mL/h dynamic, Sci Rep 2019 | loss 85.58 % to 93.91 % of initial (remaining 6.1 % to 14.4 %) | S10, Discussion | "(at 1 mL/h, the loss was comprised between 85.58% and 93.91% of initial concentration)" | FT, raw text checked | Measured in vitro |
| Diazepam | PVC/PE and PVC/SEBS etc. | 1 mL/h | PVC/PE loss 8.95 % to 15.25 %; PVC/SEBS around 50 % at T4 | S10 | "a slight loss of diazepam (ranging from 8.95% to 15.25% at 1 mL/h)" | FT via WebFetch summary (not raw checked) | Measured |
| Diazepam | PVC | 96 h static, no renewal | residual 1.29 % (PVC), 1.88 % (PVC/PU) | S10 | "residual diazepam percentages being of 1.29% ± 0.00% and 1.88% ± 0.03% respectively for PVC and PVC/PU tubings after 96 hours of contact" | FT via WebFetch summary | Measured |
| Diazepam | PVC | 10 mL/h dynamic | minimum residual 17.41 % at T1, rising to 36.10 % at T8 | S10 | "a minimum of 17.41% ± 0.21% was reached at T1" | FT via WebFetch summary | Measured |
| Diazepam | PVC (1 m, 1 mL/min, 10 mg/100 mL and 20 mg/500 mL in 5 % dextrose) | 1 mL/min, 1.05 h and 4.05 h | PVC and PU tubes sorbed more than PO tubes; PO delivered more than 90 % | S12 (PubMed abstract) | "PO-based tubes delivered more than 90% of the administered diazepam." Set-up: "delivered through 1m of tubing at 1mL/min for 1.05 and 4.05h" | AB (abstract) | Measured. PVC percentage not in the abstract |
| Diazepam | double-lumen PVC or PE/PVC extension (Table 1 volumes 0.05 to 0.51 mL) | 2.5 mL/h, 150 min simulated infusion | egress 48.58 % (PUR) to 85.06 % (PE/PVC) of initial; up to 51 % loss for diazepam | S11 | "ranged between 48.58 ± 2.88 (one of the PUR tubes) and 85.06 ± 3.94 (PE/PVC tube)" (raw text checked) | FT, raw text checked | Measured in vitro |
| Diazepam | MaxPlus Clear (PVC, 5 cm) | per internal surface area | sorption 0.232 % per mm2 (diazepam), 0.084 % per mm2 (ISDN) | S11 | "(0.084 and 0.232% per mm2 for isosorbide dinitrate and diazepam, respectively)" | FT via WebFetch summary (not raw checked) | Measured. Per-area rate, useful for a loss-model term |
| Isosorbide dinitrate | PE/PVC extension, PUR and PVC tubes | 2.5 mL/h, 150 min | egress 80.53 % (PUR) to 92.84 % (PE/PVC) of initial; up to 19 % loss | S11 | "ranged between 80.53 ± 1.66 (one of the PUR tubes) and 92.84 ± 2.73 (PE/PVC tube)" | FT, raw text checked for the range | Measured in vitro |
| Insulin | PVC tubing | 1 mL/h dynamic | loss 32.56 % to 43.53 % of initial | S10 | "loss of 32.56% to 43.53% of initial concentration at 1 mL/h" | FT, raw text checked | Measured. Adsorption marker, see S10 |
| Insulin | PVC/PE and PVC/SEBS | 1 mL/h | loss about 75 % (PVC/PE, PVC/SEBS) | S10 | "the loss was most important for PVC/PE and PVC/SEBS tubings (about 75% loss)" | FT via WebFetch summary | Measured |
| Insulin | PVC | static 24 h | decrease to around 40 % | S10 | "insulin concentrations decreased to around 40% at T24" | FT via WebFetch summary | Measured |
| Nitroglycerin | PVC tubing vs low-sorbing tubing | 1989 study, various flow rates and concentrations | distal loss 39.7 % (sd 12.7) for PVC; 2.3 % (sd 9.3) for low-sorbing tubing | S13 (secondary of Tracy TS, Bowman L, Black CD, Am J Hosp Pharm 1989;46(10):2031-5) | "An average of 39.7% (SD 12.7) of nitroglycerin was lost at the distal end of PVC tubing" and "A slow rate of flow and long tubing length increase the loss of nitroglycerin." | FT via WebFetch summary of a secondary page | Measured (primary study not opened). Citation given on S13 page; not checked in PubMed |
| Nitroglycerin | PVC bag (storage) | 50 h | 83 % loss in PVC vs 13 % in glass (1993 CJHP, snippet) | search snippet | snippet | SN only | Not verified |
| Nitroglycerin | PVC vs polyolefin, 2018 study | 8 volunteers | PO sets preferred | search snippet | snippet | SN only | Not verified |
| Clomethiazole (chlormethiazole) | PVC bag and set | 1984 study | most loss by plastic uptake, remainder by permeation; diffusion activation energy 13.5 kcal/mol | S14 (catalogue abstract, paraphrased) | not verbatim (paraphrase of the catalogue record) | AB (catalogue text) | Measured. Paraphrase |
| Clomethiazole / chlormethiazole | giving sets, 500 mL | 1980 study, flow 75 and 150 mL/h (and 999 mL/h) | recoveries 78.5 %, 82.2 %, 71.2 % for three sets | Tsuei, Nation, Thomas 1980 (search snippet) | snippet | SN only | Not verified. The source is named in a snippet only |
| Gentamicin | PVC bags and tubing | not stated | "Gentamicin sulfate was shown not to exhibit sorption to PVC bags and tubing" | a drug reference (snippet; the URL name suggests a Handbook of Injectable Drugs, not confirmed) | snippet | SN only | Not verified. No numbers |
| Ceftriaxone | elastomeric pump (silicone), not PVC | 2 days room temperature | retained more than 95.2 % | search snippet | snippet | SN only | Not PVC. Not verified |
| Ampicillin, quinine, aminophylline | PVC sets or bags | n/a | not found | none | n/a | none | Gap |

Yliruusi et al. (1982, Am J Hosp Pharm 39:1018-21, diazepam and nitroglycerin sorptive loss in three container types) and Yliruusi et al. (1986, Am J Hosp Pharm 43:2789-94, effect of tubing length on diazepam adsorption to PVC) are cited in the reference list of S10 and S11. They are leads, not opened.

## 4. Leads not opened

- Springer DOI 10.1007/BF00503678: Taylor dispersion, alkali chlorides including NaCl, 298.15 to 318.15 K (search snippet, title not read). Possible source for NaCl diffusion.
- Companion UNAM paper (fisica.unam.mx liquids papers 22 and 29), NaCl infinite dilution diffusion (search snippet).
- Methylene blue water diffusion 8.4e-10 m2/s at 25 C: arXiv paper citing a 2013 study (search snippet). Original 2013 study not identified.
- Rard and Miller NaCl mutual diffusion (name from a search snippet, not opened).
- Kestin, Khalifa, Correia 1981 NaCl viscosity tables (S18): PDF read, but the table OCR is not reliable enough for values at 0.5 mol/kg other than the figure used to check against ThermoML.
- ISO 10555-5:2013 full text (sale only; publisher preview blocked).
- ISO/DIS 10555-5 draft (mentioned in a snippet).
- ISO 10555-1:2023 (mentioned in a vendor snippet for a 1000 plus or minus 10 mm head).
- BD Insyte Autoguard BC gravity white paper BD-0694 (HTTP 403).
- BD product pages for 42233E, 42133E, 47233E, 381423, 381523 (snippets only).
- BD eIFU at https://eifu.bd.com (general portal, not per product).
- Terumo Hangzhou 510(k) K221411 (snippet: priming volume "meets acceptance criteria" but no number), https://www.accessdata.fda.gov/cdrh_docs/pdf22/K221411.pdf.
- Terumo Surflo catalogue (henryschein TerumoProductCatalog.pdf, snippet).
- Exel 60-drop set listing (fishersci, snippet).
- Romsons micro infusion set (1mg listing, snippet). Manufacturer data not found.
- Fresenius Kabi freeflex+ product page (fresenius-kabi.com/en-ca, cited in S1).
- B. Braun E3 FAQ, PAB FAQ (snippets). Excel and Ecoflac plus instructions for use.
- Baxter Viaflex Maximum Additive Volume document (cited in S1), not on the web in the results.
- Children's Health Ireland SOP (Viaflo 100 mL, 111 mL average; snippet).
- Solutran tube datasheet (cphi-online, 404) and Saint-Gobain Tygon MPF-100 datasheet (medical.saint-gobain.com, snippet).
- Kocsis, "Creep and Quasi-Relaxation Examination of Artificially Aged Plasticized PVC", ASTM J Test Eval, 2016 or 2017 (title only).
- Springer article BF02323212 (1986, differential thermomechanical technique for creep and stress relaxation of plasticised PVC; snippet).
- Tracy TS, Bowman L, Black CD 1989, Am J Hosp Pharm 46(10):2031-5 (primary nitroglycerin study; cited via S13).
- Tsuei, Nation, Thomas 1980, Eur J Clin Pharmacol (chlormethiazole giving sets; Springer DOI 10.1007/BF00561391 appeared in search results).
- Kowaluk et al. 1984 full text (J Pharm Sci 73:43-47).
- Yliruusi JK et al. 1982 and 1986 (see section 3.8).
- Viaflo or Viaflex 250 and 500 mL overfill in the Baxter Canada catalogue (catalog.baxter.ca).
- Gentamicin drug reference (download.skyscape.com ... hbinjdrg, snippet). Probably a Handbook of Injectable Drugs; not confirmed.
- Ringer lactate density and viscosity: no lead found.

## 5. What I looked for and did not find (search terms used)

- Gravity set tubing inner diameter (search terms: "gravity infusion set 20 drops/mL priming volume mL instructions for use total length tubing inner diameter"; BD results gave no inner diameter).
- Drip chamber volume: not searched separately; not on any opened page.
- 60 drops/mL microdrip priming: "60 drops/mL microdrip gravity infusion set priming volume mL total length cm instructions for use".
- Romsons and Polymed: "Romsons OR Polymed gravity infusion set 60 drops per ml priming volume ml total length specification" (no manufacturer data).
- B. Braun Excel, Ecoflac: "B. Braun Excel IV container overfill mL 500 mL 1000 mL Ecoflac Plus fill volume table" (no table; E3 and PAB FAQ only).
- Baxter Viaflex package insert: "Baxter Viaflex plus package insert overfill table nominal fill volume maximum additive volume" (no insert found).
- Gravity flow test head height: "ISO 10555-5 gravity flow rate test head height water flow cannula" (found the 1996 Annex B text via the sample).
- BD Insyte 22G and 26G: searches above (22G found; 26G not).
- Terumo Surflo 24G priming volume: "Terumo Surflo 24G cannula flow rate mL/min priming volume outer diameter length specification" (no priming volume).
- PVC tubing Shore A, Young's modulus, creep: "PVC infusion tubing plasticized DEHP Shore A hardness Young's modulus creep compliance data"; "plasticized PVC tubing Young's modulus MPa DEHP medical tubing modulus of elasticity measured"; "creep compliance plasticized poly(vinyl chloride) tubing stress relaxation modulus time dependence DEHP study" (no DEHP tubing creep or modulus).
- Saline density and viscosity: "density viscosity 0.9% sodium chloride solution 20 C 25 C mPa s measured; dextrose 5% 10% viscosity density table" (saline via ThermoML; dextrose via ThermoML only).
- Saline or dextrose specific gravity: "0.9% sodium chloride injection specific gravity density g/mL 20 C label; dextrose 5% injection specific gravity 1.017" and "dextrose 5% injection USP label specific gravity 1.017" (none).
- Water surface tension at 20 C: "water dynamic viscosity 37 C 0.69 mPa s 20 C 1.002 mPa s surface tension 72.8 mN/m 20 C NIST reference data" and "saline solution surface tension mN/m 20 C density 1.005 g/cm3 measured" (no table value).
- Glucose and NaCl diffusion: "diffusion coefficient glucose water 25 C 10^-9 m2/s measured Longsworth; methylene blue diffusion coefficient water"; "sodium chloride diffusion coefficient water 25 C 1.61 x 10^-9 m2/s; glucose ... Longsworth 1953"; "infinite dilution binary diffusion coefficient sodium chloride water 298.15 K Taylor dispersion ThermoML" (NaCl value not found in an opened source).
- Drug sorption: "diazepam sorption polyvinyl chloride infusion bag tubing loss percent flow rate study"; "nitroglycerin sorption PVC infusion bag tubing percent loss flow rate study"; "clomethiazole edisylate adsorption PVC infusion tubing bag loss percent"; "ampicillin gentamicin ceftriaxone sorption to PVC intravenous infusion set tubing no significant loss study"; "gentamicin adsorption polyvinyl chloride infusion set tubing study percent recovery".
- Overfill poster (Southern Health): 404.

## 6. Conflicts, corrections and caveats

- Correction: a search snippet said that PMC10540045 describes "cannula flow testing" with a table that levels the pump with the cannula tip to avoid siphoning. I opened it. It is a low-cost syringe pump paper (HardwareX, IEC 60601-2-24, 0.01 mL/h, 0.7 m height difference). The line about the adjustable table is about the pump centre-line relative to the cannula tip in a syringe-pump test. It is not a gravity cannula flow test and should not be used as one.
- Viaflex 100 mL: Baxter data via the CCMB table give 110 mL nominal and 54 mL maximum addition. The Children's Health Ireland SOP (snippet) gives 111 mL average and 77 mL maximum addition for "Baxter Viaflo". Viaflo and Viaflex may not be the same product. Not resolved.
- Terumo Surflo 24G (ID 0.47 mm, 15 mL/min, from snippets) versus BD Insyte 24G (ID 0.521 mm, 20 mL/min, opened). These are different products and both are plausible. Not a contradiction, but the Terumo figure is unverified.
- Gravity-set filter: the brief says 15 micrometre filter in the chamber. The Terumo winged-set leaflet says "Equipped with a 20 [glyph] filter" (micrometre glyph missing in the text extraction). The Terumo filter is on a winged set, not a gravity set. The conflict is not resolved.
- Head height: the 1996 ISO 10555-5 Annex B uses 1000 mm. Vendor snippet says 1000 plus or minus 10 mm for ISO 10555-1:2023. Not a conflict, but the 2013 ISO 10555-5 flow clause is unconfirmed.
- Derived values (section 3.5): the 0.9 % NaCl, 5 % and 10 % dextrose figures are my linear interpolations between grid points, assuming w/w composition. They are not in the source. Linear interpolation error was not quantified. Use the grid values for checks.
- Block mapping (section 3.6): the ThermoML file for S16 has six data blocks without solute names in the block. I assigned blocks to sugars by the order of the names in the abstract (arabinose, xylose, glucose, mannose, galactose, sucrose). The glucose assignment (block 3) agrees with BioNumbers 673 um2/s at 25 C (6.76e-10 vs 6.73e-10), which supports it. The mapping is inferred, not read from the file.
- Block mapping (section 3.5): S15 has water + NaCl (block 1 and 2: viscosity and density) and water + glucose (blocks 3 and 4), and a ternary (blocks 5 and 6). The NaCl and glucose assignment follows the order in the abstract and in the magnitudes (NaCl density at 4 mol/kg 1139 kg/m3; glucose 1182 kg/m3). Mapping inferred.
- Quotes marked "FT via WebFetch" were produced by a small model reading the page and returning quoted text. Where I checked the raw downloaded text myself (grep on the saved HTML or PDF), the quote is marked "raw text checked". The rest should be checked against the page before use.
- OCR quality: ISO 10555-5 (1996) and the NIST 1978 and 1981 tables are scanned images read with OCR. Numbers were checked for internal consistency (for example, water density 998.2 at 20 C in both S15 and S17). Some OCR symbols are garbled (plus-minus, micrometre, and the clause number of the flow acceptance rule).
- Glucose diffusion is at infinite dilution. The 5 % solution is at a finite concentration; the model needs a concentration correction or an assumption.
- All sorption losses in section 3.8 are in vitro, mostly at 1 mL/h to 2.5 mL/h, with 1 m or 10 cm tubing or extension tubes. They are not gravity-set measurements at 5 to 250 mL/h. Several of the values are for small-volume tubes (10 to 100 cm) and for plasticised PVC from specific manufacturers.
- No source here says whether a drug sorbs to a full gravity set. This is a gap for the model.

## 7. Commands and paths

- Downloads: local copies, not committed (PDF, HTML, XML, TXT files listed in section 2).
- Helper scripts (local, not committed): `html_to_text.py`, `thermoml_extract.py`, `thermoml_dump.py`. Parsed ThermoML data: `je020153x_points.tsv` and `je0601816_points.tsv`, also local and not committed.
- No git commands were run. The lead commits.

## 8. Items the lead should know about

- The gravity-set tubing bore, drip chamber volume and Y-site dead volume are the most important missing numbers for the model. They are not in any opened source. A manufacturer data request or a bench measurement is needed.
- The cannula priming volume (for example the 24G catheter) is also missing. A bench measurement with the test head would fill it.
- Surface tension of saline and dextrose is missing, and so is any density or viscosity for Ringer lactate.
- PVC creep and Young's modulus for tubing is missing. Bench or lab data from a tubing supplier is the likely route.
- Drug sorption for pediatric drugs (ampicillin, gentamicin, ceftriaxone, quinine, aminophylline) has no quantitative source. The one gentamicin statement is a snippet only.
