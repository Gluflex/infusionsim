"""3D view of one run: record a trace of the model state and play it back in the browser.

The view shows numbers the line model produced: drop times and volumes, liquid levels, the drug concentration
along the line, the valve, the heights of bag and cannula site, flows and delivered amounts. It computes no
physics of its own, with one exception that is display only and is labelled as such in the view: the shape of a
falling drop (free fall and a mode-2 oscillation), which the line model does not compute. The constants for that
are in DROP_DISPLAY below with their sources.

Research tool. Not for clinical dosing decisions.
"""
from __future__ import annotations

import http.server
import json
import math
import shutil
import socketserver
import threading
import webbrowser
from collections.abc import Iterable
from pathlib import Path

import numpy as np

from .devices import Device
from .line import ML, MLH
from .patient import Event
from .sim import run

VIEWER_DIR = Path(__file__).resolve().parent / "viewer"

# Display-only constants for the falling drop. The line model gives the time and the volume of each drop; how
# the drop looks while it falls is taken from the literature as used in the Dripito v3 notes
# (dripito-v3/research/drop_detachment_findings.md section 4 and the optics model of the
# v3 bench). Zhang et al. 2019, Phys. Rev. Fluids 4, 123604: speed just after detachment 0.07 m/s; mode-2
# amplitude 0.144 and initial phase 0.12 x 2 pi, damping rate about 1.5 1/s, measured on a 27 uL drop
# (radius 1.86 mm). That these values hold for a 50 uL drop is an assumption (label: estimate).
# Mode-2 angular frequency: Lamb, omega = sqrt(8 sigma / (rho R^3)) (label: standard).
# Depths of the two infrared planes below the drip tip: 13.0 and 16.9 mm, thickness 1.2 mm (defaults of the v3
# bench optics model; a design value of that project, not a measurement).
#
# Detachment (neck, thread, satellite), display only. Sequence after the same notes, section 3 (Zhang 2019
# pp. 18 to 20, Brenner 1997): the hanging drop stretches, a neck forms and thins into a thread, the thread
# pinches first at its bottom next to the drop, recoils upward, pinches again at the top and leaves one
# secondary (satellite) drop. None of this changes a drop time or a drop volume of the model, and the
# satellite volume is not taken from the drop.
# - detach_length_*: distance from the tip to the bottom of the drop at pinch-off. Notes summary item 1:
#   5.88 mm for the 27 uL drop of Zhang 2019, 8.7 to 9.6 mm for 50 uL and 4.2 to 4.7 mm for 16.7 uL (derived
#   there). The straight line through these three points is used here (label: derived). Capped at 14 mm, the
#   extrapolated value of the notes for a 10 gtt/mL set (label: estimate).
# - stretch_s: the drop lengthens over the last 100 ms (Zhang 2019 Fig. 8(b), as read in the notes section 1).
# - neck_prefactor: neck radius = prefactor x (sigma/rho)^(1/3) x (time to pinch-off)^(2/3), the scaling of
#   pinch-off without viscosity. The value 0.7 is from memory and not checked against a source (label:
#   estimate). It gives a neck of 1.3 mm radius 9.8 ms before pinch-off, which agrees with the first frame
#   of Zhang 2019 Fig. 6 being at -9.8 ms.
# - thread_radius_m, thread_recoil_s, thread_recoil_fraction: radius of the thread at its top at pinch-off,
#   time until the thread has left the tip, and the share of its length it has recoiled by then. Zhang 2019
#   gives "about a millisecond" for the pinching and a last frame at +0.4 ms; the three values are not in
#   the sources (label: estimate).
# - satellite_radius_ratio: satellite radius over drop radius. Not in the sources (label: estimate). 0.2
#   corresponds to reading the 4 % bump in the Rev-B raw signal as an area ratio, which is an interpretation.
#   The satellite starts at rest (label: estimate).
# - tip_radius_m: outer radius of the drip tip as drawn in the viewer (notes: 1.5 to 1.8 mm for a 20 gtt/mL
#   tip). tip_cap_height_ratio: height of the liquid cap that stays on the tip over the tip radius (label:
#   estimate).
# - microdrip_needle_radius_m: outer radius of the thin drip needle that is drawn for a set of 60 drops/mL or
#   more. No dimension of such a needle was found in a source. 0.6 mm is the wetted tip radius assumed for a
#   microdrip set in research/notes/P_physics_check.md section 1.6 (label: estimate); a pendant drop on a tip
#   of that radius reaches 20.3 uL before it falls in the quasi-static calculation there.
#
# Impact on the pool (crater, rebound column, ripples), display only. Every dimension and time below is an
# estimate without a checked source. Expected regime for a 50 uL drop at about 0.7 m/s (Weber number about 30
# to 40): a crater and a low rebound column, no crown of droplets. Ratios are relative to the drop diameter
# and are scaled with the square root of impact speed over splash_ref_speed_m_s. The speed of the ripples is
# the phase speed of capillary-gravity waves at ripple_wavelength_m, c = sqrt(g L / (2 pi) + 2 pi sigma /
# (rho L)) (label: standard); ripple_fade_s is 1 / (2 nu k^2) for that wavelength in water at 20 C (label:
# derived). Reflection of the ripples at the wall is not drawn. The mean pool level stays the model's level.
DROP_DISPLAY = {
    "v0_m_s": 0.07,
    "osc_amplitude": 0.144,
    "osc_phase_turns": 0.12,
    "osc_damping_1_s": 1.5,
    "osc_damping_ref_radius_m": 1.86e-3,
    "ir_plane_depth_m": [0.0130, 0.0169],
    "ir_plane_thickness_m": 0.0012,
    "detach_length_offset_m": 2.10e-3,
    "detach_length_m_per_uL": 0.141e-3,
    "detach_length_max_m": 0.014,
    "stretch_s": 0.100,
    "neck_prefactor": 0.7,
    "thread_radius_m": 0.25e-3,
    "thread_recoil_s": 0.0012,
    "thread_recoil_fraction": 0.4,
    "satellite_radius_ratio": 0.2,
    "tip_radius_m": 1.6e-3,
    "microdrip_needle_radius_m": 0.6e-3,
    "tip_cap_height_ratio": 0.9,
    "splash_ref_speed_m_s": 0.7,
    "crater_depth_ratio": 0.6,
    "crater_radius_ratio": 0.9,
    "crater_time_s": 0.030,
    "column_height_ratio": 0.5,
    "column_radius_ratio": 0.35,
    "column_time_s": 0.060,
    "ripple_amplitude_m": 0.25e-3,
    "ripple_wavelength_m": 3.0e-3,
    "ripple_fade_s": 0.11,
}


