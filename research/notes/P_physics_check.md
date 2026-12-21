# Independent physics check of docs\model.md (stream P_physics, 21.12.2026)

Checked file: `docs/model.md` (draft of 21.12.2026).
Background numbers: `dripito-v3/research/hydraulics_findings.md` (unpublished, held by the author; read-only, cited below as HF).
Helper scripts and their outputs (all numbers below come from these unless a source is named),
local and not committed: `p1_numbers.py` / `p1_numbers.out` (storage,
compliance, cannula, regulator, end of bag), `p1b_pendant.py` / `p1b.out` (pendant drop Young-Laplace),
`p5_annulus.py` / `p5_annulus.out` and `p5b_annulus_median0.py` / `p5b.out` (annulus transport model),
`p5c_buoyancy.py` / `p5c.out` (buoyancy scales). Downloads are
local copies, not committed.

Labels: **derived** (my arithmetic on stated inputs), **EST** (first-principles or from memory, not sourced),
**sourced** (quote and location given). This is a research tool; nothing here is fit for clinical dosing decisions.

## 0. Answer in brief

The draft is a sound skeleton. Nothing in it is wrong by orders of magnitude, but six things are wrong or missing
at the level that matters (more than 1 % of delivered volume or dose, or a wrong sign):

1. The chamber storage equation in 3.2 has the wrong sign on the temperature term and leaves out water vapour
   (+50 % on the thermal term) and atmospheric pressure. The model must also move bag and chamber together:
   the chamber hangs from the bag spike, so raising "the bag" on the pole does not change the chamber pressure.
   If the code treats bag height as an independent input, it creates a false 170 uL of storage per 0.3 m.
2. Viscosity and density must follow the fluid that is actually in each element. D10 is 30 % more viscous than
   saline (HF 3.4), so a roller clamp set while saline was in the line passes about 23 % less flow once D10
   (for example after a bag change) reaches the clamp.
3. Buoyancy controls cross-stream transport in the tube whenever the density difference is above about 1 kg/m3
   (carrier changes, KCl, drugs at several mg/mL). Buoyancy moves solute across the tube 5 to more than 10 000
   times faster than radial diffusion (depending on how far the front has been stretched), so the ideal laminar
   model is not reliable there. Its error can go either way. A single factor `f_mix >= 1` on D cannot represent
   this.
4. The annulus scheme as written (core node on the axis) overestimates Taylor dispersion by 20 % at n_r = 8 and
   6 % at n_r = 16. Putting the core node at its area-median radius cuts the error to below 1 % at n_r = 8.
5. The regulator creep law depends only on the time since the clamp was set. A device that moves the pincher needs
   a history-dependent (hereditary) law that also recovers when the pincher opens. The gap may also depend on the
   line pressure.
6. The end-of-bag state depends on capillary thresholds (at the regulator gap, at hydrophilic filters or air-stop
   membranes) and on how much air the bag holds. These decide whether the 8 to 10 mL below the regulator, with
   its drug, stays in the line.

The per-drop question has a clean answer (section 2): over any window,
`V_delivered = N_drops * V_drop + (pendant at start - pendant at end) - dV_chamber_storage - dV_tube_storage - dV_gas`,
and every term except `V_drop` is below one drop for all disturbances I checked, except room or device warming
at low rates.

---

## 1. Drip chamber

**Verdict: correct with caveats. One sign error, two missing terms, one geometry trap.**

### 1.1 Gas model and time constant

- The isothermal ideal gas with the liquid volume as the state is adequate for the volume balance. For fast
  events it is not isothermal: the thermal diffusion time of the chamber air is r^2/alpha = (7 mm)^2 /
  2.2e-5 m2/s = 2.2 s (derived). Events faster than about 2 s see an adiabatic compliance, 1.4 times smaller
  (41.7 instead of 58.4 uL/kPa for 6 mL of air). That changes transients, not volumes. No change needed beyond
  a comment.
- `C_air = V_air / P_abs` = 58 uL/kPa for 6 mL of air (derived). Time constant R_drip * C_air:
  0.03 s for R_drip 5e8 Pa s/m3 (macrodrip), 0.12 s for 2e9, 0.58 s for 1e10 (a thin microdrip needle, EST).
  The draft's "far shorter than a drop interval" holds for macrodrip sets. For 60 gtt/mL sets at the top of their
  range (60 mL/h = 1 drop/s) the time constant reaches the drop interval. Implicit integration still works, but
  the "equivalent quasi-steady relation" is then only approximate. R_drip should be a per-set parameter, not one
  number.

### 1.2 The storage equation

Correct form. With `p_w(T)` the saturated water vapour pressure (the chamber air sits on water and is saturated),
`P_g = P_atm + P_ch - p_w(T)` the partial pressure of the dry air, and `C_wall` the compliance of a soft chamber:

```
V_air = n_dry R T / P_g
dV_liq = -dV_air + C_wall dP_ch
       = (V_air / P_g) * (dP_ch + dP_atm - p_w'(T) dT) - V_air dT / T + C_wall dP_ch + (R T / P_g) dn_dissolved
```

(`dn_dissolved`: moles of chamber gas that went into solution; negative when gas comes out of the fluid.)

Against the draft (`dV_liq = C_air dP_ch + V_air dT/T`):

- Sign: warming expands the air and **lowers** the liquid volume, so the temperature term is `-V_air dT/T`.
  The draft's text says this correctly ("warming expands the air and lowers the pool"), the formula has the wrong
  sign. As a bound on the magnitude it is fine, as code it would be wrong.
- Water vapour: from 20 to 25 C the vapour pressure rises from 2338 to 3169 Pa (Magnus-type formula, EST to 0.1 %).
  The gas volume grows 2.55 % instead of 1.71 % for dry air (derived): 153 uL instead of 102 uL for 6 mL of air.
- Atmospheric pressure: weather changes of 1 to 2 kPa over hours give 58 to 117 uL (derived). Small, but the
  same order as the thermal term and free to add.
- Soft chambers: a PVC chamber (r 7.5 mm, wall 1 mm, E about 20 MPa, EST) adds about 9 uL/kPa, about 16 % of the
  air compliance. Rigid PS chambers (HF 2.2: "Drip chamber upper part 21 E: PS (polystyrene)") add nothing.
