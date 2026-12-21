"""Checks of the Monte Carlo collection and of the ranking, in particular when runs do not report the same outputs."""
import math
import warnings

import numpy as np
import pytest

from infusionsim import uq
from infusionsim.params import Param, ParamSet
from infusionsim.scenario import make_params
from infusionsim.uq import MCResult, collect_outputs, format_ranking, monte_carlo, rank_inputs

FAST = {"bag_nominal_mL": 20.0, "bag_overfill_mL": 2.0, "additive_mL": 0.0, "rate_mLh": 60.0, "tube_len_m": 1.0,
        "check_interval_min": 0.0}


class _StubResult:
    """What uq._one reads from a sim.Result, without a simulation. The run number decides which outputs exist:
    'sometimes' is absent in runs 1, 5, 9, ... and 'late' is absent in the first two runs."""

    def __init__(self, p, k):
        self.p, self.k = p, k
        self.alarms = []
        self.info = {"dose": 1.0, "mode_end": "run", "flush_done": False, "flush_too_late": False,
                     "rate_reachable": True}
        self.t = np.array([0.0, 10.0])
        self.m_del = np.array([0.0, p["x"]])
        self.v_del = np.array([0.0, 2.0 * p["x"]])

    def summary(self):
        s = {"y": 3.0 * self.p["x"] + 1.0}
        if self.k % 4 != 1:
            s["sometimes"] = -self.p["z"]
        if self.k >= 2:
            s["late"] = self.p["x"]
        return s


def _stub_run(p, events=(), device=None, seed=0):
    return _StubResult(p, seed)             # monte_carlo(seed=0) hands run number k to run k as its seed


def _stub_params():
    return ParamSet([Param("x", 0.5, dist={"type": "uniform", "low": 0.0, "high": 1.0}),
                     Param("z", 0.5, dist={"type": "uniform", "low": 0.0, "high": 1.0}),
                     Param("c", 3.0)])


def test_collect_outputs_takes_the_union_in_first_seen_order():
    out, missing = collect_outputs([{"a": 1.0, "b": 2.0}, {"b": 3.0, "c": 4.0}, {"a": 5.0}])
    assert list(out) == ["a", "b", "c"]
    np.testing.assert_array_equal(out["a"], [1.0, math.nan, 5.0])
    np.testing.assert_array_equal(out["b"], [2.0, 3.0, math.nan])
    np.testing.assert_array_equal(out["c"], [math.nan, 4.0, math.nan])
    assert missing == {"a": 1, "b": 1, "c": 2}
    out, missing = collect_outputs([{"a": 1.0, "b": 2.0}, {"b": 3.0, "a": 4.0}])     # same names, other order
    assert list(out) == ["a", "b"] and missing == {}


