# Dripito v3 firmware against the infusionsim line model (adapter `dripito_v3`)

Written 21.12.2026. Research tool. Nothing in this document or in the adapter is fit for clinical dosing decisions.
All runs below are simulations of a simulated firmware on a simulated line; none of it is a measurement.

Files:

- Adapter: `src/infusionsim/adapters/dripito_v3.py` (and `__init__.py`)
- Example: `examples/run_dripito_v3_firmware.py`
- Figure: `docs/figures/dripito_v3_firmware.png`
- Test: `tests/test_dripito_adapter.py`
- Run outputs (not committed): `out/dripito_v3/`
- The scratch scripts used for the numbers below are not part of the repository.

## 1. Result in short

- The adapter runs. The v3 firmware core starts through the bench operator, finds the crack point and regulates
  25 mL/h on `GravityLine` plus `Patient`, with the v3 optics, front end and valve mechanics unchanged.
- DLL: `dripito-v3/bench/build/fw_sim_core_dd9e3ab.dll` (HAL 1.2, app kind "core", the DLL of
  the bench's suite run r4b spring85 on 20.12.2026), copied to
  `out/dripito_v3/dll/`. The named `dripito-v3/bench/build/fw_sim.dll`
  does not load with the current bench code (section 7.2). Bench calibration set `spring85` (section 7.3).
- Base case, 30 min, seed 1: start-up 92.5 s, then no alarm. Delivered since t = 0: 12.625 mL against 12.500 mL set
  (ratio 1.010); the simple controller of `devices.py` on the same parameters and seed: 12.407 mL (0.993). Mean flow
  over the last 10 min: firmware 25.71 mL/h, simple controller 25.20 mL/h.
- Disturbance `elbow_flexed` at 600 s (full site occlusion for 61 s): the firmware opened the valve by 82 encoder counts
  (11.5 um) while no drops came, took it back after the release, raised no NO_FLOW, and raised RATE_NOT_REACHED at
  736.5 s (cleared at 1041.8 s). Volume at 30 min 0.31 mL below the base run. The simple controller raised `no_flow` at
  649.3 s, closed, and lost 2.37 mL until the simulated person reopened it.
- Same firmware, same occlusion, the bench's own line model: NO_FLOW at 657.1 s and the infusion stays stopped
  (3.998 mL at 30 min). The difference comes from how long drops keep falling after the occlusion starts
  (section 8.3): the tube compliance, which the bench model lacks, and the phase of the drop cycle decide whether
  the firmware alarms.
- Nothing in the private Dripito project folder (which holds `dripito-v3`) was created, changed or deleted
  (section 8.6).

Rerun at 03:03 on 21.12.2026 with the final line parameters (pool 3.3 mL, tube bore 2.85 mm, one creep factor) and
the changed simple controller (anti-windup, restart at the target rate). The numbers in this document are from the
earlier run; the rerun gives: firmware 12.637 mL at 30 min (ratio 1.011), simple controller 12.331 mL (0.987), no
alarms in the base case; `elbow_flexed`: firmware `RATE_NOT_REACHED` at 734.9 s and no `NO_FLOW`, 0.32 mL below its
base run; simple controller `no_flow` at 660.7 s, 2.44 mL below its base run. The conclusions are unchanged.
Output of the rerun: `out/dripito_v3/example_summary.json`.

## 2. What the adapter keeps and what it replaces

| Layer | v3 bench (`dripito-v3/bench/`) | In the adapter |
|---|---|---|
| Firmware | `fw_sim.dll` through `dripito_bench\fwsim.py`, one 10 ms pass per tick | kept (a copy of the DLL) |
| Start-up | `dripito_bench\ui_operator.py`: buttons, door, roller clamp, CLAMP_CHECK confirm | kept |
| Optics | `optics\model.py` `photocurrents` (drops falling through the beams, tilt, splash, ambient light) | kept |
| Drop formation | `optics\model.py` `drops_from_inflow` on the bench inflow, called in `World.drops_tick` | replaced by the drop times and volumes of `GravityLine` (section 5) |
| Front end | `circuit\reduced.py` `pd_frontend` | kept |
| Valve | `dripito_bench\valve.py` with `params\valve.toml`: servo, motor, screw, force-limit spring, end switch | kept |
| Hydraulics | `dripito_bench\hydraulics.py` `Hydraulics` with `params\hydraulics.toml` | replaced by `LineHydraulics` (GravityLine and Patient) |
| Safety, power, accelerometer, keep-alive | `safety.py`, `power.py`, `stubs.py`, `runner.py` | kept |
| Bench events | `World.apply` | kept; the six hydraulic actions act on the line (section 6) |
| Patient | none (step events only) | `infusionsim.patient.Patient` with the events of `data\disturbances.yaml` |
| Drug | none | `GravityLine` transport: drug mass at the cannula tip and the balance |

## 3. Route, and why

`dripito-v3/bench/dripito_bench/runner.py` (713 lines) was read in full on 21.12.2026. What the bench
does with the hydraulic layer:

- `World.__init__` (starts at line 109) builds `hydraulics.Hydraulics(hc)` itself (line 129) and then sets
  `hyd.cfg.p_occ_mm = valve.p_occ` and `hyd.cfg.p_contact_mm = valve.od` (lines 137 and 138).
- `World.tick` (starts at line 473; lines 512 and 513): `hyd.shut = clamp.pinching or not door_closed`, then
  `hyd.step(TICK_S, valve.p_mm)`, then `drops_tick`.
- `World.drops_tick` (lines 407 to 433) turns `hyd.q_in` into drops with `optics.drops_from_inflow`; `add_drop`
  (line 435) writes the `SIM,DROP` truth record and applies the undercount event; `optics_block` (lines 444 to 470)
  passes the recent drops to `optics.photocurrents` for the sample times of the tick, then to the front end, then to
  the firmware with `push_block`.
- `World.apply` (lines 249 to 297) sets `hyd.can_occl`, `hyd.up_occl`, `hyd.V_bag`, `hyd.tube_out` (lines 254 to 260),
  `hyd.head_extra` and `hyd.pv_extra` (lines 295 and 297).
- The trace (lines 648 to 652), the `SIM,FLOW` record (line 656) and the run statistics (line 696) read `q_out`,
  `q_in`, `delivered`, `gap_m`, `V_pool`, `air_line`.
- `ui_operator.py` (lines 155 to 163) also sets `hyd.cfg.roller_clamp`, calls `hyd.set_roller_clamp_for(q, p_mm)` and
  sets `hyd.R_clamp`.

The earlier reading (a class with the same surface put in place of `Hydraulics`) holds, with two additions: the drop
former sits in `World.drops_tick` and has to be replaced too, and the operator needs `cfg.roller_clamp`,
`set_roller_clamp_for` and `R_clamp`.

Chosen route: a subclass of `runner.World` (built at run time from the imported bench module) calls the bench
constructor, then replaces `self.hyd` with `LineHydraulics` and overrides `drops_tick`. While `run_firmware` runs, the
module attribute `runner.World` points to a factory for that subclass, so `runner.run` (loop, start-up, log parsing,
time shift to the scenario origin, statistics) is the bench's own code. The attribute is restored in a `finally`
block. Nothing is written to the bench: the change lives in the memory of the adapter's process only.

Alternatives considered: replacing `hydraulics.Hydraulics` at import covers the hydraulics but not the drops; a copy
of the run loop would duplicate code that the bench agent still changes. The test
`test_surface_covers_what_the_bench_uses` reads `runner.py` and `ui_operator.py` and fails if the bench starts using
a `hyd.<name>` that `LineHydraulics` lacks.

## 4. Units and positions

### 4.1 Valve coordinates of the bench (`valve.py`, `params\valve.toml`)

| Symbol | Meaning | Unit |
|---|---|---|
| x | nut position, the pincher-to-anvil distance the nut would set with the spring relaxed | mm |
| encoder counts | x relative to the closed-end switch (homing), 0.5 mm lead / (298 x 12 counts) = 0.1398 um per count; this is `valve_pos` in the firmware's RATE records | counts |
| c | compression of the force-limit spring; above 0 only while the tube force exceeds the 70 N preload; the tube force is 55 N at p_occ, so this happens only when the pincher presses beyond closure | mm |
| p = x + c | real pincher-to-anvil distance, `valve.p_mm` | mm |
| p_occ = 1.1 | lumen closed (2 x wall, `[tube] p_occ_mm`, labelled estimate in valve.toml) | mm |
| OD = 4.1 | first contact with the tube (`[tube] od_mm`) | mm |

### 4.2 Mapping to the line

`GravityLine.set_valve_position(x_mm, x_occ_mm)` sets the elastic gap `h_el = pinch_c * max(x_mm - x_occ_mm, 0) * 1e-3`
(m); the regulator gap is `h_el` minus the creep states. The adapter calls, every 10 ms tick,

    line.set_valve_position(min(p, OD), p_occ)        with p = valve.p_mm, p_occ = valve.p_occ, OD = valve.od

and uses `pinch_c = p["pinch_c"] * world pinch_gain` = 0.3 x 1.0 (from
`src/infusionsim/data/params_base.yaml`, label estimate, range 0.19 to 0.45). `p_occ` is
read from the bench valve at run time; it equals `valve_x_occ_mm` = 1.1 mm of params_base.yaml, which cites the same
valve.toml. The bench's own hydraulics use `c_gap_per_travel` 0.19 x `pinch_gain` (`params\hydraulics.toml`).

What the two gap laws give at 27 degC, full bag, no creep (`compare_models.py`, 21.12.2026):

| Pincher distance p (mm) | 1.15 | 1.20 | 1.25 | 1.30 | 1.40 | 1.60 |
|---|---|---|---|---|---|---|
| Bench line, flow (mL/h) | 0.80 | 6.36 | 21.34 | 50.02 | 160.15 | 537.54 |
| GravityLine, flow (mL/h) | 2.84 | 22.49 | 73.81 | 164.65 | 422.64 | 767.29 |

25 mL/h needs p = 1.258 mm (gap 30.1 um) on the bench line and p = 1.204 mm (gap 31.1 um) on GravityLine, without
creep. From 300 s to 1800 s of the base runs the firmware held the valve at 11440 to 11542 counts (p 1.222 to
1.236 mm) against GravityLine and at 11795 to 11899 counts (p 1.272 to 1.286 mm) against the bench line; the
difference to the values without creep is the creep the firmware compensates.

Assumptions of the mapping:

1. The gap grows linearly with p from p_occ to the tube OD with one constant, and not beyond the OD. The cap is in the
   adapter; `GravityLine.set_valve_position` itself has none.
2. The valve's tube force law (`valve.py` `tube_force`: 55 N at p_occ, power 1.5 to the OD) and the line's gap law are
   separate models with the same p_occ. Nothing ties `pinch_c` to the force law. The bench has the same split.
3. Creep acts on the gap (line model). The valve model's tube force does not creep.
4. 0.3 = 1.58 x 0.19 lies inside the pinch gain range 1/3 to 3 that the bench scenarios sweep, so the firmware is
   inside its tested plant range.

### 4.3 Units and time

| Quantity | GravityLine | Seen by the bench through `LineHydraulics` | In the returned `sim.Result` |
|---|---|---|---|
| flow | m3/s (`q_in`, `q_can`) | `q_in`, `q_out` in m3/s | `q_drip`, `q_can` in mL/h |
| volume | m3 | `delivered`, `V_pool`, `V_bag`, `air_line` in m3 | `v_del`, `v_dripped` in mL |
| gap | m | `gap_m` in m | `gap_um` in um |
| drop | m3, s (`drop_vols`, `drop_times`) | `Drop(t_detach_s, volume_ul, diameter_mm, ...)` in uL, mm | `drop_vols` in mL, `drop_times` in s |
| venous pressure | Pa | (not used by the bench) | `p_ven` in mmHg |
| valve | (gap only) | `valve.p_mm` in mm | `valve_mm` = p in mm; `info["valve_counts"]`, `info["valve_x_mm"]` |

Time: `GravityLine.step` runs once per bench tick with dt = 10 ms, so line time and bench time are the same clock; the
line interpolates drop times inside the step. The bench sets its scenario origin `t_origin` = (time the core entered
RUN) - 1 s (`start_s`). `Patient` events and `Result.t` use scenario time t = bench time - t_origin, as t = 0 in
`sim.run`. Before t_origin the patient is held at rest (`Patient.env(-1 s)`), and the start-up shows at negative times
(from -95 s in the runs below).

## 5. Drops

Bench: `drops_from_inflow` integrates `hyd.q_in` and detaches a drop whose volume is log-linear in flow between
patent data points (`drop_volume_ul`; about 50.2 uL at 25 mL/h for 20 drops/mL saline; `DROP_CV` 1 %), adds one
satellite with probability 0.85 (0.2 to 1.2 % of the volume, 0.3 to
1.5 ms later), gives a speed of 0.07 m/s, and switches to jet fragments above 3000 mL/h.

Adapter: each tick takes the new entries of `GravityLine.drop_times` and `drop_vols` and builds
`Drop(t_detach_s, volume_ul, diameter of the equal-volume sphere, v0 = optics model V0_M_S, satellites, kind "drop")`.
Satellites are drawn with the optics module's own constants (`P_SATELLITE`, `SAT_FRAC`, `SAT_DELAY_S`) and a seed of
the bench's form (`seed * 1_000_003 + drop index`). `add_drop` (bench code) then writes the truth record and applies
the undercount event. GravityLine forms no jet: above the optics model's jetting threshold (3000 mL/h for 20 drops/mL),
and during the bench event `stream`, the bench's own drop former runs on the line's inflow instead. Neither regime
occurs in the runs below (free flow of this line is 943 mL/h).

Drop volume at 25 mL/h, 27 degC: GravityLine 50.82 uL (mean of the run; `drop_vol_uL` 51.5 uL times the rate and
temperature factors), bench drop former 50.23 uL (bench own-line run). The firmware's own volume estimate came to 50.15 uL per drop
(12.537 mL for 250 drops in the base run).

## 6. Other couplings

| Input | How it reaches the line |
|---|---|
| Safety clamp released, door open (`hyd.shut`) | regulator closed |
| Bench event `occlusion` (fraction c) | cannula factor (1 - c)^-4 on the linear and quadratic cannula terms (`Env.occl_can`), inf at c = 1; the bench uses ^-8 on its quadratic term |
| Bench event `upstream_occlusion` | `line.r_drip_ref` = inf (no inflow) |
| Bench event `bag_volume` | bag volume set, drug mass scaled with it |
| Bench event `valve_fail_open` (`tube_out`) | gap set to the tube bore (3 mm), valve position ignored |
| Bench events `head` (m), `venous` (mmHg) | added to `Env.z_bag` and `Env.p_ven` |
| Roller clamp (operator) | series resistance added to `Env.kink` (segment below the valve); `set_roller_clamp_for` solves it from `GravityLine.steady_flow` |
| Patient events | every field of `Env` copied from `Patient.env(t)` each tick |
| Patient `tilt` events | also set the bench tilt about x (accelerometer and optics), only when such an event is in the list |
| Temperature | from `Patient` (`p["temp_c"]` and `temperature` events); the bench world gets `temp_c` too |

Roller clamp at power-on: with `roller_closed_at_start=True` (default) the roller clamp is closed until the bench
operator loads the tube at LOAD, as a primed line with the tube not yet in the device would be. The bench's own model
has the roller clamp open from power-on, so its line can flow if the valve opens during the self-test.
`roller_closed_at_start=False` gives the bench's behaviour.

Nobody answers a firmware alarm: the bench has no nurse after RUN, so a firmware stop stays a stop. `sim.run` lets a
simulated person reopen the simple controller's valve after `alarm_response_min` (5 min).

## 7. How to run

### 7.1 Commands

```
cd the repository root
.venv\Scripts\python examples\run_dripito_v3_firmware.py            (about 2.5 min: two firmware runs in parallel)
.venv\Scripts\python -m pytest tests\test_dripito_adapter.py         (about 15 s; skipped without the bench or DLL)
```

```python
from infusionsim.scenario import make_params
from infusionsim.patient import make_event
from infusionsim.adapters.dripito_v3 import run_firmware, summarise

p = make_params(device={"type": "drop_rate_controller"}).nominal()      # 25 mL/h, 20 drops/mL, pinch valve overlay
r = run_firmware(p, events=[make_event("elbow_flexed", 600)], seed=1, duration_s=1800, name="my_run")
print(summarise(r), r.alarms)            # r is an infusionsim.sim.Result; r.bench is the bench RunResult
```

Main arguments: `bench_dir` (default `dripito-v3/bench`, or the environment variable
`DRIPITO_V3_BENCH`), `out_dir` (default `out/dripito_v3`), `dll`, `fw_cfg`
(default `"spring85"`), `pinch_c`, `bench_events`, `world`, `roller_closed_at_start`, `dt_out` (record step, 2 s).

Outputs of a run in `out_dir\<name>\`: the bench's own files written by `dripito_bench.report.write_run` into that
folder (`log.txt` device log with SIM truth records, `trace.csv`, `result.json`, `plots\overview.png`) plus
`adapter_series.csv` (line state every 2 s) and `adapter_info.json`.

Speed: the start-up takes 92.5 s of simulated time. One run alone ran 21 to 22 times faster than real time, two in
parallel 13.4 to 16.1 times. The bench's own line model ran 11.4 to 12.4 times faster than real time (two in
parallel). GravityLine costs about 10 us per 10 ms step.

### 7.2 Firmware DLL

Probed on 21.12.2026 (`probe_dll.py`, copies in `out\dripito_v3\dll_probe\`):

| DLL in `dripito-v3` | Built | Loads with the current `fwsim.py` |
|---|---|---|
| `bench\build\fw_sim.dll` | 20.12.2026 02:38 | no: `function 'sim_cfg_set' not found` (the wrapper requires this export; the DLL predates it) |
| `bench\build\fw_sim_core.dll` | 20.12.2026 03:09 | no: same |
| `bench\build\fw_sim_core_dd9e3ab.dll` | 20.12.2026 09:32 | yes, HAL 1.2, core; the DLL of the bench suites r4b (`team\progress\bench.md`) |
| `bench\build\fw_sim_core_8b8273a_r4b.dll` | 20.12.2026 09:31 | yes, HAL 1.2, core |
| `firmware\build\host-sim\fw_sim.dll` | 20.12.2026 09:46 | yes, HAL 1.2, core; working-tree build with uncommitted round 6 changes (`team\progress\firmware.md`) |
| `bench\build\fw_sim_core_8b8273a.dll`, `_b662ed1.dll`, `_1f82b01.dll`, `fw_sim_standin.dll` | 20.12.2026 03:05 to 08:20 | not probed (older builds) |

Without `dll`, the adapter tries `bench\build\fw_sim.dll` first and then `bench\build\fw_sim_core_*.dll`, newest first,
and takes the first one that the bench wrapper `fwsim.FwSim` loads (HAL major version, exported functions and struct
layout are checked there). Every candidate is first copied to `out_dir\dll\<name>_<sha256 prefix>.dll`; the rejected
ones and the reason are listed in `result.info["dll_rejected"]`. The round 6 build was not used because it is an
uncommitted working-tree build; pass `dll=` to run it.

### 7.3 Bench calibration `spring85`

`fw_cfg="spring85"` writes `valve_reg_max` = 19139 and `crack_preopen` = 10439 counts through `sim_cfg_set` after every
reset (`runner.FW_CAL_SETS`). The bench changed its valve model to the Lesjofors force-limit spring on 20.12.2026; the
core's own values (11200 and 2500) assume the earlier 40 N/mm spring, with the new spring the lumen opens 10567 counts
above the end switch, and the bench reports that no infusion starts (`dripito-v3/team/progress/bench.md`, "r4b defaults: 47 of 47 failures are a
failed start"). This is a bench override, not committed firmware configuration. Runs without it were not made.

### 7.4 What protects the v3 folder

Set in the adapter's own process, nothing written to v3:

- `sys.dont_write_bytecode = True` and `PYTHONDONTWRITEBYTECODE=1` before any bench import (no `__pycache__`).
- An audit hook (`sys.addaudithook`) refuses every file open for writing and every mkdir, remove, rmdir, rename,
  replace, truncate, chmod, utime, link, shutil copy target, rmtree and move under `dripito-v3`
  and the folders named in `DRIPITO_READ_ONLY_ROOTS` (`protect()`), and `run_firmware` refuses an `out_dir` inside them. The hook covers Python code; the DLL's C code has no file I/O (no `fopen`, `fwrite` or
  `CreateFile` in `dripito-v3/firmware/**/*.c`).
- The optics model writes new ray-trace tables to `bench\optics\cache\` when a table is missing. The adapter copies the
  existing tables to `out_dir\optics_cache\` and points the model's `CACHE_DIR` there.
- `fwsim.FwSim` loads a private copy of the DLL from `tempfile`; `tempfile.tempdir` points to `out_dir\tmp\` during the
  run (the copy is removed when the run closes the DLL).
- No DLL is built: `runner.run` gets the DLL path, so `build.ensure_built()` is never called.

### 7.5 The firmware run in the 3D view

Added 22.12.2026. The setup `dripito_v3_firmware` of `src/infusionsim/data/setups.yaml` shows a firmware run in the
3D view. The setup `dripito_v3` next to it still shows the controller model of the simulator.

```
set DRIPITO_V3_BENCH=<bench folder of a v3 checkout>
infusionsim view --setup dripito_v3_firmware --disturbances typical
```

or from Python: `infusionsim.view.record_setup("dripito_v3_firmware", "typical")`, which calls
`record_firmware`. The run can also be started from the setup list of the page. Without the bench the command stops
with exit code 2 and the page shows `failed:` followed by the same text, which names the environment variable.

How it is made: `run_firmware` and `LineHydraulics` take an optional `on_output(t, line, env, state)`, called at each
record point (every `dt_out`, 2 s) once the bench has set its origin. `record_firmware` builds a frame of the
trace there with the same code as for a simulator run and keeps one frame per `frame_s` (20 s) plus the last
record. The callback only reads. Checked on 22.12.2026: a 120 s run with seed 3 gives the same 16 result arrays
with the changed adapter as before the change, and the traces of three other setups are unchanged apart from the
drop display constants, which were edited in the same work.

What the view shows for this setup, and what to keep in mind:

- Time 0 is the scenario origin of the bench, 1 s before the firmware enters RUN. The start-up before it (93 s in
  the run below) is not shown, and the first frame is at 1.0 s, because the bench sets its origin when the firmware
  enters RUN.
- Volumes and the drug balance are the totals of the line and include the start-up (0.10 mL had passed the
  cannula at time 0 in the run below). Drops are counted from time 0, by the line and by the firmware. The
  firmware volume is its own total and includes the one drop it counted before time 0. `trace["firmware"]` holds
  these amounts.
- The valve number in the readout is the pincher-to-anvil distance of the bench valve model (section 4.1), not
  the valve position of the controller model.
- The firmware's drop count, its volume and rate and its alarms are read from the firmware log after the run and
  laid onto the frames by time.
- By default the view shows 30 min after the start-up (`duration_min` of the setup; `record_setup(...,
  duration_s=...)` or `duration_min=` in the address `/api/run` changes it). The disturbances of a set that start
  later are left out of the trace.

Measured on 22.12.2026 (seed 1, disturbance set `typical`, one laptop): 89.6 s of wall time for the 30 min, the
bench ran 21.2 times faster than real time (17.8 times in a 300 s run made earlier the same night). The trace
has 91 frames and 248 drops; the firmware counted 248 drops from time 0, its volume at the end was 12.49 mL, and
12.67 mL had passed the cannula. One run, no statement about the firmware beyond section 8.

Tests: `tests/test_setups.py::test_firmware_setup_says_what_it_needs_when_the_bench_is_absent` (runs everywhere) and
`tests/test_dripito_adapter.py::test_firmware_trace_for_the_view` (needs the bench, skipped without it).

## 8. What was verified (21.12.2026, seed 1 unless stated)

Parameter set: `make_params(device={"type": "drop_rate_controller"})` as of 21.12.2026 01:53 (the full set is stored in
`out\dripito_v3\example_summary.json`, key `params`). The lead changed `params_base.yaml` at 01:53 (for example
`chamber_vol_mL` 8.0) while this work ran; all numbers below come from runs after that change.

### 8.1 Base case: firmware against GravityLine, and the simple controller

| t since origin (s) | Set (mL) | Firmware (mL) | Ratio | Simple controller (mL) | Ratio |
|---|---|---|---|---|---|
| 300 | 2.083 | 1.889 | 0.907 | 1.969 | 0.945 |
| 600 | 4.167 | 4.038 | 0.969 | 4.037 | 0.969 |
| 900 | 6.250 | 6.201 | 0.992 | 6.125 | 0.980 |
| 1200 | 8.333 | 8.339 | 1.001 | 8.207 | 0.985 |
| 1500 | 10.417 | 10.495 | 1.008 | 10.312 | 0.990 |
| 1800 | 12.500 | 12.625 | 1.010 | 12.407 | 0.993 |

- Firmware start-up 92.5 s (HOMING, SELFTEST with the latch and accelerometer self-tests, LOAD, CLAMP_CHECK, crack
  search from -61.8 s, FIRST_MOVE at 0.8 s, RUN at 1.0 s); 0.097 mL passed during the crack search before t = 0.
  "settled: opening ceiling set" at 129 s. No alarm in 30 min.
- Mean flow over 1200 to 1800 s: firmware 25.71 mL/h, simple controller 25.20 mL/h; over 0 to 1800 s 25.25 and 24.81.
- The two controllers start differently: the simple controller starts with the valve preset to the target rate at
  t = 0; the firmware starts from a closed valve and ramps up in the first 2 min (ratio 0.907 at 5 min).
- Drops: the line made 250 drops; the bench optics passed 250 to the front end and the firmware counted 250. The
  firmware's volume estimate was 12.537 mL (50.15 uL per drop) against 12.706 mL truly dripped (250 drops of
  50.82 uL mean), 1.3 % low.
- Over 1200 to 1800 s the firmware's own reading (RATE records) was 25.36 to 26.35 mL/h, mean 25.69 mL/h, inside
  its deadband of 3 % (`ctrl_deadband_pm` 30, marked BENCH in `dripito-v3/firmware/core/config.c`),
  so it left the valve alone for minutes at a time; the true flow was 25.71 mL/h, 2.8 % above the set rate. The
  straight segments of the firmware curve in panel B of the figure are these periods, with creep between valve steps.

### 8.2 Disturbance: `elbow_flexed` at 600 s

`make_event("elbow_flexed", 600)`: site occlusion, rise 1 s, hold 60 s, fall 1 s; the cannula counts as occluded while
the level exceeds 0.5, so from 600.5 to 661.5 s.

Firmware (from the device log, RATE records: measured rate, valve position, valve target in counts):

| t (s) | Measured rate (mL/h) | Valve position | Valve target |
|---|---|---|---|
| 600.9 | 25.71 | 11482 | 11485 |
| 610.9 | 23.84 | 11482 | 11506 |
| 625.4 | 12.49 | 11503 | 11567 |
| 639.8 and 654.3 | 12.49 | 11564 | 11567 |
| 674.8 | 33.75 | 11564 | 11499 |
| 695.2 to 935.2 | 26.73 falling to 25.85 | 11502 | 11499 |

- While no drops came the firmware opened the valve by 82 counts (p from 1.2279 to 1.2394 mm). After the first drops
  it moved back to 11502 counts (p 1.2308 mm) and held there until 1087 s (about 7 min) while reading 26.7 to
  25.8 mL/h, inside its deadband.
- True flow after the release: 51.5 mL/h peak (10 s mean, at 670 s), from the wider valve and the pressurised tube,
  then about 27 mL/h.
- No NO_FLOW: the drop gap was 56.8 s (last drop 607.1 s, next 663.9 s), below the firmware's limit of
  max(4 intervals, 60 s) (`config.c` `noflow_min_s` 60).
- RATE_NOT_REACHED raised at 736.5 s and cleared at 1041.8 s. In `dripito-v3/firmware/core/control.c` (`notreached_check`, lines 736 to 781) this
  alarm needs the valve at or near its opening ceiling and a window mean (delivered volume over at least 300 s and 20
  drops) below 90 % of set; it clears at 92 %. The window that held the occlusion fell below 90 %, so the alarm came
  75 s after the flow had already recovered, and cleared with the next window.
- Volume at 1800 s: 0.31 mL below the base run. The occlusion blocked about 0.42 mL (61 s at 25 mL/h); the rest was
  made up after the release.
- Seeds 2, 3 and 4 (1200 s runs, `seeds_elbow.py`): drop gaps 53.7, 39.7 and 55.9 s, no NO_FLOW, RATE_NOT_REACHED
  raised at 738.3, 705.1 and 723.5 s and cleared about 305 s later in each run.

Simple controller, same event and seed: `no_flow` at 649.3 s (its limit is 6 target intervals, 43 s at 25 mL/h), valve
closed, reopened by the simulated person 5 min later (one restart); volume at 1800 s 2.37 mL below its base run.

### 8.3 Same firmware on the bench's own line (`bench_own_line.py`)

Same DLL, `spring85`, seed 1, 25 mL/h, 20 drops/mL, unchanged `runner.World`, bench world defaults (500 mL bag,
1.0 m head, G24 cannula, 13.7 mmHg, roller clamp open from power-on) with `temp_c` 27 degC; occlusion by the bench
events `occlusion` 1.0 at 600 s and 0.0 at 661 s (outputs in `out\dripito_v3\bench_own_line\`).

| | Bench own line | GravityLine |
|---|---|---|
| Start-up | 100.5 s | 92.5 s |
| Volume before t = 0 | 0.095 mL | 0.097 mL |
| Delivered at 1800 s (ratio to set) | 12.497 mL (1.000) | 12.625 mL (1.010) |
| Mean flow 1200 to 1800 s | 25.54 mL/h | 25.71 mL/h |
| Mean drop volume | 50.23 uL | 50.82 uL |
| Valve position, 300 to 1800 s of the base run | 11795 to 11899 counts | 11440 to 11542 counts |
| Full cannula occlusion 600 to 661 s | NO_FLOW at 657.1 s, valve closed, 3.998 mL at 1800 s | no NO_FLOW, RATE_NOT_REACHED 736.5 s, 12.315 mL at 1800 s |
| Last drop after the occlusion started | none (last drop 597.1 s) | 607.1 s (seeds 2 to 4: 612.0, 627.7, 609.2 s) |

The bench line has no tube compliance: when the cannula closes, the flow through the valve stops at once and no
further drop completes, so NO_FLOW comes 60 s after the last drop (597.1 s and 657.1 s), 4 s before the release.
GravityLine's tube wall (4.6 uL per kPa and m, label estimate) keeps taking liquid through the valve for tens of seconds (the time constant of
the valve resistance at a 30 um gap times the wall compliance below the valve is about 10 s), so one more drop
completes 7 to 28 s into the occlusion and the gap stays under 60 s. The firmware's reaction to a one-minute occlusion
therefore depends on an unmeasured line parameter and on the drop phase.

### 8.4 Determinism

The example was run twice with unchanged parameters: both firmware runs gave the same log SHA-256
(`8d891ae6...` base, `f799f6b7...` disturbance). Python 3.12.10 and numpy 2.5.5 of
`.venv`; the bench README names numpy 2.4.6.

### 8.5 Tests

`tests\test_dripito_adapter.py`: 5 passed in 13.3 s (position-to-gap mapping, shut-offs, the bench's `hyd` attributes
read from `runner.py` and `ui_operator.py`, the write guard, a short firmware run with RUN reached, firmware drop
count at least 90 % of the line's, 0.2 to 2.0 mL in 120 s, and no file in the bench folder changed). With
`DRIPITO_V3_BENCH` pointing to a folder that does not exist: 2 passed, 3 skipped with the missing paths named.
Since 22.12.2026 the file has a sixth test, which also needs the bench (section 7.5).

### 8.6 The Dripito folder

- Snapshot of every file and directory in the private Dripito project folder (relative path, size, modification time in
  ns) before any work (21.12.2026 01:36), after all runs (02:05) and at the end (02:14): 15604 entries each time,
  0 added, 0 removed, 0 changed (`out\dripito_v3\snapshot_before.tsv`, `snapshot_after.tsv`, `snapshot_final.tsv`,
  `snap_compare_final.log`). This includes `.git` and every
  `__pycache__` folder.
- `git --no-optional-locks -C "dripito-v3" status --short` (21.12.2026 02:05 and 02:14, identical
  output, `out\dripito_v3\git_status_v3.txt` and `git_status_v3_final.txt`): 345 entries, all uncommitted work that predates this job (enclosure CAD, docs,
  scripts); the only bench entry, `bench/optics/out/run_tests.log`, was last modified 20.12.2026 04:37. The flag
  `--no-optional-locks` keeps git from refreshing `.git\index`, which a plain `git status` may rewrite.

## 9. Bench line model and this line model

| Aspect | Bench (`hydraulics.py`, `params\hydraulics.toml`) | GravityLine (`line.py`, `params_base.yaml` plus `overlay_pinch_valve.yaml`) |
|---|---|---|
| Heights | 1.0 m bag surface to cannula; bag surface 0.30 m above the drip tip; falls 0.10 m per 500 mL | bag outlet 0.91 m above the site, 0.12 m of liquid in the full 100 mL bag, spike 0.05 m, chamber 0.0645 m, tube in two vertical legs |
| Venous pressure | 13.7 mmHg at the site, constant unless an event adds to it | 13.7 mmHg at heart level plus the blood column to the site (17.6 mmHg at rest), time courses from `Patient` |
| Driving pressure at 27 degC, full bag | 8033 Pa | 7211 Pa |
| Upstream resistance | 4.3e8 Pa s/m3 (bench estimate) | 2.3e9 Pa s/m3 (derived from a measured free flow) |
| Tube | 1.8 m, 7.9e8 Pa s/m3, rigid | 2.2 m, Poiseuille, split at the valve (0.08 m above, 2.12 m below), wall compliance 4.6 uL/(kPa m) |
| Cannula | 24G: 9.66e9 linear plus 4.73e16 quadratic | 0.521 mm x 19 mm bore plus 5.8e16 quadratic (9.98e9 linear together with the lower tube) |
| Drip chamber | 10 mL, closed air, isothermal, 4 mL pool | 8 mL, closed air with temperature and water vapour, 4 mL pool at the time of these runs (3.3 mL since 02:07 on 21.12.2026), capillary pressure of the pendant drop with a ripple over the drop cycle |
| Pinch slit | 4.7 mm x 14 mm, gap 0.19 x (p - 1.1 mm) x pinch_gain | 4.7 mm x 14 mm, gap 0.30 x (p - 1.1 mm) |
| Creep | 0.14 of the gap with 450 s, plus 0.02 ln(1 + age/3600 s), only while pinched, recovers when released | four terms of 0.104 with 1, 10, 100 and 1000 min, history dependent, frozen while closed |
| Drops | log-linear between patent data points, CV 1 %, satellites, jetting | 51.5 uL with rate and temperature factors, CV 2.5 % |
| Free flow without valve | 1139 mL/h | 943 mL/h |
| End of the bag | chamber empties, then an air column enters the line | modes vented, drain and held, with an air front moving down the tube |
| Drug | none | transport and balance |
| Disturbances | steps: head, venous, occlusion fraction, upstream occlusion, bag volume | time courses: heights, venous pressure and floor, site occlusion, kink, temperature, tilt, infiltration |

Could this model check or replace the bench's hydraulic layer?

- Check: yes, with this adapter, now. Both line models run under the same firmware, valve, optics and bench scenario
  machinery, and the comparison in 8.3 already found a case where the firmware's alarm behaviour depends on the line
  model. A useful next step is to run the bench suite's hydraulic scenarios (occlusion, head_step, bag_empty,
  tubing_creep, valve_leak) on both lines and list where the pass or fail result changes.
- Replace: not yet. Needed first: (1) a mapping from the bench `[world]` keys (`head_m`, `bag_ml`, `cannula`,
  `pv_mmhg`, `fluid`, `creep_a1`, `creep_tau1_s`, `roller_clamp_ratio`, `chamber_od_mm`) and `[faults]` to infusionsim
  parameters, which the adapter does not do (it takes the infusionsim parameters and ignores those bench keys);
  (2) a leak path through the closed valve (`leak_gap_m` in `params\hydraulics.toml`, meant for the valve leak scenario), which GravityLine does not model; (3) running the bench's `asserts.py` on adapter runs (the adapter fills the same
  trace columns, but no assertion was run in this work); (4) measured values on the Dripito valve for the two numbers
  that dominate here, `pinch_c` and the tube compliance; both models use estimates, and the line's creep is calibrated
  on four runs with a steel 14 mm pincher at 100 mL/h (Donders 2021, Figure 27), not on the Dripito pincher.

## 10. Limitations and unverified assumptions

1. The DLL is `fw_sim_core_dd9e3ab.dll`, not the named `fw_sim.dll` (which does not load) and not the newer
   uncommitted round 6 build. Results for other firmware builds may differ.
2. `spring85` is a bench calibration override; the committed core values do not start on the current bench valve model.
3. Most line parameters are estimates. `pinch_c` 0.3 (range 0.19 to 0.45) and the tube compliance 4.6 uL/(kPa m)
   (range 2.3 to 9.3) decide the occlusion result of 8.2 and 8.3; no sweep over them was run.
4. The valve's force law and the line's gap law are independent models (4.2).
5. The roller clamp is closed until LOAD by default (6), which differs from the bench; the roller clamp resistance sits
   below the valve in the line.
6. No person answers firmware alarms; the simple controller in `sim.run` gets one after 5 min. Volumes after an alarm
   compare different handling.
7. Runs cover 30 min at 25 mL/h with 20 drops/mL. End of the bag, other rates, other sets, bench fault scenarios,
   `stream`, jetting, tilt, infiltration and the six bench hydraulic events (section 6) were not run through the
   adapter; their mapping is written but untested, except a single `occlusion` check of the surface in the unit tests.
8. The bench's optics get no pool level from the line (`fluid_level_mm` stays at the bench default, no pool in view).
9. Patient events that fall into the start-up phase are not applied (the patient is held at rest until t_origin).
10. Tilt events turn the bench tilt about x only.
11. The write guard covers Python file operations of the adapter's process. The firmware C code has no file I/O, but
    the guard does not cover native code.
12. `line.py`, `patient.py`, `sim.py` and `params_base.yaml` changed while this work ran (01:44 to 01:53). The adapter
    copies all `Env` fields by name, so a new field passes through, but other interface changes in `GravityLine`
    (`set_valve_position`, `drop_times`, `reg`, `prepare`) would break it.
13. Numbers are single deterministic runs (seed 1, plus seeds 2 to 4 for the occlusion), with no uncertainty band.

## 11. Notes on `line.py` and `sim.py`

No file under `src/infusionsim/` was edited; only `adapters\` was added. The adapter
needed no change in `line.py` or `sim.py`. Observations for the lead:

1. `GravityLine.set_valve_position` has no upper limit: the gap keeps growing past the tube OD. The adapter caps p at
   the bench's OD. A parameter such as `valve_x_contact_mm` in the line would keep the cap in one place.
2. `Env` has no input for an upstream occlusion and no roller clamp in series with a pinch valve; the adapter sets
   `line.r_drip_ref` to inf and adds the roller clamp to `Env.kink`. Explicit fields would be clearer.
3. `Regulator.advance` returns while the regulator is closed, so creep stops while the tube is pinched shut. That is a
   modelling choice worth stating in `docs\model.md`; a tube squeezed shut may creep more.
4. `sim.run` records `valve_x`, the commanded pincher position, and after an alarm `line.close()` closes the regulator
   without changing `valve_x`, so `Result.valve_mm` shows the last position during an alarm closure (panel D of the
   figure). `gap_um` shows the closure.
5. `Result.summary()` relates to `t_intended_s` (4 h for 100 mL); for 30 min runs the adapter's `summarise()` reports
   the volume since t = 0 at fixed times.
6. `Env.squeeze` was replaced by `Env.to_tissue` at 01:46 during this work; the first adapter version failed on it and
   now copies the fields generically.
