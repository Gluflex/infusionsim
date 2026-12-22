"""The trace for the 3D view: it must carry the numbers of the run, not numbers of its own."""
import json

import pytest

from infusionsim.patient import make_event
from infusionsim.scenario import make_params
from infusionsim.sim import run
from infusionsim.view import DROP_DISPLAY, record, write_view

FAST = {"bag_nominal_mL": 20.0, "bag_overfill_mL": 2.0, "additive_mL": 0.0, "rate_mLh": 60.0, "tube_len_m": 1.0,
        "prime_with_drug": 0, "end_action": "clamp"}


def test_trace_carries_the_run(tmp_path):
    dev = {"type": "drop_rate_controller"}
    p = make_params(overrides=FAST, device=dev).nominal()
    ev = [make_event("arm_raised", 300.0)]
    tr = record(p, events=ev, device=dev, seed=3, frame_s=30.0, name="t")
    r = run(p, events=[make_event("arm_raised", 300.0)], device=dev, seed=3)

    # same run: drop times, volumes and the delivered dose are those of sim.run
    assert len(tr["drops"]["t"]) == len(r.drop_times)
    assert tr["drops"]["t"][10] == pytest.approx(r.drop_times[10], abs=1e-3)
    assert 40.0 < tr["drops"]["v_uL"][10] < 65.0
    assert tr["frames"][-1]["m_del"] == pytest.approx(r.m_del[-1] / r.info["dose"], abs=1e-4)
    assert tr["summary"]["delivered_fraction_end"] == pytest.approx(r.summary()["delivered_fraction_end"], abs=1e-9)

    f0, fl = tr["frames"][0], tr["frames"][-1]
    assert f0["c_bag"] == pytest.approx(1.0) and max(f0["c_tube"]) == 0.0          # primed with carrier
    assert max(fl["c_tube"]) > 0.9                                                   # the drug front has passed
    assert sum(fl["bal"].values()) == pytest.approx(1.0, abs=2e-3)
    ts = [f["t"] for f in tr["frames"]]
    assert ts == sorted(ts)
    zs = [f["z_site"] for f in tr["frames"]]
    assert max(zs) > min(zs)                                                         # the arm moved
    assert tr["events"][0]["name"] == "arm_raised"
    assert tr["drop_display"] == DROP_DISPLAY

    index = write_view(tr, tmp_path / "view")
    assert index.is_file()
    assert (index.parent / "vendor" / "three.module.js").is_file()
    head = (index.parent / "assets" / "patient_head.glb").read_bytes()
    assert head[:4] == b"glTF" and int.from_bytes(head[8:12], "little") == len(head)
    back = json.loads((index.parent / "trace.json").read_text(encoding="utf-8"))
    assert len(back["frames"]) == len(tr["frames"])
