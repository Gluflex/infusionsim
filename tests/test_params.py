import numpy as np
import pytest

from infusionsim.params import Param, ParamSet


def test_label_and_source_rules():
    with pytest.raises(ValueError):
        Param("x", 1.0, label="guess")
    with pytest.raises(ValueError):
        Param("x", 1.0, label="measured", source="")
    Param("x", 1.0, label="estimate")


def test_ppf_ranges():
    p = Param("u", 1.0, dist={"type": "uniform", "low": 0.0, "high": 2.0})
    assert p.ppf(0.25) == pytest.approx(0.5)
    p = Param("n", 0.0, dist={"type": "normal", "mean": 0.0, "sd": 1.0, "low": -1.0, "high": 1.0})
    assert -1.0 <= p.ppf(0.001) <= p.ppf(0.999) <= 1.0
    p = Param("l", 1.0, dist={"type": "lognormal", "median": 2.0, "gsd": 1.5})
    assert p.ppf(0.5) == pytest.approx(2.0)
    p = Param("t", 1.0, dist={"type": "triangular", "low": 0.0, "mode": 1.0, "high": 4.0})
    assert 0.0 < p.ppf(0.5) < 4.0
    p = Param("d", "a", dist={"type": "discrete", "values": ["a", "b"], "weights": [1, 3]})
    assert p.ppf(0.1) == "a" and p.ppf(0.9) == "b"


def test_latin_hypercube_covers_the_range():
    ps = ParamSet([Param("u", 0.5, dist={"type": "uniform", "low": 0.0, "high": 1.0}), Param("c", 3.0)])
    s = ps.sample(100, seed=1)
    u = np.sort([d["u"] for d in s])
    # one sample per stratum of width 1/100
    assert np.all(np.floor(u * 100) == np.arange(100))
    assert all(d["c"] == 3.0 for d in s)
    assert ps.uncertain_names() == ["u"]
