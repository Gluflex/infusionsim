# Model description

Research tool. Nothing here is fit for clinical dosing decisions.

This file describes what the code computes. It was rewritten on 21.12.2026 after the code was built and after an
independent physics check (`research/notes/P_physics_check.md`). Later on the same day the sections were renumbered
and sections 15 to 17 were added. The old section numbers are listed at the end of the file.

Paths are relative to the repository root. Parameter names in `code font` are entries of
`src/infusionsim/data/params_base.yaml` or of the overlay file named in the section. Each entry has a value, a
unit, a label (measured, standard, derived, estimate, choice) and a source or a note.

## 1. Boundary and quantity of interest

Inside: the bag after the additive was injected, the giving set from the spike to the cannula tip, optional
extension elements between the tube and the cannula hub (section 15), the handling steps (priming, setting the
rate, checks, end of the bag, flush), the patient as a pressure and height at the cannula tip, and optionally a
device on the drip chamber, a volumetric pump in place of the regulator (section 13) and a load cell that weighs
the bag (section 14).

Outside: what the drug does in the body, chemical stability of the drug, compounding errors (wrong amount put into
the bag), syringe pumps, and a second line that joins at a Y-site.

Output: the drug mass that has passed the cannula tip into the vein as a function of time, and a balance of where
the rest is: bag, spike and drip tube, chamber pool, tubing, extension elements, hub and cannula, sorbed to the
wall, priming waste, infiltrated into tissue, left in a bag that was replaced. The balance adds up to the dose to
rounding error (tested). A second output is the liquid left in the set at the end of the run (section 16).

## 2. The chain

```
bag -> spike and drip tube -> pendant drop -> chamber pool -> tube 1 -> regulator -> tube 2
    -> extension elements (optional) -> hub -> cannula -> vein
```

Hydraulic states: bag volume, pendant drop volume, liquid volume in the drip chamber `V_liq`, pressure just below
the regulator `p_b`, four creep states of the regulator. Code: `src/infusionsim/line.py`. With a pump, the pump
stands where the regulator is (section 13).

## 3. Hydraulics

All pressures are gauge pressures. `rho` and `mu` are density and viscosity of the carrier fluid at the room
temperature (`src/infusionsim/fluids.py`, water table times a factor per fluid).

**Head above the drip tip.** `h_up = spike_len_m + bag_fluid_height_m * V_bag / V_bag_start`. The bag and the
chamber move together when the bag height changes.

**Drip tube and pendant drop.** Flow into the pendant drop:

```
Q_in = (rho g h_up - p_cap - P_ch) / R_drip      if positive, else 0
```

`R_drip = r_drip_ref * mu / 1 mPa s` is the resistance of spike and drip tube. `p_cap` is the capillary pressure of
the pendant drop, `p_cap_Pa` with a ripple of `p_cap_ripple_Pa` over the drop cycle. Liquid does not go back up
the drip tube.

**Chamber.** A closed air cushion above the pool:

```
P_ch = n R T / (V_ch - V_liq) + p_vapour(T) - P_atm
```

The amount of dry air is fixed at priming. Water vapour is saturated (Magnus formula, written from memory and not
checked against an opened source). After a bag that contains air has run empty and the spike has drained, the
chamber is open to the bag air and `P_ch = 0`.

**Tube 1, regulator, node B.** Tube 1 runs from the chamber to the regulator, tube 2 from the regulator to the
hub. Each has a Poiseuille resistance and a wall compliance `tube_compliance_uL_kPa_m` per metre. The compliance
of tube 1 is lumped at the chamber outlet, that of tube 2 at node B below the regulator. A kink above the
regulator (disturbance kind `kink_upstream`) adds to `R_tube1`.

```
Q_reg = (P_ch + rho g (z_pool - z_reg) - p_b) / (R_tube1 + R_reg)          (signed)
```

**Downstream.** From node B to the vein:

```
p_b + rho g (z_reg - z_site) - p_site = R_dn Q_can + K Q_can |Q_can|        (signed)
R_dn = R_tube2 + (r_set_extra_ref + sum of r_ref of the extension elements) * mu / 1 mPa s
       + R_kink + R_cannula * occlusion factor
```