def _bag_conc(bag) -> float:
    v = bag.volume
    return float(bag.mass() / v) if v > 1e-15 else 0.0


class _Recorder:
    """Builds the frames of a trace from the line state. Used by record() and record_firmware(), so that a frame
    means the same in both. The geometry and the reference concentration are taken at the first frame."""

    def __init__(self, p: dict, n_x: int = 96):
        self.p = p
        self.n_x = n_x
        self.frames: list[dict] = []
        self.geom: dict = {}
        self.c0 = 0.0
        self.rho = 1000.0

    def frame(self, t, line, env, state) -> dict:
        p, geom, n_x = self.p, self.geom, self.n_x
        if not geom:
            self.c0 = max(_bag_conc(line.bag), line.pool.c, 1e-30)
            self.rho = float(line.rho)
            geom.update({
                "spike_len_m": line.l_spike, "chamber_len_m": line.h_ch,
                "chamber_radius_m": math.sqrt(line.a_ch / math.pi), "chamber_vol_mL": line.v_ch / ML,
                "tube_len_m": line.tube_len, "tube_id_m": 2.0 * line.tube_a, "tube_od_m": p.get("tube_od_mm", 4.1) * 1e-3,
                "reg_pos_m": line.l1, "can_len_m": line.can_len, "can_id_m": 2.0 * line.can_a,
                "z_heart_m": p.get("z_heart_m", env.z_site),
            })
        c0 = self.c0
        x1 = (np.arange(line.tube1.n_x) + 0.5) * line.tube1.dx
        x2 = line.l1 + (np.arange(line.tube2.n_x) + 0.5) * line.tube2.dx
        xs = np.concatenate([x1, x2])
        cs = np.concatenate([line.tube1.c.mean(axis=0), line.tube2.c.mean(axis=0)]) / c0
        xg = (np.arange(n_x) + 0.5) * line.tube_len / n_x
        return {
            "t": round(t, 2),
            "mode": line.mode,
            "v_bag": round(line.v_bag / ML, 3),
            "c_bag": round(_bag_conc(line.bag) / c0, 4),
            "v_ch": round(line.v_liq / ML, 3),
            "c_ch": round(line.pool.c / c0, 4),
            "c_hub": round(line.hub.c / c0, 4),
            "c_tube": [round(float(v), 3) for v in np.interp(xg, xs, cs)],
            "s_air": round(float(line.s_front), 4) if line.mode in ("drain", "held") else 0.0,
            "z_bag": round(env.z_bag, 4), "z_site": round(env.z_site, 4),
            "tilt": round(env.tilt_deg, 2), "p_ven": round(env.p_ven / 133.322, 2),
            "temp": round(env.temp_c, 2),
            "occl": bool(env.occl_can > 1.5 or env.kink > 0.0), "tissue": bool(env.to_tissue),
            "q_can": round(line.q_can / MLH, 3), "q_in": round(line.q_in / MLH, 3),
            "gap_um": round(line.reg.gap() * 1e6, 3), "closed": bool(line.reg.closed),
            "valve_mm": None if (state["valve_x"] != state["valve_x"]) else round(state["valve_x"], 4),
            "v_del": round(line.v_del / ML, 4), "m_del": round(line.m_del / line.dose, 5) if line.dose > 0 else 0.0,
            "n_drops": len(line.drop_times), "n_detected": int(state["n_detected"] or 0),
            "pump": state.get("pump"),
            "hook_g": None if state.get("hook_g") is None else round(float(state["hook_g"]), 2),
            "est": {k: [round(float(v), 3), None if q != q else round(float(q), 2)]
                    for k, (v, q) in state.get("est", {}).items()},
            "bal": {k: round(v / line.dose, 4) for k, v in line.balance().items() if k != "sum"} if line.dose > 0 else {},
        }


