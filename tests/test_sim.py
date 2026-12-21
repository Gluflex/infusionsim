"""Checks of the scenario runner, the virtual patient, the device interface and the uncertainty tools."""
import math

import numpy as np
import pytest

from infusionsim.devices import Command, Device, Observation
from infusionsim.params import ParamSet
from infusionsim.patient import Event, Patient, load_disturbances, make_event
from infusionsim.scenario import make_params
from infusionsim.sim import run
from infusionsim.uq import monte_carlo, rank_inputs

FAST = {"bag_nominal_mL": 20.0, "bag_overfill_mL": 2.0, "additive_mL": 0.0, "rate_mLh": 60.0, "tube_len_m": 1.0,
        "check_interval_min": 0.0}


def test_every_parameter_has_label_and_source():
    for name in ("params_base", "overlay_pinch_valve", "overlay_microdrip_60", "overlay_revb_set", "overlay_pump",
                 "overlay_load_cell"):
        ps = ParamSet.from_package(name)
        for p in ps:
            assert p.label in ("measured", "standard", "derived", "estimate", "choice")
            if p.label in ("measured", "standard", "derived"):
                assert p.source, p.name
            if p.label == "estimate":
                assert p.note or p.source, p.name


def test_disturbance_library_is_complete():
    lib = load_disturbances()
    for name in lib:
        ev = make_event(name, 10.0, lib)
        assert ev.label in ("measured", "standard", "derived", "estimate")
        assert ev.source
        assert ev.level(ev.t0 + ev.rise + 0.5 * ev.hold) == pytest.approx(1.0)
        assert ev.level(ev.t0 - 1.0) == 0.0


def test_patient_height_change_nearly_cancels_in_venous_pressure():
    base = dict(z_bag=1.7, z_site=0.8, z_heart=0.85, pvp_heart_mmHg=13.7)
    lowered = Patient(events=[Event("site_height", 0.0, -0.25, hold=100.0)], **base).env(50.0)
    rest = Patient(**base).env(50.0)
    # lowering the hand raises the venous pressure at the site by the blood column
    assert lowered.p_ven - rest.p_ven == pytest.approx(1055.0 * 9.80665 * 0.25, rel=1e-6)
    raised = Patient(events=[Event("site_height", 0.0, 0.6, hold=100.0)], **base).env(50.0)
    assert raised.p_ven == 0.0                 # vein collapsed: no cancellation any more


def test_run_balance_and_flush():
    for end, lo, hi in (("clamp", 0.3, 0.75), ("flush", 0.9, 1.0)):
        p = make_params(overrides=dict(FAST, end_action=end, flush_mL=20.0)).nominal()
        r = run(p, seed=2)
        assert r.balance["sum"] == pytest.approx(p["dose"], rel=1e-9)
        assert lo < r.m_del[-1] / p["dose"] <= hi
    assert r.info["flush_done"]


def test_controller_holds_the_drop_rate_and_clamp_does_not():
    dev = {"type": "drop_rate_controller"}
    over = dict(FAST, bag_nominal_mL=40.0, end_action="clamp")
    r_dev = run(make_params(overrides=over, device=dev).nominal(), device=dev, seed=3)
    r_clamp = run(make_params(overrides=over).nominal(), seed=3)
    t = 20 * 60.0
    n_dev = np.searchsorted(r_dev.drop_times, t)
    n_clamp = np.searchsorted(r_clamp.drop_times, t)
    target = 60.0 * 20 / 60.0 * 20            # drops in 20 min at 60 mL/h and 20 drops/mL
    assert n_dev == pytest.approx(target, rel=0.03)
    assert n_clamp < 0.85 * target


def test_custom_device_sees_only_drops_and_position():
    seen = []

    class Recorder(Device):
        def step(self, obs: Observation) -> Command:
            seen.append((obs.t, len(obs.drop_times), obs.valve_position_mm))
            return Command()

    p = make_params(overrides=dict(FAST, end_action="clamp")).nominal()
    r = run(p, device=Recorder(), seed=1, t_max_s=300.0)
    assert sum(n for _, n, _ in seen) == pytest.approx(len(r.drop_times), abs=2)
    assert all(not math.isnan(x) for _, _, x in seen)


def test_tilt_blinds_the_sensor_and_the_controller_alarms():
    dev = {"type": "drop_rate_controller"}
    p = make_params(overrides=dict(FAST, bag_nominal_mL=60.0, end_action="clamp"), device=dev).nominal()
    r = run(p, events=[make_event("chamber_tilted", 300.0)], device=dev, seed=1, t_max_s=1500.0)
    assert any(a == "no_flow" for _, a in r.alarms)


def test_infiltration_is_booked_separately():
    p = make_params(overrides=dict(FAST, end_action="clamp")).nominal()
    r = run(p, events=[make_event("infiltration", 300.0)], seed=1)
    assert r.balance["infiltrated_into_tissue"] > 0.0
    assert r.balance["sum"] == pytest.approx(p["dose"], rel=1e-9)


def test_monte_carlo_and_ranking_find_the_input_that_matters():
    ps = make_params(overrides=dict(FAST, end_action="clamp"))
    mc = monte_carlo(ps, n=24, seed=1, workers=1)
    assert mc.m_frac.shape[0] == 24
    rows = rank_inputs(mc, "frac_tubing", bins=4)
    assert len(rows) == len(mc.names)
    assert all(0.0 <= r["s1_binned"] <= 1.0 for r in rows)


def test_valve_commanded_shut_can_open_again():
    """Regression (review finding C1): a device that closes the valve by position must be able to reopen it."""

    class Dip(Device):
        def start(self, t, target_drops_per_min, valve_position_mm):
            self.x0 = valve_position_mm

        def step(self, obs: Observation) -> Command:
            return Command(valve_target_mm=1.05 if 300.0 <= obs.t < 310.0 else self.x0)

    dev = {"type": "drop_rate_controller"}
    p = make_params(overrides=dict(FAST, bag_nominal_mL=60.0, end_action="clamp"), device=dev).nominal()
    r = run(p, device=Dip(), seed=1, t_max_s=1200.0)
    assert r.at(1200.0, "v_del") - r.at(400.0, "v_del") > 5.0      # mL in 13 min at 60 mL/h, with creep


def test_controller_does_not_wind_up_during_a_partial_occlusion():
    dev = {"type": "drop_rate_controller"}
    p = make_params(overrides=dict(FAST, bag_nominal_mL=200.0, rate_mLh=25.0, end_action="clamp"), device=dev).nominal()
    ev = [Event("site_occlusion", 1200.0, 500.0, rise=5.0, hold=900.0, fall=5.0)]
    r = run(p, events=ev, device=dev, seed=1, t_max_s=3000.0)
    q60 = (np.interp(r.t + 60.0, r.t, r.v_del) - r.v_del) * 60.0
    assert q60[r.t > 1200.0].max() < 2.0 * 25.0


def test_flush_with_a_device_reaches_the_patient():
    dev = {"type": "drop_rate_controller"}
    p = make_params(overrides=dict(FAST, end_action="flush", flush_mL=25.0), device=dev).nominal()
    r = run(p, device=dev, seed=4)
    assert r.info["flush_done"]
    assert not r.info.get("still_running", False)
    assert r.m_del[-1] / p["dose"] > 0.93
    assert r.balance["sum"] == pytest.approx(p["dose"], rel=1e-9)