`r_set_extra_ref` and the `r_ref` of the extension elements (section 15) are stated at 1 mPa s and scale with the
viscosity. `R_cannula` is the Poiseuille resistance of the bore (`can_id_mm`, `can_len_mm`). `K = can_k_quad` is a
quadratic term fitted so that the cannula passes its catalogue flow at a 1 m water head. At drip rates the
quadratic term is a few pascal. A negative `Q_can` is blood entering the line; the model tracks that volume and
delivers nothing until it has been pushed back.

**Volume balances.**

```
d/dt [ V_liq + C1 p_1 ] = Q_in - Q_reg
d/dt [ C2 (p_b + offset) ] = Q_reg - Q_can
```

The chamber cushion is stiff against the drip tube (time constant about 0.1 s), so both equations are integrated with the implicit
Euler method and a two-by-two Newton iteration per step of `dt_s` (0.1 s).

**Tube path.** The tube is treated as two vertical legs: down from the chamber, then up to the site. This gives
the heights of the regulator and of the tube sections, and it decides how far an air front runs at the end.

## 4. Regulator and creep

The squeezed tube is a slit of width `reg_width_mm`, length `reg_len_mm` and gap `h`:

```
R_reg = 12 mu L / (w h^3)
```

Creep: `h = h_el - sum_k s_k`, where `h_el` is the gap the position of the roller or pincher would give without
creep, and each `s_k` relaxes towards `a_k h_el` with a fixed time constant of 1, 10, 100 or 1000 min
(`creep_a_1min` ... `creep_a_1000min`). With equal amplitudes this gives a loss of gap of about `a` per decade of
time, which is the form the calibration runs show. The states keep the history, so a pincher that moves many times
is handled. The four amplitudes were calibrated as one number, so their uncertainty is one common factor
(`creep_scale`) and not four independent ones.

- Roller clamp: a person sets the gap so that the drop rate is right at that moment (`set_flow`). When the clamp
  is reset at a later check, the fraction `reset_creep_on_check` of the creep so far is forgotten (1: the creep
  starts afresh, 0: the history is kept). In the one 6 h run with a second setting the data lie between the two
  (`docs/validation.md`, case 2), so the fraction is sampled over its whole range.
- Pinch valve: `h_el = pinch_c * (x - valve_x_occ_mm)`, with `x` the pincher position.

Calibration and validation of the amplitudes: `docs/validation.md`.

## 5. Drops

The pendant drop grows by `Q_in`. It falls when its volume reaches

```
V_drop = drop_vol_uL * (1 + drop_rate_slope * (Q - 50 mL/h) / 100 mL/h) * (1 + drop_temp_coeff * (T - 22)) * sigma_rel * (1 + drop_cv * N(0,1))
```

The drop volume is a data-driven input, not computed from drop formation physics. The time of each drop is
interpolated inside the time step.

## 6. End of the bag

- Bag without air (`bag_has_air = 0`): the bag collapses, inflow stops, the line stays full.
- Bag with air: the spike drains, the chamber opens to the bag air, the pool drains, and an air front moves down
  the tube. It stops (a) at the regulator if the head below it is less than the capillary entry pressure of the gap
  `2 sigma / h`, (b) where the remaining column is balanced by the venous pressure, or (c) at the tube end.
- What a person does then is part of the scenario: `end_action` clamp, leave, or flush with `flush_mL` of plain
  carrier from a new bag, after `end_delay_min`.

Not modelled: finite air volume in the bag, vented rigid bottles, and an in-line filter or membrane that stops
air. An extension element (section 15) can stand for the volume and the resistance of a filter and for nothing
else.

## 7. Drug transport

Code: `src/infusionsim/transport.py`.