def record(p: dict, events: Iterable[Event] = (), device: Device | dict | None = None, seed: int = 0,
           frame_s: float = 20.0, n_x: int = 96, name: str = "run", monitors=()) -> dict:
    """Run the scenario once and return a trace (plain dict, JSON serialisable) for the viewer."""
    events = list(events)
    rec = _Recorder(p, n_x)

    def snap(t, line, env, state) -> None:
        rec.frames.append(rec.frame(t, line, env, state))

    r = run(p, events=events, device=device, seed=seed, dt_out=frame_s, on_output=snap, monitors=monitors)
    dev_name = "none (roller clamp)" if r.info["source"] == "gravity" else "volumetric pump"
    if device is not None:
        dev_name = device.get("type", "device") if isinstance(device, dict) else type(device).__name__
    return _trace(p, name, dev_name, r, rec, events, r.drop_times, r.drop_vols)


def _trace(p: dict, name: str, dev_name: str, r, rec: _Recorder, events: list, drop_times, drop_vols) -> dict:
    """The trace dict of one run: what record() and record_firmware() hand to the viewer."""
    sigma = p.get("sigma_N_m", 0.072) * p.get("sigma_rel", 1.0)
    return {
        "name": name,
        "note": "Model output of infusionsim. Research tool, not for clinical dosing decisions.",
        "device": dev_name,
        "source": r.info.get("source", "gravity"),
        "rate_mLh": r.info["rate_mLh"], "t_intended_s": r.info["t_intended_s"],
        "bag_nominal_mL": p["bag_nominal_mL"], "drop_factor": p["drop_factor_nominal"],
        "sensor_tilt_limit_deg": p.get("sensor_tilt_limit_deg", 90.0),
        "rho": rec.rho, "sigma": sigma,
        "geom": rec.geom,
        "drop_display": DROP_DISPLAY,
        "frames": rec.frames,
        "drops": {"t": [round(float(t), 4) for t in drop_times],
                  "v_uL": [round(float(v) * 1000.0, 2) for v in drop_vols]},
        "events": [{"name": e.name or e.kind, "kind": e.kind, "t0": e.t0, "t1": e.t_end, "label": e.label}
                   for e in events],
        "alarms": [{"t": float(t), "name": a} for t, a in r.alarms],
        "summary": {k: (None if isinstance(v, float) and v != v else v) for k, v in r.summary().items()},
    }


