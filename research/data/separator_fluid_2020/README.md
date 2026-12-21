# separator_fluid_2020: washout of a dye-filled IV line, flush volume to reach 2 percent

Created 21.12.2026. Derived numbers only, copied from the tables of the paper.

## Source

"Quantitative assessment of required separator fluid volume in multi-infusion settings", Journal of Vascular Access,
2020, authors Doesburg F, Middendorp D, Dieperink W, Bult W, Nijsten MW, Touw DJ (author names from the PubMed Central record),
DOI 10.1177/1129729820917262, PubMed Central PMC7675775. Full text read 21.12.2026 from PubMed Central (E-utilities, XML).
Licence of the source (checked 21.12.2026): Creative Commons Attribution-NonCommercial 4.0 (CC BY-NC 4.0; PMC7675775 XML and Crossref), copyright The Author(s) 2020.
The raw time courses of part 2 are in "Supplemental Figures S1-S6" and in a PDF supplement (figshare). I could not download
the supplement (bot protection). Only the tabulated summaries are here.

## Setup (verbatim quotes from the paper)

- Tubing: "A 2-mL (2-m, 6-French) IV tube was completely filled with MB solution."
  Vygon V-Green IV tubes, "2-m length, 2-mL volume, 6-French outer diameter". Inner diameter is not stated. From 2 mL over 2 m the
  mean inner diameter would be about 1.13 mm (derived here, not stated in the paper).
- Shared infusion volume (tubing plus stopcocks): "In profiles with 2 or 4 mL tubing, the SIV is 2.52 or 4.52 mL, respectively."
- Pumps: "three Alaris Asena GH syringe pumps", 50 mL BD Plastipak syringes, Steritex 3W three-way stopcocks.
- Rates: part 1 "Three different rates were used: 50, 100, and 200 mL/h." Part 2: "The administration rate was kept constant at 50 mL/h."
- Tracers: methylene blue (MB) 40 mg/L in 0.9 percent NaCl (NS) or 5 percent glucose (G5); eosin yellow (EY) 75 mg/L in G5.
- Collection: "Samples of 0.67 mL were collected in tubes using a fraction collector. Administration of SF was stopped after 10 mL of SF
  was administered." Detector: UV-Vis plate reader, MB at 668 nm, EY at 524 nm. Temperature not stated.
- Outcome: "We arbitrarily chose a concentration of 2% relative to the original MB and EY solutions as the cut-off point";
  the volume is read from a curve fit ("plateau followed by one phase decay" in part 2).

## Files

### table1_flush_volume_part1.csv (paper Table 1, part 1)
Single 2 m, 2 mL line, filled with MB solution, flushed with separator fluid (SF) at the given rate.
- solvent_of_tracer_solution: NS or G5 (the MB was dissolved in this)
- separator_fluid: NS or G5 (what was pushed in)
- rate_mL_per_h: pump rate, 50, 100 or 200
- separator_fluid_volume_to_2pct_mL_mean, sd_mL: volume of SF at which the outlet MB concentration fell to 2 percent of initial (mean, SD of 3 repeats)

Check done: the row pairing follows the rowspan structure of the table in the PMC XML (solvent spans 6 rows, separator fluid spans 3 rows each).
It is also consistent with the pooled statements in the text: mean of the G5-separator rows = (3.60+3.63+3.73+3.57+3.70+3.63)/6 = 3.64 mL
(text: "3.64 +/- 0.13 mL" for G5 as separator fluid) and of the NS-separator rows = (3.80+3.93+3.93+3.73+3.77+3.77)/6 = 3.82 mL
(text: "3.82 +/- 0.11 mL"). The authors' SD are over all runs, mine are per-condition SD copied from the table.

### table3_profiles_part2.csv (paper Table 3, part 2)
Different fill and sequence profiles at 50 mL/h, 2 mL and 4 mL tubing. Profile code: tubing volume, pre-start content, sequence of volumes
(MB = methylene blue, NS = saline separator, EY = eosin yellow, number = mL).
- sfv_*: separator fluid volume needed to bring the named dye to 2 percent at the outlet
- ratio_*_to_siv: that volume divided by the shared infusion volume (2.52 or 4.52 mL)

## What this data can and cannot do

Good for: checking the width (dispersion) of a washout front in a 1 m per mL line at 50 to 200 mL/h, and its rate independence, in a model of
one line without drug sorption. The numbers are a single point (2 percent level) per run, not a full curve.
Not good for: gravity lines with a drip chamber, or very low flow. No cannula. No absolute concentration time course in this folder.