- Bag: well mixed, or with an unmixed bottom layer that leaves first (`bag_mix_fraction`, `bag_layer_mL`).
- Spike and drip tube, cannula: plug flow.
- Chamber pool, the volume stored in the tube wall, hub: well mixed.
- Tube 1 and tube 2: two modes, sampled as a model-form uncertainty (`transport_mode`).
  - `laminar`: the tube is divided into rings of equal area. Each ring is advected with the parabolic velocity
    profile, and the rings exchange drug by radial diffusion (`drug_diffusivity_m2s`). This reproduces Taylor
    dispersion and pure convection in their limits (tests in `tests/test_transport.py`).
  - `plug`: the cross-section is fully mixed at every position. This stands for strong mixing by buoyancy, which
    the physics check found can be much faster than diffusion when the drug solution and the carrier differ in
    density.
- Extension elements, between tube 2 and the hub: each one plug flow or well mixed, as its entry says
  (section 15).
- Wall sorption: optional first-order uptake into a wall layer (`wall_k_m_s`, `wall_capacity_ratio`). Off by
  default. It acts in tube 1 and tube 2 only.

Only forward volume moves the drug. The drug is moved every `dt_transport_s` (5 s).

## 8. Virtual patient and surroundings

Code: `src/infusionsim/patient.py`. Library: `src/infusionsim/data/disturbances.yaml` (magnitude, range, time
course, label and source for each).

```
p_site = max( p_collapse, pvp_mmHg + rho_blood g (z_heart - z_site) + dP_events )
```

and at least the pressure of a cuff or tourniquet between the site and the heart. Events are trapezoids in time
(rise, hold, fall, repeats) of one of these kinds: height of the site, height of the whole patient, bag height,
venous pressure, venous floor (cuff), occlusion at the site, kink, kink above the regulator or pump, temperature,
tilt of the chamber, infiltration (the cannula is outside the vein; outflow is booked as infiltrated), a pull on
the bag hook, swinging of the bag, and tube taken off the hook. The last three change the load on the hook
(section 14) and nothing in the flow.

Lowering or raising the arm changes the hydrostatic head of the line and the venous pressure at the site by nearly
the same amount, so the two cancel until the vein collapses.

## 9. Handling

Code: `src/infusionsim/sim.py`, function `run`.

- Preparation: bag content = `bag_nominal_mL + bag_overfill_mL + additive_mL`. The line is primed either from the
  bag that already holds the drug (`prime_with_drug = 1`, `prime_waste_mL` of solution lost) or with the plain
  carrier before the drug was added.
- Start: the drop rate is set to the target times `(1 + set_error)`.
- Checks: every `check_interval_min` a person resets the roller clamp to the target with a relative error of
  standard deviation `check_error_sd`. If the target cannot be reached (the line is occluded), the clamp is left
  as it is.
- End of the bag: section 6. The air front is taken as stopped when the flow falls below 0.001 mL/h.
- Device alarm: `docs/device_interface.md`.
- The run ends 30 s after the line is clamped or has stopped, or at `t_max_factor` (4) times the intended
  duration. A run that is still flowing then is marked `still_running`; its final values are lower bounds, and the
  share of such runs is printed with every Monte Carlo table.
- At the end the drug balance (section 1) and the liquid left in the set (section 16) are recorded.

## 10. Uncertainty

Code: `src/infusionsim/uq.py`. Every parameter with a distribution is sampled by Latin hypercube. Inputs are ranked
by two measures: the squared standardised rank regression coefficient and a binned first-order variance share.
The second is shown with its noise floor for the sample size used. Categorical inputs (for example `end_action`)
are ranked by the mean of the output per category.

How to read the tables and the ranking: `docs/reading_results.md`.

## 11. Verification (does the code solve the equations)

- Transport against the analytic limits: `tests/test_transport.py`.
- Conservation of drug mass and of liquid volume, steady flow equal to the set flow, the cube law, creep history,
  end of bag, reflux, warming: `tests/test_line.py`.
- Runner, patient, devices, Monte Carlo: `tests/test_sim.py`.
- Pump, hook load, load cell and the weighing monitors: `tests/test_pump_and_weighing.py`.
- Components, extension elements, liquid left in the set, errors in scenario files: `tests/test_components.py`.
- Label and source rules, distributions, coverage of the Latin hypercube: `tests/test_params.py`.
- Monte Carlo runs that do not all report the same outputs: `tests/test_uq.py`.

