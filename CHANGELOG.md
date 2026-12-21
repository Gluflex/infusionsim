# Changelog

Research tool. Nothing here is fit for clinical dosing decisions.

A change that moves a published number is listed under "Results". Dates are DD.MM.YYYY.

## 0.1.0 (21.12.2026)

First public version.

### Model

- Gravity line from the bag to the vein: bag, spike, drip chamber with single drops, tube with wall compliance,
  roller clamp or pinch valve with creep of the tube, cannula, venous pressure, handling steps (priming, setting
  the rate, checks, end of the bag, flush).
- Volumetric pump in place of the regulator, with alarms and keep-vein-open rate.
- Drug transport in the tube in two modes (laminar with diffusion, plug) and in mixed volumes; drug balance by
  place at the end of every run.
- Virtual patient with 23 named disturbances.
- Devices: drop-rate controller, monitors that count drops, weigh the bag or do both, models of the Dripito drop
  counters, adapter for the Dripito v3 firmware build.
- Load cell on the bag hook.
- Monte Carlo over labelled parameters with a ranking of causes.
- 3D view of one run in the browser.

### Added on the way to publication (21.12.2026)

- Component library: a line can be described by naming a set, a cannula, a bag, a fluid and extension elements
  (`docs/components.md`). The parameter table shows where every entry comes from.
- Extension elements as volumes in series between the tube and the cannula hub.
- Every run reports the liquid left in the set at its end (`Result.info["set_liquid_end_mL"]`).
- Scenario files are checked when they are loaded; an error names the key and the allowed values.
- Public Python interface: the names exported by `infusionsim/__init__.py`.
- `infusionsim components`; `infusionsim params <scenario file>`.
- Monte Carlo collects outputs that are missing in some runs without failing and reports how many runs lack them.
- Worked examples for four kinds of readers (`docs/examples.md`), a bench protocol for the missing tracer
  measurement with a comparison script (`docs/bench_protocol_tracer.md`, `validation/tracer_timecourse.py`).
- Continuous integration on Linux, Windows and macOS; a check that fails when a Monte Carlo table was written by
  other model code than the code next to it (`tools/check_results_fresh.py`).

### Results

- No result of a run changed through the additions above: five reference runs and a parameter sample were
  compared with the state before them and are identical. A run has one new output, the drug held in extension
  elements, which is 0 without elements.
- The three Monte Carlo tables (`docs/results/dripito_case.md`, `microdrip_60.md`, `pump_case.md`) were written
  again on the final code, because their checksum covers the text of the model files.
- Validation case 7 (set volumes) has an added table of the liquid left in the set by end state. It is a
  description; the verdict of the case is unchanged (fails).

### Data that is not included

- Three files with curves extracted from the Donders 2021 thesis are not in the repository, because the thesis
  has no open licence (`research/data/dropadjust_thesis/README.md`). The two creep cases of the validation need
  them; their stored results and figures are included.

### Known failures and open points

See `docs/validation.md` for the four failed comparisons, `docs/review_findings.md` for the review findings that
are still open and `docs/limitations.md` for what the model lacks.
