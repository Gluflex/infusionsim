# Components: describing a line by naming its parts

Research tool. Nothing here is fit for clinical dosing decisions.

A line can be described by naming a giving set, a cannula, a bag, a fluid and extension elements. Each name
stands for a group of parameter entries in `src/infusionsim/data/components.yaml`. Every entry keeps its value,
unit, label (measured, standard, derived, estimate, choice), source and range, so you still see where each number
comes from.

```yaml
# my_case.yaml
name: adult antibiotic, 100 mL in 30 min
line:
  set: bd_42000_20gtt
  cannula: bd_insyte_22g
  bag: viaflex_100
  fluid: saline_0_9
  extension: [pe_line_100cm]
set: {rate_mLh: 200, dose: 1000}
```

```
infusionsim run my_case.yaml --plot out/my_case.png
infusionsim params my_case.yaml        # every parameter of this case with label, source and where it comes from
infusionsim components                 # the whole library with sources
infusionsim components cannula         # one kind
```

In Python:

```python
import infusionsim as isim
ps = isim.make_params(line={"set": "bd_42000_20gtt", "cannula": "bd_insyte_22g"}, overrides={"rate_mLh": 200})
print(ps.table())      # the column "From" names the component or the file of each entry
r = isim.run(ps.nominal())
```

Order of precedence, lowest first: the parameter files (`params:`), the components (`line:`), the overrides
(`set:`). A part you do not name keeps the values of the base file, which describe the reference case: a Volumed
20 drops/mL set, a BD 24G cannula, a 100 mL Viaflex bag and 0.9 % saline.

A wrong name stops the run with a message that names the key, the nearest allowed names and the full list.

## Your own value for a part

A plain override such as `set: {tube_id_mm: 2.70}` fixes the value but keeps the label and the source text of the
entry it replaces, so a value you measured would still read "estimate". Write the override as a full entry when
the value is yours:

```yaml
line: {set: bd_42000_20gtt}
set:
  tube_id_mm: {value: 2.70, label: measured, source: "pin gauge on three sets of lot 1234, 21.12.2026"}
```

An entry needs a label and a source or a note. It may carry a range (`dist: {type: uniform, low: 2.65, high:
2.75}`); without one the value is held fixed. `infusionsim params my_case.yaml` then shows the value with your
label and "set by the scenario, with its own label" in the column "From". A parameter file of your own under
`params:` does not do this for a part that a component also sets, because components are laid over the files.

## What is in the library

The table gives the names and what each component changes. `infusionsim components` prints every value with its
label and source.

| Kind | Name | Changes | Read level of the data |
|---|---|---|---|
| set | `volumed_20gtt` | tube length 2.2 m, bore 2.85 mm | thesis appendix, read; bore is an estimate |
| set | `bd_42000_20gtt` | tube length 2.64 m, bore 2.65 mm, 20 drops/mL | manufacturer page through a fetch summary; bore derived from the priming volume, an estimate |
| set | `intrafix_safeset_180` | tube length 1.80 m, bore 2.6 mm | paper, full text; bore derived from a measured residual volume, an estimate |
| set | `generic_60gtt` | drop volume and its rate dependence of three 60 drops/mL sets | conference paper, tables and figure readings |
| set | `bd_42434e_60gtt` | as `generic_60gtt`, tube length 2.64 m | manufacturer page through a fetch summary |
| set | `revb_bench_20gtt` | drop volume and rate dependence of one measured set | own bench data of the Dripito Rev-B repository |
| cannula | `bd_insyte_24g` | bore 0.521 mm, length 19 mm, quadratic loss | manufacturer page through a fetch summary |
| cannula | `bd_insyte_22g` | bore 0.648 mm, length 25.4 mm, quadratic loss | search snippet only, not verified |
| cannula | `terumo_surflo_24g` | bore 0.47 mm, length 19 mm, quadratic loss | search snippet only, not verified |
| bag | `viaflex_50`, `_100`, `_250`, `_500`, `_1000` | labelled volume, overfill, liquid height | overfill from a hospital table that cites a manufacturer document that was not opened; liquid height is a guess |
| bag | `freeflex_100`, `_250`, `_500`, `_1000` | labelled volume, overfill, liquid height | as above |
| fluid | `water`, `saline_0_9`, `dextrose_5`, `dextrose_10` | density and viscosity against temperature | Kestin 1978 (water), derived from Comesana 2003 (solutions), see `src/infusionsim/fluids.py` |
| extension | `pe_line_100cm` | 1.1 mL in series, resistance of a 1.0 mm bore over 100 cm | paper, full text; resistance derived |

What a component does not change stays at the base value. This matters most for the sets: no set in the library
has its own creep law, chamber volume or regulator. The creep of the tube under the clamp was measured on one set
type in one laboratory (Donders 2021) and is used for all sets.