def record_firmware(p: dict, events: Iterable[Event] = (), seed: int = 0, duration_s: float = 1800.0,
                    frame_s: float = 20.0, n_x: int = 96, name: str = "Dripito v3 firmware",
                    out_dir: str | Path | None = None, bench_dir: str | Path | None = None) -> dict:
    """Run the Dripito v3 firmware in its bench loop against the line (adapters.dripito_v3.run_firmware) and return a
    trace of the same shape as record().

    Needs a local Dripito v3 bench checkout, which is not published: bench_dir, or the environment variable
    DRIPITO_V3_BENCH. Without it this raises adapters.dripito_v3.AdapterUnavailable with a plain message.

    What differs from a trace of record():
    - t = 0 is the scenario origin of the bench, 1 s before the firmware enters RUN. The start-up before it (self
      test, loading of the tube, about 95 s) is not shown, and the first frame is at about t = 1 s, when the
      firmware enters RUN. Volumes and the drug balance are the totals of the line and include what ran during
      the start-up; trace["firmware"] gives those amounts.
    - drops and the two drop counts start at the origin.
    - valve_mm is the pincher-to-anvil distance of the bench valve model.
    - n_detected, est["dripito_v3_firmware"] (the firmware's own volume and rate) and the alarms are read from the
      firmware log after the run and laid onto the frames by time. The firmware volume is its own total, which
      includes the drops it counted during the start-up.
    """
    import os

    from .adapters import dripito_v3 as fw
    given = bench_dir or os.environ.get("DRIPITO_V3_BENCH")
    bench = Path(given or fw.DEFAULT_BENCH)
    st = fw.bench_status(bench)
    if not st["bench"]:
        why = ("In the folder given, " + str(bench) + ", these are missing: " + "; ".join(st["missing"])) if given \
            else "DRIPITO_V3_BENCH is not set."
        raise fw.AdapterUnavailable(
            "This setup runs the real Dripito v3 firmware and needs a local Dripito v3 bench checkout, which is not "
            "published. Set the environment variable DRIPITO_V3_BENCH to the bench folder of a checkout and start "
            "again. " + why)
    events = list(events)
    rec = _Recorder(p, n_x)
    pending: list[dict] = []
    next_frame = [0.0]

    def snap(t, line, env, state) -> None:
        f = rec.frame(t, line, env, state)
        if t >= next_frame[0] - 1e-9:
            next_frame[0] = (math.floor(t / frame_s + 1e-9) + 1) * frame_s
            rec.frames.append(f)
            pending.clear()
        else:
            pending[:] = [f]                  # kept so that the last record of the run becomes the last frame

    r = fw.run_firmware(p, events=events, seed=seed, duration_s=duration_s, bench_dir=bench,
                        out_dir=out_dir or fw.DEFAULT_OUT / "view", name="view", write_outputs=False, on_output=snap)
    frames = rec.frames
    if pending and (not frames or pending[0]["t"] > frames[-1]["t"]):
        frames.append(pending[0])
    # ---- what only the firmware log holds, laid onto the frames by time
    log = r.info["firmware"]["drops"]                     # (t, count, volume mL, rate mL/h), t in scenario time
    t_log = np.array([x[0] for x in log]) if log else np.zeros(0)
    keep = np.asarray(r.drop_times) >= 0.0
    n0_line = int((~keep).sum())
    n0_fw = int(log[np.searchsorted(t_log, 0.0, side="right") - 1][1]) if log and t_log[0] <= 0.0 else 0
    for f in frames:
        i = int(np.searchsorted(t_log, f["t"], side="right")) - 1
        f["n_drops"] -= n0_line
        f["n_detected"] = max(int(log[i][1]) - n0_fw, 0) if i >= 0 else 0
        f["est"] = {"dripito_v3_firmware": [round(float(log[i][2]), 3), round(float(log[i][3]), 2)] if i >= 0
                    else [0.0, None]}
    t_end = frames[-1]["t"] if frames else 0.0
    trace = _trace(p, name, "dripito_v3_firmware", r, rec, [e for e in events if e.t0 <= t_end],
                   np.asarray(r.drop_times)[keep], np.asarray(r.drop_vols)[keep])
    i = r.info
    trace["note"] = ("The Dripito v3 firmware (PC build) in its bench loop against the line model of infusionsim. Time "
                     "0 is 1 s before the firmware enters RUN; the start-up before it is not shown. Volumes are totals "
                     "of the line and include the start-up; drops are counted from time 0. The valve number is the "
                     "pincher-to-anvil distance of the bench valve model. Research tool, not for clinical dosing "
                     "decisions.")
    trace["firmware"] = {
        "start_up_s": i.get("start_up_s"), "v_del_at_origin_mL": round(float(i["v_del_at_origin_mL"]), 4),
        "drops_before_origin": n0_line, "firmware_count_at_origin": n0_fw, "duration_s": float(duration_s),
        "dll_sha256": i.get("dll_sha256"), "app_kind": i.get("app_kind"), "fw_cfg_name": i.get("fw_cfg_name"),
        "wall_s": i.get("wall_s"), "real_time_factor": i.get("real_time_factor"),
    }
    return trace