- Dissolved gas: at the chamber overpressure of about 1.5 kPa, fluid saturated at 1 atm can take up a further
  0.28 uL of air per mL that passes (Bunsen coefficient 0.0187 at 20 C, EST from memory of solubility tables).
  At 20 mL/h that is at most 6 uL/h, so the chamber level creeps up by about 0.1 mL per day. Negligible for dose.
  Cold fluid (from a fridge at 4 C, warming to 22 C) is supersaturated by about 8 uL of air per mL (EST from the
  same tables); if that gas comes out in the chamber or the line, it is 0.8 % of the volume flow. This is the one
  gas effect that can exceed 1 %. Treat it as a scenario input (fluid temperature at hanging), labelled EST.

### 1.3 Storage for the requested events (derived, V_air 6 mL, drop 50 uL)

| Event | dP_ch | dV_liq in chamber | Comment |
|---|---|---|---|
| Bag and chamber raised or lowered 0.3 m together (normal case: chamber hangs from the spike) | 0 Pa | 0 uL | h_up is set by the bag fill level only. Only the tube storage changes (section 3). |
| Bag moved 0.3 m relative to the chamber (only possible if the model decouples them) | 2958 Pa | 173 uL (3.5 drops) | Would clear in 31 s at 20 mL/h, 124 s at 5 mL/h. Must not happen in the code by accident. |
| Bag drains full to empty (h_up falls about 0.12 m, EST) | 1183 Pa | 69 uL over the whole bag | 0.014 % of 500 mL. |
| Venous pressure +2 kPa | about 1 Pa | 0.04 uL | P_ch is fixed by the upstream side. |
| Regulator 20 to 100 mL/h | 11 Pa (macro), 222 Pa (micro, EST) | 0.65 uL / 13 uL | below one drop |
| Room warming 5 K (with vapour) | - | -153 uL (3.1 macro drops, 9.2 micro drops) | 6.1 % of the volume delivered over a 30 min warming at 5 mL/h, 1.5 % at 20 mL/h, 0.15 % over 60 min at 100 mL/h. |
| Atmospheric change 1 kPa | - | 58 uL | over hours |

Consequence for the draft text: "When the bag is lowered quickly ... q_in is zero" (3.2) does not hold for the
normal geometry, because lowering the bag lowers the chamber with it and h_up does not change. q_in stops only
when h_up falls (bag emptying or collapsing, bag squeezed and released, chamber squeezed) or the chamber is
pressurised from below (pincher closing, reflux). The draft is right that the head uses `h_up + z_pool`, so the
fall height from drip tip to pool (about 30 to 40 mm, 0.3 to 0.4 kPa) is correctly lost.

Bag shape: `h_fluid` proportional to the remaining volume is not what a hanging soft bag does (its height falls
slowly while it is a full pillow and quickly near the end, and its walls pull the pressure below atmospheric when
nearly empty). Over a whole bag this is a head change of about 0.1 m of about 1 m (HF 3.1, EST), a 10 % flow
drift in open loop. **Change:** use a measured h_fluid(V) curve per bag type and a negative-pressure tail near
empty; the shape sets when the drift happens, not only how large it is.

Missing heat source worth a scenario: a clip-on device with electronics, LEDs and a motor sits on the chamber.
Warming the chamber air by 2 K stores about 60 uL (derived from the 5 K row). If the device heats in bursts,
drop count and delivery separate by that amount.

### 1.4 Squeezed chamber, non-rigid chamber, backflow

Squeezing the chamber (priming, a hand, a clip) or closing a pincher that pushes tube volume up into the pool
raises V_liq and therefore P_ch. P_ch above `rho g h_up - p_cap` drives liquid back up the drip tube into the bag.
The upstream path (R_drip about 5e8) is about 1000 times less resistive than the downstream path (about 3e11 to
1.4e12 at regulated rates), so almost all of the displaced volume goes back to the bag and is never counted. The
draft's `q_in = max(0, ...)` forbids this. **Change:** allow negative q_in (liquid, then air, going back through the
drip tube), or at least record the volume as "returned to bag" so the balance closes.

### 1.5 Pendant drop capillary pressure

With R_drip C_air much shorter than a drop interval, the quasi-steady balance is
`P_ch + p_cap(V_pendant) = rho g h_up - q_in R_drip`. Differentiating gives
`q_in = q_out / (1 + C_air dp_cap/dV)`. So:

- Over a drop cycle P_ch swings by the swing of p_cap, and the chamber gas stores `C_air * dp_cap`. With the
  swings from 1.6 (55 to 67 Pa macro, 180 Pa micro) this is 3.2 to 3.9 uL for a macrodrip set (7 % of a drop)
  and 10.5 uL for a microdrip set (63 % of a 16.7 uL drop) (derived), zero mean over a cycle.
- The outflow sees the P_ch swing divided by the driving pressure: a sawtooth ripple of about 0.7 to 0.8 %
  (macro) and 2.3 % (micro) peak to peak at the drop frequency for 8 kPa driving (derived). Zero mean.
- Growth is stable while `dp_cap/dV > -1/C_air = -17 Pa/uL`. The quasi-static p_cap(V) curve falls with
  infinite slope at its volume maximum, which is where the runaway (necking and detachment) starts. This is
  consistent with the draft's approach of taking the drop volume from data.
- Magnitudes of p_cap from the Young-Laplace calculation are in section 1.6.
- The detachment itself moves liquid from the pendant to the pool inside the chamber, so V_liq and P_ch do not
  jump. The pool level jumps by V_d / A_pool: 0.25 to 0.44 mm for chamber ID 16 to 12 mm, that is 2.5 to 4.4 Pa,
  0.03 to 0.05 % of an 8 kPa driving pressure (derived). Drop impact: 50 uL at 0.77 m/s after a 30 mm fall
  carries 3.8e-5 N s; spread over the pool and about 10 ms this is a pulse of a few tens of Pa for 10 ms, with
  negligible volume effect.

**Change:** none to the structure (a constant p_cap is adequate for volume). But the constant should be the
cycle mean of p_cap, not 2 sigma / r_tip: about 40 Pa for a macrodrip tip and about 85 Pa for a microdrip tip
(1.6), against the draft's "about 100 Pa". The difference, 60 Pa, is 0.75 % of an 8 kPa driving pressure. Make
`p_cap` a per-set parameter and document the in-cycle ripple as a known, zero-mean simplification.

### 1.6 Pendant drop numbers (derived, `p1b_pendant.py`, quasi-static Young-Laplace, water, sigma 0.072 N/m)

