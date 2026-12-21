# Oh 2025: drop mass versus flow setting and residual bag volume, dial-a-flow gravity sets

Read: full text (PMC12340695, Europe PMC XML) plus the nine supplementary PDF tables from the journal site, 21.12.2026. Local copies, which are not part of the repository: `research/downloads/C2_validation_gravity/pmc12340695.txt` and `research/downloads/C2_validation_gravity/oh2025/st1.pdf` to `st9.pdf`.

## Citation
Oh D, Ko MJ, Kim JH, Park Y, Moon S. "Enhanced accuracy in gravity-based intravenous infusion using pulse oximeter drop counting and measured single-drop weights." Anesth Pain Med (Seoul) 2025;20(3):230-241. doi:10.17085/apm.25207. PMID 40792368. PMC12340695.

## Licence status
Open access, Creative Commons Attribution Non-Commercial (CC BY-NC 4.0; PMC12340695 XML, checked 21.12.2026). The nine supplementary tables are listed inside the same article record, and no separate licence was seen for them. They are on the journal site `https://www.anesth-pain-med.org/upload/media/apm-25207-Supplementary-Table-N.pdf`. The numbers here are transcribed from the supplementary tables. Attribute the source. The NC clause may matter if this project is later published under a licence that allows commercial use; this has not been resolved.

## Setup
- Three commercial Korean gravity sets with a dial-type intravenous infusion flow regulator (IIFR): A (Sungwon Innofuser SF5.OR-WL-R6), B (Ace Medical AutoFiltro), C (Medic-Pro flow regulator set). Nominal 20 drops per mL (the paper uses 20 drops = 1 mL for the manufacturer value).
- Fluid: 0.9 % saline, 1000 mL bag, plus bags with 900, 500 and 100 mL residual volume (made by removing fluid through the injection port). No drug.
- Height: "distance from the air-fluid level in the drip chamber to the outlet, where the fluid dripped into the beaker, was 100 cm". Outlet open to air into a beaker on a scale, room about 24 degC, roller clamp fully open, dial set to the listed mL/h.
- Mass of exactly 100 drops was collected and weighed (electronic scale, CAS MWII-H). Two trials, one set per trial. Fluid density: "weight of 100 ml of the fluid at 24 degC" was measured but the value is not given in the text.
- Averaging 100 drops hides drop to drop scatter.

## Files
- `oh2025_suppl_tables_7_8_9_mass_of_100_drops.csv`: columns `product` (A, B, C), `trial` (1, 2), `residual_bag_volume_mL`, `iifr_dial_mL_per_h`, `nominal_drops_per_min_if_20gtt_per_mL` (dial / 3, my arithmetic), `mass_of_100_drops_g` (transcribed from Supplementary Tables 7 to 9, resolution 0.1 g), `mass_per_drop_mg` (my arithmetic, = 10 x mass of 100 drops). Resolution of 0.1 g per 100 drops means 1 mg per drop, i.e. 2 percent of the nominal drop.
- `oh2025_table2_table4_mape_by_dial_setting.csv`: Tables 2 and 4 of the paper. MAPE (mean absolute percentage error) of the 10 minute collected volume predicted (a) from the measured drop rate and the measured drop mass ("PO"), (b) from the measured drop rate and the nominal 0.05 mL per drop ("C"), (c) from the dial setting and measured drop mass ("IIFR", i.e. dial versus actual flow). All products pooled. These are absolute errors, so the sign is not in the table.

## Summary computed from the CSV
Mean mass of 100 drops over all dial settings and trials: product A 4.91 g (nominal 5.0 g, -1.8 %), product B 5.37 g (+7.3 %), product C 5.47 g (+9.3 %). Mass per drop rises with dial setting (more drops per minute) in A (4.6 g at 80 mL/h to 5.1 g at 300 mL/h). It is slightly lower when the bag is emptier (mean mass of 100 drops at 900 mL residual versus 100 mL residual: A 4.96 versus 4.89 g, B 5.39 versus 5.35 g, C 5.50 versus 5.41 g).
