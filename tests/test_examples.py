"""The four worked examples of examples/ run in their quick form (docs/examples.md).

Each example has main(quick=False, out_dir=None). The tests call main(quick=True) with a temporary output folder
and check facts that hold on every platform: the files are written, the drug balance sums to the dose, a flush
delivers more than no flush, flow rises with the height of the bag. No number is compared with a tight threshold.
"""
import importlib.util
from pathlib import Path

import matplotlib
import pytest

matplotlib.use("Agg")

import infusionsim as isim  # noqa: E402

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
NAMES = ("device_developer", "pharmacist_flush", "teaching_gravity_line", "researcher_add_parameter")
NOTICE = "Research tool. Model results, not measurements. Nothing here is fit for clinical dosing decisions."


def load(name):
    spec = importlib.util.spec_from_file_location(f"example_{name}", EXAMPLES / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def registry():
    """The device example registers two device types; take them out again after the test."""
    before = dict(isim.DEVICES)
    yield
    isim.DEVICES.clear()
    isim.DEVICES.update(before)


def is_png(path: Path) -> bool:
    return path.is_file() and path.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"


@pytest.mark.parametrize("name", NAMES)
def test_notice_in_the_docstring_and_main_takes_quick_and_out_dir(name, registry):
    module = load(name)
    assert NOTICE in " ".join(module.__doc__.split())
    assert f"python examples/{name}.py" in module.__doc__
    args = module.main.__code__.co_varnames[:module.main.__code__.co_argcount]
    assert args[:2] == ("quick", "out_dir")


def test_device_developer(tmp_path, capsys, registry):
    module = load("device_developer")
    assert issubclass(module.StepController, isim.Device)
    res = module.main(quick=True, out_dir=tmp_path)
    assert capsys.readouterr().out.rstrip().endswith(NOTICE)
    assert is_png(tmp_path / "device_developer.png")
    assert isim.DEVICES["step_controller"] is module.StepController
    rows = res["rows"]
    assert {r["setup"] for r in rows} == set(res["results"])
    assert len(res["results"]) == 3
    for r in rows:
        # a drop counter with a fixed drop volume reads within a few percent of the truth; the bounds are wide
        assert r["true_mL"] > 0.0
        assert 0.8 < r["believed_mL"] / r["true_mL"] < 1.2
    # two devices on the same run are shown the same drops
    same_run = [r for r in rows if r["setup"] == "built-in drop_rate_controller"]
    assert len(same_run) == 2
    assert same_run[0]["believed_mL"] == pytest.approx(same_run[1]["believed_mL"], rel=1e-6)
    # the roller clamp alone falls behind the set rate (creep of the tube), and every run closes its drug balance
    clamp = next(r for r in rows if r["setup"] == "roller clamp alone")
    assert clamp["true_mL"] < res["planned_mL"]
    for r in res["results"].values():
        assert r.balance["sum"] == pytest.approx(r.info["dose"], rel=1e-6)


def test_pharmacist_flush(tmp_path, capsys):
    res = load("pharmacist_flush").main(quick=True, out_dir=tmp_path)
    out = capsys.readouterr().out
    assert out.rstrip().endswith(NOTICE)
    assert "plug mode agreed" in " ".join(out.split())
    assert is_png(tmp_path / "pharmacist_flush.png")
    rows = res["rows"]
    assert {r["mode"] for r in rows} == {"plug", "laminar"}
    for r in rows:
        assert r["balance_sum"] == pytest.approx(1.0, abs=1e-6)          # the drug balance sums to the dose
        assert 0.0 < r["delivered"] < 1.0
        assert r["set_liquid_mL"] > 0.0
        assert r["flush_done"] == (r["flush_mL"] > 0)
    for mode in ("plug", "laminar"):
        none = next(r for r in rows if r["mode"] == mode and r["flush_mL"] == 0)
        flush = next(r for r in rows if r["mode"] == mode and r["flush_mL"] > 0)
        assert flush["delivered"] > none["delivered"]                    # a flush delivers more than no flush
        assert flush["in_set"] < none["in_set"]
        assert none["in_set"] > 0.02                                     # without a flush part of the dose stays


def test_teaching_gravity_line(tmp_path, capsys):
    res = load("teaching_gravity_line").main(quick=True, out_dir=tmp_path)
    assert capsys.readouterr().out.rstrip().endswith(NOTICE)
    assert is_png(tmp_path / "teaching_gravity_line.png")
    heights, flows = res["height"]["height_m"], res["height"]["flow_mLh"]
    assert heights == sorted(heights) and len(heights) >= 3
    assert all(b > a > 0.0 for a, b in zip(flows, flows[1:]))            # flow rises with the height of the bag
    fluid = dict(zip(res["fluid"]["fluid"], res["fluid"]["flow_mLh"]))
    assert fluid["10 % dextrose"] < fluid["0.9 % saline"]                # the more viscous fluid runs slower
    for gap in res["fluid"]["gap_um"]:
        assert gap == pytest.approx(res["fluid"]["gap_ref_um"], rel=1e-3)   # with the same clamp opening
    assert res["time"]["flow_last_minute_mLh"] < res["time"]["flow_first_minute_mLh"]   # the flow falls with time


def test_researcher_add_parameter(tmp_path, capsys):
    res = load("researcher_add_parameter").main(quick=True, out_dir=tmp_path)
    out = capsys.readouterr().out
    assert out.rstrip().endswith(NOTICE)
    assert "1000 runs" in out and "noisy" in out
    assert is_png(tmp_path / "researcher_add_parameter.png")
    raw = res["overlay"].read_bytes()
    assert b"\r" not in raw
    assert "label: measured" in raw.decode("utf-8")
    before, after = res["label_counts_before"], res["label_counts_after"]
    assert after["measured"] == before["measured"] + 1
    assert after["estimate"] == before["estimate"] - 1
    assert sum(after.values()) == sum(before.values())
    assert "| estimate |" in res["table_row_before"]
    assert "| measured |" in res["table_row_after"] and "researcher_overlay.yaml" in res["table_row_after"]
    est, meas = res["sets"][0], res["sets"][-1]
    assert est["spread"]["n"] == meas["spread"]["n"] == res["n"] <= 48
    # the range of the input is narrower; what that does to the output is not asserted for so few runs
    assert meas["input_range"][1] - meas["input_range"][0] < est["input_range"][1] - est["input_range"][0]
    assert len(est["ranking"]) == res["n_inputs"]
    assert 1 <= meas["place"] <= res["n_inputs"]