| Wetted tip radius | 2 sigma / r | Max p_cap (at volume) | Quasi-static volume limit | p_cap at the limit | Swing | Cycle mean (volume average) |
|---|---|---|---|---|---|---|
| 1.5 mm (macro) | 96 Pa | 86 Pa (5.8 uL) | 51.7 uL | 19 Pa | 67 Pa | about 38 Pa (11 to 52 uL) |
| 1.8 mm (macro) | 80 Pa | 68 Pa (8.9 uL) | 62.1 uL | 13 Pa | 55 Pa | not computed |
| 0.6 mm (micro) | 240 Pa | 232 Pa (0.3 uL) | 20.3 uL | 52 Pa | 180 Pa | about 83 Pa (3 to 20 uL) |

p(V) samples, 1.5 mm tip: 11 uL 80 Pa, 17 uL 58 Pa, 25 uL 48 Pa, 35 uL 26 Pa, 43 uL 21 Pa, 52 uL 19 Pa.
Micro tip: 3 uL 140 Pa, 6 uL 102 Pa, 11 uL 86 Pa, 14 uL 67 Pa, 17 uL 59 Pa, 20 uL 52 Pa.
Check: the 1.5 mm tip gives a quasi-static limit of 51.7 uL, close to the nominal 50 uL of a 20 gtt/mL set, and
the micro tip 20.3 uL against a nominal 16.7 uL (real drops detach below the quasi-static limit and leave a
residual). The tip radii are EST; the real ones should be measured on the sets in use.

---

## 2. Per-drop transfer from drop arrival to cannula flow

**Verdict: correct. The outflow is steady within a drop cycle to about 1 % (macrodrip) and 2 to 3 %
(microdrip), with zero mean.**

Chain after a drop lands: pool level step 2.5 to 4.4 Pa (section 1.5) -> through the series path to the cannula.
The tube downstream of the regulator is a compliance C2 that discharges through the cannula, so the cannula flow
follows a pool pressure step with a first-order lag `tau = C2 * (R_reg || R_down)`, about `C2 * R_can`:
0.04 to 0.17 s for a 1.5 m segment with E 20 to 5 MPa (derived, section 3). The drop interval is 0.7 to 36 s,
so the step reaches the cannula fully within each cycle. Size: 0.03 to 0.05 % of the flow, decaying back as the
pool drains between drops (a sawtooth). The larger in-cycle term is the capillary ripple through the chamber gas,
0.7 to 0.8 % peak to peak for macrodrip and 2.3 % for microdrip sets, also zero mean (1.5). The time-averaged
flow over any whole number of drop cycles is not affected.

Answer to the Drop-to-Infusion Volume Coupling question in model terms (derived): over a window [t1, t2],

```
V_del(t1,t2) = N_drops * V_d                       (V_d: per-set, per-fluid, per-rate drop volume, the dominant unknown)
             + V_pendant(t1) - V_pendant(t2)       (0 to 1 drop; quantisation)
             - [V_liq,ch(t2) - V_liq,ch(t1)]       (chamber storage, 1.2-1.3)
             - [V_tube(t2) - V_tube(t1)]           (wall compliance plus thermal expansion, section 3 and 9)
             - V_gas,line(t1,t2)                   (bubbles formed or trapped in the line)
             - V_returned_to_bag                   (backflow through the drip tube, 1.4)
```

Sizes for realistic disturbances: chamber storage 0 to 0.17 mL, tube storage below 0.03 mL, gas up to 0.8 % of
the flow for cold fluid. The quantisation term dominates short windows: at 5 mL/h a 20 gtt/mL set drops
1.7 times per minute, so a 1 minute window has an error of up to one drop (60 %), a 60 minute window about 1 %.
A device that uses drop phase (time since the last drop) reduces it.

What the hydraulics cannot fix is V_d itself. Oh et al. 2025 (below) report a mean absolute percentage error of
"1.49 ± 1.29" % when drop counts were combined with the measured single-drop weight, against "5.90 ± 3.32" % with
the nominal 20 drops = 1 mL (Table 2, "Overall" row; 10 min windows). So the drop volume term (about 6 % with
the nominal drop volume, about 1.5 % with a measured one) is larger than every storage term I computed, except
during warming at low rates.

---

## 3. Tubing compliance

**Verdict: correct with a caveat. Lumped quasi-steady treatment is adequate; the value must come from the bench.**

### 3.1 Derivation (Lame thick-walled cylinder, derived)

Inner radius a = 1.5 mm, outer b = 2.05 mm. At the bore, sigma_r = -p, sigma_theta = p (b^2+a^2)/(b^2-a^2),
sigma_z = p a^2/(b^2-a^2) for closed ends (pressure force carried by the end fittings, tube free in length) or 0
for open ends. Volume change per metre `dV/L = pi a^2 (2 eps_theta(a) + eps_z)`.

| E (MPa) | nu 0.45 | nu 0.5 |
|---|---|---|
| 5 | 9.3 uL/(kPa m) = 1.24 uL/(mmHg m) | 9.1 uL/(kPa m) = 1.22 uL/(mmHg m) |
| 10 | 4.7 = 0.62 | 4.6 = 0.61 |
| 20 | 2.3 = 0.31 | 2.3 = 0.30 |

Open and closed ends differ by less than 2 %. For nu = 0.5 the tube does not change length under pressure.
Modulus: by Gent's Shore A to modulus relation (from memory, EST) Shore A 65, 75, 85 give about 4.4, 7.1 and
13 MPa, so 5 to 20 MPa is a fair range for plasticised PVC, with the lower half more likely. Plasticised PVC is
viscoelastic: the long-time compliance is higher than the short-time one, so a pressure step keeps displacing
volume for minutes. That is small here (next section) but should be noted.

### 3.2 Literature

I did not find a measured compliance per metre of a 3.0 x 4.1 mm gravity set in the time box. What I opened:

- Weiss et al. 2000 (Intensive Care Med, PMID 10945397, abstract only, 21.12.2026): line compliance was
  "calculated using a pressure transducer and measurement of the occlusion release bolus at 300 mmHg occlusion
  pressure"; no values in the abstract. Weiss et al. 2000 (Paediatr Anaesth, PMID 11186873, abstract only):
  occlusion times "correlated strongly" with estimated compliance; no per-metre values.
- Hong et al. 2023 (J Clin Monit Comput, doi 10.1007/s10877-023-00973-y, abstract only): "The contributions to
  system compliance from syringes were significantly greater compared to those of extended infusion lines."
- PMC11701957 (Paediatr Anaesth 2025, full text via NCBI efetch, 21.12.2026): PVC line "bore 0.9 mm", PE line
  "bore 1.0 mm"; compliance discussed qualitatively only.

