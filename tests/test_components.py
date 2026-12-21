"""Component library, extension elements and the checks on scenario files."""
import math

import pytest
import yaml

from infusionsim.components import KINDS, ComponentError, load_components, table
from infusionsim.line import ML, Env, GravityLine
from infusionsim.params import LABELS
from infusionsim.scenario import ScenarioError, load_scenario, make_params
from infusionsim.sim import run

BASE_LINE = {"set": "volumed_20gtt", "cannula": "bd_insyte_24g", "bag": "viaflex_100", "fluid": "saline_0_9"}


def test_every_component_entry_has_a_label_and_a_source_or_note():
    lib = load_components()
    assert set(KINDS) <= set(lib)
    n = 0
    for kind in ("set", "cannula", "bag", "fluid"):
        for name in lib[kind]:
            ps = make_params(line={kind: name})
            mine = [p for p in ps if p.origin.startswith(f"component {kind}:{name}")]
            assert mine, f"{kind}:{name} sets no parameter"
            for p in mine:
                n += 1
                assert p.label in LABELS
                assert p.source or p.note, f"{kind}:{name} {p.name} has neither source nor note"
                if p.label == "estimate" and p.name not in ("can_len_mm",):
                    assert p.uncertain, f"{kind}:{name} {p.name} is an estimate without a range"
    for name, comp in lib["extension"].items():
        for key in ("vol_mL", "r_ref", "mixing"):
            e = comp["element"][key]
            assert e.get("label") in LABELS and (e.get("source") or e.get("note")), f"extension:{name} {key}"
    assert n > 40
    assert "bd_insyte_22g" in table("cannula")


def test_base_components_reproduce_the_base_parameter_file():
    a, b = make_params().nominal(), make_params(line=BASE_LINE).nominal()
    assert a == b
    ps = make_params(line=BASE_LINE)
    assert ps["can_id_mm"].origin.startswith("component cannula:bd_insyte_24g")
    assert ps["tube_compliance_uL_kPa_m"].origin == "params_base.yaml"


def test_components_change_the_parameters_and_overrides_win():
    ps = make_params(line={"set": "bd_42000_20gtt", "cannula": "bd_insyte_22g", "bag": "viaflex_250",
                           "fluid": "dextrose_5"}, overrides={"rate_mLh": 100.0})
    p = ps.nominal()
    assert (p["tube_len_m"], p["can_id_mm"], p["bag_nominal_mL"], p["fluid"]) == (2.64, 0.648, 250.0, "dextrose_5")
    assert p["rate_mLh"] == 100.0 and "set by the scenario" in ps["rate_mLh"].origin
    assert ps["can_id_mm"].label == "estimate" and "snippet" in ps["can_id_mm"].note
    assert make_params(line={"set": "generic_60gtt"}).nominal()["drop_factor_nominal"] == 60.0


@pytest.mark.parametrize("line, word", [
    ({"set": "bd_42000"}, "bd_42000_20gtt"),
    ({"canula": "bd_insyte_24g"}, "cannula"),
    ({"extension": ["pe_line"]}, "pe_line_100cm"),
    ({"extension": [{"name": "f", "vol_mL": 0.5, "mixing": "stirred"}]}, "mixed"),
    ({"extension": [{"name": "f"}]}, "vol_mL"),
    ({"extension": [{"name": "f", "vol_mL": 0.5, "volume": 1}]}, "vol_mL"),
])
def test_wrong_component_names_are_named_with_the_allowed_values(line, word):
    with pytest.raises(ComponentError) as e:
        make_params(line=line)
    assert word in str(e.value) and "Allowed" in str(e.value) or word in str(e.value)


def _prepared(p):
    line = GravityLine(p, seed=0)
    v_bag = (p["bag_nominal_mL"] + p["bag_overfill_mL"] + p["additive_mL"]) * ML
    line.prepare(Env(), v_bag, p["dose"])
    return line, v_bag