def write_view(trace: dict, out_dir: str | Path) -> Path:
    """Write the viewer and the trace into out_dir. Returns the path of index.html."""
    out = Path(out_dir)
    (out / "vendor").mkdir(parents=True, exist_ok=True)
    for f in VIEWER_DIR.iterdir():
        if f.is_file() and f.suffix in (".html", ".js"):
            shutil.copyfile(f, out / f.name)
    for sub in ("vendor", "assets"):
        (out / sub).mkdir(exist_ok=True)
        for f in (VIEWER_DIR / sub).iterdir():
            if f.is_file():
                shutil.copyfile(f, out / sub / f.name)
    (out / "trace.json").write_text(json.dumps(trace, separators=(",", ":")), encoding="utf-8")
    return out / "index.html"


# ---------------------------------------------------------------------------------------------- setups
# What can stand on the line (roller clamp, the Dripito versions, pumps) is listed in data/setups.yaml. The view
# shows that list and asks this module for a new run; the page itself computes nothing.
SETUPS_FILE = Path(__file__).resolve().parent / "data" / "setups.yaml"
_RUN_LOCK = threading.Lock()


def load_setups(path: str | Path = SETUPS_FILE) -> dict:
    import yaml
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def setup_scenario(setup: str, disturbances: str = "none", rate_mLh: float | None = None, seed: int = 0,
                   overrides: dict | None = None):
    """The Scenario of a setup from data/setups.yaml with one of its disturbance sets laid over it.

    A setup with the key `needs` is not run by the simulator alone (today: the Dripito v3 firmware in its bench
    loop). It has no Scenario that sim.run could run, so this raises ValueError for it; use record_setup().
    """
    cat = load_setups()
    if setup in cat["setups"] and cat["setups"][setup].get("needs"):
        raise ValueError(f"setup {setup!r} is not run by the simulator alone (needs: {cat['setups'][setup]['needs']}); "
                         "use infusionsim.view.record_setup() or 'infusionsim view --setup'")
    return _setup_scenario(setup, disturbances, rate_mLh, seed, overrides)


def _setup_scenario(setup: str, disturbances: str = "none", rate_mLh: float | None = None, seed: int = 0,
                    overrides: dict | None = None):
    from .adapters import dripito_versions  # noqa: F401  (registers the device types dripito_v1 and dripito_v2)
    from .scenario import Scenario, make_params
    cat = load_setups()
    if setup not in cat["setups"]:
        raise KeyError(f"unknown setup {setup!r}; known: {', '.join(cat['setups'])}")
    if disturbances not in cat["disturbances"]:
        raise KeyError(f"unknown disturbance set {disturbances!r}; known: {', '.join(cat['disturbances'])}")
    s = cat["setups"][setup]
    over = dict(s.get("set") or {})
    over.update(overrides or {})
    if rate_mLh is not None:
        over["rate_mLh"] = float(rate_mLh)
    device = s.get("device")
    monitors = [dict(m, seed=seed) if str(m.get("type", "")).startswith("dripito_") else dict(m)
                for m in s.get("monitors") or []]
    if s.get("needs") == "dripito_v3_bench":
        # The firmware stands in for the controller model. The pinch valve parameters come with the device type of
        # the controller model, as in docs/dripito_adapter.md; the Scenario itself carries no device.
        params = make_params(s.get("params", ["params_base"]), over, {"type": "drop_rate_controller"}, monitors)
        device = None
    else:
        params = make_params(s.get("params", ["params_base"]), over, device, monitors)
    return Scenario(name=s["label"], params=params, events=list(cat["disturbances"][disturbances]["events"]),
                    device=device, monitors=monitors)