So the derived numbers stay **derived** with an unsourced modulus. Bench measurement (occlusion release into a
balance, or a pressure step with a pressure sensor and a balance) on the sets in use is the fix.

### 3.3 Adequacy and displaced volumes (derived)

- Time constants: downstream segment (1.5 m) discharging through the cannula, `C2 * R_can,lin` = 0.04 to 0.17 s.
  Upstream segment (chamber to regulator) about 1e-4 s. Lumped, quasi-steady storage is adequate.
- Venous pressure step +2 kPa: only the segment downstream of the regulator changes pressure (the regulator
  takes the difference). 1.2 to 1.5 m of tube: 5.5 to 27 uL, that is 0.1 to 0.55 drops. This is also the
  upper bound of the compliance-driven reflux the draft describes in 3.4 (a fast venous rise briefly reverses the
  cannula flow while the downstream segment refills, over about 0.1 s). It is more than the 24G bore volume
  (3.7 uL for 0.5 mm x 19 mm, derived), so blood can enter the catheter for a moment, but it is small next to
  the quasi-steady reflux of section 4.2.
- Lowering the arm 0.3 m with an open vein: venous pressure at the site rises by rho_b g 0.3 = 3.10 kPa, the
  column from a fixed point of the tube to the site grows by rho g 0.3 = 2.96 kPa. The tube pressure changes by
  only (rho_b - rho) g 0.3 = 147 Pa, about 0.7 uL per metre. Negligible.
- Pressure just below a regulator that sits near the chamber, 0.8 to 1.0 m above the site with a PVP of 1.8 kPa:
  -6.0 to -8.0 kPa gauge. The draft does not say that most of the line runs below atmospheric pressure. The
  linear compliance still holds (the round tube buckles only near -99 kPa for E 10 MPa), but the suction (a) makes
  dissolved gas come out more easily and (b) pulls air in at any loose Luer joint or port below the regulator.
- Pincher stroke: the lumen under a 14 mm pincher holds 99 uL; the full operating range of 0.4 mm travel moves
  about 26 uL (derived from HF 4.4 geometry). This volume goes mainly upstream into the pool (1.4). Relevant for
  priming and first closure, not for small corrections.

**Change:** keep the lumped quasi-steady compliance; make C' a parameter with the range 2.3 to 9.3 uL/(kPa m),
labelled derived; note the negative gauge pressure below the regulator; route the pincher stroke volume to the
chamber.

---

## 4. Venous side and effective outlet pressure

**Verdict: the cancellation argument is correct in sign and nearly in size; the formula needs three fixes.**

### 4.1 Check of the argument (derived)

With an open vein below the collapse level, driving pressure
`dP = rho g (z_pool - z_site) - [P_ref + rho_b g (z_heart - z_site)] - ...`, so
`d(dP)/d(z_site) = (rho_b - rho) g`. For saline (1005) against blood (1055, EST): 490 Pa/m, for D10 (1036):
186 Pa/m. Lowering the site 0.3 m lowers the driving pressure by 147 Pa (about 2 % of 8 kPa). Raising the site
above the collapse level lowers it by rho g = 9.9 kPa/m, with no cancellation. The draft's statement is right.

Points that hold up:
- Reference level: venous pressure is referred to the right atrium (phlebostatic level). The peripheral value at
  heart level is CVP plus a flow gradient. Leipoldt et al. 2006 (PMID 17142655, abstract only, 21.12.2026),
  supine children "requiring a central venous line": "offset (bias) of PVP > CVP was 3.7 mmHg with SD 2.6".
  Anter and Bondok 2004 (PMID 15352955, abstract only): bias "1.92 (0.47) mmHg" ventilated and "2.45 (0.57) mmHg"
  spontaneous breathing. Note the Leipoldt population needed central lines, so its mean PVP of 13.7 mmHg (used as
  the nominal in HF 3.2) may be higher than in ward children (my inference).
- Venous valves: they block retrograde flow only. In a resting limb the column toward the heart is continuous, so
  the hydrostatic term applies below heart level. The infusion flows antegrade and does not load the valves.
- Collapse above heart level: peripheral veins collapse when the inside pressure falls to the surrounding tissue
  pressure; above that height the vein acts as a Starling resistor and the pressure at the site stays near
  tissue pressure. The draft's `max(P_collapse, ...)` is the right simple form.
- Venous outflow resistance: the infusate has to pass a small vein. A 1.5 mm x 50 mm vein segment with blood
  viscosity 3.5 mPa s gives 1.4e9 Pa s/m3, about 100 Pa at 250 mL/h (EST). Small next to the regulator, but it
  belongs in the outlet law as a linear term R_v q, and it grows a lot in a thrombosed or partly occluded vein.

### 4.2 Equation I would use

```
P_out(t) = max( P_ext(t),  P_ref(t) + rho_b g (z_ref(t) - z_site(t)) ) + R_v q
P_ref(t) = CVP_0 + dP_periph + dP_resp(t) + dP_events(t)       (crying, coughing, straining act here)
P_ext(t) = P_tissue + P_cuff(t)                                   (cuff or tourniquet proximal to the site)
dP_drive = P_ch + integral from z_site to z_pool of rho(s) g dz - P_out
           (rho(s): density of the fluid actually in the line at that height, section 9;
            equals rho g (z_pool - z_site) for one fluid)
```

If a cry raises CVP enough, the collapse height moves above the site and the vein reopens; with `dP_events`
inside the max this happens by itself.

Changes against the draft:
1. `dP_events` belongs inside the max (they act on central venous pressure). Added outside, a cry raises the
   outlet pressure of a collapsed vein above heart level, which it does not do.
2. A cuff or tourniquet acts only if it sits **proximal** to the site (between site and heart); the draft says
   "upstream of the site", which is ambiguous for a vein. It works as an external pressure in the max, so
   P_out rises to about the cuff pressure and can exceed the whole line head (backflow).
3. Allow backflow through the regulator (see 3.4 of the draft): the regulator is a passive resistance. When
   P_out exceeds the static head, blood enters the cannula and line at `(P_out - head) / R_total`, for example
   1.7 kPa over 1.4e12 Pa s/m3 is 4.4 mL/h-equivalent, 36 uL in 30 s (derived). The reflux buffer is fine for
   small volumes, but it must be fed from this rate, not only from compliance, and it can exceed the cannula and
   extension volume (about 0.06 to 0.14 mL, section 6) during a cuff inflation.

