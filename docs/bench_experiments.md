# Bench experiments that would shrink the largest uncertainties

Ranked by how much each would change what the simulator can claim. Each needs the precision scale, a gravity set,
a bag and a cannula. Written on 21.12.2026 from the model, the physics check
(`research/notes/P_physics_check.md`) and the parameter audit (summarised in `docs/review_findings.md`). The ranking of
uncertain inputs behind this list is in `docs/results/dripito_case.md`.

Checked against the final Monte Carlo run and the independent review (summarised in `docs/review_findings.md`, review R) on
21.12.2026. The order stands, with one remark: experiment 6 (set geometry, 2 hours) is the cheapest way to settle
the second-largest model doubt (the model line holds about 18 mL against a stated 16 mL, and tube length and bore
are ranks 2 and 3 for the final dose), so it is worth doing first even though it is not ranked first. The largest
causes of the spread in the roller clamp arm (check interval, setting error, end-of-bag practice) are practice, not
physics: a bench cannot shrink them, a ward observation could. Experiment 7 (tube compliance) also decides whether
the v3 firmware raises NO_FLOW on a one-minute occlusion (`docs/dripito_adapter.md`, section 9).

Research tool. Nothing here is fit for clinical dosing decisions.

| Rank | Experiment | What to measure | Which model part it settles | Effort |
|---|---|---|---|---|
| 1 | Creep of the regulator actually used | Flow against time for 6 h at a fixed setting, by scale, for (a) the roller clamp of the sets used in the target ward, (b) the Dripito v3 pinch valve. Three starting rates (10, 25, 100 mL/h), two runs each. Then reset to the starting rate and record again. | The creep amplitudes (now from one set type in one laboratory, Donders 2021) and whether a reset starts the creep afresh. This is the largest cause of under-delivery without a device in the model. | 1 to 2 days, mostly waiting |
| 2 | What stays in the line at the end | Let a 100 mL bag run empty at 25 mL/h (a) with a roller clamp, (b) with the pinch valve. Note where the air front stops. Weigh what can be drained from the set afterwards. Repeat with a bag that has no air. | The end-of-bag model (capillary stop at the regulator gap) and the residual volume, 10 to 20 % of the dose of a small bag. | Half a day |
| 3 | Drop volume of the set and fluid in use | Mass of 100 drops at 10, 25, 50, 100 mL/h, at two room temperatures, with saline, with 5 % glucose and with one real drug solution. Chamber vertical and tilted 10 and 20 degrees. | `drop_vol_uL`, `drop_rate_slope`, `drop_temp_coeff`, `sigma_rel`. The drop volume is the largest term between drop count and volume. No data was found for any drug solution. | Half a day |
| 4 | Flow at three heads with one regulator setting | Fix the clamp or pincher, measure flow by scale at bag heights of 0.6, 0.9 and 1.2 m above the outlet, quickly (within 5 min in total, to keep creep small), in both orders. | Whether the gap depends on line pressure. If flow over head is constant the slit model stands. If not, the response to every height and pressure disturbance in the model is off. | 2 hours |
| 5 | Drug front through the set | Prime with water, then switch to a dyed or salted solution (conductivity or colour at the outlet, or weigh and titrate fractions) at 10, 25 and 100 mL/h. Record the outlet concentration against the volume passed. Repeat with a denser solution (10 % glucose). Then the reverse: flush a dyed line with water and record the washout. | The transport bracket (laminar or plug) and the flush volume needed. With a denser solution it shows whether buoyancy mixes the tube. | 1 day |
| 6 | Set geometry | Inner diameter of the tubing (pin gauges, or mass of water per metre), chamber volume and length, priming volume, volume of spike and drip tube, for the sets in use. | `tube_id_mm`, `chamber_vol_mL`, `spike_vol_mL`. All estimates or from one set. The tubing volume decides how much drug stays in the line. | 2 hours |
| 7 | Tube compliance | Close the outlet, raise the pressure by raising a water column by 0.5 m steps, measure the volume taken up (scale on the column). | `tube_compliance_uL_kPa_m` (an estimate from an assumed wall modulus). It sets the size of rebound and reflux after venous pressure events. | 2 hours |
| 8 | Cannula at low flow | Flow through the 24G cannula alone at heads of 5, 10, 20, 50 cm of water. | `can_id_mm` and the quadratic term. The model says the cannula is a small part of the resistance at drip rates; a wrong bore changes that with the fourth power. | 1 hour |
| 9 | Venous back pressure step | With the line running at 25 mL/h into a water column, raise the column by 20 and 40 cm for 30 s and record drops and outflow mass. | The response to crying, coughing and a cuff: transient storage, reflux volume, recovery. | 2 hours |
| 10 | Counted drops against delivered mass with the v3 unit | Run the Dripito v3 unit on the line for 4 h at 25 mL/h with the scale under the outlet; repeat with two disturbances (bag lowered by 30 cm, outlet raised by 30 cm). | The whole chain of the device case: this is the validation run for the result tables. | 1 day |
| 11 | What moves the weight on the hook | Hang the bag and set from the precision scale (hook below the pan, or the scale on a bracket) with the outlet clamped. Record the reading while (a) the outlet end is raised and lowered by 20 and 40 cm, (b) 30 cm of tube is laid on a table and picked up, (c) the line is tugged as a child would, (d) the stand is bumped. Then let it run at 25 mL/h with a drop counter and repeat (a) to (d). | The hook load model of `src/infusionsim/sensors.py` and the four weight disturbances of the library, all of which are estimates. Added on 21.12.2026 with `docs/results/weighing.md`; it decides whether weighing is usable beside a moving child. | Half a day |

Experiments 1, 2 and 10 need the time series of the scale (one reading per second is enough). For all of them:
note room temperature, the set type and lot, the fluid, and the bag fill.