def record_setup(setup: str, disturbances: str = "none", rate_mLh: float | None = None, seed: int = 0,
                 frame_s: float = 20.0, overrides: dict | None = None, duration_s: float | None = None,
                 out_dir: str | Path | None = None) -> dict:
    """Run a setup once and return its trace for the viewer.

    duration_s and out_dir only matter for a setup that runs the Dripito v3 firmware: the simulated time after the
    start-up (default: duration_min of the setup) and the folder for the copies the bench needs (DLL, optics cache).
    """
    sc = _setup_scenario(setup, disturbances, rate_mLh, seed, overrides)
    s = load_setups()["setups"][setup]
    if s.get("needs") == "dripito_v3_bench":
        dur = float(duration_s) if duration_s is not None else 60.0 * float(s.get("duration_min", 30.0))
        trace = record_firmware(sc.params.nominal(), events=sc.build_events(), seed=seed, duration_s=dur,
                                frame_s=frame_s, name=sc.name, out_dir=out_dir)
    else:
        trace = record(sc.params.nominal(), events=sc.build_events(), device=sc.device, seed=seed, frame_s=frame_s,
                       name=sc.name, monitors=sc.monitors)
    trace["setup"] = {"key": setup, "label": s["label"], "about": s["about"], "disturbances": disturbances,
                      "seed": seed}
    return trace


def _api(folder: str, path: str, query: dict) -> dict:
    """Answer of the view server to /api/setups and /api/run. Only keys of data/setups.yaml are accepted."""
    if path == "/api/setups":
        cat = load_setups()
        return {"setups": [{"key": k, "label": v["label"], "about": v["about"], "needs": v.get("needs")}
                           for k, v in cat["setups"].items()],
                "disturbances": [{"key": k, "label": v["label"]} for k, v in cat["disturbances"].items()]}
    if path == "/api/run":
        setup, dist = query.get("setup", ""), query.get("disturbances", "none")
        seed = int(query.get("seed", "0"))
        rate = float(query["rate"]) if query.get("rate") else None
        if rate is not None and not 0.5 <= rate <= 1000.0:
            raise ValueError("rate must lie between 0.5 and 1000 mL/h")
        dur = 60.0 * float(query["duration_min"]) if query.get("duration_min") else None
        if dur is not None and not 60.0 <= dur <= 12 * 3600.0:
            raise ValueError("duration_min must lie between 1 and 720")
        # copies a firmware run needs (DLL, optics cache) go next to the served folder, not into it
        fw_out = Path(folder).parent / (Path(folder).name + "_firmware")
        with _RUN_LOCK:                       # one simulation at a time
            trace = record_setup(setup, dist, rate, seed, duration_s=dur, out_dir=fw_out)
            name = f"{setup}__{dist}__{trace['rate_mLh']:g}mLh__seed{seed}.json".replace("/", "_")
            out = Path(folder) / "traces"
            out.mkdir(exist_ok=True)
            (out / name).write_text(json.dumps(trace, separators=(",", ":")), encoding="utf-8")
        return {"trace": f"traces/{name}", "frames": len(trace["frames"]), "drops": len(trace["drops"]["t"])}
    raise KeyError(f"no such address: {path}")


def serve(folder: str | Path, port: int = 8765, open_browser: bool = True, block: bool = True):
    """Serve the folder on localhost (a browser does not load script modules from file://) and open it.

    The server also answers /api/setups and /api/run, which the setup list of the page uses to start a new run.
    It listens on 127.0.0.1 only.
    """
    folder = str(Path(folder).resolve())

    class Handler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *a, **k):
            super().__init__(*a, directory=folder, **k)

        def log_message(self, *a):          # quiet
            pass

        def do_GET(self):
            from urllib.parse import parse_qs, urlparse
            u = urlparse(self.path)
            if not u.path.startswith("/api/"):
                return super().do_GET()
            try:
                body, code = _api(folder, u.path, {k: v[0] for k, v in parse_qs(u.query).items()}), 200
            except Exception as e:          # the page shows the text
                body, code = {"error": f"{type(e).__name__}: {e}"}, 400
            data = json.dumps(body).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(data)

    socketserver.TCPServer.allow_reuse_address = True
    httpd = None
    for p in range(port, port + 20):
        try:
            httpd = http.server.ThreadingHTTPServer(("127.0.0.1", p), Handler)
            break
        except OSError:
            continue
    if httpd is None:
        raise OSError(f"no free port between {port} and {port + 19}")
    url = f"http://127.0.0.1:{httpd.server_address[1]}/index.html"
    print(f"Serving {folder} at {url} (Ctrl+C to stop)")
    if open_browser:
        webbrowser.open(url)
    if not block:
        threading.Thread(target=httpd.serve_forever, daemon=True).start()
        return httpd, url
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()
    return None, url