def test_extension_elements_add_volume_and_resistance():
    p0 = make_params().nominal()
    ext = [{"name": "line", "vol_mL": 1.1, "r_ref": 4.07e10}, {"name": "filter", "vol_mL": 0.6, "mixing": "mixed"}]
    p1 = make_params(line={"extension": ext}).nominal()
    l0, v_bag = _prepared(p0)
    l1, _ = _prepared(p1)
    # priming takes the extra 1.7 mL from the bag
    assert (l0.bag.volume - l1.bag.volume) / ML == pytest.approx(1.7, abs=1e-6)
    assert l1.set_liquid()["extension_elements"] / ML == pytest.approx(1.7)
    assert (l1.set_liquid()["total"] - l0.set_liquid()["total"]) / ML == pytest.approx(1.7, abs=1e-3)
    # what the set holds plus what is left in the bag is what was in the bag (the wall store is counted once)
    assert (l1.set_liquid()["total"] + l1.bag.volume) / ML == pytest.approx(v_bag / ML, abs=0.02)
    # same regulator gap: less flow with the extra resistance
    env = Env()
    for line in (l0, l1):
        line.reg.closed = False
        line.reg.set_gap(60e-6)
    assert 0.0 < l1.steady_flow(env) < l0.steady_flow(env)
    mu_ratio = l1.mu / 1.0e-3
    assert l1.r_extra_ref - l0.r_extra_ref == pytest.approx(4.07e10)
    assert mu_ratio > 0.5


def test_drug_balance_closes_with_extension_elements_and_the_drug_arrives_later():
    over = {"prime_with_drug": 0, "end_action": "clamp", "transport_mode": "plug", "set_error": 0.0,
            "check_interval_min": 0.0}
    ext = [{"name": "line", "vol_mL": 3.0}, {"name": "filter", "vol_mL": 1.0, "mixing": "mixed"}]
    r0 = run(make_params(overrides=over).nominal(), seed=1)
    r1 = run(make_params(overrides=over, line={"extension": ext}).nominal(), seed=1)
    for r in (r0, r1):
        assert r.balance["sum"] == pytest.approx(r.info["dose"], rel=1e-9)
    assert r0.balance["extension_elements"] == 0.0
    assert r1.balance["extension_elements"] > 0.0
    # the front of the drug needs about 4 mL more delivered volume to reach the cannula tip
    def v_at(r, frac):
        y = r.m_del / r.info["dose"]
        k = int((y >= frac).argmax())
        return float(r.v_del[k])
    assert 2.5 < v_at(r1, 0.02) - v_at(r0, 0.02) < 6.0
    assert r1.info["set_liquid_end_mL"]["extension_elements"] == pytest.approx(4.0)
    assert r1.summary()["delivered_fraction_end"] < r0.summary()["delivered_fraction_end"]


def test_liquid_left_in_the_set_at_the_end_is_reported():
    p = make_params(overrides={"end_action": "leave", "bag_has_air": 1}).nominal()
    r = run(p, seed=0)
    left = r.info["set_liquid_end_mL"]
    assert left["total"] == pytest.approx(sum(v for k, v in left.items() if k != "total"))
    tube_full = math.pi * (0.5e-3 * p["tube_id_mm"]) ** 2 * p["tube_len_m"] / ML
    assert r.info["mode_end"] == "held"
    assert left["chamber"] == 0.0 and 0.0 < left["tube"] < tube_full + 0.2


def test_an_override_written_as_an_entry_carries_its_own_label_and_source():
    entry = {"value": 2.70, "label": "measured", "source": "pin gauge, test"}
    ps = make_params(line={"set": "bd_42000_20gtt"}, overrides={"tube_id_mm": entry, "rate_mLh": 50})
    p = ps["tube_id_mm"]
    assert (p.value, p.label, p.source, p.unit, p.uncertain) == (2.70, "measured", "pin gauge, test", "mm", False)
    assert "own label" in p.origin and ps["rate_mLh"].label == "choice"
    ranged = dict(entry, dist={"type": "uniform", "low": 2.65, "high": 2.75})
    assert make_params(overrides={"tube_id_mm": ranged})["tube_id_mm"].uncertain
    for bad in ({"value": 2.7}, {"value": 2.7, "label": "measured"}, {"value": 2.7, "label": "sure", "source": "x"},
                {"value": 2.7, "label": "measured", "source": "x", "range": 1}):
        with pytest.raises(KeyError):
            make_params(overrides={"tube_id_mm": bad})


