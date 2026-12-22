"""Setups of data/setups.yaml (what stands on the line) and the Dripito v1 and v2 sensing models."""
import json
import threading
import urllib.error
import urllib.request

import pytest

from infusionsim.adapters.dripito_versions import DripitoV1, DripitoV2, load_values
from infusionsim.devices import DEVICES, Device, Observation
from infusionsim.patient import load_disturbances, make_event
from infusionsim.sim import run
from infusionsim.view import _api, load_setups, record_setup, serve, setup_scenario


def test_catalogue_is_complete():
    cat = load_setups()
    assert list(cat["setups"]) == ["roller_clamp", "dripito_v1", "dripito_v2", "dripito_v3", "dripito_v3_firmware",
                                   "volumetric_pump", "lowcost_pump"]
    lib = load_disturbances()
    for d in cat["disturbances"].values():
        for e in d["events"]:
            assert e["name"] in lib
    for key, s in cat["setups"].items():
        if s.get("needs"):                         # not run by the simulator alone, see the test below
            with pytest.raises(ValueError, match="not run by the simulator alone"):
                setup_scenario(key, "bad_day")
            continue
        sc = setup_scenario(key, "bad_day")
        assert sc.params.nominal()["rate_mLh"] > 0
        for m in sc.monitors:
            assert m["type"] in DEVICES


def test_sources_of_the_dripito_versions_add_up():
    v = load_values()
    assert v["v1_miss_prob"] == pytest.approx(1 / (1430 + 154), rel=0.01)
    assert v["v2_miss_prob"] == pytest.approx(2 / (339 + 153 + 2), rel=0.02)
    assert v["v2_gap_rate_per_h"] == pytest.approx(3 * 3600 / (185.6 + 573.5 + 600.0 + 599.7), rel=0.01)
    est, true = [58.35, 49.84, 57.29, 41.59], [55.5, 55.8, 53.0, 51.8]
    assert v["v2_volume_ratio"] == pytest.approx([e / t for e, t in zip(est, true)], abs=0.001)


def _feed(dev, n=20000, interval=2.0, vol_uL=52.0, with_volumes=True):
    dev.drop_factor = 20.0
    dev.start(0.0, 30.0, 0.0)
    t, sent = 0.0, 0
    while sent < n:
        t += interval
        dev.step(Observation(t, [t - 0.05], float("nan"), None, [vol_uL] if with_volumes else None)
                 if with_volumes else Observation(t, [t - 0.05], float("nan"), None))
        sent += 1
    return t


def test_v1_misses_one_drop_in_about_1600():
    dev = DripitoV1(seed=3)
    _feed(dev, n=40000, with_volumes=False)
    missed = 40000 - dev.n_counted
    assert 10 <= missed <= 45                      # expectation 25
    assert dev.volume_mL == pytest.approx(dev.n_counted / 20.0)


def test_v2_sizes_drops_and_has_gaps():
    ratios = load_values()["v2_volume_ratio"]
    seen = set()
    for seed in range(12):
        dev = DripitoV2(seed=seed)
        assert dev.volume_ratio in ratios
        seen.add(dev.volume_ratio)
    assert len(seen) >= 3                          # the run factor differs from run to run
    dev = DripitoV2(seed=1, volume_ratio=1.0)
    t_end = _feed(dev, n=20000, vol_uL=52.0)
    hours = t_end / 3600.0
    assert 0.5 * 5.5 * hours <= dev.n_gaps <= 1.6 * 5.5 * hours
    # counted drops are sized at their true volume times the ratio, so the reading is low by the missed share only
    assert dev.volume_mL == pytest.approx(dev.n_counted * 0.052, rel=1e-6)
    share_missed = 1.0 - dev.n_counted / 20000
    assert 0.03 <= share_missed <= 0.10            # gaps: 5.5 per h of 38 s on average are 5.8 % of the time
    # without true volumes the nominal drop volume of the set stands in
    dev = DripitoV2(seed=1, volume_ratio=0.9, miss_prob=0.0, gap_rate_per_h=0.0)
    _feed(dev, n=100, with_volumes=False)
    assert dev.volume_mL == pytest.approx(100 * 0.9 / 20.0)


