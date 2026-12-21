"""Transport of a dissolved drug through the volumes of an infusion line.

Three building blocks, all exactly mass conserving:

AnnularTube   laminar flow in a straight tube with radial diffusion, solved in two dimensions (axial, radial)
              on equal-area annuli. Reproduces Taylor dispersion at long residence times and pure convection at
              short ones (tests/test_transport.py). Optional plug mode and optional uptake by the tube wall.
MixedVolume   a well-mixed volume whose size may change (drip chamber pool, connector, filter, tube wall storage).
PlugFifo      a first-in first-out plug-flow volume (spike and drip tube).

Units: SI (m3, kg, s). Concentration is kg of drug per m3 of fluid.
"""
from __future__ import annotations

import math
from collections import deque

import numpy as np


def _van_leer(r: np.ndarray) -> np.ndarray:
    return (r + np.abs(r)) / (1.0 + np.abs(r))


class AnnularTube:
    """Laminar tube segment.

    The cross-section is divided into n_r annuli of equal area. Annulus i (0 at the axis) moves with the mean
    speed of its area in Poiseuille flow, u_i = 2 U (1 - (i + 0.5) / n_r). Neighbouring annuli exchange solute by
    radial diffusion. Axial advection uses a flux-limited second-order scheme (van Leer limiter). The inlet
    concentration is uniform over the cross-section; the outlet concentration is the flow-weighted mean.
    """

    def __init__(self, radius_m: float, length_m: float, diffusivity_m2_s: float, n_r: int = 12, n_x: int = 200,
                 c0: float = 0.0, name: str = "tube"):
        self.name = name
        self.a = float(radius_m)
        self.L = float(length_m)
        self.n_r = int(n_r)
        self.n_x = int(n_x)
        self.area = math.pi * self.a ** 2
        self.volume = self.area * self.L
        self.dx = self.L / self.n_x
        self.vcell = self.area * self.dx              # volume of one axial slice (all annuli)
        self.c = np.full((self.n_r, self.n_x), float(c0))
        self.plug = False                             # True: all annuli move with the mean speed
        self._w_lam = 2.0 * (1.0 - (np.arange(self.n_r) + 0.5) / self.n_r)
        self._w_plug = np.ones(self.n_r)
        self.set_diffusivity(diffusivity_m2_s)
        # wall uptake (off by default)
        self.k_wall = 0.0                             # m/s, mass transfer coefficient into the wall
        self.wall_capacity = math.inf                 # partition coefficient x wall volume per slice / slice volume
        self.m_wall = np.zeros(self.n_x)              # kg per axial slice

    # ------------------------------------------------------------------ set-up
    def set_diffusivity(self, d: float) -> None:
        """Radial exchange matrix K (1/s), dc/dt = -K c, and its eigen-decomposition for exact time integration."""
        self.D = float(d)
        n, a = self.n_r, self.a
        K = np.zeros((n, n))
        if n > 1 and d > 0:
            edges = a * np.sqrt(np.arange(n + 1) / n)
            rc = a * np.sqrt((np.arange(n) + 0.5) / n)
            area = self.area / n
            for i in range(n - 1):
                g = d * 2.0 * math.pi * edges[i + 1] / (rc[i + 1] - rc[i]) / area
                K[i, i] += g
                K[i, i + 1] -= g
                K[i + 1, i + 1] += g
                K[i + 1, i] -= g
        self._lam, self._vec = np.linalg.eigh(K)
        self._lam = np.clip(self._lam, 0.0, None)

    def set_wall_uptake(self, k_wall_m_s: float, capacity_ratio: float = math.inf) -> None:
        """Sorption sink at the wall: flux per wall area = k_wall * (c_outer - c_wall_equivalent).

        capacity_ratio is the amount the wall of one slice can hold at equilibrium with fluid concentration c,
        divided by the amount in the fluid of that slice (partition coefficient times wall to lumen volume ratio).
        """
        self.k_wall = float(k_wall_m_s)
        self.wall_capacity = float(capacity_ratio)

    # ------------------------------------------------------------------ state
    def fill(self, c: float) -> None:
        self.c[:] = c

    def mass(self) -> float:
        """Drug mass in the fluid of the segment."""
        return float(self.c.sum()) * self.vcell / self.n_r

    def mass_wall(self) -> float:
        return float(self.m_wall.sum())

    def mass_beyond(self, volume_from_inlet: float) -> float:
        """Drug mass in the part of the segment further than the given volume from the inlet (plug geometry)."""
        j = volume_from_inlet / self.vcell
        j0 = int(min(max(math.floor(j), 0), self.n_x))
        col = self.c.sum(axis=0) * self.vcell / self.n_r
        m = float(col[j0:].sum())
        if j0 < self.n_x:
            m -= float(col[j0]) * (j - j0)
        return max(m, 0.0)

    def mean_concentration(self) -> float:
        return float(self.c.mean())

    # ------------------------------------------------------------------ step
    def step(self, dv: float, dt: float, c_in: float) -> float:
        """Move the fluid on by volume dv (m3, >= 0) during time dt (s) with inlet concentration c_in.

        Returns the drug mass that left through the outlet. Radial diffusion and wall uptake act for dt even
        when dv is zero.
        """
        out = 0.0
        if dv > 0.0:
            w = self._w_plug if self.plug else self._w_lam
            nu_max = w[0] * dv / self.vcell
            n_sub = max(1, int(math.ceil(nu_max / 0.9)))
            nu = (w * (dv / n_sub) / self.vcell)[:, None]
            for _ in range(n_sub):
                c = self.c
                ce = np.empty((self.n_r, self.n_x + 3))
                ce[:, :2] = c_in
                ce[:, 2:-1] = c
                ce[:, -1] = c[:, -1]
                d = np.diff(ce, axis=1)
                dup, ddn = d[:, :-1], d[:, 1:]
                with np.errstate(divide="ignore", invalid="ignore"):
                    r = np.where(np.abs(ddn) > 1e-300, dup / np.where(ddn == 0.0, 1.0, ddn), 0.0)
                face = ce[:, 1:-1] + 0.5 * (1.0 - nu) * _van_leer(r) * ddn      # right faces of ce[1..n_x+1]
                face[:, 0] = c_in
                self.c = c - nu * (face[:, 1:] - face[:, :-1])
                out += float(np.sum(nu[:, 0] * face[:, -1])) * self.vcell / self.n_r
        if dt > 0.0:
            if self.D > 0.0 and self.n_r > 1:
                e = (self._vec * np.exp(-self._lam * dt)) @ self._vec.T
                self.c = e @ self.c
            if self.k_wall > 0.0:
                self._wall_step(dt)
        return out

    def _wall_step(self, dt: float) -> None:
        """Exchange between the outermost annulus and the wall, implicit in time, per axial slice."""
        v_ann = self.vcell / self.n_r                       # fluid volume of the outer annulus in one slice
        s_wall = 2.0 * math.pi * self.a * self.dx           # wall area of one slice
        c_o = self.c[-1]
        if math.isinf(self.wall_capacity):
            # irreversible first-order uptake: dc/dt = -(k S / V) c
            f = math.exp(-self.k_wall * s_wall / v_ann * dt)
            self.m_wall += c_o * v_ann * (1.0 - f)
            self.c[-1] = c_o * f
            return
        cap = self.wall_capacity * self.vcell               # m3 of fluid equivalent held by the wall of a slice
        # two-box exchange toward equilibrium c_o = m_wall / cap, rate k S (1/V_ann + 1/cap)
        rate = self.k_wall * s_wall * (1.0 / v_ann + 1.0 / cap)
        tot = c_o * v_ann + self.m_wall
        c_eq = tot / (v_ann + cap)
        c_new = c_eq + (c_o - c_eq) * math.exp(-rate * dt)
        self.m_wall = tot - c_new * v_ann
        self.c[-1] = c_new


