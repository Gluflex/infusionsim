"""Run the Dripito v3 firmware (PC build, fw_sim.dll) in the v3 bench loop against GravityLine and Patient.

    from infusionsim.scenario import make_params
    from infusionsim.adapters.dripito_v3 import run_firmware
    p = make_params(device={"type": "drop_rate_controller"}).nominal()
    result = run_firmware(p, events=[], seed=1, duration_s=1800)     # infusionsim.sim.Result

What it keeps and what it replaces
    The v3 bench runner (dripito_bench.runner.run and World.tick) drives the firmware DLL in 10 ms ticks with its
    own models: optics and photodiode front end (bench\\optics\\model.py, bench\\circuit\\reduced.py), valve servo,
    motor, screw and force-limit spring (valve.py), safety hardware, power, accelerometer, and the bench operator
    that starts the infusion through the buttons (ui_operator.py). All of that is kept as it is.
    Replaced: the hydraulic layer (World.hyd, dripito_bench.hydraulics.Hydraulics) by LineHydraulics below, which
    has the same attribute surface and is backed by infusionsim.line.GravityLine and infusionsim.patient.Patient;
    and the drop former in World.drops_tick (optics.drops_from_inflow on the bench inflow) by the drop times and
    volumes that GravityLine produces.

        firmware -> bench valve servo and mechanics -> pincher distance p_mm -> GravityLine.set_valve_position
        GravityLine drops (time, volume) -> bench optics photocurrents -> front end ADC samples -> firmware
        Patient events (heights, venous pressure, site occlusion, kink, temperature, tilt) -> GravityLine Env

How it is wired
    A subclass of runner.World replaces World.hyd after the bench has built it and overrides World.drops_tick.
    While run_firmware runs, the name runner.World in the imported bench module points to a factory for that
    subclass, so runner.run (start-up, log parsing, post-processing) is the bench's own code. The name is restored
    afterwards. Nothing in the v3 folder is changed.

Read-only protection of the v3 folder (all in this process, nothing written there)
    sys.dont_write_bytecode and PYTHONDONTWRITEBYTECODE are set before the bench is imported; an audit hook
    (sys.addaudithook) refuses any file write, create, rename or delete under the v3 folder; the optics model's
    ray-trace cache (bench\\optics\\cache) is copied to the output folder and the model is pointed there; the DLL is
    copied into the output folder and tempfile.tempdir points into it while the bench loads its private DLL copy;
    every bench output (log.txt, trace.csv, result.json, overview.png) is written into out_dir.

Research tool. Nothing here is fit for clinical dosing decisions.
"""
from __future__ import annotations

import dataclasses
import hashlib
import importlib
import json
import math
import os
import shutil
import sys
import tempfile
import time
from collections.abc import Iterable
from pathlib import Path
from types import SimpleNamespace

import numpy as np

from ..fluids import MMHG
from ..line import ML, MLH, Bag, Env, GravityLine
from ..patient import Event, Patient
from ..sim import Result

# The Dripito v3 bench is unpublished (held by the author of Dripito). Set the environment variable
# DRIPITO_V3_BENCH to the bench folder of a v3 checkout; without it the adapter reports the bench as absent.
DEFAULT_BENCH = Path(os.environ.get("DRIPITO_V3_BENCH") or "DRIPITO_V3_BENCH_not_set")
DEFAULT_OUT = Path(__file__).resolve().parents[3] / "out" / "dripito_v3"
# Folders that are never written, in addition to the v3 checkout that holds bench_dir (bench_dir.parent).
# More such folders can be named in DRIPITO_READ_ONLY_ROOTS (separated by os.pathsep); each is protected
# when it contains bench_dir.
READ_ONLY_ROOTS = tuple(Path(x) for x in os.environ.get("DRIPITO_READ_ONLY_ROOTS", "").split(os.pathsep) if x)
# DLL search order when no dll is given. bench\build\fw_sim.dll first (the named PC build); a candidate is used
# only if the bench's own wrapper (fwsim.FwSim) loads it, which checks the HAL major version, the exported
# functions and the struct layout. Then the bench's archived core builds, newest first.
DLL_NAMES = ("fw_sim.dll",)
DLL_GLOB = "fw_sim_core_*.dll"
TICK_S = 0.010
_ENV_FIELDS = tuple(f.name for f in dataclasses.fields(Env))


class AdapterUnavailable(RuntimeError):
    """The v3 bench or a loadable firmware DLL is missing; the message says exactly what."""


