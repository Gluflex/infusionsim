"""Tests of the Dripito v3 firmware adapter (infusionsim.adapters.dripito_v3).

The firmware tests need the bench folder of a Dripito v3 checkout (unpublished; set DRIPITO_V3_BENCH) and a
firmware DLL there; they are skipped when either is absent. The bench folder is only read: the adapter refuses writes under it, and the last test checks
that no file in the bench folder changed.
"""
import os
import re
import sys

import numpy as np
import pytest

sys.dont_write_bytecode = True
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"

from infusionsim.adapters import dripito_v3 as A  # noqa: E402
from infusionsim.line import ML, GravityLine  # noqa: E402
from infusionsim.patient import Patient  # noqa: E402
from infusionsim.scenario import make_params  # noqa: E402

BENCH = A.DEFAULT_BENCH
STATUS = A.bench_status(BENCH)
needs_bench = pytest.mark.skipif(not STATUS["bench"], reason="Dripito v3 bench or DLL absent: "
                                 + "; ".join(STATUS["missing"]))


def _params():
    return make_params(device={"type": "drop_rate_controller"}).nominal()


def _hyd(p):
    pat = Patient.from_params(p, [])
    line = GravityLine(p, seed=0)
    v_bag = (p["bag_nominal_mL"] + p["bag_overfill_mL"] + p["additive_mL"]) * ML
    line.prepare(pat.env(-1.0), v_bag, p["dose"], prime_with_drug=True, prime_waste=p["prime_waste_mL"] * ML)
    return A.LineHydraulics(line, pat, p_occ_mm=1.1, p_contact_mm=4.1, pinch_c=0.3, roller_closed_at_start=False)


def test_position_to_gap_mapping():
    h = _hyd(_params())
    assert h.gap_for_position(1.1) == 0.0
    assert h.gap_for_position(0.5) == 0.0
    assert h.gap_for_position(1.2) == pytest.approx(0.3 * 0.1e-3)
    assert h.gap_for_position(9.0) == pytest.approx(0.3 * 3.0e-3)       # capped at first contact (tube OD)
    h.step(0.01, 1.2)
    assert h.line.reg.h_el == pytest.approx(0.3 * 0.1e-3)
    assert not h.line.reg.closed
    h.step(0.01, 1.0)
    assert h.line.reg.closed and h.gap_m == 0.0


def test_shut_offs_stop_the_flow():
    h = _hyd(_params())
    for _ in range(3000):
        h.step(0.01, 1.25)
    assert h.q_out > 0.0 and h.q_in > 0.0
    h.can_occl = 1.0
    for _ in range(500):
        h.step(0.01, 1.25)
    assert h.q_out == 0.0
    h.can_occl = 0.0
    h.shut = True
    for _ in range(3000):
        h.step(0.01, 1.25)
    assert abs(h.q_out) < 1e-12 and h.gap_m == 0.0


@pytest.mark.skipif(not (BENCH / "dripito_bench" / "runner.py").exists(), reason="Dripito v3 bench absent")
def test_surface_covers_what_the_bench_uses():
    """Every hyd attribute that runner.py and ui_operator.py touch exists on LineHydraulics (read from the source)."""
    used = set()
    for f in ("runner.py", "ui_operator.py"):
        src = (BENCH / "dripito_bench" / f).read_text(encoding="utf-8")
        used |= set(re.findall(r"\bhyd\.([A-Za-z_]\w*(?:\.[A-Za-z_]\w*)?)", src))
    used.discard("cfg")
    h = _hyd(_params())
    missing = []
    for name in sorted(used):
        obj = h
        for part in name.split("."):
            if not hasattr(obj, part):
                missing.append(name)
                break
            obj = getattr(obj, part)
    assert not missing, f"LineHydraulics lacks {missing}"


@needs_bench
def test_write_guard_refuses_writes_in_the_bench():
    for r in A._guard_roots(BENCH.resolve()):
        A.protect(r)
    target = BENCH / "no_such_folder_adapter_test" / "x.txt"        # folder absent: nothing can be created
    with pytest.raises(PermissionError):
        open(target, "w")
    assert not target.parent.exists()


def _snapshot(root):
    out = {}
    for dp, _, fs in os.walk(root):
        for f in fs:
            p = os.path.join(dp, f)
            st = os.stat(p)
            out[p] = (st.st_size, st.st_mtime_ns)
    return out


@needs_bench
def test_firmware_trace_for_the_view(tmp_path):
    from infusionsim.view import record_setup, write_view
    before = _snapshot(BENCH)
    try:
        tr = record_setup("dripito_v3_firmware", "none", seed=3, frame_s=10.0, duration_s=120.0, out_dir=tmp_path / "fw")
    except A.AdapterUnavailable as e:
        pytest.skip(f"no usable firmware DLL: {e}")
    f = tr["frames"]
    assert tr["device"] == "dripito_v3_firmware" and tr["source"] == "gravity" and tr["setup"]["key"] == "dripito_v3_firmware"
    # the first frame when the firmware enters RUN (1 s after time 0), then every 10 s, then the last record
    assert 12 <= len(f) <= 14 and 0.9 < f[0]["t"] < 1.2 and f[-1]["t"] > 118.0
    assert all(b["t"] > a["t"] for a, b in zip(f, f[1:]))
    # drops are counted from the origin, by the line and by the firmware
    n = len(tr["drops"]["t"])
    assert n >= 10 and min(tr["drops"]["t"]) >= 0.0 and f[-1]["n_drops"] == n
    assert 0.9 * n <= f[-1]["n_detected"] <= n + 1
    v_fw, rate_fw = f[-1]["est"]["dripito_v3_firmware"]
    assert 0.3 < v_fw < 2.0 and f[0]["est"]["dripito_v3_firmware"][0] <= v_fw
    assert tr["firmware"]["start_up_s"] > 30.0 and tr["firmware"]["drops_before_origin"] >= 0
    assert 1.0 < f[-1]["valve_mm"] < 1.5                                            # pincher distance of the bench valve
    assert (write_view(tr, tmp_path / "view")).exists()
    assert _snapshot(BENCH) == before, "a file in the bench folder changed"


@needs_bench
def test_firmware_runs_against_gravityline(tmp_path):
    before = _snapshot(BENCH)
    p = _params()
    try:
        r = A.run_firmware(p, seed=3, duration_s=120.0, out_dir=tmp_path, name="pytest_short")
    except A.AdapterUnavailable as e:
        pytest.skip(f"no usable firmware DLL: {e}")
    i = r.info
    assert i["operator_phase"] == "run", "the firmware did not reach RUN against the line"
    assert i["app_kind"] == "core"
    assert i["drops_line"] >= 10
    assert i["fw_drop_count_end"] >= 0.9 * i["drops_line"]             # the bench optics passed the line's drops
    assert np.all(np.diff(r.v_del) >= -1e-9)
    v = r.at(120.0, "v_del") - r.at(0.0, "v_del")
    assert 0.2 < v < 2.0, v                                             # set 25 mL/h: 0.83 mL in 120 s
    assert (tmp_path / "pytest_short" / "log.txt").exists()
    assert _snapshot(BENCH) == before, "a file in the bench folder changed"