class MixedVolume:
    """Well-mixed volume with drug mass m. The volume may change (inflow and outflow need not be equal)."""

    def __init__(self, volume_m3: float, c0: float = 0.0, name: str = "mixed"):
        self.name = name
        self.v = float(volume_m3)
        self.m = float(c0) * self.v

    @property
    def c(self) -> float:
        return self.m / self.v if self.v > 1e-18 else 0.0

    def mass(self) -> float:
        return self.m

    def step(self, dv_in: float, c_in: float, dv_out: float) -> float:
        """Add dv_in at concentration c_in, then remove dv_out of the mixture. Returns the mass removed.

        The outflow is integrated implicitly in the mixing (the removed fluid has the concentration after the
        inflow has mixed in), which is stable for any ratio of step volume to held volume.
        """
        self.m += dv_in * c_in
        self.v += dv_in
        if dv_out <= 0.0 or self.v <= 0.0:
            return 0.0
        dv_out = min(dv_out, self.v)
        m_out = self.m * dv_out / self.v
        self.m -= m_out
        self.v -= dv_out
        return m_out


class PlugFifo:
    """Plug-flow volume as a queue of parcels (volume, mass). Fixed total volume."""

    def __init__(self, volume_m3: float, c0: float = 0.0, name: str = "plug"):
        self.name = name
        self.volume = float(volume_m3)
        self.q: deque[list[float]] = deque()
        if self.volume > 0:
            self.q.append([self.volume, float(c0) * self.volume])

    def mass(self) -> float:
        return sum(p[1] for p in self.q)

    def fill(self, c: float) -> None:
        self.q.clear()
        if self.volume > 0:
            self.q.append([self.volume, c * self.volume])

    def replace_inlet(self, dv: float, m: float) -> None:
        """Replace the dv that entered last (inlet side) by a parcel of volume dv and mass m.

        Used when the part of the spike that had filled with air is refilled from a new bag. Any drug mass in the
        replaced part is kept in the new parcel, so mass is conserved.
        """
        need, m_old = dv, 0.0
        while need > 1e-21 and self.q:
            p = self.q[-1]
            if p[0] <= need * (1.0 + 1e-15):
                need -= p[0]
                m_old += p[1]
                self.q.pop()
            else:
                f = need / p[0]
                m_old += p[1] * f
                p[1] -= p[1] * f
                p[0] -= need
                need = 0.0
        self.q.append([dv, m + m_old])

    def step(self, dv: float, c_in: float) -> float:
        """Push dv in at c_in, return the mass pushed out at the other end."""
        if dv <= 0.0:
            return 0.0
        if self.volume <= 0.0:
            return dv * c_in
        last = self.q[-1] if self.q else None
        if last is not None and last[0] > 0 and abs(last[1] / last[0] - c_in) <= 1e-12 * max(abs(c_in), 1e-30):
            last[0] += dv
            last[1] += dv * c_in
        else:
            self.q.append([dv, dv * c_in])
        need, m_out = dv, 0.0
        while need > 0.0 and self.q:
            p = self.q[0]
            if p[0] <= need * (1.0 + 1e-15):
                need -= p[0]
                m_out += p[1]
                self.q.popleft()
            else:
                f = need / p[0]
                m_out += p[1] * f
                p[1] -= p[1] * f
                p[0] -= need
                need = 0.0
        return m_out