Validation against measurements is a different question: `docs/validation.md`.

## 12. View of a run

`infusionsim view` (code: `src/infusionsim/view.py`, `src/infusionsim/viewer/index.html`,
`src/infusionsim/viewer/models.js`) plays back the state of the line model in a 3D scene. It reads a trace recorded
through the `on_output` callback of `sim.run` and computes nothing that enters a result.

What the model supplies: the heights of the bag and the cannula site, the volumes in the bag and the chamber, the
time and volume of each drop, the drug concentration along the line, the position of the air front, the state of
the regulator or pump, the readings of the monitors, the disturbances and alarms.

What is display only: the shapes and materials of all parts (drawn at true size, built in the browser from simple
solids and from implicit surfaces, no scanned or downloaded model), the path of the tube (a hanging chain of the
tube's own length), the patient and the bed, the room. The arm is raised while a disturbance of kind
`site_height` is active; other changes of height move the bed. The tint of the liquid shows the drug
concentration; real solutions are mostly clear.

The drop is display only as well: the line model gives each drop a time and a volume and nothing else. Drawn from
`DROP_DISPLAY` in `src/infusionsim/view.py`, where every constant has its source or the label estimate:

| Part of the sequence | Basis |
|---|---|
| Stretch of the hanging drop over the last 100 ms, detachment length by drop volume | Zhang 2019 as quoted in the Dripito v3 drop notes, three volumes, straight line between them |
| Neck radius falling with (time to pinch-off)^(2/3) | inviscid pinch-off scaling; the prefactor 0.7 is an estimate |
| Thread, pinch-off next to the drop, recoil in about 1 ms | sequence from Zhang 2019; thread radius and recoil length are estimates |
| One satellite drop of 0.2 drop radii | estimate (the sources give no size) |
| Free fall from 0.07 m/s, mode-2 oscillation: period from the Lamb formula with the drop volume of the model, amplitude 0.144, phase 0.12 turns, damping 1.5 1/s | Zhang 2019, measured on a 27 uL drop and assumed to hold for other volumes |
| Crater, rebound column, ripples on the pool | estimates; the ripple speed is from the capillary-gravity dispersion relation; the mean pool level stays the model's |
| Shadow on the two light planes | geometry of the drawn shapes only, no refraction, wall or photodiode |

Nothing of this enters a result, and it is not a computation of the flow in the drop.

The list "What stands on the line" asks the view server for a new run of a setup from
`src/infusionsim/data/setups.yaml` (`view.py`: `setup_scenario`, `record_setup`) and loads its trace. The page
computes nothing itself.

## 13. Volumetric pump as the flow source

Code: `src/infusionsim/pump.py`. Parameters: `src/infusionsim/data/overlay_pump.yaml`. A scenario uses it with
`params: [params_base, overlay_pump]`.

The pump replaces the regulator. It sits on the tube at `reg_pos_m` below the chamber. The flow between tube
segment 1 and tube segment 2 is no longer a pressure difference over a resistance but what the mechanism moves:

    q = rate_set (1 + bias) (1 + k_in min(p_in - p_in_ref, 0)) (1 - k_out (p_out - p_out_ref))
        (1 + wear t_run) waveform(phase) fill(p_in)

- `p_in` is the pressure at the pump inlet (chamber pressure plus the column down to the pump, minus the loss in
  segment 1 at the mean flow of the pump), `p_out` the pressure in segment 2 at the pump. The mean flow and `p_in`
  depend on each other and are solved together in each step (bisection); `p_in` is therefore the mean over a pump
  cycle, and that mean is what the upstream alarm compares with its limit. `p_out` is taken from the previous
  time step.
- The inlet term acts only below the reference: the manuals state a loss of rate when the container hangs lower
  than in the test and none when it hangs higher.
- `waveform` is one pump cycle of volume `pump_cycle_uL`: no flow for the share `pump_cycle_pause_frac` of the
  cycle, constant flow for the rest, with the same mean. The elastic tube below the pump and the cannula smooth it.
- `fill` falls from 1 to 0 over `pump_fill_range_kPa` below the upstream alarm pressure.
- When the pump is stopped the tube is shut. There is no free flow.

Everything below the pump is the line model as before: compliance of segment 2, extension elements, cannula,
venous pressure, disturbances, drug transport. The drip chamber above the pump still forms drops, so a drop
counter can watch a pump.

What the pump senses and does:

| Event | Condition | Action |
|---|---|---|
| downstream occlusion | `p_out` above `pump_occl_alarm_kPa` for `pump_occl_confirm_s` | stop, alarm, take back the share `pump_occl_relief_frac` of the stored volume |
| upstream occlusion | `p_in` below `pump_upstream_alarm_kPa` for `pump_occl_confirm_s` | stop, alarm |
| air in line | the air front that follows an empty bag reaches the pump | stop, alarm |
| volume reached | the pump's own count reaches the programmed volume | alarm, continue at `pump_kvo_mLh` |

`pump_downstream_sensor` and `pump_upstream_sensor` say whether the pump has a pressure sensor on that side (1 if
the entry is absent). With 0 the pump never raises that occlusion alarm and keeps turning.
`src/infusionsim/data/overlay_pump_lowcost.yaml` describes such a pump; every value in that file is an estimate.

The pump's count of the volume is `rate_set x running time`. That is what its display shows, and it is reported
as the reading `pump_display` next to the true volume. `pump_vtbi_rule` says what the person programs: the
nominal bag volume, or no limit (the pump then runs until the bag is empty and alarms).

A person answers a pump alarm after `alarm_response_min`: restart if the bag is not empty, else the end-of-bag
practice of the scenario (`end_action`). One case ends differently: if the bag held air and the air front has
reached the pump, the person stops the infusion. Removing the air from the set and going on is not modelled, so a
flush is recorded as too late (`flush_too_late`, `ended_on_air_alarm`) and the drug below the pump stays in the
tube. A real nurse can clear the air and flush; for this case the model gives a lower bound of the delivered dose.

`pump_occl_confirm_s` is zero: the alarm times in the manuals, on which the compliance of the line was calibrated,
already contain whatever delay the pump has.

## 14. Weighing: the load on the bag hook and a load cell

Code: `src/infusionsim/sensors.py`. Parameters: `src/infusionsim/data/overlay_load_cell.yaml`, loaded by itself when
a device or monitor weighs the bag.

True load on the hook, in grams:

    load = [ bag (empty) + spike and chamber + clip-on device
             + liquid in the bag, the spike and the chamber (pool and pendant drop)
             + (tube wall + liquid) per metre x supported tube length ]
           x (1 - theta0^2 cos(2 w t))  +  pull / g

- Supported tube length: the tube path of the line model is two vertical legs, down from the chamber to the lowest
  point and up to the cannula. The hook carries the down leg. Raising the arm or the bed, or lowering the bag,
  shortens the down leg and takes weight off the hook without any liquid being infused. With a pump the hook
  carries the piece between the chamber and the pump only.
- `tube_off_hook` (a disturbance) is tube that has come to rest on the bed.
- Pendulum term: a point mass swinging with the small amplitude `theta0` loads its support with
  `m g (1 - theta0^2 cos(2 w t))`, `w = sqrt(g / L)`. The mean is unchanged.
- A pull on the line (`hook_force`, in newtons) adds `F / g`.

Load cell reading, ten per second:

    reading = (load + creep) (1 + gain_error + span_tc (T - T0)) + zero_tc (T - T0) + drift + noise

`creep` relaxes towards `lc_creep_frac x load` with `lc_creep_tau_min`; the bag has been hanging for
`lc_hang_before_start_min` at the start. `drift` is a random walk. The device does not know the density of the
fluid; the monitors assume 1.000 g/mL.

Step rejection of the weight monitor (`LoadCellMonitor` in `src/infusionsim/devices.py`): the readings are reduced
to one median per second. The change from one second to the next is compared with the trend (the median of the
last 30 changes). A change that differs from the trend by more than 0.15 g, or by more than six times the scatter
of the recent changes, is removed from all later readings, together with the changes that follow it directly in
the same direction. If five changes in a row are removed, the flow itself has changed: they are put back. So a
step of the hook load that is complete within about 4 s is removed, a slower one is kept, and a change of the flow
rate is always followed, whatever its size. The monitor cannot tell a lasting step of the hook load from volume:
a tube that is draped differently over more than 4 s, and the liquid a pump takes back after a downstream
occlusion alarm (about 0.4 mL per alarm, which the monitor counts a second time when it is pumped again).

## 15. Extension elements in series

Code: `src/infusionsim/line.py` (`self.elements`, `v_elements`), `src/infusionsim/components.py` (`_element`).
How to write one into a scenario: `docs/components.md`, section "Extension elements".

An extension element is a volume in series between tube 2 and the hub of the cannula: an extension line, a filter
housing, a connector, a stopcock. A scenario lists the elements under `line: extension:`, each by a name from
`src/infusionsim/data/components.yaml` or written out. They reach the line model as the parameter `line_elements`,
a list in flow order. One element has three entries:

- `vol_mL`: the liquid volume `V_e` it holds.
- `r_ref`: its linear flow resistance at a viscosity of 1 mPa s, in Pa s/m3. 0 if not given.
- `mixing`: `plug` (the default) or `mixed`.

**Hydraulics.** The `r_ref` of all elements are added to the linear resistance downstream of node B (section 3):

```
R_dn = R_tube2 + (r_set_extra_ref + sum_e r_ref_e) * mu / 1 mPa s + R_kink + R_cannula * occlusion factor
```

Nothing else in the hydraulics changes. The elements lie below the regulator or pump and below the wall compliance
of tube 2. The resistance of an element depends on the viscosity of the fluid and on nothing else.

**Priming.** `prepare()` adds `v_elements = sum_e V_e` to the volume that priming takes from the bag. Every
element starts filled at the priming concentration: that of the bag when the line is primed with the drug, zero
when it is primed with plain carrier.

**Transport.** Every `dt_transport_s` the forward volume `dV` that passed the cannula in that interval is pushed
through the wall store, tube 2, the elements in the order given, the hub and the cannula. `c_in` is the
concentration that leaves the part before the element, `m` the drug mass in the element:

```
plug:    first in, first out. What leaves is what entered one volume V_e earlier.
mixed:   m_out = (m + dV c_in) * dV / (V_e + dV),     then  m = m + dV c_in - m_out
```

In the mixed case the inflow is mixed in before the outflow is taken, which is stable for any ratio of `dV` to
`V_e`. The volume of an element does not change.

**Balance and outputs.** `balance()` reports the drug in all elements together as `extension_elements`
(`frac_extension_elements` in the summary of a run). `set_liquid()` counts every element as full in every state,
because the air front stops at the end of tube 2 at the latest (section 16).

**What an element leaves out.**

- Wall compliance. `C2` is that of tube 2 alone.
- A height of its own. The tube path and every hydrostatic term are those of the tube alone.
- Weight on the bag hook (section 14 counts the tube only).
- Air trapped in the element and its removal.
- Sorption: the wall uptake of section 7 acts in tube 1 and tube 2 only, and no drug binds to a filter membrane.
- A filter that clogs: `r_ref` is constant.
- The laminar profile: transport in an element is plug flow or full mixing, whatever `transport_mode` is.

The library holds one element with a sourced volume, `pe_line_100cm` (`src/infusionsim/data/components.yaml`).
An element written into a scenario without a label counts as an estimate. Tests: `tests/test_components.py`
(added volume and resistance, closed drug balance, later arrival of the drug).

## 16. Liquid left in the set

Code: `GravityLine.set_liquid()` in `src/infusionsim/line.py`; stored at the end of every run as
`Result.info["set_liquid_end_mL"]` (`src/infusionsim/sim.py`) and printed by `infusionsim run`.

The drug balance of section 1 says where the drug mass is. `set_liquid()` says how much liquid the set holds, by
place. This is the volume that would have to be drained or flushed. The bag is not part of the set.

| Place | Line still full (modes `run`, `vented`) | Chamber empty, air front in the tube (modes `drain`, `held`) |
|---|---|---|
| `spike_and_drip_tube` | `spike_vol_mL` minus the air that has entered the spike | the same |
| `chamber` | `V_liq`, the liquid in the chamber with the pendant drop | 0 |
| `tube` | cross-section x `tube_len_m`, plus the volume stored in the tube wall | cross-section x (`tube_len_m` - position of the air front), plus the volume stored in the tube wall |
| `extension_elements` | sum of `vol_mL` of the elements | the same |
| `hub_and_cannula` | `hub_vol_mL` plus the bore of the cannula | the same |
| `total` | sum of the rows above | sum of the rows above |

The volume stored in the tube wall is `C1 p_1 + C2 (p_b + offset)` of section 3, taken as 0 if negative. The tube
above the air front is counted as empty: no film and no droplets stay behind in the model. `info["mode_end"]` and
`info["front_m"]` say in which state the run ended and where the air front stands.

Which state a run ends in follows from section 6. A line that is clamped while the chamber still holds liquid, and
a line on a bag without air, end full. A line on a bag with air that nobody clamps ends with the chamber empty and
the air front where it stopped. With a pump the air front stops at the pump, so the tube below the pump stays
full.

Caveat. The volume the model line holds failed its check against measurements (`docs/validation.md`, case 7,
verdict "fails"; by the addendum of that document the model line is 22 to 47 percent above the stated volumes of
four of five sets). The addendum of 21.12.2026 to case 7 lists `set_liquid()` for the two sets measured by Bolla
2020 in two end states, run dry and stopped full. Both measured residual volumes lie between the two end states of
the model, at a bore of 2.85 mm and at 3.0 mm, and no end state at the base bore is within 10 % of the
measurement. The paper does not say in which state the sets were measured. That table was written after the case
had failed, so it describes the model and validates nothing. Treat the absolute value of the liquid left in the
set as uncertain by several mL.

## 17. Parameter files, component library and order of precedence

Code: `make_params` in `src/infusionsim/scenario.py`, `apply_components` in `src/infusionsim/components.py`,
`Param` and `ParamSet` in `src/infusionsim/params.py`. Library: `src/infusionsim/data/components.yaml`. User
guide: `docs/components.md`.

The parameter set of a run is built in three steps. A later step replaces what an earlier one set.

1. Parameter files (`params:` in a scenario). A later file replaces entries of an earlier one. Files named from
   `src/infusionsim/data` are read first, in the order given. After them `overlay_pinch_valve` is loaded when a
   device moves the pinch valve and `overlay_load_cell` when a device or monitor weighs the bag. Files given as a
   path to a YAML file are read after all of these, in the order given.
2. Components (`line:` in a scenario), in the order set, cannula, bag, fluid. A component is a group of parameter
   entries of the library that replace the entries of the same names. The extension elements come last and become
   the one entry `line_elements` (section 15).
3. Overrides (`set:` in a scenario). An override changes the value of an existing entry and removes its
   distribution, so the entry is held fixed in a Monte Carlo run. An override of a name that does not exist is an
   error.

An entry that comes from a parameter file or a component keeps its own value, unit, label, source, note and
distribution. A component entry with a distribution is therefore sampled like any other.

Every entry carries where it comes from in `Param.origin`: the name of the parameter file, `component <kind>:<name>`,
or `line: extension`, followed by `, value set by the scenario` when an override changed the value.
`ParamSet.table()` shows it in the column "From". `infusionsim params <scenario file>` prints that table for one
scenario, and `infusionsim components` prints the library with its sources.

What a component does not set stays at the value of the parameter files. A set of the library sets some of these:
tube length, bore, drop factor, drop volume and its rate dependence, resistance of the drip tube, capillary
pressure. No component sets a creep amplitude, the chamber volume or the regulator (item 20 of section 18).

## 18. Known simplifications

1. One fluid for viscosity and density in the whole line. A change from saline to a more viscous or denser fluid
   (a bag change to 10 % glucose) is not followed element by element.
2. The slit law has a fixed exponent of 3 and a gap that does not depend on the line pressure. The physics check
   estimates that the pinched wall could deflect by micrometres per kPa. Bench experiment 1 in
   `docs/bench_experiments.md` tests this.
3. Creep amplitudes come from one set type in one laboratory. Temperature dependence of creep is not modelled.
   Creep stops while the regulator is fully closed, although a tube squeezed shut may creep more. A pinch valve
   position has no upper limit in the line model (the Dripito adapter caps it at the tube diameter).
4. The drop volume is an input. Tilt, surfactants and drug solutions change it; only temperature and rate are
   included, both with wide ranges.
5. Transport in the tube is a bracket between two idealisations. A dead layer in horizontal sections is not
   modelled.
6. Y-sites, burettes and secondary lines are not modelled. An extension line, a filter, a connector or a stopcock
   can be put in series as a volume with a linear resistance (section 15; what that leaves out is item 19).
   `r_set_extra_ref` and `hub_vol_mL` can also stand for an extension set.
7. Bag: no finite air volume, no vented bottle. Incomplete mixing is a two-layer model.
8. Gas coming out of solution when cold fluid warms, and bubbles in the line, are not modelled.
9. Movement is quasi-static: accelerations of the tube are not a pressure source.
10. The sensor misses drops with a probability and when tilted. False drops are not generated.
11. Infiltration is an event set by the scenario. The model does not predict when it happens.
12. The liquid volume of the line is not settled. The set that supplies tube length and bore states a priming
    volume of 16 mL; the model line holds about 18 mL at the central bore of 2.85 mm and 19.4 mL at the stated
    3.0 mm (`docs/validation.md`, case 7). The dose left in the line scales with this volume, and so does the
    liquid left in the set (section 16).
13. The stop of the air front at the regulator uses the ideal slit (`2 sigma / gap`). A squeezed tube has corner
    channels with a lower entry pressure. The independent review puts the effect at 2 to 3 percentage points of
    the dose for a line that is left open (`docs/review_findings.md`, R, m8).
14. The reset rule of the roller clamp (`reset_creep_on_check`) is a model-form choice without data. Results by
    the intended end are therefore also reported per reset fraction.
15. The pump is a generic one. Its parameters come from the manuals of three pumps and one bench study, two of
    the manuals in older editions. The cycle is a rectangle; no manual states a stroke volume. The delay of the
    first minute after a start that the manuals show at 1 mL/h is not modelled. The air detector is the arrival of
    the air front at the pump; single bubbles are not modelled. A pump cannot be combined with a valve controller.
16. The hook load uses the two-leg tube path. A real tube is stiff enough to carry part of its weight to either
    end and it rests on things. Every magnitude of a pull, a swing or a re-laid tube is an estimate.
17. Load cell: creep is taken as proportional to the load, hysteresis and vibration of the stand are not
    modelled, and the noise of the cell and its mounting is an estimate above the converter noise. Hysteresis and
    repeatability are each about 0.5 g on a 1 kg cell by the data sheets. The load is sampled at instants although
    the converter averages over its conversion time.
18. Pump: after an air-in-line alarm the run ends; clearing the air and going on is not modelled (section 13).
    The cycle volume is fixed at 50 uL and only the pause share is varied, because the manuals tie down only the
    product of the two.
19. Extension elements have no wall compliance, no height of their own and no weight on the bag hook. Air trapped
    in an element, drug sorbed in it and a filter that clogs are not modelled. Transport in an element is plug
    flow or full mixing (section 15).
20. No component of the library has its own creep law, drip chamber volume or regulator. The creep amplitudes
    were calibrated on one set type in one laboratory (item 3) and are used for every set that a scenario names
    (section 17, `docs/components.md`).

## Note on section numbers

Section numbers changed on 21.12.2026: sections 1 to 11 kept their numbers, 11a became 12, 11b became 13, 11c
became 14, and the old section 12 (Known simplifications) became 18. Sections 15, 16 and 17 are new. The items of
the list of simplifications kept their numbers; items 19 and 20 are new.
