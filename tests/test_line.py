"""Checks of the line model: conservation, steady state, creep, end of bag."""
import math

import pytest

from infusionsim.line import ML, MLH, Env, GravityLine, Regulator
from infusionsim.scenario import make_params


@pytest.fixture()
def p():
    return make_params().nominal()


def make_line(p, rate=25.0, seed=1, **prep):
    env = Env(z_bag=p["z_bag_m"], z_site=p["z_site_m"], p_ven=13.7 * 133.322, temp_c=p["temp_c"])
    line = GravityLine(p, seed=seed)
    kw = dict(bag_volume=115 * ML, dose=200.0, prime_with_drug=True, prime_waste=1 * ML)
    kw.update(prep)
    line.prepare(env, **kw)
    line.set_flow(rate * MLH, env, reset_creep=True)
    return line, env


def test_set_flow_gives_the_target_as_steady_flow(p):
    line, env = make_line(p, 25.0)
    assert line.steady_flow(env) / MLH == pytest.approx(25.0, rel=1e-9)
    for _ in range(300):
        line.step(0.02, env)
    # after 6 s the dynamic model is at the quasi-steady flow (minus a little creep)
    assert line.q_can / MLH == pytest.approx(line.steady_flow(env) / MLH, rel=0.01)


def test_drug_mass_and_liquid_volume_are_conserved(p):
    line, env = make_line(p, 60.0)
    v0 = line.liquid_volume()
    for i in range(36000):                     # 1 h
        if i == 9000:
            env.p_ven += 4000.0                # step of venous pressure
        if i == 18000:
            env.z_site += 0.3                  # arm raised
        line.step(0.1, env)
    line.flush_transport()
    b = line.balance()
    assert b["sum"] == pytest.approx(200.0, rel=1e-9)
    assert line.liquid_volume() == pytest.approx(v0, abs=2e-9)      # within 2 microlitres


def test_dripped_volume_equals_sum_of_drops_plus_pendant(p):
    line, env = make_line(p, 100.0)
    for _ in range(6000):
        line.step(0.1, env)
    assert sum(line.drop_vols) + line.v_pend == pytest.approx(line.v_dripped, rel=1e-9)
    # volume through the cannula differs from the dripped volume only by the storage in chamber and tube wall
    assert abs(line.v_del - line.v_dripped) < 0.3 * ML


def test_flow_at_fixed_clamp_falls_with_the_cube_of_the_gap(p):
    line, env = make_line(p, 100.0)
    for _ in range(3000):                      # 5 min
        line.step(0.1, env)
    g = line.reg.gap() / line.reg.h_el
    a = [p[k] for k in ("creep_a_1min", "creep_a_10min", "creep_a_100min", "creep_a_1000min")]
    expect = 1.0 - sum(ak * (1 - math.exp(-300.0 / tk)) for ak, tk in zip(a, (60.0, 600.0, 6000.0, 60000.0)))
    assert g == pytest.approx(expect, rel=1e-6)
    assert line.q_can / (100.0 * MLH) == pytest.approx(g ** 3, rel=0.02)


def test_regulator_creep_depends_on_history():
    r = Regulator(4.7e-3, 3e-3, (0.05, 0.05, 0.05, 0.05))
    r.set_gap(20e-6, reset_creep=True)
    for _ in range(900):
        r.advance(1.0)
    g15 = r.gap()
    assert g15 < 20e-6
    r.set_gap(20e-6)                           # reset without forgetting the creep so far
    for _ in range(900):
        r.advance(1.0)
    assert 20e-6 > r.gap() > g15               # the second 15 min lose less than the first


def test_end_of_bag_with_air_drains_and_holds(p):
    p = dict(p, bag_has_air=1)
    line, env = make_line(p, 250.0, bag_volume=40 * ML)
    while line.mode != "held" and line.t < 3 * 3600:
        line.step(0.1, env)
    line.flush_transport()
    assert line.mode == "held"
    assert line.balance()["sum"] == pytest.approx(200.0, rel=1e-9)
    assert 0.0 < line.s_front <= line.tube_len


def test_bag_without_air_keeps_the_line_full(p):
    p = dict(p, bag_has_air=0)
    line, env = make_line(p, 250.0, bag_volume=40 * ML)
    for _ in range(36000):
        line.step(0.1, env)
    assert line.mode == "run"
    assert line.q_can == pytest.approx(0.0, abs=1e-12)
    assert line.v_liq > 0.5 * p["pool_vol_mL"] * ML


def test_venous_pressure_above_the_head_gives_reflux_not_delivery(p):
    line, env = make_line(p, 25.0)
    for _ in range(600):
        line.step(0.1, env)
    v_before = line.v_del
    env.p_ven = 140 * 133.322                  # cuff pressure, far above the gravity head
    for _ in range(150):
        line.step(0.1, env)
    assert line.v_reflux > 0.0
    assert line.v_del < v_before
    env.p_ven = 13.7 * 133.322
    for _ in range(3000):
        line.step(0.1, env)
    assert line.v_reflux == pytest.approx(0.0, abs=1e-15)
    line.flush_transport()
    assert line.balance()["sum"] == pytest.approx(200.0, rel=1e-9)


def test_warming_expands_the_chamber_air(p):
    line, env = make_line(p, 25.0)
    for _ in range(600):
        line.step(0.1, env)
    v_cold = line.v_liq
    env.temp_c += 5.0
    for _ in range(600):
        line.step(0.1, env)
    air = line.v_ch - v_cold
    dv = v_cold - line.v_liq
    # dry air expands by 5/300; with water vapour the pool falls by more than that
    assert dv > air * 5.0 / 300.0 * 0.9
    assert dv < air * 5.0 / 300.0 * 2.0


def test_bag_change_creates_no_liquid(p):
    """Regression (review finding m4): the emptied part of the spike is refilled from the new bag."""
    p = dict(p, bag_has_air=1)
    line, env = make_line(p, 250.0, bag_volume=40 * ML)
    while line.supply_air < 0.5 * line.v_spike and line.t < 3600:
        line.step(0.1, env)
    assert line.mode == "run" and line.supply_air > 0.0
    v0 = line.liquid_volume()
    line.new_bag(20 * ML, 0.0)
    assert line.liquid_volume() == pytest.approx(v0 + 20 * ML, abs=1e-12)
    for _ in range(600):
        line.step(0.1, env)
    line.flush_transport()
    assert line.liquid_volume() == pytest.approx(v0 + 20 * ML, abs=2e-9)
    assert line.balance()["sum"] == pytest.approx(200.0, rel=1e-9)


def test_drain_ends_in_held_when_the_column_is_balanced(p):
    """Regression (review finding m2): the air front stops instead of creeping for ever."""
    p = dict(p, bag_has_air=1, sigma_N_m=0.0, reg_pos_m=1.9)     # no capillary stop, regulator near the site
    line, env = make_line(p, 250.0, bag_volume=40 * ML)
    while line.mode != "held" and line.t < 6 * 3600:
        line.step(0.1, env)
    assert line.mode == "held"
    assert line.q_can == 0.0
