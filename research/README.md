# research/: notes and source data behind the model

Research tool. Nothing in this folder is fit for clinical dosing decisions. The numbers were collected to build and
check a simulator. Nobody has checked them for use on patients.

## What is here

- `notes/`: notes of a literature and software search done on 21.12.2026 by AI research agents. Each
  note states per source how the source was read: full text, abstract only, summary of a page returned by a fetch
  tool, or search snippet. A value taken from a summary or a search snippet has not been compared with the text of
  the source. Where a note or a data README says "I" or "my", the writer is the agent that wrote the file.
- `prior_art.md`: a summary compiled from the notes on 21.12.2026. No new searching was done for it.
- `data/`: 14 folders with numbers copied or derived from published sources. The `README.md` of each folder names
  the source, how it was read and what each file holds. `data/tracer_bench_template/` holds empty templates for a
  bench experiment of this project and no measurements.

## Path conventions in source texts

The parameter files under `src/infusionsim/data/`, the notes and the documents name their sources by short paths.

- `N:` stands for `research/notes/`. In `dripito_versions.yaml` it stands for the single note
  `research/notes/L_local_data.md`, as the header of that file says.
- `D:` stands for a folder under `research/data/` in `params_base.yaml`, `components.yaml` and
  `overlay_microdrip_60.yaml`. Two parameter files use it for a local download folder, and the header of each says
  so: `overlay_pump.yaml` has "D: = research/downloads/F_pump/", and `overlay_load_cell.yaml` has "files in
  research/downloads/G_load_cell/ (D: below)".
- `dripito-revb/...` names a file in the public Dripito Rev-B repository, https://github.com/Gluflex/dripito
  (DOI 10.5281/zenodo.20199232).
- `dripito-v3/...` names a file in an unpublished project folder held by the author of Dripito. These files cannot
  be opened from this repository.
- Paths that start with `research/downloads/` or `research/scratch/` name local working copies: downloaded papers
  under their own copyright, and scratch scripts. They are not part of the repository. The paths are kept in the
  text so that the read level of a number can be traced. The source itself is named by DOI or URL in the same text
  or in the note that the text cites.

## Licences of the data folders

The text written for this project is under CC BY 4.0 (`../LICENSE-docs.md`). Numbers and quotations taken from
publications, under `data/` and `notes/`, are not covered by it. They remain under the terms of their sources
(`../LICENSE-docs.md`, `../NOTICE`). The table gives the licence of each source as it was found on 21.12.2026.

| Folder under `data/` | Source | Licence as found on 21.12.2026 | What is reproduced |
|---|---|---|---|
| `abstract_only_facts` | 13 papers, named in the column `source` of the CSV | No open licence (Europe PMC isOpenAccess = N for all 13) | Single numbers with short quotes from the abstracts |
| `abstract_values_C1` | 5 papers: Lovich 2013, Sherwin 2009, Decaudin 2009, Hutton and Thornberry 1986, Gibson 2022 (DOIs in the README) | No open licence (Europe PMC) | Numbers from the abstracts with short quotes |
| `detry_2025_design` | Detry et al., IEEE Open J Eng Med Biol 2025, DOI 10.1109/OJEMB.2025.3555807 | CC BY 4.0 (PMC12251075 XML and Crossref) | Flow schedule and expected concentrations of Table I |
| `donders_2021_tudelft` | Donders WEC, MSc thesis, TU Delft, graduation date 14.09.2021, https://repository.tudelft.nl/record/uuid:7a00a60f-ed0b-4576-9fba-b5b72b414d32 | No licence on the record page, see the note below the table | Both curves of Figure 43 by colour detection (25 rows), Figure 27 read by eye (48 rows), bar labels of Figures 44 (7 rows) and 28 (8 rows), 6 free-flow numbers |
| `dropadjust_thesis` | The same thesis | The same | 34 curves of Figures 27, 43, 65, 66, 84 (1837 rows) and 12 curves of Figure 30 (176 rows) extracted from the vector graphics, bar labels of Figures 28, 31, 32, 42, 44 (46 rows), 6 numbers from Appendix C, one table of 34 rows computed here from the extracted curves |
| `han_lee_2023_model` | Han and Lee, J Multidiscip Healthc 2023, DOI 10.2147/JMDH.S409050 | CC BY-NC 3.0 Unported through the Dove Medical Press terms (PMC10684996 XML) | Tables 1 and 2, which are model output |
| `ko_2022_viscosity_iifr` | Ko et al., J Korean Med Sci 2022, DOI 10.3346/jkms.2022.37.e71 | CC BY-NC 4.0 (PMC8901879 XML) | Table 1 |
| `konings_2017_fig11` | Konings et al., BioMed Eng OnLine 2017, DOI 10.1186/s12938-016-0309-4 | CC BY 4.0, plus a CC0 waiver for "the data made available in this article" (PMC5240402 XML) | Points of Figure 11, digitised |
| `krysiak_2024_jpp` | Krysiak et al., J Pharm Pharmacol 2024, DOI 10.1093/jpp/rgad108 | CC BY 4.0 (Crossref licence URL; Europe PMC licence field "cc by") | 12 rows of times to steady state and delivered fractions. Most rows come from a summary of the page and are not confirmed against the paper (see the README) |
| `leetang_2013_imeko_drop_volume` | Leetang et al., IMEKO TC9 conference 2013, paper IMEKO-TC9-2013-041 | No copyright or licence notice in the PDF (text search of the PDF). IMEKO handles reuse by a permission form (imeko.org/scientific-publications/copyright-permission, seen through a fetch tool that summarises) | Tables 2 and 3, and readings by eye from Figures 3 and 4 |
| `oh_2025_drop_weight` | Oh et al., Anesth Pain Med (Seoul) 2025, DOI 10.17085/apm.25207 | CC BY-NC 4.0 (PMC12340695 XML). The nine supplementary tables are listed inside the same article record, no separate licence seen | Supplementary Tables 7 to 9, Tables 2 and 4 |
| `park_2025_accudrip` | Park et al., Med Devices (Auckl) 2025, DOI 10.2147/MDER.S495996 | CC BY-NC 4.0 through the Dove Medical Press terms (PMC12054547 XML) | Table 2 |
| `separator_fluid_2020` | Doesburg et al., J Vasc Access 2020, DOI 10.1177/1129729820917262 | CC BY-NC 4.0 (PMC7675775 XML and Crossref) | Tables 1 and 3 |
| `revb_bench` | Bench data of the Dripito Rev-B repository, https://github.com/Gluflex/dripito, DOI 10.5281/zenodo.20199232 | That repository states "Code, firmware, docs, data: CC BY 4.0" (not checked again on 21.12.2026) | Re-formatted drop times, a de-duplicated balance series, tables computed from them, one figure |

Note on the thesis: the record page of the TU Delft repository was seen on 21.12.2026 through a fetch tool that
returns a summary of the page. It says "License info not available" and "Other than for strictly personal use, it is
not permitted to download, forward or distribute the text or part of it, without the consent of the author(s) and/or
copyright holder(s), unless the work is under an open content license such as Creative Commons." For that reason the
three files that hold curves extracted point by point from the thesis (`dropadjust_thesis/creep_timecourses.csv`,
`dropadjust_thesis/flow_vs_pinch_position.csv`, `donders_2021_tudelft/fig43_21mLh_6h_digitised.csv`) are not in the
public repository. The bar labels, single numbers and the table computed from the curves are.