def test_a_registered_monitor_of_your_own_does_not_bring_the_pinch_valve():
    from infusionsim.devices import DEVICES, Device, DropRateController

    class MyMonitor(Device):
        pass

    class MyController(DropRateController):
        pass

    DEVICES["test_my_monitor"], DEVICES["test_my_controller"] = MyMonitor, MyController
    try:
        base = make_params().nominal()
        assert make_params(device={"type": "test_my_monitor"}).nominal() == base
        assert make_params(device={"type": "monitor"}).nominal() == base
        with_valve = make_params(device={"type": "drop_rate_controller"}).nominal()
        assert with_valve != base
        assert make_params(device={"type": "test_my_controller"}).nominal() == with_valve
        assert make_params(device={"type": "not_registered"}).nominal() == with_valve
    finally:
        del DEVICES["test_my_monitor"], DEVICES["test_my_controller"]


def test_a_ranking_from_few_runs_says_that_it_is_noise():
    from infusionsim.uq import format_ranking
    row = {"input": "a", "srrc2": 1.4, "sign": "+", "s1_binned": 0.3, "categorical": False, "r2_rank_regression": 1.0,
           "noise_floor_s1": 0.15, "n_runs": 48, "n_inputs": 43}
    assert "Only 48 runs for 43 sampled inputs" in format_ranking([row])
    assert "Only" not in format_ranking([dict(row, n_runs=1000)])


def _write(tmp_path, text):
    f = tmp_path / "case.yaml"
    f.write_text(text, encoding="utf-8")
    return f


def test_scenario_file_with_components_loads(tmp_path):
    sc = load_scenario(_write(tmp_path, yaml.safe_dump({
        "name": "adult", "line": {"set": "bd_42000_20gtt", "cannula": "bd_insyte_22g", "bag": "viaflex_500",
                                  "fluid": "dextrose_5", "extension": ["pe_line_100cm"]},
        "set": {"rate_mLh": 125}, "events": [{"name": "bag_lowered", "t_min": 30}]})))
    p = sc.params.nominal()
    assert p["bag_nominal_mL"] == 500.0 and p["line_elements"][0]["vol_mL"] == 1.1
    assert "Maiguy-Foinard" in sc.params["line_elements"].source
    assert len(sc.build_events()) == 1


@pytest.mark.parametrize("text, words", [
    ("sett: {rate_mLh: 25}\n", ["sett", "set"]),
    ("set: {rate_mlh: 25}\n", ["rate_mlh", "rate_mLh"]),
    ("line: {set: volumed}\n", ["volumed", "volumed_20gtt"]),
    ("device: {type: drop_controller}\n", ["drop_controller", "drop_rate_controller"]),
    ("events: [{name: cryin, t_min: 5}]\n", ["cryin", "crying"]),
    ("events: [{name: crying}]\n", ["t_min"]),
    ("events: [{name: crying, t_min: 5, size: 2}]\n", ["size", "magnitude"]),
    ("params: [params_bas]\n", ["params_bas"]),
    ("set: {tube_id_mm: {value: 2.7, label: measured}}\n", ["tube_id_mm", "source"]),
    ("monitors: [{type: dripito_v9}]\n", ["dripito_v9", "dripito_v1"]),
])
def test_scenario_errors_name_the_key_and_the_allowed_values(tmp_path, text, words):
    with pytest.raises(ScenarioError) as e:
        load_scenario(_write(tmp_path, text))
    for w in words:
        assert w in str(e.value), str(e.value)