def test_runs_with_different_outputs_are_collected_and_counted(monkeypatch):
    """Regression: the collection took its names from the first run and crashed when a later run lacked one
    (and it dropped an output that the first run did not have)."""
    monkeypatch.setattr(uq, "run", _stub_run)
    with pytest.warns(RuntimeWarning, match="sometimes: 3 of 12, late: 2 of 12"):
        mc = monte_carlo(_stub_params(), n=12, seed=0, t_end_s=10.0, n_t=3, workers=1)
    x = np.array([s["x"] for s in mc.inputs])
    z = np.array([s["z"] for s in mc.inputs])
    assert list(mc.out) == ["y", "sometimes", "n_alarms", "restarts", "late"]
    assert mc.missing == {"sometimes": 3, "late": 2}
    assert all(len(v) == 12 for v in mc.out.values())
    np.testing.assert_array_equal(mc.out["y"], 3.0 * x + 1.0)
    lacks = np.arange(12) % 4 == 1
    assert np.isnan(mc.out["sometimes"][lacks]).all()
    np.testing.assert_array_equal(mc.out["sometimes"][~lacks], -z[~lacks])
    assert np.isnan(mc.out["late"][:2]).all()
    np.testing.assert_array_equal(mc.out["late"][2:], x[2:])
    assert mc.m_frac.shape == (12, 3) and mc.v_del.shape == (12, 3)

    # quantiles are those of the runs that have the output
    assert mc.n_valid("late") == 10 and mc.n_valid("y") == 12
    assert mc.quantiles("late") == pytest.approx(np.percentile(x[2:], (2.5, 25, 50, 75, 97.5)), rel=1e-12)
    assert mc.quantiles("sometimes", q=(50,)) == pytest.approx([np.median(-z[~lacks])], rel=1e-12)

    # the ranking is the ranking over the runs that have the output, and it says how many runs it left out
    rows = rank_inputs(mc, "late", bins=3)
    keep = [i for i in range(12) if i >= 2]
    only = MCResult(inputs=[mc.inputs[i] for i in keep], names=mc.names, out={"late": mc.out["late"][keep]},
                    t_grid=mc.t_grid, m_frac=mc.m_frac[keep], v_del=mc.v_del[keep])
    without_count = [{k: v for k, v in r.items() if k != "runs_without_output"} for r in rows]
    assert without_count == rank_inputs(only, "late", bins=3)
    assert all(r["runs_without_output"] == 2 for r in rows)
    assert rows[0]["input"] == "x" and rows[0]["srrc2"] > 0.9           # 'late' is x itself
    assert rows[0]["noise_floor_s1"] == pytest.approx(2 / 10)
    assert format_ranking(rows).endswith("2 runs did not report this output and are left out.")
    rows_y = rank_inputs(mc, "y", bins=3)
    assert all("runs_without_output" not in r for r in rows_y)
    assert "did not report" not in format_ranking(rows_y)


def test_ranking_needs_two_runs_with_a_value():
    mc = MCResult(inputs=[{"x": 0.1}, {"x": 0.2}, {"x": 0.3}], names=["x"],
                  out={"none": np.full(3, math.nan), "one": np.array([1.0, math.nan, math.nan])},
                  t_grid=np.zeros(1), m_frac=np.zeros((3, 1)), v_del=np.zeros((3, 1)))
    for name in ("none", "one"):
        with pytest.raises(ValueError, match="at least 2"):
            rank_inputs(mc, name)


def test_identical_outputs_are_collected_as_before(monkeypatch):
    """Regression of the usual case (every run reports the same outputs) on four runs of the line model: the
    arrays are, bit for bit, those of the earlier collection (names of the first run, one array per name)."""
    seen = []
    real_one = uq._one

    def recording_one(args):
        r = real_one(args)
        seen.append(r)
        return r

    monkeypatch.setattr(uq, "_one", recording_one)
    ps = make_params(overrides=dict(FAST, end_action="clamp"))
    with warnings.catch_warnings():
        warnings.simplefilter("error")                      # no warning about missing outputs
        mc = monte_carlo(ps, n=4, seed=1, workers=1)
    assert len(seen) == 4 and mc.missing == {}
    before = {k: np.array([r[0][k] for r in seen], dtype=float) for k in seen[0][0].keys()}
    assert list(mc.out) == list(before)
    for k, v in before.items():
        assert mc.out[k].dtype == v.dtype and mc.out[k].tobytes() == v.tobytes(), k
    assert {"delivered_fraction_end", "frac_tubing", "n_alarms", "restarts"} <= set(mc.out)
    np.testing.assert_array_equal(mc.m_frac, np.array([r[1] for r in seen]))
    np.testing.assert_array_equal(mc.v_del, np.array([r[2] for r in seen]))
    assert mc.info == [r[3] for r in seen]
    q = mc.quantiles("delivered_fraction_end")
    assert q.tobytes() == np.nanpercentile(before["delivered_fraction_end"], (2.5, 25, 50, 75, 97.5)).tobytes()
    assert mc.n_valid("delivered_fraction_end") == 4
    assert all("runs_without_output" not in r for r in rank_inputs(mc, "frac_tubing", bins=2))
