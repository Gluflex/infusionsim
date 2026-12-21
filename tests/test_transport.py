"""Verification of the transport building blocks against analytic results."""
import math

import numpy as np
import pytest

from infusionsim.transport import AnnularTube, MixedVolume, PlugFifo

A_RADIUS = 1.5e-3
LENGTH = 1.8


def step_response(tube: AnnularTube, q: float, t_end: float, courant: float = 0.8):
    dt = courant * tube.dx / (2 * q / tube.area)
    ts, cout = [], []
    t = 0.0
    while t < t_end:
        m = tube.step(q * dt, dt, 1.0)
        t += dt
        ts.append(t)
        cout.append(m / (q * dt))
    return np.array(ts), np.array(cout), dt


def test_taylor_coefficient_of_the_discrete_model():
    """Long-time axial dispersion of the annulus model equals a^2 U^2 / (48 D) within 1 % for n_r >= 8."""
    d, u = 5e-10, 1e-3
    for n_r in (8, 12, 16):
        tube = AnnularTube(A_RADIUS, LENGTH, d, n_r=n_r, n_x=10)
        # K from the eigen-decomposition; effective dispersion = u~^T K^+ u~ / n_r
        k = (tube._vec * tube._lam) @ tube._vec.T
        ut = (tube._w_lam - 1.0) * u
        d_eff = float(ut @ (np.linalg.pinv(k) @ ut)) / n_r
        exact = A_RADIUS ** 2 * u ** 2 / (48 * d)
        assert d_eff == pytest.approx(exact, rel=0.01)


def test_pure_convection_step_response():
    """Without diffusion the outlet mixing-cup concentration after a step is 1 - (t0 / 2t)^2 for t > t0 / 2."""
    q = 100e-9 / 3.6
    tube = AnnularTube(A_RADIUS, LENGTH, 0.0, n_r=24, n_x=600)
    t0 = tube.volume / q
    ts, co, _ = step_response(tube, q, 3 * t0)
    exact = np.where(ts > t0 / 2, 1 - (t0 / (2 * ts)) ** 2, 0.0)
    assert np.sqrt(np.mean((co - exact) ** 2)) < 0.01
    assert np.max(np.abs(co - exact)) < 0.03


def test_taylor_regime_step_response():
    """At long residence time the step response is the error-function front of Taylor dispersion."""
    d = 5e-9                                   # large D so that D L / (U a^2) = 8
    q = 5e-9 / 3.6 * 1.0                       # 5 mL/h
    tube = AnnularTube(A_RADIUS, LENGTH, d, n_r=12, n_x=300)
    u = q / tube.area
    assert d * LENGTH / (u * A_RADIUS ** 2) > 5
    t0 = tube.volume / q
    ts, co, _ = step_response(tube, q, 2.0 * t0)
    k_eff = d + A_RADIUS ** 2 * u ** 2 / (48 * d)
    from scipy.special import erfc
    exact = 0.5 * erfc((LENGTH - u * ts) / np.sqrt(4 * k_eff * ts))
    assert np.max(np.abs(co - exact)) < 0.03


def test_mass_is_conserved_exactly():
    tube = AnnularTube(A_RADIUS, LENGTH, 5e-10, n_r=12, n_x=100)
    rng = np.random.default_rng(1)
    m_in = m_out = 0.0
    for _ in range(500):
        dv = float(rng.uniform(0, 3)) * tube.vcell       # includes steps that need sub-cycling
        c_in = float(rng.uniform(0, 2))
        m_in += dv * c_in
        m_out += tube.step(dv, 1.0, c_in)
    assert tube.mass() + m_out == pytest.approx(m_in, rel=1e-10)
    assert tube.c.min() > -1e-9


def test_wall_uptake_conserves_mass():
    tube = AnnularTube(A_RADIUS, 1.0, 5e-10, n_r=8, n_x=50, c0=1.0)
    tube.set_wall_uptake(1e-6, capacity_ratio=2.0)
    m0 = tube.mass()
    out = 0.0
    for _ in range(200):
        out += tube.step(0.2 * tube.vcell, 5.0, 1.0)
    m_in = 200 * 0.2 * tube.vcell * 1.0
    assert tube.mass() + tube.mass_wall() + out == pytest.approx(m0 + m_in, rel=1e-10)
    assert tube.mass_wall() > 0


def test_plug_mode_moves_a_sharp_front():
    tube = AnnularTube(A_RADIUS, 1.0, 0.0, n_r=4, n_x=200)
    tube.plug = True
    out = 0.0
    for _ in range(100):                                   # push half the volume
        out += tube.step(tube.volume / 200, 1.0, 1.0)
    assert out == pytest.approx(0.0, abs=1e-12)
    assert tube.mass() == pytest.approx(0.5 * tube.volume, rel=1e-9)
    assert tube.mass_beyond(0.6 * tube.volume) < 1e-6 * tube.volume


def test_mixed_volume_washout():
    v = MixedVolume(4e-6, c0=1.0)
    q, dt = 20e-9 / 3.6, 1.0
    for _ in range(720):
        v.step(q * dt, 0.0, q * dt)
    # implicit Euler of exp(-t q / V): t q / V = 1 after 720 s
    assert v.c == pytest.approx(math.exp(-1.0), rel=0.01)


def test_plug_fifo_delay_and_mass():
    p = PlugFifo(1e-6, c0=0.0)
    out = [p.step(0.1e-6, 1.0) for _ in range(15)]
    assert sum(out[:10]) == pytest.approx(0.0, abs=1e-18)
    assert out[10] == pytest.approx(0.1e-6)
    assert p.mass() + sum(out) == pytest.approx(1.5e-6)
