# Device plug-in point

A device is something clipped onto the drip chamber of the simulated line: a monitor that only counts drops, or a
controller that also moves a pinch valve. The simulator owns the line, the valve mechanics, the sensor faults and
the truth. The device sees only what the real device would see and commands only what it would command.

Research tool. Nothing here is fit for clinical dosing decisions.

Code: `src/infusionsim/devices.py`. The loop that calls the device: `src/infusionsim/sim.py`, function `run`.

## The interface

```python
from infusionsim.devices import Device, Observation, Command

class MyDevice(Device):
    name = "my_device"
    period_s = 0.1                      # the simulator calls step() every period_s of simulated time

    def start(self, t, target_drops_per_min, valve_position_mm):
        """Called once at the start, and again when a person restarts the device after an alarm."""

    def step(self, obs: Observation) -> Command:
        self.count(obs)                 # books the drops of this call; without it the device reports 0 mL
        return Command()
```

`Device.count(obs)` adds the drops of this call to `self.n_counted` and keeps the recent drop times, from which
`self.drops_per_h()` gives the drop rate over the last `rate_window_s`. A device that overrides `step()` calls
`count(obs)` first, or keeps its own count and defines its own `volume_mL` and `rate_mLh`. A device that does
neither reports a volume of 0 for the whole run, without an error.

| Object | Field | Unit | Meaning |
|---|---|---|---|
| `Observation` | `t` | s | simulated time of this call |
| | `drop_times` | s | times of the drops the sensor detected since the previous call (may be empty) |
| | `valve_position_mm` | mm | present pincher position |
| | `hook_load_g` | g | reading of the load cell on the bag hook; `None` unless a device with `uses_load_cell = True` is attached |
| | `drop_volumes_uL` | uL | true volume of each drop in `drop_times`. No real device has this. It is for models of a sensor that sizes drops: the model takes the true volume and applies its own measured error (see `dripito_v2` below) |
| `Command` | `valve_target_mm` | mm | pincher position to move to; `None` leaves it as it is |
| | `alarm` | text | an alarm raised in this call; `None` for no alarm |
| | `close` | bool | close the valve fully and stop regulating until a person restarts the device |

The device does not see the flow, the pressure, the bag content or the venous pressure. A model of a device
that only counts drops must not use `drop_volumes_uL`.

Every device also reports what it believes: the properties `volume_mL` (infused so far) and `rate_mLh`. The
simulator records both next to the truth in `Result.est[name]`, so a monitor can be judged by its reading. The
base class reads `drops counted / drop_factor`; `drop_factor` is set by the simulator to the nominal value of the
set, as a person would select the set type.

## Writing your own device: what else to know

- Registering. `infusionsim.DEVICES["my_device"] = MyDevice` makes the type usable in a scenario file and in
  `make_params`. The other keys of the scenario entry go to the constructor as keyword arguments:
  `device: {type: my_device, gain_mm: 0.006}` calls `MyDevice(gain_mm=0.006)`. The key `name` is a label for the
  results and is not passed on.
- Monitor or controller. The class attribute `passive` says whether the device ever moves a valve. It is `True`
  in `Device` and `False` in `DropRateController`, and a subclass inherits it: a controller written as a subclass
  of `Device` must set `passive = False`. A scenario whose `device` is not passive gets the pinch valve overlay
  (below); a passive one keeps the roller clamp. A type that is not registered counts as a controller.
- Position values. A monitor gets `valve_position_mm = NaN` in `start()`, and `obs.valve_position_mm` is NaN on a
  line without a device that moves a valve.
- `start()` is called again when a person restarts the device after an alarm. Do not reset the counted volume
  there.
- Period. All attached devices are stepped together, at the smallest `period_s` of any of them.
- Readings. `Result.est[name]` is `{"v": volume in mL, "q": rate in mL/h}`, two arrays on the time axis
  `Result.t`. Two devices with the same name get `_2` appended to the second.
- Valve sensitivity. Near 25 mL/h on the base line a step of 0.001 mm changes the flow by 2 to 3 % (the gap
  changes by 0.3 um on about 31 um and the flow goes with the cube of the gap; a model number from the values of
  `overlay_pinch_valve.yaml`, not a measurement).

`examples/device_developer.py` is a complete monitor and a complete controller written from this page.

## Monitors

`run(p, device=..., monitors=[...])` takes one device that may move the valve and any number of monitors, devices
that only watch. All see the same drops and the same load cell reading, so their readings can be compared on
identical conditions. In a scenario file:

```yaml
monitors:
  - {type: monitor, name: drop_count}
  - {type: load_cell_monitor, name: weight, rate_window_s: 300}
  - {type: fused_monitor, name: drops_and_weight}
```

`name` is a label of your choice for the results. A line driven by a pump (`params: [params_base, overlay_pump]`)
takes monitors only.

## What the simulator does around the device

- Start: a person sets the valve so that the drop rate is the target times `(1 + set_error)`. The device gets the
  resulting position in `start`.
- Sensor: a drop is passed to the device unless the chamber is tilted beyond `sensor_tilt_limit_deg` or it is lost
  with probability `sensor_miss_prob`. Drop times are exact to within the hydraulic time step (0.1 s by default,
  interpolated inside the step). Satellite drops and optical noise are not modelled.
- Actuator: the commanded position is rounded to `valve_res_um` and approached at `valve_speed_mm_s`. The gap of
  the pinched tube is `pinch_c * (position - valve_x_occ_mm)` minus the creep of the tube wall, so the device has to
  work against creep as the real one does.
- Alarm with `close`: the valve is closed. After `alarm_response_min` a person answers. If the bag is not empty the
  person restarts the device: the valve is set for the target drop rate as at the start (or, if the line is
  occluded at that moment, put back to the last open position) and `start` is called again. If the bag is empty the person follows the
  end-of-bag practice of the scenario (`end_action`: clamp, or hang a flush bag and restart the device).