# ------------------------------------------------------------------------------------------------ write guard
_PROTECTED: list[str] = []
_GUARD_ON = False
_WRITE_FLAGS = os.O_WRONLY | os.O_RDWR | os.O_APPEND | os.O_CREAT | os.O_TRUNC
_PATH_EVENTS = {"os.mkdir": (0,), "os.remove": (0,), "os.rmdir": (0,), "os.rename": (0, 1), "os.replace": (0, 1),
                "os.truncate": (0,), "os.chmod": (0,), "os.utime": (0,), "os.link": (0, 1), "os.symlink": (1,),
                "shutil.copyfile": (1,), "shutil.copymode": (1,), "shutil.copystat": (1,), "shutil.copytree": (1,),
                "shutil.rmtree": (0,), "shutil.move": (0, 1), "os.chflags": (0,)}


def _norm(path) -> str | None:
    if isinstance(path, int) or path is None:
        return None
    if isinstance(path, bytes):
        path = os.fsdecode(path)
    try:
        return os.path.normcase(os.path.abspath(os.fspath(path)))
    except (TypeError, ValueError):
        return None


def _protected(path) -> bool:
    n = _norm(path)
    if n is None:
        return False
    return any(n == r or n.startswith(r + os.sep) for r in _PROTECTED)


def _audit(event: str, args) -> None:
    if event == "open":
        path, mode, flags = (tuple(args) + (None, None, None))[:3]
        if mode is not None:
            writing = any(c in str(mode) for c in "wax+")
        else:
            writing = bool((flags or 0) & _WRITE_FLAGS)
        if writing and _protected(path):
            raise PermissionError(f"infusionsim dripito_v3 adapter: write refused in read-only folder: {path}")
    elif event in _PATH_EVENTS:
        for i in _PATH_EVENTS[event]:
            if i < len(args) and _protected(args[i]):
                raise PermissionError(f"infusionsim dripito_v3 adapter: {event} refused in read-only folder: {args[i]}")


def protect(root: str | os.PathLike) -> None:
    """Refuse every file write, create, rename or delete under root in this process (cannot be undone)."""
    global _GUARD_ON
    n = _norm(root)
    if n and n not in _PROTECTED:
        _PROTECTED.append(n)
    if not _GUARD_ON:
        sys.addaudithook(_audit)
        _GUARD_ON = True


def protected_roots() -> list[str]:
    return list(_PROTECTED)


# ------------------------------------------------------------------------------------------------ bench access
def bench_status(bench_dir: str | os.PathLike = DEFAULT_BENCH) -> dict:
    """What is present: {'bench': bool, 'missing': [...], 'dll_candidates': [paths]} (no DLL is loaded)."""
    b = Path(bench_dir)
    need = [b / "dripito_bench" / n for n in ("runner.py", "fwsim.py", "scenario.py", "valve.py", "report.py")]
    missing = [str(x) for x in need if not x.exists()]
    cands = [b / "build" / n for n in DLL_NAMES if (b / "build" / n).exists()]
    cands += sorted((b / "build").glob(DLL_GLOB), key=lambda q: q.stat().st_mtime, reverse=True) if (b / "build").exists() else []
    if not cands:
        missing.append(str(b / "build" / "fw_sim.dll") + " (or any " + DLL_GLOB + ")")
    return {"bench": not missing, "missing": missing, "dll_candidates": [str(c) for c in cands]}


def _guard_roots(bench_dir: Path) -> list[Path]:
    roots = [bench_dir.parent]
    for r in READ_ONLY_ROOTS:
        try:
            bench_dir.relative_to(r.resolve())
            roots.append(r.resolve())
        except ValueError:
            pass
    return roots


def _import_bench(bench_dir: Path) -> SimpleNamespace:
    """Import dripito_bench from bench_dir without writing bytecode (the write guard is already on)."""
    sys.dont_write_bytecode = True
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    sb = str(bench_dir)
    if sb not in sys.path:
        sys.path.insert(0, sb)
    loaded = sys.modules.get("dripito_bench")
    if loaded is not None and Path(loaded.__file__).resolve().parent.parent != bench_dir:
        raise AdapterUnavailable(f"another dripito_bench is already imported from {loaded.__file__}")
    mods = {n: importlib.import_module(f"dripito_bench.{n}")
            for n in ("runner", "scenario", "report", "fwsim", "interfaces", "ui_operator")}
    return SimpleNamespace(**mods)