Limits: the max() hides a smooth transition over a few cm; P_tissue and the collapse level are not well known
in children; respiration modulates CVP at 0.3 to 1 Hz (zero mean, rectified only through the max and the
no-reflux rule); neonatal scalp and foot sites have their own reference heights.

Missing sink: **infiltration** is not an occlusion. With the tip outside the vein the gravity line keeps running
into tissue against a tissue pressure that rises with the infiltrated volume. The drug that leaves the cannula
then does not enter the vein. Add `m_infiltrated` to the balance in section 1 of the draft and model the outlet as
a tissue compliance during infiltration.

---

## 5. Laminar transport

**Verdict: regime estimate and annulus velocities correct; the radial exchange needs one fix; buoyancy makes the
ideal model unreliable for many real fluid pairs.**

### 5.1 Regime and velocities

- tau = D L / (U a^2): 0.51 at 20 mL/h and 0.041 at 250 mL/h for D 5e-10, L 1.8 m, a 1.5 mm (derived, agrees
  with the draft); 2.0 at 5 mL/h. Neither limit applies across the range. Correct.
- Equal-area annuli: r^2/a^2 is uniform in the area coordinate, so the area mean of 2U(1 - r^2/a^2) over annulus
  i is exactly 2U(1 - (i + 0.5)/n_r), and the flow-weighted sum gives U. Correct.
- Consequence to document: the fastest annulus moves at 2U(1 - 0.5/n_r), so at tau << 1 the first arrival is at
  0.533 t0 for n_r = 8 and 0.516 t0 for n_r = 16, not 0.5 t0.

### 5.2 Radial exchange and Taylor limit (numerical experiment, `p5_annulus.py`, `p5b_annulus_median0.py`)

I computed the exact long-time dispersion coefficient of the discrete annulus model from its cell problem,
`D_T = -(phi u')^T L^+ (phi u')`, and compared it with a^2 U^2 / (48 D). The draft leaves the node radius
`r_i,c` open; it matters:

| Node radius | n_r = 8 | 12 | 16 | 32 |
|---|---|---|---|---|
| core node on the axis, others at area-median radius | 1.196 | 1.097 | 1.057 | 1.016 |
| core node on the axis, others at arithmetic mid-radius | 1.201 | 1.101 | 1.061 | 1.017 |
| **every node at its area-median radius sqrt((r_i^2 + r_(i+1)^2)/2), core at a sqrt(0.5/n_r)** | **0.993** | **0.998** | **0.999** | **1.000** |

(Ratios D_T,model / D_T,exact.)

Finite tubes: variance of the outlet residence time (uniform inlet, flow-weighted outlet), exact in time through
Laplace-domain derivatives, against an n_r = 256 reference:

| tau | reference var/t0^2 | n_r=8, core on axis | n_r=8, median core | n_r=16, core on axis | n_r=16, median core |
|---|---|---|---|---|---|
| 0.04 | 0.3399 | -1.0 % | -1.1 % | -0.25 % | -0.27 % |
| 0.5 | 0.0729 | +10.4 % | -0.75 % | +3.1 % | -0.13 % |
| 2.0 | 0.0202 | +17.3 % | -0.75 % | +5.1 % | -0.10 % |

Mass and mean transit time are exact for every n_r. **Change:** place every node, the core included, at the
area-median radius; then n_r = 8 is within about 1 % and n_r = 12 within 0.5 %. The reference variances above are
good unit-test targets for the transport code (they contain no axial discretisation error, so they also expose
numerical diffusion of the axial scheme: run n_x refinement until the variance matches).

### 5.3 Axial molecular diffusion

Negligible: the ratio of D to the Taylor coefficient is 48 D^2/(a^2 U^2) = 9e-6 at 20 mL/h (derived). The axial
scheme's own numerical diffusion is the real risk: first-order upwinding with 3.6 mm cells at 20 mL/h adds about
U dx / 2 = 1.4e-6 m2/s per annulus, 2.4 % of the Taylor coefficient (derived). Keep the limiter and test
convergence.

### 5.4 Buoyancy (derived, `p5c_buoyancy.py`)

Horizontal tube with an axial density gradient G = drho/l: the odd part of the flow solves
`mu lap(u) = g G y` with u = 0 at r = a, giving `u = g G y (r^2 - a^2) / (8 mu)` and a peak exchange speed
`u_b = 0.0481 g drho a^3 / (mu l)`. The ratio of buoyant cross-stream transport to radial diffusion is
`u_b a / D`.

| Pair (drho) | u_b at l = 3 mm / 0.1 m / 1 m | u_b a/D at l = 1 m | Vertical finger speed, upper scale g' a^2/(8 nu) (a sinking core with return flow is several times slower) |
|---|---|---|---|
| D5 after saline (12 kg/m3) | 6.4 / 0.19 / 0.019 mm/s | 57 | 33 mm/s |
| D10 after saline (31) | 16 / 0.49 / 0.049 | 148 | 86 |
| drug 10 mg/mL, drho about 3 (EST: 1 - rho*vbar = 0.3) | 1.6 / 0.048 / 0.005 | 14 | 8.3 |
| KCl 20 mmol/L, drho about 1 (EST) | 0.53 / 0.016 / 0.0016 | 4.8 | 2.8 |
| drug 1 mg/mL, drho about 0.3 (EST) | 0.16 / 0.005 / 0.0005 | 1.4 | 0.8 |

Mean speeds are 0.8 to 10 mm/s. Readings:

- Cross-section: even a front already stretched over 1 m gives u_b a / D of 5 to 150 for density differences of
  1 to 31 kg/m3. Buoyancy, not radial diffusion, then sets how solute moves across the tube. The draft's
  mechanism (radial diffusion against shear) is the wrong one for these fluid pairs.
- Horizontal parts: denser fluid slumps under lighter fluid. The slump spreads a D5/saline front by about 5 cm in
  60 s and 15 cm in 600 s, comparable to the shear stretching at 0.8 mm/s (4.8 cm in 60 s). It produces a gravity
  tongue (denser along the bottom, lighter along the top). Spreading is probably larger than in the ideal model
  (not computed beyond these scales), and a dense
  drug layer can stay on the bottom of a horizontal section (tube lying on the bed) while a light flush passes
  over it: slower washout and more drug left in the line.
