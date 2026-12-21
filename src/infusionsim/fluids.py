"""Fluid properties of infusion fluids as functions of temperature.

Sources (details and read levels in research/notes/E2_hardware_parameters.md):
- Water viscosity and density: Kestin, Sokolov, Wakeham, J Phys Chem Ref Data 7:941 (1978), Table 2.
- Saline and dextrose: relative viscosity and density at 20 degC derived by linear interpolation in molality from
  Comesana et al., J Chem Eng Data 48:362 (2003) (NIST ThermoML record). Label: derived.
The relative viscosity of the solutions is taken as independent of temperature. Check from the same data:
saline 1.012 at 20 degC and 1.015 at 30 degC; dextrose 5 % 1.148 at 20 degC and 1.138 at 30 degC.
"""
from __future__ import annotations

import math

G = 9.80665
P_ATM = 101325.0
MMHG = 133.322
RHO_BLOOD = 1055.0     # kg/m3, whole blood (textbook value, label estimate; only used in the venous column)

# temperature degC -> (density kg/m3, viscosity Pa s) of water, Kestin 1978 Table 2
_WATER = [(20.0, 998.2336, 1.0020e-3), (25.0, 997.0751, 0.8903e-3), (30.0, 995.6783, 0.7975e-3),
          (35.0, 994.0635, 0.7195e-3), (40.0, 992.2473, 0.6535e-3)]

# name -> (relative viscosity to water, density ratio to water at 20 degC)
FLUIDS = {
    "water": (1.000, 1.0000),
    "saline_0_9": (1.012, 1.0063),      # 1.014 mPa s and 1004.5 kg/m3 at 20 degC (derived)
    "dextrose_5": (1.148, 1.0190),      # 1.150 mPa s and 1017.2 kg/m3 at 20 degC (derived)
    "dextrose_10": (1.330, 1.0393),     # 1.333 mPa s and 1037.5 kg/m3 at 20 degC (derived)
}


def vapour_pressure(temp_c: float) -> float:
    """Saturation pressure of water vapour in Pa (Magnus formula, written from memory, not checked against an
    opened source; about 2.3 kPa at 20 degC and 4.2 kPa at 30 degC). Used for the air cushion of the chamber."""
    return 610.94 * math.exp(17.625 * temp_c / (temp_c + 243.04))


def _interp_water(temp_c: float) -> tuple[float, float]:
    # The table covers 20 to 40 degC. A temperature outside is held at the nearest end without a warning, so a
    # line at 18 degC gets the properties of 20 degC (docs/limitations.md).
    t = min(max(temp_c, _WATER[0][0]), _WATER[-1][0])
    for (t0, r0, m0), (t1, r1, m1) in zip(_WATER, _WATER[1:]):
        if t <= t1:
            f = (t - t0) / (t1 - t0)
            # viscosity interpolated in log, density linearly
            return r0 + f * (r1 - r0), math.exp(math.log(m0) + f * (math.log(m1) - math.log(m0)))
    return _WATER[-1][1], _WATER[-1][2]


def density(fluid: str, temp_c: float) -> float:
    return _interp_water(temp_c)[0] * FLUIDS[fluid][1]


def viscosity(fluid: str, temp_c: float, rel_factor: float = 1.0) -> float:
    """Dynamic viscosity in Pa s. rel_factor multiplies the result (for fluids not in the table)."""
    return _interp_water(temp_c)[1] * FLUIDS[fluid][0] * rel_factor