def test_runner_hands_true_drop_volumes_to_sensor_models():
    class Probe(Device):
        name = "probe"

        def __init__(self):
            super().__init__()
            self.vols = []

        def step(self, obs):
            assert obs.drop_volumes_uL is not None and len(obs.drop_volumes_uL) == len(obs.drop_times)
            self.vols += obs.drop_volumes_uL
            return super().step(obs)

    probe = Probe()
    sc = setup_scenario("roller_clamp")
    r = run(sc.params.nominal(), monitors=[probe], t_max_s=600.0)
    assert len(probe.vols) == probe.n_counted > 50
    assert sum(probe.vols) * 1e-3 == pytest.approx(float(r.drop_vols[:len(probe.vols)].sum()), rel=1e-9)
    # a result key that only some runs carry breaks the Monte Carlo collection (it did for microdrip_60)
    assert r.balance["left_in_replaced_bag"] == 0.0 and "frac_left_in_replaced_bag" in r.summary()


def test_pump_without_pressure_sensor_keeps_turning():
    lib = load_disturbances()
    kink = [make_event("tube_kinked", 600.0, lib)]
    with_sensor = setup_scenario("volumetric_pump").params.nominal()
    without = setup_scenario("lowcost_pump").params.nominal()
    assert without["pump_downstream_sensor"] == 0 and "pump_downstream_sensor" not in with_sensor
    a = run(with_sensor, events=kink, t_max_s=1500.0)
    b = run(without, events=list(kink), t_max_s=1500.0)
    assert any("occlusion_downstream" in name for _, name in a.alarms)
    assert not any("occlusion" in name for _, name in b.alarms)


def test_firmware_setup_says_what_it_needs_when_the_bench_is_absent(tmp_path, monkeypatch):
    from infusionsim.adapters import dripito_v3 as A
    listed = {s["key"]: s for s in _api(str(tmp_path), "/api/setups", {})["setups"]}
    assert listed["dripito_v3_firmware"]["needs"] == "dripito_v3_bench" and listed["roller_clamp"]["needs"] is None
    assert "DRIPITO_V3_BENCH" in listed["dripito_v3_firmware"]["about"]
    # with no bench the run stops before anything is loaded, with a message a person can act on
    monkeypatch.delenv("DRIPITO_V3_BENCH", raising=False)
    monkeypatch.setattr(A, "DEFAULT_BENCH", tmp_path / "no_bench_here")
    with pytest.raises(A.AdapterUnavailable, match="DRIPITO_V3_BENCH") as e:
        record_setup("dripito_v3_firmware", "none", out_dir=tmp_path / "fw")
    assert "not published" in str(e.value) and not (tmp_path / "fw").exists()
    # the view server hands that text to the page
    httpd, url = serve(tmp_path, port=0, open_browser=False, block=False)
    try:
        with pytest.raises(urllib.error.HTTPError) as he:
            urllib.request.urlopen(url.rsplit("/", 1)[0] + "/api/run?setup=dripito_v3_firmware", timeout=30)
        body = json.load(he.value)
        assert he.value.code == 400 and body["error"].startswith("AdapterUnavailable") and "DRIPITO_V3_BENCH" in body["error"]
    finally:
        threading.Thread(target=httpd.shutdown).start()
        httpd.server_close()


def test_view_server_runs_a_setup(tmp_path):
    from infusionsim.view import write_view
    trace = record_setup("dripito_v1", "none", frame_s=120.0, overrides={"bag_nominal_mL": 50.0})
    assert trace["setup"]["key"] == "dripito_v1" and "dripito_v1" in trace["frames"][-1]["est"]
    write_view(trace, tmp_path)
    # port 0: the operating system picks a free port and serve() reports it in the address it returns, so two test
    # runs on one machine (or a port that is in use) cannot collide
    httpd, url = serve(tmp_path, port=0, open_browser=False, block=False)
    try:
        base = url.rsplit("/", 1)[0]
        assert httpd.server_address[1] > 0 and base == f"http://127.0.0.1:{httpd.server_address[1]}"
        cat = json.load(urllib.request.urlopen(base + "/api/setups", timeout=30))
        assert [s["key"] for s in cat["setups"]][:2] == ["roller_clamp", "dripito_v1"]
        with pytest.raises(urllib.error.HTTPError):
            urllib.request.urlopen(base + "/api/run?setup=no_such_setup", timeout=30)
        out = json.load(urllib.request.urlopen(base + "/api/run?setup=volumetric_pump&disturbances=none&rate=100",
                                               timeout=300))
        got = json.load(urllib.request.urlopen(base + "/" + out["trace"], timeout=30))
        assert got["source"] == "pump" and got["rate_mLh"] == 100.0 and got["setup"]["key"] == "volumetric_pump"
    finally:
        threading.Thread(target=httpd.shutdown).start()
        httpd.server_close()
