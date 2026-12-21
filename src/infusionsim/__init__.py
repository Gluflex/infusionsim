"""infusionsim: research simulator of an intravenous infusion line.

Delivered volume and drug mass at the cannula over time, with uncertainty, for gravity infusions and volumetric
pumps, with a virtual patient and a plug-in point for drip monitors and controllers.

This is a research tool. It is not fit for clinical dosing decisions.

The public interface is what this module exports. The shortest use:

    import infusionsim as isim

    ps = isim.make_params(line={"set": "bd_42000_20gtt", "cannula": "bd_insyte_24g"}, overrides={"rate_mLh": 50})
    r = isim.run(ps.nominal(), events=[isim.make_event("crying", 30 * 60)])
    print(r.summary())                 # delivered fraction, time to half the dose, ...
    print(ps.table())                  # every parameter with value, label and source

    sc = isim.load_scenario("scenarios/dripito_case.yaml")        # the same from a file
    r = sc.run(seed=1)

    mc = isim.monte_carlo(ps, n=200)   # parameters sampled from their ranges
    print(isim.format_ranking(isim.rank_inputs(mc, "delivered_fraction_at_intended_end")))

A device of your own is a subclass of `Device` (docs/device_interface.md). Names not exported here (the line
model, the transport classes, the adapters) can change between versions without notice.
"""

from .components import ComponentError, load_components
from .devices import DEVICES, Command, Device, Observation, make_device
from .params import LABELS, Param, ParamSet
from .patient import Event, load_disturbances, make_event
from .scenario import Scenario, ScenarioError, load_scenario, make_params
from .sim import Result, run
from .uq import MCResult, format_ranking, monte_carlo, rank_inputs

__version__ = "0.1.0"

__all__ = [
    "DEVICES", "LABELS", "Command", "ComponentError", "Device", "Event", "MCResult", "Observation", "Param",
    "ParamSet", "Result", "Scenario", "ScenarioError", "format_ranking", "load_components", "load_disturbances",
    "load_scenario", "make_device", "make_event", "make_params", "monte_carlo", "rank_inputs", "run",
    "__version__",
]