## Extension elements

An extension element is a volume in series between the tube of the set and the hub of the cannula: an extension
line, a filter, a connector, a stopcock. It has three numbers:

- `vol_mL`: the liquid it holds. It adds to the priming volume, delays the drug and holds drug at the end.
- `r_ref`: its flow resistance at a viscosity of 1 mPa s, in Pa s/m3. It is added downstream of the regulator.
  The default is 0. For a round bore: `r_ref = 8 * 0.001 * length / (pi * radius^4)` in SI units.
- `mixing`: `plug` (first in, first out, the default) or `mixed` (well mixed, for a chamber such as a filter
  housing).

Only one element with a sourced volume is in the library. No volume was found for an in-line filter or a
needle-free connector. Write your own element into the scenario file and label it:

```yaml
line:
  extension:
    - pe_line_100cm
    - {name: my_filter, vol_mL: 0.6, r_ref: 2.0e10, mixing: mixed, label: measured, source: "weighed dry and filled, 21.12.2026"}
```

Without a label the element counts as an estimate. `infusionsim params my_case.yaml` shows the elements with
their labels and sources in the entry `line_elements`.

What the model leaves out for an element: wall compliance, height of its own, air trapped in it, drug sorbed to a
filter membrane, and the pressure-dependent resistance of a filter that clogs.

## Liquid left in the set

Every run reports the liquid left in the set at its end, in mL and by place (spike, chamber, tube, extension
elements, hub and cannula): `Result.info["set_liquid_end_mL"]`, and a line in the output of `infusionsim run`.
Together with the drug balance (`Result.balance`) this is the number a flush has to move. The value depends on
how the infusion ends (the bag runs dry, or the flow stops with a full chamber); `docs/validation.md` case 7 lists
both end states against the two sets measured by Bolla 2020. The set volume of the model failed its check against
those measurements, so treat the absolute value as uncertain by several mL.

## Adding a component

Add an entry to `src/infusionsim/data/components.yaml` in the form of the existing ones. Each parameter needs a
value, a unit, a label and a source or note. Use the label `estimate` and give a range when you did not read the
value in a primary source yourself, and say in the text how the source was read (full text, abstract, summary of a
page, search snippet). `tests/test_components.py` fails when an entry has no label or neither source nor note.
`CONTRIBUTING.md` describes the labels.

## Ranges of use

The reference case of this repository is a child: 100 mL bag, 24G cannula, 25 mL/h (10 mL/kg over 4 h for 10 kg).
The components let you describe an adult line, but the data behind several parameters do not move with them.

| Part of the model | Range the data cover | Outside that range |
|---|---|---|
| Drop volume against rate, 20 drops/mL | 25 to 500 mL/h, water (Horiuchi 2020); 50 to 250 mL/h (Leetang 2013) | extrapolated |
| Drop volume against rate, 60 drops/mL | 10 to 120 mL/h, water (Leetang 2013) | extrapolated |
| Creep of the tube under the clamp | fitted at 100 mL/h, checked on one run at 21 mL/h, one set type (Donders 2021) | not checked; other sets and other clamps are assumed to behave alike |
| Cannula loss | 24G from a manufacturer flow figure; 22G and the Terumo 24G from search snippets | no data for 20G, 18G or larger in the notes of this project; give `can_id_mm`, `can_len_mm` and `can_k_quad` yourself |
| Resting venous pressure | 30 children, supine, hand catheter (Leipoldt 2006, abstract only) | for adults set `pvp_mmHg` yourself and label it |
| Disturbances of the patient | 21 of 23 magnitudes are estimates; the sources are a mix of adult and pediatric reports | treat as scenarios, not as frequencies |
| Viscosity of the fluid | water, 0.9 % saline, 5 % and 10 % dextrose | the check against a measured series of viscous fluids failed (`docs/validation.md` case 5); blood products, lipids and colloids are not in the fluid table |
| Bag | overfill from one hospital table; the liquid height of every bag but the 100 mL one is a guess | the head changes by the liquid height as the bag empties, so the guess matters for large bags |
| Height of the bag above the site | about 0.9 m from a nursing text written for adults | set `z_bag_m` and `z_site_m` for your case |

## What cannot be described

- A second line joining at a Y-site (piggyback, carrier flow). Published models for that case: Konings 2017 and
  the SMART model (Chandran Suja 2025), both listed in `research/prior_art.md`.
- A syringe pump with its compliance and start-up delay.
- A burette or a set with a second chamber.
- A filter with air elimination, a back-check valve, a flow regulator dial in place of the roller clamp.

`docs/limitations.md` lists what the model lacks in general.