def _sha256(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _select_dll(bench_dir: Path, out_dir: Path, dll, fwsim) -> tuple[Path, dict]:
    """Copy the DLL into out_dir and check that the bench wrapper loads it. Returns (copy, info)."""
    dll_dir = out_dir / "dll"
    dll_dir.mkdir(parents=True, exist_ok=True)
    cands = [Path(dll)] if dll else [Path(c) for c in bench_status(bench_dir)["dll_candidates"]]
    tried = []
    for src in cands:
        if not src.exists():
            tried.append((str(src), "missing"))
            continue
        sha = _sha256(src)
        dst = dll_dir / f"{src.stem}_{sha[:12]}{src.suffix}"
        if not dst.exists() or _sha256(dst) != sha:
            shutil.copyfile(src, dst)
        try:
            fw = fwsim.FwSim(dst)
            kind, api = fw.app_kind, fw.api_version
            fw.close()
        except Exception as e:                       # noqa: BLE001 - report every reason
            tried.append((str(src), f"{type(e).__name__}: {e}"[:300]))
            continue
        return dst, {"dll_source": str(src), "dll_copy": str(dst), "dll_sha256": sha, "app_kind": kind,
                     "hal_api": api, "dll_rejected": tried}
    raise AdapterUnavailable("no firmware DLL that the bench wrapper (dripito_bench.fwsim.FwSim) loads: "
                             + "; ".join(f"{s}: {why}" for s, why in tried))


# ------------------------------------------------------------------------------------------------ hydraulics
class LineHydraulics:
    """The attribute surface of dripito_bench.hydraulics.Hydraulics that runner.World and ui_operator use, backed
    by GravityLine and Patient.

    Used by the bench (all SI): step(dt, p_mm), q_in, q_out, delivered, gap_m, V_pool, air_line, V_bag (read and
    write), shut, can_occl, up_occl, tube_out, head_extra, pv_extra, R_clamp, cfg.p_occ_mm, cfg.p_contact_mm,
    cfg.roller_clamp, set_roller_clamp_for(q, p_ceiling_mm).

    Pincher to gap: GravityLine.set_valve_position(min(p_mm, p_contact_mm), p_occ_mm), that is
    h_el = pinch_c * (min(p, p_contact) - p_occ), with p the bench valve's pincher-to-anvil distance (valve.p_mm),
    p_occ and p_contact the bench valve's lumen-closed and first-contact distances (valve.toml [tube]), and pinch_c
    from the infusionsim parameters (times the bench world's pinch_gain). The line's creep acts on h_el.
    """

    def __init__(self, line: GravityLine, patient: Patient, *, p_occ_mm: float, p_contact_mm: float,
                 pinch_c: float, roller_closed_at_start: bool = True, couple_tilt: bool = False, dt_out: float = 2.0,
                 on_output=None):
        self.line = line
        self.patient = patient
        self.cfg = SimpleNamespace(p_occ_mm=float(p_occ_mm), p_contact_mm=float(p_contact_mm), roller_clamp="open")
        self.pinch_c = float(pinch_c)
        line.pinch_c = self.pinch_c
        self.can_occl = 0.0          # bench event "occlusion": 0 open, 1 fully occluded at the cannula
        self.up_occl = False         # bench event "upstream_occlusion"
        self.tube_out = False        # bench event "valve_fail_open": tube not in the valve
        self.head_extra = 0.0        # bench event "head" (m), added to the bag height
        self.pv_extra = 0.0          # bench event "venous" (mmHg), added to the venous pressure
        self.shut = False            # safety clamp released or door open (door guard)
        # roller clamp: closed until the bench operator loads the tube (LOAD), see run_firmware(roller_closed_...)
        self.R_clamp = math.inf if roller_closed_at_start else 0.0
        self.couple_tilt = couple_tilt
        self.world = None
        self._r_drip0 = line.r_drip_ref
        self._env = Env()
        self.dt_out = float(dt_out)
        self._next_rec = 0.0
        self._origin_rec = False
        self.rec: list[tuple] = []
        # on_output(t, line, env, state): called at every record point once the bench has set its origin, with t
        # in scenario time, as sim.run calls its on_output. The bench sets the origin when the firmware enters
        # RUN, 1 s after time 0, so the first call is at about t = 1 s. It only reads; a run with it gives the
        # same Result.
        self.on_output = on_output

    # ---- read-only views in the bench's units (SI)
    @property
    def q_in(self) -> float:
        return self.line.q_in

    @property
    def q_out(self) -> float:
        return self.line.q_can

    @property
    def delivered(self) -> float:
        return self.line.v_del

    @property
    def gap_m(self) -> float:
        return self.line.reg.gap()

    @property
    def V_pool(self) -> float:
        return self.line.v_liq

    @property
    def p_ch(self) -> float:
        return self.line.p_ch

    @property
    def air_line(self) -> float:
        ln = self.line
        return ln.s_front * ln.tube_area if ln.mode in ("drain", "held") else 0.0

    @property
    def V_bag(self) -> float:
        return self.line.v_bag

    @V_bag.setter
    def V_bag(self, v: float) -> None:        # bench event "bag_volume": drug mass scales with the volume
        ln = self.line
        ln.flush_transport()
        v = max(float(v), 0.0)
        old = ln.bag.volume
        ln.bag = Bag(v, ln.bag.mass() * v / old if old > 0.0 else 0.0)
        ln.v_bag = v

    # ---- regulator mapping
    def gap_for_position(self, p_mm: float) -> float:
        """Elastic gap (m, no creep) that the pincher distance p_mm gives."""
        return self.pinch_c * max(min(p_mm, self.cfg.p_contact_mm) - self.cfg.p_occ_mm, 0.0) * 1e-3

    def set_roller_clamp_for(self, target_m3_s: float, p_ceiling_mm: float) -> None:
        """Bench operator, LOAD step: roller clamp so that the steady flow at p_ceiling_mm is ratio x target."""
        rc = self.cfg.roller_clamp
        if rc == "open" or rc is None:
            self.R_clamp = 0.0
            return
        q_want = float(rc) * float(target_m3_s)
        ln = self.line
        h = self.gap_for_position(p_ceiling_mm)
        if h <= 0.0 or q_want <= 0.0:
            self.R_clamp = 0.0
            return
        r_reg = 12.0 * ln.mu * ln.reg.lp / (ln.reg.w * h ** 3)
        base = dataclasses.replace(self._env, kink=0.0)

        def q(r: float) -> float:
            return ln.steady_flow(dataclasses.replace(base, kink=r), r_reg)

        if q(0.0) <= q_want:
            self.R_clamp = 0.0
            return
        lo, hi = 0.0, 1e9
        while q(hi) > q_want and hi < 1e16:
            hi *= 10.0
        for _ in range(80):
            mid = 0.5 * (lo + hi)
            if q(mid) > q_want:
                lo = mid
            else:
                hi = mid
        self.R_clamp = hi

    # ---- one bench tick
    def step(self, dt: float, p_mm: float) -> None:
        w = self.world
        ln = self.line
        t_scen = (w.t - w.t_origin) if (w is not None and w.origin_set) else None
        env = self.patient.env(t_scen if t_scen is not None else -1.0)
        e = self._env
        for f in _ENV_FIELDS:                    # every field the patient sets, whatever Env holds
            setattr(e, f, getattr(env, f))
        e.z_bag = env.z_bag + self.head_extra
        e.z_site = env.z_site
        e.p_ven = env.p_ven + self.pv_extra * MMHG
        occ = env.occl_can
        if self.can_occl > 0.0:
            occ_b = math.inf if self.can_occl >= 1.0 else (1.0 - self.can_occl) ** -4
            occ = max(occ, occ_b)
        e.occl_can = occ
        e.kink = env.kink + self.R_clamp
        reg = ln.reg
        if self.tube_out:                        # no pinch: slit as wide as the lumen, negligible resistance
            reg.h_el = 2.0 * ln.tube_a
            reg.closed = False
        else:
            ln.set_valve_position(min(p_mm, self.cfg.p_contact_mm), self.cfg.p_occ_mm)
        if self.shut:
            reg.closed = True
        ln.r_drip_ref = math.inf if self.up_occl else self._r_drip0
        ln.step(dt, e)
        if self.couple_tilt and w is not None:
            w.tilt = [float(e.tilt_deg), float(w.tilt[1])]
        self._record(w, p_mm)

    def _record(self, w, p_mm: float) -> None:
        ln = self.line
        t_b = w.t if w is not None else ln.t
        first = w is not None and w.origin_set and not self._origin_rec
        if t_b >= self._next_rec - 1e-9 or first:
            if first:
                self._origin_rec = True
            self._next_rec = (math.floor(t_b / self.dt_out + 1e-9) + 1) * self.dt_out
            ln.flush_transport()
            v = w.valve if w is not None else None
            self.rec.append((t_b, ln.v_del, ln.m_del, ln.v_dripped, len(ln.drop_times), ln.q_can, ln.q_in,
                             self._env.p_ven, p_mm, ln.reg.gap(), v.x if v else math.nan,
                             float(v.position) if v else math.nan, ln.v_liq, ln.p_b))
            if self.on_output is not None and w is not None and w.origin_set:
                # valve_x is the pincher-to-anvil distance of the bench valve model (mm). What only the firmware
                # log holds (its drop count, its volume, its alarms) is not known here and is left empty.
                self.on_output(t_b - w.t_origin, ln, self._env,
                               {"valve_x": p_mm, "n_detected": None, "alarm_closed": bool(self.shut), "pump": None,
                                "hook_g": None, "est": {}})


# ------------------------------------------------------------------------------------------------ world
def _world_class(runner, interfaces):
    """Subclass of runner.World with GravityLine hydraulics and GravityLine drops (built per bench import)."""
    Drop = interfaces.Drop

    class LineWorld(runner.World):
        def __init__(self, sc, dll, make_hyd):
            super().__init__(sc, dll)
            self.bench_hyd = self.hyd                      # the bench's own object, kept for reference only
            self.hyd = make_hyd(self)
            self.hyd.world = self
            self.hyd.cfg.p_occ_mm = self.valve.p_occ       # as World.__init__ does for Hydraulics
            self.hyd.cfg.p_contact_mm = self.valve.od
            self.hyd.pinch_c *= float(self.w.get("pinch_gain", 1.0))
            self.hyd.line.pinch_c = self.hyd.pinch_c
            self._n_line_drops = 0
            self._jet = False
            o = self.optics
            self._p_sat = float(getattr(o, "P_SATELLITE", 0.0))
            self._sat_frac = tuple(getattr(o, "SAT_FRAC", (0.0, 0.0)))
            self._sat_delay = tuple(getattr(o, "SAT_DELAY_S", (0.0, 0.0)))
            self._v0 = float(getattr(o, "V0_M_S", 0.07))
            qj = getattr(o, "Q_JET_MLH", None)
            self._q_jet = (float(qj.get(self.set_gtt, 3000.0)) if isinstance(qj, dict) else math.inf) * MLH

        def drops_tick(self, t0: float, t1: float) -> None:
            ln = self.hyd.line
            n = len(ln.drop_times)
            new = list(zip(ln.drop_times[self._n_line_drops:n], ln.drop_vols[self._n_line_drops:n]))
            self._n_line_drops = n
            jet = ln.q_in > self._q_jet
            if self.streaming or jet:
                # regimes GravityLine does not form drops for (bench event "stream", or inflow above the optics
                # model's jetting threshold): the bench's own drop former on the line's inflow
                if jet and not self._jet:
                    self.t_last_det, self.q_hist_vol = t0, 0.0
                self._jet = jet
                runner.World.drops_tick(self, t0, t1)
                return
            self._jet = False
            for td, v in new:
                v_ul = v * 1e9
                rng = np.random.default_rng(self.seed * 1_000_003 + self.drop_idx)
                sats = []
                if self._p_sat > 0.0 and rng.random() < self._p_sat:
                    sats.append((td + float(rng.uniform(*self._sat_delay)), v_ul * float(rng.uniform(*self._sat_frac))))
                self.add_drop(Drop(t_detach_s=float(td), volume_ul=float(v_ul),
                                   diameter_mm=float((6.0 * v_ul / math.pi) ** (1.0 / 3.0)), v0_m_s=self._v0,
                                   satellites=sats, kind="drop"))
                self.drop_idx += 1
            if new:
                self.t_last_det = new[-1][0]

    return LineWorld


# ------------------------------------------------------------------------------------------------ main entry
def run_firmware(p: dict, events: Iterable[Event] = (), seed: int = 0, duration_s: float = 1800.0,
                 bench_dir: str | os.PathLike = DEFAULT_BENCH, out_dir: str | os.PathLike = DEFAULT_OUT,
                 dll: str | os.PathLike | None = None, fw_cfg: str | dict | None = "spring85",
                 pinch_c: float | None = None, bench_events: Iterable[dict] = (), world: dict | None = None,
                 roller_closed_at_start: bool = True, dt_out: float = 2.0, name: str | None = None,
                 write_outputs: bool = True, verbose: bool = False, on_output=None) -> Result:
    """Run the v3 firmware in the v3 bench loop with GravityLine and Patient as the line. Returns a sim.Result.

    p               infusionsim parameter values (scenario.make_params(...).nominal()); rate_mLh and
                    drop_factor_nominal set up the firmware (through the bench operator's button presses),
                    bag_nominal_mL is the volume to be infused (VTBI)
    events          infusionsim.patient.Event list; t0 counts from the scenario origin of the bench (start_s = 1 s
                    before the firmware enters RUN), as t = 0 in sim.run
    seed            bench scenario seed (optics, front end, accelerometer noise) and GravityLine seed (drop scatter)
    duration_s      simulated time after the origin; the start-up (about 3 to 5 min) comes before, at t < 0
    bench_dir       the bench folder of a Dripito v3 checkout (read only); default from DRIPITO_V3_BENCH
    out_dir         every output and copy goes here (never inside the v3 folder)
    dll             firmware DLL; default: bench\\build\\fw_sim.dll if the bench wrapper loads it, else the
                    newest bench\\build\\fw_sim_core_*.dll that it loads (copied into out_dir\\dll first)
    fw_cfg          bench calibration overrides written through sim_cfg_set after every reset: a name in
                    runner.FW_CAL_SETS ("spring85": valve range for the current valve.toml spring), a dict, or None
    pinch_c         gap per pincher travel (mm/mm); default p["pinch_c"]; the bench's own value is 0.19
    bench_events    bench event dicts ({"t_s": 600, "action": "occlusion", "value": 1.0}), applied by World.apply
    world           extra bench [world] keys (runner.World.DEFAULTS)
    roller_closed_at_start  True: no flow until the bench operator loads the tube (LOAD); False: the bench's
                    behaviour (roller clamp open from power-on, the tube counts as in the valve during the self-test)
    on_output       on_output(t, line, env, state), called every dt_out once the bench has set its origin, as
                    sim.run does. The start-up is left out, and the first call is at about t = 1 s, because the
                    bench sets the origin when the firmware enters RUN. state: valve_x (pincher-to-anvil
                    distance of the bench valve model, mm), alarm_closed; n_detected is None and est is empty,
                    because the firmware's count and volume are only read from its log after the run. The
                    callback only reads: the Result is the same with and without it.
    """
    t_wall0 = time.perf_counter()
    bench_dir = Path(bench_dir).resolve()
    out_dir = Path(out_dir).resolve()
    st = bench_status(bench_dir)
    if not st["bench"]:
        raise AdapterUnavailable("Dripito v3 bench not usable: missing " + "; ".join(st["missing"]))
    for r in _guard_roots(bench_dir):
        protect(r)
    if _protected(out_dir):
        raise ValueError(f"out_dir {out_dir} lies inside a read-only folder ({protected_roots()})")
    out_dir.mkdir(parents=True, exist_ok=True)
    B = _import_bench(bench_dir)
    dll_copy, dll_info = _select_dll(bench_dir, out_dir, dll, B.fwsim)

    if isinstance(fw_cfg, str):
        cal = dict(B.runner.FW_CAL_SETS[fw_cfg])
        cal_name = fw_cfg
    else:
        cal = dict(fw_cfg or {})
        cal_name = "custom" if cal else None

    # ---- line and patient, prepared as in sim.run
    events = list(events)
    patient = Patient.from_params(p, events)
    env0 = patient.env(-1.0)
    line = GravityLine(p, seed=seed)
    dose = p["dose"]
    v_bag = (p["bag_nominal_mL"] + p["bag_overfill_mL"] + p["additive_mL"]) * ML
    line.prepare(env0, v_bag, dose, prime_with_drug=bool(p["prime_with_drug"]), prime_waste=p["prime_waste_mL"] * ML,
                 mix_fraction=p["bag_mix_fraction"], layer_volume=p["bag_layer_mL"] * ML)
    pc = float(p["pinch_c"] if pinch_c is None else pinch_c)
    couple_tilt = any(ev.kind == "tilt" for ev in events)

    def make_hyd(wld):
        return LineHydraulics(line, patient, p_occ_mm=wld.valve.p_occ, p_contact_mm=wld.valve.od, pinch_c=pc,
                              roller_closed_at_start=roller_closed_at_start, couple_tilt=couple_tilt, dt_out=dt_out,
                              on_output=on_output)

    # ---- bench scenario (no TOML file)
    rate = float(p["rate_mLh"])
    gtt = int(round(p["drop_factor_nominal"]))
    wcfg = {"set_gtt": gtt, "temp_c": float(p["temp_c"]), "trace_every": 10, "fw_cfg": cal}
    wcfg.update(world or {})
    run_id = name or f"gravityline_seed{seed}"
    sc = B.scenario.Scenario(
        id=run_id, title="Dripito v3 firmware against infusionsim GravityLine", path=None, reqs=[], sim="ADAPTER",
        duration_s=float(duration_s), seed=int(seed), models={},
        device={"mode": 1, "gtt": gtt, "target_mlh": rate, "vtbi_ml": float(p["bag_nominal_mL"])},
        world=wcfg, faults={}, events=sorted((dict(e) for e in bench_events), key=lambda e: float(e["t_s"])),
        asserts=[])

    # ---- optics cache: copy, then point the model at the copy (it writes new tables to CACHE_DIR)
    cache_src = bench_dir / "optics" / "cache"
    cache_dst = out_dir / "optics_cache"
    cache_dst.mkdir(parents=True, exist_ok=True)
    if cache_src.is_dir():
        for f in cache_src.glob("*.npz"):
            if not (cache_dst / f.name).exists():
                shutil.copyfile(f, cache_dst / f.name)

    LineWorld = _world_class(B.runner, B.interfaces)
    holder: list = []

    def factory(sc_, dll_):
        wld = LineWorld(sc_, dll_, make_hyd)
        if hasattr(wld.optics, "CACHE_DIR"):
            wld.optics.CACHE_DIR = cache_dst
        holder.append(wld)
        return wld

    def progress(t_sim, dur):
        if verbose:
            print(f"  [{run_id}] bench t = {t_sim:7.1f} s, wall {time.perf_counter() - t_wall0:6.1f} s", flush=True)

    tmp = out_dir / "tmp"
    tmp.mkdir(parents=True, exist_ok=True)
    saved_world, saved_tmp = B.runner.World, tempfile.tempdir
    B.runner.World = factory
    tempfile.tempdir = str(tmp)
    try:
        res = B.runner.run(sc, dll_copy, progress=progress)
    finally:
        B.runner.World = saved_world
        tempfile.tempdir = saved_tmp
    wall = time.perf_counter() - t_wall0
    w = holder[0]
    hyd = w.hyd
    t0 = float(w.t_origin)

    # ---- results in scenario time (t = 0 at the bench origin)
    a = np.array(hyd.rec, dtype=float)
    t = a[:, 0] - t0
    log = res.log
    actions = {0: "raise", 1: "clear", 2: "audio_pause", 3: "acknowledge", 4: "reset", 5: "escalate"}  # logfmt
    alm = [(float(r.t_abs_s), log.alarm_name(r.fields.get("id")), actions.get(r.fields.get("action"), "?"))
           for r in log.records if r.type == "ALM"]
    raised = [(ta, n) for ta, n, act in alm if act == "raise"]
    drops_fw = [(float(r.t_abs_s), int(r.fields.get("n") or 0), (r.fields.get("vtot_ul") or 0) / 1000.0,
                 (r.fields.get("rate_ulh") or 0) / 1000.0) for r in log.of("DROP") if r.t_abs_s is not None]
    rate_fw = [(float(r.t_abs_s), (r.fields.get("rate_ulh") or 0) / 1000.0, (r.fields.get("target_ulh") or 0) / 1000.0,
                r.fields.get("valve_pos"), r.fields.get("valve_tgt"), r.fields.get("ctrl_state"))
               for r in log.of("RATE") if r.t_abs_s is not None]
    d_t = np.array([x[0] for x in drops_fw]) if drops_fw else np.zeros(0)
    d_n = np.array([x[1] for x in drops_fw]) if drops_fw else np.zeros(0)
    n_det = np.zeros_like(t)
    if d_t.size:
        idx = np.searchsorted(d_t, t, side="right") - 1
        n_det = np.where(idx >= 0, d_n[np.clip(idx, 0, None)], 0.0)
    mm_per_count = float(w.valve.mm_per_count)
    info = {
        "dose": dose, "rate_mLh": rate, "t_intended_s": p["bag_nominal_mL"] / rate * 3600.0,
        "target_drops_per_min": rate * p["drop_factor_nominal"] / 60.0, "device": "dripito_v3_firmware",
        "t_bag_empty_s": (line.t_bag_empty - t0) if line.t_bag_empty is not None else None,
        "mode_end": line.mode, "front_m": line.s_front, "v_reflux_end_mL": line.v_reflux / ML, "flooded": line.flooded,
        "t_origin_bench_s": t0, "start_up_s": res.stats.get("start_up_s"), "operator_phase": res.stats.get("operator"),
        "fw_cfg_name": cal_name, "fw_cfg": cal, "pinch_c": hyd.pinch_c, "p_occ_mm": hyd.cfg.p_occ_mm,
        "p_contact_mm": hyd.cfg.p_contact_mm, "valve_mm_per_count": mm_per_count,
        "roller_closed_at_start": roller_closed_at_start,
        "wall_s": round(wall, 1), "bench_wall_s": res.stats.get("wall_s"),
        "sim_s_total": round(float(w.t), 2), "real_time_factor": round(float(w.t) / wall, 2) if wall > 0 else None,
        "drops_line": len(line.drop_times), "drops_true_bench": res.stats.get("drops_true"),
        "drops_optics_bench": res.stats.get("drops_optics"), "fw_drop_count_end": int(d_n[-1]) if d_n.size else 0,
        "fw_volume_end_mL": drops_fw[-1][2] if drops_fw else 0.0,
        "v_del_at_origin_mL": float(np.interp(0.0, t, a[:, 1])) / ML,
        "alarm_records": alm, "bench_stats": res.stats, "seed": seed, "duration_s": duration_s,
        "write_guard_roots": protected_roots(), **dll_info,
        "firmware": {"rate": rate_fw, "drops": drops_fw},
        "valve_x_mm": a[:, 10], "valve_counts": a[:, 11], "pool_mL": a[:, 12] / ML,
    }
    result = Result(t=t, v_del=a[:, 1] / ML, m_del=a[:, 2], v_dripped=a[:, 3] / ML, n_drops=a[:, 4],
                    n_detected=n_det, q_can=a[:, 5] / MLH, q_drip=a[:, 6] / MLH, p_ven=a[:, 7] / MMHG,
                    valve_mm=a[:, 8], gap_um=a[:, 9] * 1e6, drop_times=np.array(line.drop_times) - t0,
                    drop_vols=np.array(line.drop_vols) / ML, balance=line.balance(), info=info, alarms=raised)
    result.bench = res                                   # dripito_bench.runner.RunResult (log, trace, events)
    if write_outputs:
        d = B.report.write_run(res, out_dir, plots=True)
        _write_series(result, d / "adapter_series.csv")
        js = {k: v for k, v in info.items() if k not in ("valve_x_mm", "valve_counts", "pool_mL", "firmware",
                                                          "bench_stats")}
        js["bench_stats"] = res.stats
        js["alarms_raised"] = raised
        js["summary"] = summarise(result)
        (d / "adapter_info.json").write_text(json.dumps(js, indent=1, default=str), encoding="utf-8")
        info["out_dir"] = str(d)
    return result


def _write_series(r: Result, path: Path) -> None:
    cols = ["t_s", "v_del_mL", "m_del", "v_dripped_mL", "n_drops_line", "n_detected_fw", "q_can_mLh", "q_drip_mLh",
            "p_ven_mmHg", "p_mm", "gap_um", "nut_x_mm", "valve_counts", "pool_mL"]
    arr = np.column_stack([r.t, r.v_del, r.m_del, r.v_dripped, r.n_drops, r.n_detected, r.q_can, r.q_drip, r.p_ven,
                           r.valve_mm, r.gap_um, r.info["valve_x_mm"], r.info["valve_counts"], r.info["pool_mL"]])
    np.savetxt(path, arr, delimiter=",", header=",".join(cols), comments="", fmt="%.6g")


def summarise(r: Result, t_marks=(300, 600, 900, 1200, 1500, 1800)) -> dict:
    """Delivered volume since the origin at given scenario times, against the set rate."""
    v0 = float(np.interp(0.0, r.t, r.v_del))
    rate = r.info["rate_mLh"]
    out = {"v_del_at_origin_mL": round(v0, 4), "t_end_s": round(float(r.t[-1]), 1)}
    for tm in t_marks:
        if tm <= r.t[-1] + 1e-6:
            v = float(np.interp(tm, r.t, r.v_del)) - v0
            out[f"v_{tm}s_mL"] = round(v, 4)
            out[f"ratio_{tm}s"] = round(v / (rate * tm / 3600.0), 4)
    out["alarms_raised"] = [(round(ta, 1), n) for ta, n in r.alarms]
    return out
