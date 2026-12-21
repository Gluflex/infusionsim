# tracer_bench_template: templates for the tracer bench experiment

Created 21.12.2026.

**This folder holds templates and NO measurements.** On 21.12.2026 no tracer run on a gravity line has been made.
Nothing in this folder may be cited as data.

Research tool. Nothing here is fit for clinical dosing decisions.

## What the templates are for

The transport part of the model has no validation data for a gravity line (`docs/validation.md`, section "Parts of
the model with no validation data"). The bench protocol `docs/bench_protocol_tracer.md` describes an experiment that
would supply them. These two files fix the format in which the data go to the comparison script
`validation/tracer_timecourse.py`.

| File | Content |
|---|---|
| `setup_template.yaml` | Every field the protocol asks for, one file per run. All values are empty. `is_template: true` makes the script refuse the file. |
| `run_template.csv` | Header of the run file and two placeholder rows in comment lines. The script skips comment lines and refuses a file without data rows. |

## How to use them

1. Make a new folder for the real data, for example `research/data/tracer_bench_DDMMYYYY/`, with its own README
   (who measured, when, with what, what was checked).
2. Copy both templates into it once per run and name them after the run, for example `A_025_1.yaml` and
   `A_025_1.csv`. Set `is_template: false` in the copy.
3. Fill in what was measured. Leave a field empty if it was not measured. The script then uses the model default
   and says so.
4. Run, from the repository root:

   ```
   .venv/Scripts/python validation/tracer_timecourse.py research/data/tracer_bench_DDMMYYYY/A_025_1.yaml research/data/tracer_bench_DDMMYYYY/A_025_1.csv --plot out/tracer/A_025_1.png --json out/tracer/A_025_1.json
   ```

Do not put filled-in files into this folder.

## Synthetic data

`validation/tracer_timecourse.py --demo` makes a synthetic run from the model plus noise, to show what the output
looks like. It writes only under `out/tracer_demo/`, which git ignores, and labels everything "SYNTHETIC DATA, NOT A
MEASUREMENT". Synthetic numbers must never be copied into `research/data/` or `docs/`.

## Column and field definitions

They are in the comment lines of the two templates. The run file has one row per reading (inline) or per collected
fraction, with the time, the cumulative outlet mass, the raw tracer reading, the calibrated concentration relative
to the reference concentration, and its standard uncertainty.

## Licence

CC BY 4.0, as for the other files under `research/` (`LICENSE-docs.md`).
