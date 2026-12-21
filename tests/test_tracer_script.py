"""Checks of validation/tracer_timecourse.py in its demo mode (synthetic data, no measurement needed)."""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "validation" / "tracer_timecourse.py"
DEMO_ROOT = ROOT / "out" / "tracer_demo"
TEMPLATES = ROOT / "research" / "data" / "tracer_bench_template"
LABEL = "SYNTHETIC DATA, NOT A MEASUREMENT"


def call(*args):
    return subprocess.run([sys.executable, str(SCRIPT), *args], cwd=ROOT, capture_output=True, text=True,
                          encoding="utf-8", timeout=120)


@pytest.fixture
def demo_dir():
    """A temporary folder under out/tracer_demo/, the only place the script accepts for synthetic output."""
    DEMO_ROOT.mkdir(parents=True, exist_ok=True)
    d = Path(tempfile.mkdtemp(prefix="pytest_", dir=DEMO_ROOT))
    yield d
    shutil.rmtree(d, ignore_errors=True)


def test_demo_from_plug_is_matched_better_by_plug(demo_dir):
    r = call("--demo", "--demo-truth", "plug", "--demo-dir", str(demo_dir))
    assert r.returncode == 0, r.stderr
    assert LABEL in r.stdout
    for name in ("demo_setup.yaml", "demo_run.csv", "demo_plot.png", "demo_result.json"):
        assert (demo_dir / name).stat().st_size > 0, name
    assert LABEL in (demo_dir / "demo_run.csv").read_text(encoding="utf-8").splitlines()[0]
    res = json.loads((demo_dir / "demo_result.json").read_text(encoding="utf-8"))
    assert res["synthetic"] is True and res["label"] == LABEL
    lam, plug = res["modes"]["laminar"], res["modes"]["plug"]
    assert plug["rms_transition"] < lam["rms_transition"]
    assert plug["rms_run"] < lam["rms_run"]
    assert plug["verdict"] == "agrees"
    assert lam["verdict"] != "agrees"
    # the three levels of the plug model lie within 10 percent of the synthetic data
    assert all(abs(plug["dev_V"][k]) <= 0.10 for k in ("0.05", "0.5", "0.95"))


def test_synthetic_output_is_refused_outside_the_demo_folder(tmp_path):
    r = call("--demo", "--demo-dir", str(tmp_path))
    assert r.returncode != 0
    assert "only" in r.stderr
    assert not any(tmp_path.iterdir())


def test_templates_hold_no_data_and_are_refused():
    assert sorted(p.name for p in TEMPLATES.iterdir()) == ["README.md", "run_template.csv", "setup_template.yaml"]
    rows = [ln for ln in (TEMPLATES / "run_template.csv").read_text(encoding="utf-8").splitlines()
            if ln.strip() and not ln.lstrip().startswith("#")]
    assert rows == ["t_s,outlet_mass_g,tracer_reading,c_rel,u_c_rel,note"]
    assert "NO measurement" in (TEMPLATES / "README.md").read_text(encoding="utf-8")
    r = call(str(TEMPLATES / "setup_template.yaml"), str(TEMPLATES / "run_template.csv"))
    assert r.returncode != 0
    assert "template" in (r.stderr + r.stdout)
