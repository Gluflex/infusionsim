"""Gravity infusion line: hydraulics (lumped) and drug transport, from the bag to the cannula tip.

Chain in flow order:

    bag -> spike and drip tube -> pendant drop -> chamber pool -> tube segment 1 -> regulator
        -> tube segment 2 -> extension elements (optional) -> hub -> cannula -> vein

Extension elements (parameter line_elements, see components.py) are volumes in series with a linear resistance:
an extension line, a filter, a connector. They add their resistance downstream of the regulator and delay and
hold the drug; they have no wall compliance and no height of their own.

With a pump (attribute pump, see pump.py) the regulator is replaced by a flow source at the same place: the flow
between segment 1 and segment 2 is what the pump mechanism moves, and it is zero when the pump is stopped.

Hydraulic states: liquid volume in the drip chamber (stiff, closed air cushion), pressure downstream of the
regulator (elastic tube wall), creep states of the regulator, bag volume, pendant drop volume. The two stiff
states are integrated with the implicit Euler method (two-by-two Newton iteration per step).

The equations are written out in docs/model.md. Units inside this module: SI.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from .fluids import P_ATM, G, density, vapour_pressure, viscosity
from .transport import AnnularTube, MixedVolume, PlugFifo

ML = 1e-6            # m3 per mL
MLH = 1e-6 / 3600.0  # m3/s per mL/h
MU_REF = 1.0e-3      # Pa s, viscosity at which the reference resistances are stated
MU_AIR = 1.8e-5      # Pa s
INF = math.inf


@dataclass(slots=True)
class Env:
    """What the surroundings and the patient impose on the line at one instant."""
    z_bag: float = 1.6        # height of the bag outlet above the floor, m
    z_site: float = 0.8       # height of the cannula tip above the floor, m
    p_ven: float = 1800.0     # venous pressure at the cannula tip, Pa (gauge)
    occl_can: float = 1.0     # factor on the cannula resistance (inf = occluded at the site)
    kink: float = 0.0         # extra resistance in tube segment 2, Pa s/m3 (inf = kinked shut)
    temp_c: float = 25.0      # temperature of the room and of the fluid in the line
    tilt_deg: float = 0.0     # tilt of the drip chamber from the vertical
    to_tissue: bool = False   # True: the cannula has left the vein, what flows out goes into the tissue
    kink_up: float = 0.0      # extra resistance in tube segment 1, Pa s/m3 (inf = shut above the regulator or pump)
    hook_force: float = 0.0   # N, extra downward force on the hook that carries the bag (a pull on the line)
    swing_deg: float = 0.0    # amplitude of the pendulum motion of the hanging bag, degrees
    tube_off_hook: float = 0.0  # m of filled tube whose weight has been taken off the hook (lying on the bed)


class Bag:
    """Bag contents. Well mixed, or with an unmixed bottom layer that leaves first."""

    def __init__(self, volume: float, mass: float, layer_volume: float = 0.0, layer_mass: float = 0.0):
        self.v_layer = float(layer_volume)
        self.m_layer = float(layer_mass)
        self.v_bulk = float(volume) - self.v_layer
        self.m_bulk = float(mass) - self.m_layer

    @property
    def volume(self) -> float:
        return self.v_layer + self.v_bulk

    def mass(self) -> float:
        return self.m_layer + self.m_bulk

    def remove(self, dv: float) -> tuple[float, float]:
        """Take dv from the outlet. Returns (volume actually taken, drug mass taken)."""
        v_out = m_out = 0.0
        if self.v_layer > 0.0 and dv > 0.0:
            x = min(dv, self.v_layer)
            m = self.m_layer * x / self.v_layer
            self.v_layer -= x
            self.m_layer -= m
            v_out += x
            m_out += m
            dv -= x
        if self.v_bulk > 0.0 and dv > 0.0:
            x = min(dv, self.v_bulk)
            m = self.m_bulk * x / self.v_bulk
            self.v_bulk -= x
            self.m_bulk -= m
            v_out += x
            m_out += m
        return v_out, m_out


CREEP_TAUS = (60.0, 600.0, 6000.0, 60000.0)     # s: one creep term per decade of time (1, 10, 100, 1000 min)


class Regulator:
    """Squeezed tube section as a slit of width w, length lp and gap h, with creep of the gap.

    h = h_el - sum(s_k). h_el is the gap that the position of the roller or pincher would give without creep.
    Each creep state s_k relaxes towards a_k * h_el with the time constant tau_k (a Prony series, so the gap
    depends on the history of h_el and not only on the time since the last setting).
    """

    def __init__(self, w: float, lp: float, amplitudes, taus=CREEP_TAUS):
        self.w, self.lp = w, lp
        self.a = [float(x) for x in amplitudes]
        self.tau = [float(x) for x in taus]
        self.s = [0.0] * len(self.a)
        self.h_el = 0.0
        self.closed = True
        self._dt = None
        self._f = [0.0] * len(self.a)

    def gap(self) -> float:
        return 0.0 if self.closed else max(self.h_el - sum(self.s), 0.0)

    def advance(self, dt: float) -> None:
        if self.closed:
            return
        if dt != self._dt:
            self._dt = dt
            self._f = [1.0 - math.exp(-dt / tau) for tau in self.tau]
        h_el, a, s, f = self.h_el, self.a, self.s, self._f
        for k in range(len(s)):
            s[k] += (a[k] * h_el - s[k]) * f[k]

    def resistance(self, mu: float) -> float:
        h = self.gap()
        return INF if h <= 0.0 else 12.0 * mu * self.lp / (self.w * h ** 3)

    def gap_for_resistance(self, r: float, mu: float) -> float:
        return (12.0 * mu * self.lp / (self.w * r)) ** (1.0 / 3.0)

    def set_gap(self, h: float, reset_creep: float = 0.0) -> None:
        """Set the elastic gap so that the present gap equals h.

        reset_creep is the fraction of the creep so far that is forgotten when the roller moves (True or 1: the
        creep starts afresh, as for a new tube section under the roller; False or 0: the history is kept).
        """
        f = min(max(float(reset_creep), 0.0), 1.0)
        if f > 0.0:
            self.s = [x * (1.0 - f) for x in self.s]
        self.h_el = h + sum(self.s)
        self.closed = h <= 0.0


class GravityLine:
    """A primed gravity line. Call step(dt, env) repeatedly; read the public attributes for the state."""

    # ------------------------------------------------------------------ construction
    def __init__(self, p: dict, seed: int = 0):
        self.p = p
        self.rng = np.random.default_rng(seed)
        self.fluid = p.get("fluid", "saline_0_9")
        self.visc_rel = p.get("visc_rel", 1.0)
        self.t = 0.0
        self._temp = None
        self._set_temp(p["temp_c"])

        # geometry of the upper part
        self.l_spike = p["spike_len_m"]
        self.v_spike = p["spike_vol_mL"] * ML
        self.h_ch = p["chamber_len_m"]
        self.v_ch = p["chamber_vol_mL"] * ML
        self.a_ch = self.v_ch / self.h_ch
        self.r_drip_ref = p["r_drip_ref"]
        self.p_cap0 = p["p_cap_Pa"]
        self.p_cap_rip = p["p_cap_ripple_Pa"]
        self.bag_h_full = p["bag_fluid_height_m"]
        self.bag_has_air = bool(p["bag_has_air"])

        # tube
        self.tube_a = 0.5 * p["tube_id_mm"] * 1e-3
        self.tube_area = math.pi * self.tube_a ** 2
        self.tube_len = p["tube_len_m"]
        self.l1 = min(max(p["reg_pos_m"], 0.02), self.tube_len - 0.02)
        self.l2 = self.tube_len - self.l1
        c_len = p["tube_compliance_uL_kPa_m"] * 1e-9 / 1e3          # m3/Pa per m
        self.c1 = c_len * self.l1
        self.c2 = max(c_len * self.l2, 1e-15)
        self.r_extra_ref = p["r_set_extra_ref"]
        # extension elements in series between tube segment 2 and the hub: (name, transport volume)
        self.elements: list[tuple[str, MixedVolume | PlugFifo]] = []
        for e in p.get("line_elements") or ():
            v_e = float(e["vol_mL"]) * ML
            obj = (MixedVolume(max(v_e, 1e-12), name=e["name"]) if e.get("mixing", "plug") == "mixed"
                   else PlugFifo(v_e, name=e["name"]))
            self.elements.append((e["name"], obj))
            self.r_extra_ref += float(e.get("r_ref", 0.0))
        self.v_elements = sum(float(e["vol_mL"]) for e in p.get("line_elements") or ()) * ML

        # regulator
        cs = p.get("creep_scale", 1.0)      # one factor on all creep terms (they were calibrated as one amplitude)
        self.reg = Regulator(p["reg_width_mm"] * 1e-3, p["reg_len_mm"] * 1e-3,
                             (cs * p["creep_a_1min"], cs * p["creep_a_10min"], cs * p["creep_a_100min"],
                              cs * p["creep_a_1000min"]))
        self.pump = None                  # a pump.VolumetricPump replaces the regulator as the flow-setting element
        self.p_pump_in = 0.0              # Pa, pressure at the pump inlet in the last step
        self.m_discarded = 0.0            # drug in a bag that was taken down before it was empty
        self.pinch_c = p["pinch_c"]
        self.sigma = p["sigma_N_m"]

        # cannula
        self.can_a = 0.5 * p["can_id_mm"] * 1e-3
        self.can_len = p["can_len_mm"] * 1e-3
        self.can_k = p["can_k_quad"]
        self.v_can = math.pi * self.can_a ** 2 * self.can_len
        self.v_hub = p["hub_vol_mL"] * ML

        # drops
        self.v_drop_ref = p["drop_vol_uL"] * 1e-9
        self.drop_slope = p["drop_rate_slope"]
        self.drop_cv = p["drop_cv"]
        self.drop_tcoef = p["drop_temp_coeff"]
        self.drop_sigma_rel = p.get("sigma_rel", 1.0)
        self.v_pend = 0.0
        self.drop_times: list[float] = []
        self.drop_vols: list[float] = []

        # transport objects (filled by prime)
        d = p["drug_diffusivity_m2s"] * p["f_mix"]
        n_r = int(p.get("n_r", 12))
        dx = p.get("dx_m", 0.01)
        self.tube1 = AnnularTube(self.tube_a, self.l1, d, n_r=n_r, n_x=max(4, int(round(self.l1 / dx))), name="tube1")
        self.tube2 = AnnularTube(self.tube_a, self.l2, d, n_r=n_r, n_x=max(4, int(round(self.l2 / dx))), name="tube2")
        if p.get("wall_k_m_s", 0.0) > 0.0:
            cap = p.get("wall_capacity_ratio", INF)
            self.tube1.set_wall_uptake(p["wall_k_m_s"], cap)
            self.tube2.set_wall_uptake(p["wall_k_m_s"], cap)
        if p.get("transport_mode", "laminar") == "plug":
            self.tube1.plug = self.tube2.plug = True
        self.spike = PlugFifo(self.v_spike, name="spike")
        self.pool = MixedVolume(p["pool_vol_mL"] * ML, name="pool")
        self.store2 = MixedVolume(1e-12, name="wall_store")
        self.hub = MixedVolume(max(self.v_hub, 1e-12), name="hub")
        self.cannula = PlugFifo(self.v_can, name="cannula")
        self.bag = Bag(0.0, 0.0)
        self.v_bag = 0.0
        self.v_bag_ref = 1e-9

        # hydraulic state
        self.v_liq = p["pool_vol_mL"] * ML
        self.pv_ref = 0.0                 # n R T at the reference temperature t_ref
        self.t_ref = self._temp + 273.15
        self.p_b = 0.0
        self.mode = "run"                 # run | vented | drain | held
        self.s_front = 0.0                # position of the air front in the tube in drain mode, m from the chamber
        self.supply_air = 0.0             # volume of air that has entered the spike after the bag ran empty
        self.q_in = self.q_reg = self.q_can = 0.0
        self.p_ch = 0.0
        self.v_reflux = 0.0               # blood that has entered the line at the cannula, m3
        self.v_reflux_max = 0.0
        self.v_back = 0.0                 # liquid that has gone back through the regulator, m3
        self.v_del = 0.0                  # net volume through the cannula tip, m3
        self.v_dripped = 0.0              # volume that has left the drip tip (pendant drop growth), m3
        self.m_del = 0.0
        self.m_tissue = 0.0              # drug that left the cannula while it was outside the vein
        self.v_tissue = 0.0
        self._to_tissue = False
        self.m_waste = 0.0                # drug lost at priming
        self.dose = 0.0
        self.flooded = False
        self.n_not_converged = 0          # time steps in which the Newton iteration hit its limit
        self.t_bag_empty = None
        self._geom_key = None
        self._p1_old = None
        self._off2_old = None
        # transport accumulators
        self._acc_in = self._acc_air = self._acc_reg = self._acc_can = self._acc_dt = 0.0
        self.dt_transport = p.get("dt_transport_s", 5.0)
        self._next_drop_volume(0.0)

    # ------------------------------------------------------------------ properties
    def _set_temp(self, temp_c: float) -> None:
        self._temp = temp_c
        self.rho = density(self.fluid, temp_c)
        self.mu = viscosity(self.fluid, temp_c, self.visc_rel)
        self.rho_g = self.rho * G

    def _geometry(self, env: Env) -> None:
        """Heights that depend on the bag and site position. Tube path: two vertical legs (down, then up)."""
        key = (env.z_bag, env.z_site)
        if key == self._geom_key:
            return
        self._geom_key = key
        self.z_tip = env.z_bag - self.l_spike
        self.z_cb = self.z_tip - self.h_ch
        big_h = self.z_cb - env.z_site
        length = self.tube_len
        self.l_down = min(max(0.5 * (length + big_h), 0.0), length)
        self.z_reg = self._path_z(self.l1)
        self.z1m = self._path_mean(0.0, self.l1)
        self.z2m = self._path_mean(self.l1, length)

    def _path_z(self, s: float) -> float:
        return self.z_cb - s if s <= self.l_down else self.z_cb - self.l_down + (s - self.l_down)

    def _path_mean(self, s0: float, s1: float) -> float:
        n = 20
        return sum(self._path_z(s0 + (s1 - s0) * (i + 0.5) / n) for i in range(n)) / n

    def _next_drop_volume(self, q_in: float) -> None:
        f_rate = 1.0 + self.drop_slope * (q_in / MLH - 50.0) / 100.0
        f_temp = 1.0 + self.drop_tcoef * (self._temp - 22.0)
        f = min(max(f_rate * f_temp * self.drop_sigma_rel * (1.0 + self.drop_cv * self.rng.standard_normal()), 0.3), 2.0)
        self.v_drop_next = self.v_drop_ref * f

    def mean_drop_volume(self, q: float) -> float:
        """Expected drop volume at flow q (m3/s) and the present temperature."""
        return self.v_drop_ref * (1.0 + self.drop_slope * (q / MLH - 50.0) / 100.0) * (
            1.0 + self.drop_tcoef * (self._temp - 22.0)) * self.drop_sigma_rel

    # ------------------------------------------------------------------ preparation and handling
    def prepare(self, env: Env, bag_volume: float, dose: float, prime_with_drug: bool = True,
                prime_waste: float = 0.0, mix_fraction: float = 1.0, layer_volume: float = 0.0) -> None:
        """Fill the bag, prime the line and set the chamber air.

        bag_volume: liquid in the bag after the additive was injected (m3). dose: drug mass in it (any unit).
        prime_with_drug True: the line is primed from the bag that already holds the drug, and prime_waste (m3)
        of that solution is lost. False: the line was primed with the plain carrier before the drug was added.
        mix_fraction < 1: that fraction of the dose is mixed evenly, the rest sits in a bottom layer of
        layer_volume that leaves the bag first.
        """
        self._geometry(env)
        self.dose = dose
        self.p_b = env.p_ven + self.rho_g * (env.z_site - self.z_reg)
        self._off2_old = self.rho_g * (self.z_reg - self.z2m)
        v_s2 = max(self.c2 * (self.p_b + self._off2_old), 0.0) + 1e-9
        v_line = (self.v_spike + self.pool.v + self.tube1.volume + self.tube2.volume + self.v_elements + self.hub.v
                  + self.v_can + v_s2)
        if prime_with_drug:
            layer_m = (1.0 - mix_fraction) * dose if layer_volume > 0.0 else 0.0
            self.bag = Bag(bag_volume, dose, layer_volume if layer_m > 0.0 else 0.0, layer_m)
            v, m = self.bag.remove(v_line + prime_waste)
            c_line = m / v
            self.m_waste = c_line * prime_waste
        else:
            # carrier taken out before the additive went in; the dose is then in what is left
            v_left = bag_volume - v_line - prime_waste
            if v_left <= 0.0:
                raise ValueError(f"The bag ({bag_volume / ML:.1f} mL) holds less than the line needs for priming "
                                 f"({(v_line + prime_waste) / ML:.1f} mL). Use a larger bag or a smaller line.")
            layer_m = (1.0 - mix_fraction) * dose if layer_volume > 0.0 else 0.0
            self.bag = Bag(v_left, dose, layer_volume if layer_m > 0.0 else 0.0, layer_m)
            c_line = 0.0
        self.v_bag = self.bag.volume
        self.v_bag_ref = max(bag_volume, 1e-9)
        self.spike.fill(c_line)
        self.pool.m = c_line * self.pool.v
        self.tube1.fill(c_line)
        self.tube2.fill(c_line)
        for _, obj in self.elements:
            if isinstance(obj, PlugFifo):
                obj.fill(c_line)
            else:
                obj.m = c_line * obj.v
        self.hub.m = c_line * self.hub.v
        self.cannula.fill(c_line)
        # chamber air: static state with the regulator closed
        p_up = self.rho_g * self._h_up() - self.p_cap0
        self.p_ch = p_up
        self.pv_ref = (P_ATM + p_up - vapour_pressure(self._temp)) * (self.v_ch - self.v_liq)   # dry air only
        self.t_ref = self._temp + 273.15
        zp = self.z_cb + self.v_liq / self.a_ch
        self._p1_old = self.p_ch + self.rho_g * (zp - self.z1m)
        self.store2 = MixedVolume(v_s2, c0=c_line, name="wall_store")

    def new_bag(self, volume: float, dose: float = 0.0) -> None:
        """Hang a new bag on the same set (bag change or flush bag). The spike keeps its contents."""
        self.flush_transport()
        self.dose += dose
        self.m_discarded += self.bag.mass()
        self.bag = Bag(volume, dose)
        refill = min(self.supply_air, self.v_spike, volume)     # the emptied part of the spike fills from the new bag
        if refill > 0.0:
            v, m = self.bag.remove(refill)
            self.spike.replace_inlet(refill, m)
        self.v_bag = self.bag.volume
        self.v_bag_ref = max(volume, 1e-9)
        self.supply_air = 0.0
        self.t_bag_empty = None
        if self.mode == "vented":
            self.pv_ref = ((P_ATM - vapour_pressure(self._temp)) * (self.v_ch - self.v_liq) * self.t_ref
                           / (self._temp + 273.15))
            self.mode = "run"

    def _h_up(self) -> float:
        v = self.v_bag
        if v > 0.0:
            return self.l_spike + self.bag_h_full * min(v / self.v_bag_ref, 1.0)
        return self.l_spike * max(1.0 - self.supply_air / max(self.v_spike, 1e-12), 0.0)

    # ---- regulator handling
    def _resistances(self, env: Env) -> tuple[float, float, float, float]:
        s = self.mu / MU_REF
        r_d = self.r_drip_ref * s
        r_t1 = 8.0 * self.mu * self.l1 / (math.pi * self.tube_a ** 4) + env.kink_up
        r_t2 = 8.0 * self.mu * self.l2 / (math.pi * self.tube_a ** 4)
        r_can = 8.0 * self.mu * self.can_len / (math.pi * self.can_a ** 4)
        r_dn = r_t2 + self.r_extra_ref * s + env.kink + r_can * env.occl_can
        k = self.can_k * (env.occl_can if env.occl_can < INF else 1.0)
        return r_d, r_t1, r_dn, k

    def steady_flow(self, env: Env, r_reg: float | None = None) -> float:
        """Quasi-steady flow (m3/s) for the present state and a given regulator resistance."""
        self._geometry(env)
        r_d, r_t1, r_dn, k = self._resistances(env)
        if r_reg is None:
            r_reg = self.reg.resistance(self.mu)
        r = r_d + r_t1 + r_reg + r_dn
        if not r < INF:
            return 0.0
        dp = self.rho_g * self._h_up() - self.p_cap0 + self.rho_g * (self.z_cb + self.v_liq / self.a_ch - env.z_site) - env.p_ven
        if dp <= 0.0:
            return 0.0
        return 2.0 * dp / (r + math.sqrt(r * r + 4.0 * k * dp))

    def set_flow(self, q_target: float, env: Env, reset_creep: float = 0.0, only_if_reachable: bool = False) -> bool:
        """Move the regulator so that the quasi-steady flow equals q_target now. False if not reachable.

        If the target cannot be reached (for example the line is occluded), the regulator is opened fully,
        or left as it is when only_if_reachable is set.
        """
        self._geometry(env)
        if q_target <= 0.0:
            self.reg.closed = True
            return True
        r_d, r_t1, r_dn, k = self._resistances(env)
        dp = self.rho_g * self._h_up() - self.p_cap0 + self.rho_g * (self.z_cb + self.v_liq / self.a_ch - env.z_site) - env.p_ven
        r_reg = (dp - k * q_target ** 2) / q_target - (r_d + r_t1 + r_dn)
        ok = r_reg > 0.0 and r_reg < INF
        if not ok and only_if_reachable:
            return False
        h = self.reg.gap_for_resistance(r_reg, self.mu) if ok else 0.5 * self.tube_a
        self.reg.closed = False
        self.reg.set_gap(h, reset_creep)
        return ok

    def set_valve_position(self, x_mm: float, x_occ_mm: float) -> None:
        """Pinch valve: elastic gap from the pincher position (mm). Creep states are kept."""
        h_el = self.pinch_c * max(x_mm - x_occ_mm, 0.0) * 1e-3
        self.reg.h_el = h_el
        self.reg.closed = h_el <= 0.0

    def close(self) -> None:
        self.reg.closed = True

    def relieve(self, frac: float, env: Env) -> None:
        """A pump backs off after an occlusion alarm: the share frac of the stored pressure is taken back."""
        p_static = env.p_ven + self.rho_g * (env.z_site - self.z_reg)
        dp = frac * (self.p_b - p_static)
        if dp > 0.0:
            self.p_b -= dp
            self.v_liq += self.c2 * dp
            self._account(-self.c2 * dp, 0.0)

    # ------------------------------------------------------------------ time step
    def step(self, dt: float, env: Env) -> None:
        if env.to_tissue != self._to_tissue:
            self.flush_transport()
            self._to_tissue = env.to_tissue
        if env.temp_c != self._temp:
            self._set_temp(env.temp_c)
        self._geometry(env)
        self.reg.advance(dt)
        if self.mode == "drain" or self.mode == "held":
            self._step_drain(dt, env)
        else:
            self._step_run(dt, env)
        self.t += dt
        self._acc_dt += dt
        if self._acc_dt >= self.dt_transport - 1e-9:
            self.flush_transport()

    def _step_run(self, dt: float, env: Env) -> None:
        rho_g = self.rho_g
        r_d, r_t1, r_dn, k = self._resistances(env)
        r_up = r_t1 + self.reg.resistance(self.mu)
        vented = self.mode == "vented"
        supply = (self.v_bag > 0.0 or (self.bag_has_air and self.supply_air < self.v_spike)) and not vented
        p_cap = self.p_cap0 + self.p_cap_rip * (0.5 - min(self.v_pend / self.v_drop_next, 1.0))
        p_up = rho_g * self._h_up() - p_cap
        nrt = self.pv_ref * (self._temp + 273.15) / self.t_ref
        p_off = P_ATM - vapour_pressure(self._temp)      # the cushion is dry air plus saturated water vapour
        v_ch, a_ch = self.v_ch, self.a_ch
        z_cb, z_site, z_reg, p_ven = self.z_cb, env.z_site, self.z_reg, env.p_ven
        c1, c2 = self.c1, self.c2
        off2 = rho_g * (z_reg - self.z2m)
        v0, pb0, p1_0, off2_0 = self.v_liq, self.p_b, self._p1_old, self._off2_old
        open_up = r_up < INF
        open_dn = r_dn < INF
        q_fix = 0.0
        pump = self.pump
        if pump is not None:
            # the pump sets the flow between the two tube segments. Its mean flow and the pressure at its inlet
            # depend on each other through the loss in the tube above it and are solved together: the inlet
            # pressure is the mean over a pump cycle, which is also what the upstream alarm looks at.
            open_up = False
            if r_t1 < INF:
                p_stat = self.p_ch + rho_g * (z_cb + v0 / a_ch - z_reg)
                r_loss = min(r_t1, 1e15)
                q_hi = pump.rate(p_stat, pb0)
                q_m = q_hi
                if q_hi > 0.0 and abs(pump.rate(p_stat - r_loss * q_hi, pb0) - q_hi) > 1e-9 * q_hi:
                    q_lo = 0.0
                    for _ in range(40):
                        q_m = 0.5 * (q_lo + q_hi)
                        if pump.rate(p_stat - r_loss * q_m, pb0) > q_m:
                            q_lo = q_m
                        else:
                            q_hi = q_m
                    q_m = 0.5 * (q_lo + q_hi)
                p_in = p_stat - r_loss * q_m
            else:
                p_in = -P_ATM
            q_fix = pump.flow(dt, p_in, pb0)
            if not supply:
                q_fix = min(q_fix, max(v0 - 1e-8, 0.0) / dt)      # no more than what is left above the pump
            self.p_pump_in = p_in
        v, pb = v0, pb0
        q_in = q_reg = q_can = p_ch = p1 = 0.0
        for _ in range(40):
            if vented:
                p_ch, dpch = 0.0, 0.0
            else:
                va = v_ch - v
                p_ch = nrt / va - p_off
                dpch = nrt / (va * va)
            dzp = rho_g / a_ch
            if supply and p_up > p_ch:
                q_in = (p_up - p_ch) / r_d
                dqin = -dpch / r_d
            else:
                q_in, dqin = 0.0, 0.0
            p1 = p_ch + rho_g * (z_cb + v / a_ch - self.z1m)
            dp1 = dpch + dzp
            if open_up:
                q_reg = (p_ch + rho_g * (z_cb + v / a_ch - z_reg) - pb) / r_up
                dqr_v = dp1 / r_up
                dqr_p = -1.0 / r_up
            else:
                q_reg, dqr_v, dqr_p = q_fix, 0.0, 0.0
            if open_dn:
                e = pb + rho_g * (z_reg - z_site) - p_ven
                ae = abs(e)
                root = math.sqrt(r_dn * r_dn + 4.0 * k * ae)
                q_can = math.copysign(2.0 * ae / (r_dn + root), e)
                dqc = 1.0 / root
            else:
                q_can = dqc = 0.0
            f1 = (v - v0) + c1 * (p1 - p1_0) - dt * (q_in - q_reg)
            f2 = c2 * (pb + off2 - pb0 - off2_0) - dt * (q_reg - q_can)
            j11 = 1.0 + c1 * dp1 - dt * (dqin - dqr_v)
            j12 = dt * dqr_p
            j21 = -dt * dqr_v
            j22 = c2 - dt * (dqr_p - dqc)
            det = j11 * j22 - j12 * j21
            dv = (-f1 * j22 + f2 * j12) / det
            dpb = (-f2 * j11 + f1 * j21) / det
            v_new = v + dv
            if not vented and v_new > v_ch - 1e-9:
                v_new = 0.5 * (v + v_ch - 1e-9)
            if v_new < 0.0:
                v_new = 0.5 * v
            v, pb = v_new, pb + dpb
            if abs(dv) < 1e-16 and abs(dpb) < 1e-7:
                break
        else:
            self.n_not_converged += 1
        # the flows of the last evaluation belong to the state before the last (tiny) update: accept
        self.v_liq, self.p_b, self.p_ch = v, pb, p_ch
        self._p1_old = p_ch + rho_g * (z_cb + v / a_ch - self.z1m)
        self._off2_old = off2
        self.q_in, self.q_reg, self.q_can = q_in, q_reg, q_can
        self.flooded = (v_ch - v) < 0.25 * v_ch
        # supply bookkeeping
        dv_in = q_in * dt
        if dv_in > 0.0:
            take = min(dv_in, self.v_bag)
            self.v_bag -= take
            self._acc_in += take
            if dv_in > take:
                self.supply_air += dv_in - take
                self._acc_air += dv_in - take
            self.v_dripped += dv_in
            self.v_pend += dv_in
            while self.v_pend >= self.v_drop_next:
                over = self.v_pend - self.v_drop_next
                self.drop_times.append(self.t + dt * (1.0 - min(over / dv_in, 1.0)))
                self.drop_vols.append(self.v_drop_next)
                self.v_pend = over
                self._next_drop_volume(q_in)
        if self.v_bag <= 0.0:
            if self.t_bag_empty is None:
                self.t_bag_empty = self.t + dt
            if not vented and self.bag_has_air and self.supply_air >= self.v_spike:
                self.mode = "vented"
        self._account(q_reg * dt, q_can * dt)
        if vented and self.v_liq <= 2e-8:
            self.flush_transport()
            self.mode = "drain"
            self.s_front = 0.0
            self.tube1.plug = self.tube2.plug = True

    def _account(self, dv_reg: float, dv_can: float) -> None:
        """Signed volumes through the regulator and the cannula; only forward volume moves the drug."""
        if dv_reg < 0.0:
            self.v_back -= dv_reg
        else:
            pay = min(self.v_back, dv_reg)
            self.v_back -= pay
            self._acc_reg += dv_reg - pay
        self.v_del += dv_can
        if dv_can < 0.0:
            self.v_reflux -= dv_can
            if self.v_reflux > self.v_reflux_max:
                self.v_reflux_max = self.v_reflux
        else:
            pay = min(self.v_reflux, dv_can)
            self.v_reflux -= pay
            self._acc_can += dv_can - pay

    def _step_drain(self, dt: float, env: Env) -> None:
        """The bag and the chamber are empty: an air front moves down the tube. Quasi-steady, explicit."""
        self.q_in = 0.0
        self.p_ch = 0.0
        r_d, r_t1, r_dn, k = self._resistances(env)
        s = self.s_front
        z_f = self._path_z(s)
        dp = self.rho_g * (z_f - env.z_site) - env.p_ven
        r_reg = self.reg.resistance(self.mu)
        if s < self.l1:
            r = r_t1 * (1.0 - s / self.l1) + r_reg + r_dn
        else:
            # air has passed the regulator: the slit carries air, and only the liquid part of tube 2 resists
            r_t2 = 8.0 * self.mu * self.l2 / (math.pi * self.tube_a ** 4)
            r = r_reg * MU_AIR / self.mu + r_t2 * max(1.0 - (s - self.l1) / self.l2, 0.02) + (r_dn - r_t2)
        if self.pump is not None:
            # the pump draws the air front down to its air detector, then stops
            q = self.pump.flow(dt, 0.0, self.p_b) if (self.mode == "drain" and r_dn < INF) else 0.0
            if s + q * dt / self.tube_area >= self.l1:
                q = max(self.l1 - s, 0.0) * self.tube_area / dt
                self.pump.air = True
                self.mode = "held"
        elif self.mode == "held" or dp <= 0.0 or not r < INF:
            q = 0.0
            if dp <= 0.0:
                self.mode = "held"            # the column is balanced by the pressure at the site
        else:
            q = 2.0 * dp / (r + math.sqrt(r * r + 4.0 * k * dp))
            if q < 1e-3 * MLH:
                q = 0.0                       # the front creeps towards the static balance: call it stopped
                self.mode = "held"
        ds = q * dt / self.tube_area
        if self.pump is None and s < self.l1 <= s + ds:
            # the meniscus arrives at the slit: it passes only if the head exceeds the capillary entry pressure
            gap = self.reg.gap()
            p_entry = 2.0 * self.sigma / gap if gap > 0.0 else INF
            head_static = self.rho_g * (self.z_reg - env.z_site) - env.p_ven
            if head_static < p_entry:
                ds = self.l1 - s
                q = ds * self.tube_area / dt
                self.mode = "held"
        if s + ds >= self.tube_len:
            ds = max(self.tube_len - s, 0.0)
            q = ds * self.tube_area / dt
            self.mode = "held"
        self.s_front = s + ds
        self.q_reg = self.q_can = q
        self._account(q * dt, q * dt)

    # ------------------------------------------------------------------ transport
    def flush_transport(self) -> None:
        """Move the drug by the volumes accumulated since the last call."""
        dt = self._acc_dt
        dv_in, dv_air, dv_reg, dv_can = self._acc_in, self._acc_air, self._acc_reg, self._acc_can
        self._acc_in = self._acc_air = self._acc_reg = self._acc_can = self._acc_dt = 0.0
        draining = self.mode in ("drain", "held")
        # bag -> spike -> pool
        m = 0.0
        if dv_in > 0.0:
            v_taken, m_bag = self.bag.remove(dv_in)
            m += self.spike.step(dv_in, m_bag / dv_in)
        if dv_air > 0.0:
            m += self.spike.step(dv_air, 0.0)
        self.pool.m += m
        self.pool.v += dv_in + dv_air
        # pool -> tube 1 (volume through the regulator)
        if draining:
            m1 = self.tube1.step(dv_reg, dt, 0.0)
        else:
            m_pool = self.pool.step(0.0, 0.0, dv_reg)
            m1 = self.tube1.step(dv_reg, dt, m_pool / dv_reg if dv_reg > 0.0 else 0.0)
        # wall store -> tube 2 -> hub -> cannula (volume through the cannula)
        self.store2.m += m1
        self.store2.v += dv_reg
        m_s = self.store2.step(0.0, 0.0, dv_can)
        m2 = self.tube2.step(dv_can, dt, m_s / dv_can if dv_can > 0.0 else 0.0)
        for _, obj in self.elements:
            c_in = m2 / dv_can if dv_can > 0.0 else 0.0
            m2 = obj.step(dv_can, c_in) if isinstance(obj, PlugFifo) else obj.step(dv_can, c_in, dv_can)
        self.hub.m += m2
        self.hub.v += dv_can
        m_h = self.hub.step(0.0, 0.0, dv_can)
        m_out = self.cannula.step(dv_can, m_h / dv_can if dv_can > 0.0 else 0.0)
        if self._to_tissue:
            self.m_tissue += m_out
            self.v_tissue += dv_can
        else:
            self.m_del += m_out

    def balance(self) -> dict:
        """Where the drug is now. The values add up to the dose."""
        b = {
            "delivered": self.m_del,
            "infiltrated_into_tissue": self.m_tissue,
            "bag": self.bag.mass(),
            "spike_and_drip_tube": self.spike.mass(),
            "chamber_pool": self.pool.mass(),
            "tubing": self.tube1.mass() + self.tube2.mass() + self.store2.mass(),
            "extension_elements": sum(obj.mass() for _, obj in self.elements),
            "hub_and_cannula": self.hub.mass() + self.cannula.mass(),
            "sorbed_to_wall": self.tube1.mass_wall() + self.tube2.mass_wall(),
            "priming_waste": self.m_waste,
        }
        # always present, so that every run of a Monte Carlo set has the same result keys
        b["left_in_replaced_bag"] = self.m_discarded
        b["sum"] = sum(b.values())
        return b

    def set_liquid(self) -> dict:
        """Liquid held by the set now, in m3, by place: what would have to be drained or flushed.

        While the line is full the tube is full. Once the bag and the chamber are empty (modes drain and held)
        the tube holds liquid only below the air front. The elastic store of the tube wall is counted with the
        tube. The bag is not part of the set.
        """
        draining = self.mode in ("drain", "held")
        tube = self.tube_area * (self.tube_len - self.s_front if draining else self.tube_len)
        store = 0.0 if self._p1_old is None else self.c1 * self._p1_old + self.c2 * (self.p_b + self._off2_old)
        out = {"spike_and_drip_tube": max(self.v_spike - self.supply_air, 0.0),
               "chamber": 0.0 if draining else self.v_liq,
               "tube": tube + max(store, 0.0),
               "extension_elements": self.v_elements,
               "hub_and_cannula": self.v_hub + self.v_can}
        out["total"] = sum(out.values())
        return out

    def liquid_volume(self) -> float:
        """All liquid in the system plus the net delivered volume (constant if volume is conserved).

        Valid while the line is full (modes run and vented); the tube contents are not counted, so it is not a
        conservation check once the air front is in the tube (modes drain and held).
        """
        v_s1 = self.c1 * self._p1_old
        v_s2 = self.c2 * (self.p_b + self._off2_old)
        return self.v_bag + (self.v_spike - self.supply_air) + self.v_liq + v_s1 + v_s2 + self.v_del