- Vertical part (chamber downward): heavy following light is unstably stratified. The gradient Rayleigh number
  `g (drho/rho) a^4 / (nu D l)` is about 1.2e4 for D5/saline over l = 0.1 m, far above the critical value for a
  vertical tube with impermeable walls (about 68, Taylor/Hales, from memory, not verified). Convective fingering
  then carries the heavy fluid down the vertical part faster than the Poiseuille centre speed 2U and mixes it, so
  it can reach the patient before the ideal model's first arrival. Light following heavy (a saline
  flush after a dense drug) is stable: the front is flatter than Poiseuille and washout in the vertical part is
  better than the ideal model predicts.
- Below about 0.3 kg/m3 (dilute drugs in the same carrier) the ideal model is fine at all pediatric rates.

Direction: depends on orientation and on which fluid is heavier. A one-sided `f_mix >= 1` cannot represent it.
**Change:** (a) compute `drho` for each fluid pair and flag scenarios with drho above about 1 kg/m3 as
model-form uncertain; (b) for those, bracket the transport by running the ideal laminar model and a plug-flow
model (and for washout, a "dead layer" variant that keeps the bottom third of horizontal sections until diffusion
clears it); (c) report the bracket, not a single curve; (d) validate against tracer data with a real line layout
(vertical drop plus a horizontal run), see stream C1. Make `f_mix` two-sided (0.3 to 10, EST) if it is kept as a
single knob. The drip chamber pool has the same issue: dense drops sink toward the outlet, so "well mixed" should
be bracketed by plug flow for density-different fluids.

---

## 6. Cannula

**Verdict: sound with two caveats (what the fit constrains, and the extension set).**

Derived, 24G with bore 0.50 mm (EST; HF quotes 0.47 mm for 26G from an unopened brochure), length 19 mm, saline
20 C. Poiseuille R = 1.26e10 Pa s/m3.

