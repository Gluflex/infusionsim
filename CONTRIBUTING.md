# Contributing

InfusionSim is a research tool. Its value is that every number has a source and a label and that failed
validations stay visible. Contributions are welcome as long as they keep that.

Nothing in this repository is fit for clinical dosing decisions, and no contribution may suggest otherwise.

## Rules that every change must keep

1. Every parameter has a source and a label. An estimate is called an estimate and gets a wide range.
2. Do not cite a source you did not open. State what you read: full text, abstract only, or a search snippet.
3. Fitting a parameter to a dataset and then reporting agreement with the same dataset is calibration, not
   validation. Say which data were used for which.
4. A failed validation is reported as failed, with its plot. A failing case is not removed to make the table
   look better. If you fix the model, show the result before and after.
5. Visuals show numbers the model produced. Anything drawn beyond that is labelled display only.
6. Prose: plain English, dates as DD.MM.YYYY, say the literal thing.

## Set up

```
python -m venv .venv
.venv/bin/python -m pip install -e '.[dev]'        (Linux, macOS)
.venv\Scripts\python -m pip install -e .[dev]      (Windows)
python -m pytest
```

## Add or change a parameter

Parameters live in `src/infusionsim/data/*.yaml`. `params_base.yaml` is the base set; the `overlay_*.yaml` files
replace or add entries for one configuration. An entry looks like this:

```yaml
tube_len_m:
  value: 2.2
  unit: m
  label: standard        # measured | standard | derived | estimate | choice
  source: "Author Year, table or page, and what you read (full text, abstract only)."
  note: "Optional: conditions, doubts, how the range was chosen."
  dist: {type: uniform, low: 1.7, high: 2.6}     # optional; leave out for a fixed value
```

The labels:

| Label | Meaning |
|---|---|
| measured | a published or own measurement of this quantity |
| standard | the text of a standard or a manufacturer specification |
| derived | arithmetic on sourced inputs; the method is stated in the note |
| estimate | not verified; a placeholder. Must carry a distribution, and a wide one |
| choice | defined by the scenario (dose, rate, bag size, set type); never sampled |

The distribution types (`fixed`, `uniform`, `normal`, `lognormal`, `triangular`, `discrete`) are described at
the top of `src/infusionsim/params.py`.

Never promote a label (for example estimate to measured) without having read the source yourself. If a source
note belongs with the entry, add it under `research/notes/` and list the source with its read level in
`research/prior_art.md`.

If the parameter changes model results, the tables in `docs/results/` become stale. Regenerate them (commands in
`README.md`) and say in the pull request which numbers moved and why.

## Add a validation case

1. Put the data under `research/data/<source>/` with a `README.md` that names the publication, what was read,
   how the numbers were extracted, and the licence of the source. Do not commit a downloaded paper.
2. Write `validation/<case>.py`. The docstring states the data, what is compared, and the criterion for
   "agrees", "partly" and "fails". Fix the criterion before you look at the result.
3. The script writes `validation/results/<case>.json` and `docs/figures/<case>.png`.
4. Add the case to `CASES` in `validation/run_all.py` and a section to `docs/validation.md`: data and read
   level, what was compared, the criterion, the result, the verdict, and what limits the comparison.
5. State whether the data were used to choose or fit any parameter. If they were, the case is calibration.

## Add a device

A device watches the drops (and optionally the weight on the hook) and may command a pinch valve. The interface
is in `docs/device_interface.md`. In short: subclass `infusionsim.devices.Device`, implement the methods named
there, and add the class to the dictionary `infusionsim.devices.DEVICES` under a name so that a scenario file
can refer to it (`device: {type: <name>}`). Add a test that runs the device on the undisturbed line and on at
least one disturbance.

## Add a component (set, cannula, bag, fluid)

Components are named entries in the component library (see `docs/components.md`). Each number in an entry needs
its own source and label, exactly like a parameter.

## Tests and checks

- `python -m pytest` must pass.
- The drug balance must close: every run accounts for the whole dose.
- If you touch `src/infusionsim/*.py` or a parameter file, the checksum printed in the result tables no longer
  matches. Regenerate the tables or say in the pull request that they are stale.

## Reporting a problem with a number

Open an issue with the "Wrong or doubtful number" template. Name the file and the entry, the source you
compared it with, and what you read there.