- A scenario that names a device loads the pinch valve overlay
  (`src/infusionsim/data/overlay_pinch_valve.yaml`): pinch length, position on the line and creep amplitudes of a
  pinch valve instead of a roller clamp.

## Devices provided

| Name | What it is |
|---|---|
| none | No device. A roller clamp set by a person, checked every `check_interval_min` (0 = never). |
| `monitor` | Base class `Device`. Counts drops, commands nothing. |
| `drop_rate_controller` | Simple closed-loop controller (not the Dripito firmware). After each drop it compares the mean of the last two intervals with the target and moves the pincher by `gain_mm * ln(target rate / measured rate)`, at most `max_step_mm`. It does not open while no drops arrive. Anti-windup: it may open at most `max_open_mm` (0.03 mm) beyond the last position at which the rate was on target, plus `ceiling_rate_mm_min` (0.002 mm) per minute since then. For `settle_s` (60 s) after a start or restart it only watches. After six target intervals without a drop it raises `no_flow` and closes. The numbers are choices of this project, not taken from a product. |
| `load_cell_monitor` | Weighs the bag and ignores the drops. Volume = weight lost / assumed density. One median per second. A change between two seconds that differs from the trend of the last 30 s by more than 0.15 g (or six times the recent scatter) is removed as a disturbance; five such changes in a row are a change of the flow and are put back, so free flow is seen. A step of the hook load that takes longer than about 4 s is not removed. Rate = slope over `rate_window_s`. Options: `reject_steps`, `step_tol_g`, `persist_bins`, `trend_bins`. Details: `docs/model.md` section 14. |
| `fused_monitor` | Counts drops and weighs the bag. The weight lost per detected drop is fitted in blocks of 2 min; blocks with scatter above 0.1 g are thrown away; the drop volume is the median of the last 15 blocks. Volume = drops x that drop volume. Missed drops are calibrated in. |
| `weight_calibrated_controller` | The drop-rate controller with the same calibration: its drop rate target is the wanted mL/h divided by the measured drop volume (at most 25 % from nominal). |
| `dripito_v1` | Drop sensing of Dripito v1 (Rev-A, 2025) as a monitor: counts drops, volume = count / drop factor, misses 1 drop in 1584 (bachelor thesis, Appendix B: 1429 of 1430 and 154 of 154 drops). Registered by `infusionsim.adapters.dripito_versions`. |
| `dripito_v2` | Drop sensing of Dripito v2 (Rev-B, 2026) as a monitor: counts drops and sizes each one. The estimated drop volume is the true one times a factor that is fixed for a run and drawn from the four measured runs (1.05, 0.89, 1.08, 0.80). It misses single drops (2 in 494) and has stretches of 22 to 47 s without a counted drop, 5.5 per hour; that these stretches are missed detections is an inference from the drop intervals. |
| Dripito v3 firmware | The firmware build of the v3 bench, run through an adapter. See `docs/dripito_adapter.md`. |

Every number of `dripito_v1` and `dripito_v2` with its source and label is in
`src/infusionsim/data/dripito_versions.yaml`. The command line registers both types. In Python, import
`infusionsim.adapters.dripito_versions` before a scenario names them. The misses of these two models come on top
of the sensor model of the simulator (`sensor_miss_prob`, `sensor_tilt_limit_deg`).

## Setups

`src/infusionsim/data/setups.yaml` lists what can stand on the line, each entry a scenario without events:

| Key | What it is |
|---|---|
| `roller_clamp` | Gravity, roller clamp set by a person and reset at every check (`check_interval_min`, 60 min in the base file), no device |
| `dripito_v1` | Gravity, roller clamp, the `dripito_v1` monitor |
| `dripito_v2` | Gravity, roller clamp, the `dripito_v2` monitor |
| `dripito_v3` | Gravity, pinch valve, `drop_rate_controller` (the controller model, not the firmware) |
| `volumetric_pump` | `overlay_pump.yaml`: hospital pump with pressure and air monitoring on a pump set |
| `lowcost_pump` | `overlay_pump_lowcost.yaml` on top: roller pump on an ordinary gravity set, no pressure sensors (`pump_downstream_sensor: 0`, `pump_upstream_sensor: 0`). No such pump was measured; every value is an estimate |

The same file holds three disturbance sets (`none`, `typical`, `bad_day`). `infusionsim view --setup <key>
--disturbances <set> --rate <mL/h>` starts the 3D view with one of them, and the list in the view switches
between all of them and starts a new run. `infusionsim view --list-setups` prints the list. In Python:
`infusionsim.view.setup_scenario(key, disturbances)` returns the scenario.

## Using a device

In a scenario file:

```yaml
name: my_case
params: [params_base]
device: {type: drop_rate_controller, gain_mm: 0.006}
```

In Python, with any object that follows the interface:

```python
from infusionsim.scenario import make_params
from infusionsim.sim import run

dev = {"type": "drop_rate_controller"}
p = make_params(device=dev).nominal()          # device=... loads the pinch valve overlay
r = run(p, device=MyDevice(), seed=1)
print(r.summary(), r.alarms)
```

## Limits of the interface

- Two sensors (drops, hook load) and one actuator (pinch position). A device with a pressure sensor or a camera
  estimate of the drop size needs more observation fields.
- The load cell devices here are simple estimators written for this comparison. They are not a design.
- The device is called on a fixed period. An interrupt-driven firmware is served by a short period (the Dripito
  adapter steps the firmware in its own tick inside each call).
- Sensor faults are limited to missed drops and tilt. False drops (splashes, ambient light) are not generated.