| Flow | U (m/s) | Re | Entrance length 0.06 Re d | dp Poiseuille | rho U^2/2 | K = 2.8 loss |
|---|---|---|---|---|---|---|
| 20 mL/min (maker's figure) | 1.70 | 841 | 25 mm (longer than the cannula) | 4186 Pa | 1448 Pa | 4055 Pa |
| 250 mL/h | 0.35 | 175 | 5.3 mm | 872 Pa | 63 Pa | 176 Pa |
| 100 mL/h | 0.14 | 70 | 2.1 mm | 349 Pa | 10 Pa | 28 Pa |
| 5 mL/h | 0.007 | 3.5 | 0.1 mm | 17 Pa | 0 | 0 |

K = 2.8 is my EST sum of developing-flow excess (about 1.25), inlet contraction (about 0.5) and exit loss
(about 1). At the maker's figure the predicted total (8.2 kPa) is close to a 1 m head, so the "Poiseuille plus
quadratic" form is physically right: at full flow the flow is laminar but developing over the whole length.

Caveats:
- The free-flow figure constrains the sum, but at pediatric rates the linear term is 83 % (250 mL/h) to 99 %
  (5 mL/h) of the cannula drop, and the linear term goes with bore^-4: a bore error of 0.02 mm moves it by about 17 %. Fit K only after
  fixing R_lin from a measured bore, or treat R_lin as uncertain with the d^-4 sensitivity. The test head of the
  maker's figure (ISO 10555-1 Annex E) is still unverified (HF 6).
- The catheter lies in the body. At 100 mL/h the transit time through the bore is 0.13 s against a radial heat
  diffusion time of 0.45 s (derived), so the fluid warms partly; water viscosity falls about 28 % from 20 to 35 C.
  Effect on regulated flow is 1 to 3 % (the cannula is 4 to 12 % of the resistance). Use mu at an element
  temperature, not one global mu.
- Hub: wide bore, negligible resistance. **Extension sets are not negligible**: 1.0 mm x 0.15 m gives
  6.2e9 Pa s/m3 (half the cannula), 0.6 mm x 0.2 m gives 6.4e10 (five times the cannula) (derived). Their volume,
  0.06 to 0.14 mL, is also dead volume for transport. Make the extension a required element with its own bore and
  length.

---

## 7. Regulator

**Verdict: viscous flow is right; the creep law has the wrong form for a moving pincher; the gap may depend on
pressure.**

- Reynolds number of a slit, `Re = 2Q / (w nu)`, does not depend on the gap. For w = 4.7 mm: 2.3, 12 and 29 at
  20, 100, 250 mL/h. For the real geometry, two edge channels: if each is about 0.18 mm across (the size that
  carries 100 mL/h at 8 kPa over 14 mm), Re is about 100 and the dynamic pressure about 160 Pa, 2 % of the drop
  (derived). Viscous flow with a small inertial correction at the top of the range. The cube-law slit is an
  adequate empirical map; a power law `Q ~ (x - x_occ)^n` with n fitted (3 for a slit, about 4 for duct-like edge
  channels) costs nothing and lets the data choose.
- Pressure dependence: a 4.7 mm wide strip of the flattened wall (0.55 mm thick, E 10 MPa, clamped) deflects
  about 7 um per kPa of transmural pressure (derived), the same order as the operating gaps of 10 to 70 um. In the
  contact zone the pincher holds the walls with about 1 MPa, so the real effect is smaller, but the upstream end
  of the pinch sits at a few kPa above atmospheric and the downstream end below atmospheric (3.3). If the gap
  responds, flow is not proportional to (head - venous pressure) at a fixed setting. **Bench test:** at one fixed
  pinch, measure flow at three heads. If Q/dp is constant, the slit model stands; if not, use a 1D collapsible
  constriction (dp/dx = -8 pi mu Q / A(p_tm)^2 integrated along the pinch, Shapiro-type tube law).
- Creep law: `h(t) = h0 (1 - a1 (1 - exp(-t/tau1)) - a2 ln(1 + t/tau2))` depends only on the time since setting.
  It cannot describe recovery after the pincher opens, nor any history in which the pincher moves several times,
  which is exactly what a closed-loop device does. **Change:** a linear hereditary law (Boltzmann superposition)
  on the pincher displacement history,
  `h(t) = c [ x(t) - x_occ - sum_k g_k * integral( (1 - exp(-(t-s)/tau_k)) dx(s) ) ]`,
  with tau_k spaced by decades (10, 100, 1000, 10000 s) so that the sum reproduces the log-like creep, and with a
  temperature shift factor on all tau_k (creep is "strongly temperature dependant", HF 4.6). For a roller clamp set
  once it reduces to the draft's curve; for a moving pincher it gives creep after closing and recovery after
  opening. Calibrate the g_k on one dataset, validate on another, as the draft plans.

---

## 8. End of the bag

**Verdict: the three cases are right in outline; the stopping point is set by thresholds the draft does not have.**

- Vented rigid bottle: during normal running a spike-vented bottle is a Mariotte bottle. Air enters at the vent,
  so the pressure at the spike is set by the vent height (plus a bubbling pressure that pulses with each bubble),
  not by the liquid level. **Change:** for bottles, `h_up = z_vent - z_tip` (constant) instead of
  `h_fluid(V_bag)`; add a bubbling pressure term with a ripple.
- Flexible bag without air: correct. When the bag is fully collapsed, inflow stops, the chamber gas expands while
  the pool drains, and flow stops when `P_ch + rho g (z_pool - z_site) = P_out`. From +1.5 to -8 kPa, 6 mL of air
  grows by 0.61 mL (derived): about 12 drops' worth delivered with no drops seen, then the line stays full. If the
  pool holds less than that, air enters the tube.
- Flexible bag with air: the air in the bag is finite. The pool and the tube can drain only as far as the bag air
  plus further bag collapse can replace the volume. The chamber pool plus the tube above the stop height is about
  4 + 9 = 13 mL (EST); a bag with less air than that ends like the no-air case. **Change:** make the bag air volume
  a parameter.
- Stopping height with an open path: the column stops where `rho g (z_meniscus - z_site) = P_out - p_meniscus`,
  about 18 cm above the site for 1.8 kPa (71 uL per cm of tube). "Plus losses" in the draft drops out at rest.
- Surface tension in the 3 mm tube: Eotvos number rho g d^2 / sigma = 1.23, below Bretherton's 3.37, so a meniscus
  in a vertical 3 mm tube is stable and the air pushes the liquid as a plug (the draft's plug description is
  right). Meniscus pressure 0 to 48 Pa for contact angles 90 to 60 degrees: at most 0.5 cm of column, 35 uL.
  Wall film (Bretherton, h = 1.34 Ca^(2/3) a): 1.0 to 5.4 um at 0.8 to 10 mm/s, 9.5 to 51 uL per metre if the wall
  wets; plasticised PVC wets poorly, so less. Negligible for volume (below 0.1 mL).
- **Thresholds that decide the residual** (missing): air must enter the regulator gap to drain the tube below it.
  The capillary entry pressure of a slit is `2 sigma cos(theta) / h`: 0.99, 1.6 and 4.9 kPa for 50, 30 and 10 um
  at 70 degrees (derived). The suction available below a high regulator is about 6 to 8 kPa (3.3). At the gaps of
  the lowest rates (11 to 18 um, HF 4.4) the result depends on the receding contact angle (at 50 degrees the entry
  pressure is 8.4 kPa for 11 um and 5.1 kPa for 18 um): the meniscus can stop at the regulator and the 8 to 10 mL
  below it stay in the line. At higher rates (wider gaps) it passes. A device that closes its valve when drops
  stop also keeps the line full. A hydrophilic in-line filter (high bubble point) or an air-stop membrane at
  the chamber outlet always stops it. For a 50 or 100 mL bag, 8 to 10 mL is 10 to 20 % of the dose.
  **Change:** model the air front explicitly with entry pressures at the regulator gap, filter and air-stop
  membrane, and report "left in the line" from that state.

---

## 9. Missing items that can exceed 1 %

| Item | Size (derived unless noted) | Change |
|---|---|---|
| Fluid properties per element | D10 viscosity 1.30 x saline at 20 C (HF 3.4); density 3.1 % higher | mu(fluid, T) and rho(fluid) per element from the transport state of the previous step; head as `integral rho(s) g dz` along the line. With a regulator dominating, a carrier change from saline to D10 cuts flow about 23 % at a fixed setting. |
| Drop volume | nominal vs measured drop weight: 5.90 % vs 1.49 % MAPE (Oh et al. 2025, Table 2) | Keep V_d0 x f_rate, add surface tension (drugs with surfactants or lipids), temperature (sigma falls about 0.2 %/K, EST), tilt, set-to-set systematic offset plus per-drop random part; satellite drops as a sensor issue. This is the dominant term in the drop-to-patient relation. |
| Bag overfill and actual fill volume | not quantified here | The concentration in the bag depends on the actual volume (nominal plus overfill plus additive volume). Make the actual volume an uncertain input; it moves the delivered dose one to one when infusion is stopped by volume or time. |
| Cold fluid, warm patient end, incubator | up to about 0.8 % of the flow as gas (EST, solubility tables from memory) | Scenario input "fluid temperature at hanging"; gas released in the chamber goes to storage, in the line it displaces liquid (bubbles). |
| Temperature in general | -2 %/K viscosity (HF 4.6) at the regulator; line liquid expansion 13 uL per 5 K; chamber 153 uL per 5 K | room T and device heating as inputs; element temperatures. |
| Window quantisation | 1 drop per window; 60 % of a 1 min window at 5 mL/h, 1 % of 60 min | Report counted-vs-delivered with the window length; let devices use drop phase. |
| Infiltration | up to 100 % of the dose while it lasts | separate sink (section 4). |
| Residual line volume at the end | 8 to 10 mL below the regulator | capillary thresholds (section 8). |
| Movement inertia | tube accelerations of 4 to 10 m/s2 over 0.3 to 0.5 m: 1.2 to 5 kPa transients | zero mean; add `rho * integral(a . ds)` as a pressure source for movement events only if reflux or bubbles matter. Fluid inertance itself: L/R about 1 ms, negligible. |
| Side ports and stopcocks | dead legs, volume not sourced | model a side branch as a dead-end volume exchanging slowly, not as an in-line well-mixed volume, when boluses are given there. |
| Evaporation, leaks | evaporation negligible over hours; leaks are faults | fault scenario for a Luer leak below the regulator (suction pulls air in). |
| Pool height | 1 mm per 150 uL of storage, 10 Pa | already in the model, keep. |

---

## 10. Ranked list of the five changes that matter most

1. **Fluid properties follow the fluid in each element.** Viscosity by fluid and element temperature, density in
   the hydrostatic integral, both taken from the transport state. Size: up to about 23 % flow change at a fixed
   roller clamp on a saline to D10 change, 1 to 3 % for the warm cannula, 3 % head for D10.
2. **History-dependent regulator law.** Replace the time-since-setting creep curve by a hereditary (Prony series,
   Boltzmann superposition) law on the pincher displacement, with a temperature shift; test on the bench whether
   the gap depends on line pressure (flow at three heads, one setting). Size: creep is the 20 to 50 %/h effect
   the device has to fight (HF 4.5); the draft form gives wrong recovery for any moving pincher.
3. **Transport: fix the annulus node radius and treat buoyancy as model-form uncertainty.** Area-median node radii
   (n_r = 8 error from +10 to +17 % down to below 1 %); flag fluid pairs with drho above about 1 kg/m3 and report
   a bracket (laminar, plug, dead-layer washout); make f_mix two-sided. Size: shifts of drug arrival and washout by
   minutes at low rates; residual drug in horizontal tube sections after a flush.
4. **End-of-bag and end-of-line state from thresholds.** Capillary entry pressure at the regulator gap, filters
   and air-stop membranes, finite air in a flexible bag, Mariotte head for vented bottles. Size: whether 8 to 10 mL
   of drug solution stays in the line, 10 to 20 % of the dose of a small bag.
5. **Chamber storage equation and geometry.** Correct sign of the temperature term, add vapour pressure (+50 % on
   the thermal term) and atmospheric pressure, add soft-chamber compliance; bag and chamber move as one body;
   allow backflow through the drip tube (returned-to-bag volume) and through the regulator (reflux from the
   venous side, with `dP_events` inside the max and a proximal cuff as external pressure). Size: 0.1 to 0.2 mL,
   which is up to 6 % of the drop-to-delivery relation during a 5 K warming over 30 min at 5 mL/h, plus a false
   170 uL per 0.3 m if bag and chamber are decoupled.

Also important but smaller or already in the plan: infiltration as a separate sink (4), extension set as a
required element (6), drop volume physics (9, already data-driven in the draft).

---

## 11. Sources opened

| Citation | ID | What was read | Date | Local file |
|---|---|---|---|---|
| Weiss M, Baenziger O, Neff T, Fanconi S. Influence of infusion line compliance on drug delivery rate during acute line loop formation. Intensive Care Med 2000;26:776-9 | PMID 10945397, doi 10.1007/s001340051246 | abstract only | 21.12.2026 | `abs_weiss2000.txt` |
| Weiss M, Neff T, Gerber A, Fischer J. Impact of infusion line compliance on syringe pump performance. Paediatr Anaesth 2000;10:595-9 | PMID 11186873 | abstract only | 21.12.2026 | same file |
| Hong KY et al. Effects of infusion tubing line lengths and syringe sizes on infusion system compliance. J Clin Monit Comput 2023;37:1379-86 | doi 10.1007/s10877-023-00973-y | abstract only | 21.12.2026 | `abs_36648629.json` |
| Effect of infusion line connection and infusion line characteristics on start-up fluid delivery from syringe infusion pumps used for microinfusion. Paediatr Anaesth 2025 | PMC11701957, PMID 39508406 | full text (NCBI efetch XML), searched for compliance values | 21.12.2026 | `PMC11701957.xml` |
| Multi-infusion setups in NICU, a mass transport evaluation and GUI development. Sci Rep 2026 | PMC13575159, PMID 42336944 | full text searched for buoyancy, density, gravity: no hits; states "Re<13" and convection-dominated transport | 21.12.2026 | `PMC13575159.xml` |
| Oh D, Ko MJ, Kim JH, Park Y, Moon S. Enhanced accuracy in gravity-based intravenous infusion using pulse oximeter drop counting and measured single-drop weights. Anesth Pain Med 2025 | PMC12340695, doi 10.17085/apm.25207 | full text (NCBI efetch XML); Table 2 "Overall 1.49 ± 1.29 ... 5.90 ± 3.32" (PO group vs nominal 20 drops = 1 ml group, MAPE %) | 21.12.2026 | `PMC12340695.xml` |
| Pierce ET, Kumar V, Zheng H, Peterfreund RA. Medication and volume delivery by gravity-driven micro-drip intravenous infusion: potential variations during "wide-open" flow. Anesth Analg 2013;116:614-8 | PMID 23400996 | abstract only; "varied 2.9-fold" with catheter size and column height at wide-open flow | 21.12.2026 | `abs_23400996.txt` |
| Leipoldt CC et al. Peripheral venous pressure predicts central venous pressure poorly in pediatric patients. Can J Anaesth 2006;53:1207-12 | PMID 17142655 | abstract only | 21.12.2026 | `abs_pvp.txt` |
| Anter AM, Bondok RS. Peripheral venous pressure is an alternative to central venous pressure in paediatric surgery patients. Acta Anaesthesiol Scand 2004;48:1101-4 | PMID 15352955 | abstract only | 21.12.2026 | same file |
| Li J et al. Optimization of flushing strategies to minimize dilution of high-concentration radiopharmaceuticals in intravenous tubing. Med Phys 2026 | PMID 42461850 | abstract only; nothing on density | 21.12.2026 | `abs_42461850.txt` |
| Maiguy-Foinard A et al. Influence of a double-lumen extension tube on drug delivery. PLoS One 2016;11:e0154917 | PMC4859544 | full text via WebFetch summary; extension tube dimensions only, no compliance | 21.12.2026 | not saved |

## 12. Leads not opened

- Clarkson DM, Barbosa R. Measurement of compliance of infusion device consumable elements using an analytical
  weighing balance. Med Eng Phys 2014;36:1502-7, doi 10.1016/j.medengphy.2014.07.016 (repository record says no
  full text; likely has per-component compliance values).
- De Gruyter Biomed Tech 2014 papers bmt-2014-0148 and bmt-2014-0139 (metrology of infusion compliance and
  flow variability; the site refused the fetch with HTTP 405).
- Snijder RA et al., systematic review of flow variability and its physical causes in infusion technology
  (Biomed Tech 2015, from memory; not searched).
- G.I. Taylor / Hales critical Rayleigh number for convection in a vertical tube (value 67.9 for insulating walls,
  from memory).
- ISO 10555-1 Annex E test head for cannula flow figures (paywalled, HF 6).

## 13. Searched and not found

- Europe PMC: `(compliance AND "infusion line" AND tubing)`; `(density OR buoyancy OR gravity) AND ("infusion line"
  OR "infusion tubing") AND (delivery OR mixing)`; `("density difference" OR stratification OR "specific gravity"
  OR buoyancy) AND (infusion) AND (tubing OR catheter OR line) AND ("drug delivery" OR dispersion)`;
  `"drip chamber" AND (drop OR drops) AND (volume)`.
- Web: `infusion line tubing compliance measured uL/mmHg per metre PVC polyethylene extension line`.
- Not found: a measured compliance per metre for 3 mm PVC gravity sets; any measurement of density-driven
  transport in IV tubing.
