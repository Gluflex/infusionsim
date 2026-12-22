"""Command line: infusionsim run | mc | view | params | components | disturbances.

    infusionsim run scenarios/dripito_case.yaml --plot out/run.png
    infusionsim mc scenarios/dripito_case.yaml -n 200
    infusionsim params                 table of all parameters with source and label
    infusionsim params my_case.yaml    the same for one scenario, with its components and overrides
    infusionsim components             the component library: sets, cannulas, bags, fluids, extensions
    infusionsim disturbances           the disturbance library

Research tool. Nothing it prints is fit for clinical dosing decisions.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np

from .adapters import dripito_versions  # noqa: F401  (registers the device types dripito_v1 and dripito_v2)
from .params import ParamSet
from .patient import load_disturbances
from .scenario import Scenario, ScenarioError, load_scenario, make_params
from .sim import run

NOTE = "Research tool. Model results, not measurements. Nothing here is fit for clinical dosing decisions."


def _scenario(path: str | None) -> Scenario:
    if path:
        return load_scenario(path)
    return Scenario(name="dripito_case (built-in base parameters)", params=make_params())


def plot_run(r, path: str, title: str = "") -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(3, 1, figsize=(9, 9), sharex=True)
    th = r.t / 3600.0
    ax[0].plot(th, 100 * r.m_del / r.info["dose"], "C3", label="drug through the cannula tip")
    ax[0].plot(th, 100 * r.intended_m() / r.info["dose"], "k--", lw=1, label="intended")
    ax[0].set_ylabel("percent of the dose")
    ax[0].legend(fontsize=8)
    ax[1].plot(th, r.v_del, "C0", label="volume through the cannula tip")
    ax[1].plot(th, r.n_detected / (r.info["target_drops_per_min"] * 60.0 / r.info["rate_mLh"]), "C2", lw=1,
               label="detected drops x nominal drop volume")
    for k, (name, e) in enumerate(r.est.items()):
        ax[1].plot(th, e["v"], color=f"C{4 + k}", lw=1, ls="-.", label=f"reading of {name}")
    ax[1].plot(th, np.minimum(r.intended_v(), r.info["rate_mLh"] * r.info["t_intended_s"] / 3600.0), "k--", lw=1, label="intended")
    ax[1].set_ylabel("mL")
    ax[1].legend(fontsize=8)
    ax[2].plot(th, r.q_can, "C0", lw=0.8, label="flow at the cannula")
    ax[2].axhline(r.info["rate_mLh"], color="k", ls="--", lw=1)
    ax[2].set_ylim(0, 2.5 * r.info["rate_mLh"])
    ax[2].set_ylabel("mL/h")
    ax[2].set_xlabel("time (h)")
    ax2 = ax[2].twinx()
    ax2.plot(th, r.p_ven, "C1", lw=0.6, alpha=0.7)
    ax2.set_ylabel("venous pressure at the site (mmHg)", color="C1")
    ax[0].set_title(title)
    fig.tight_layout()
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=130)


def cmd_run(a) -> int:
    sc = _scenario(a.scenario)
    r = run(sc.params.nominal(), events=sc.build_events(), device=sc.device, seed=a.seed, monitors=sc.monitors)
    print(f"Scenario: {sc.name}")
    if sc.line:
        print("Line: " + ", ".join(f"{k} {v if isinstance(v, str) else [e if isinstance(e, str) else e.get('name') for e in v]}"
                                   for k, v in sc.line.items()))
    print(f"Flow set by: {'volumetric pump' if r.info['source'] == 'pump' else 'gravity'}")
    print(f"Device: {sc.device['type'] if sc.device else 'none' if r.info['source'] == 'pump' else 'none (roller clamp)'}")
    d = r.info["dose"]
    print(f"Intended: {d:g} dose units in {r.info['t_intended_s'] / 3600:.2f} h at {r.info['rate_mLh']:g} mL/h")
    for k, v in r.summary().items():
        if not k.startswith("frac_"):
            print(f"  {k:40s} {v:8.3f}")
    print("Where the drug is at the end (fraction of the dose):")
    for k, v in r.balance.items():
        if k != "sum":
            print(f"  {k:40s} {v / d:8.4f}")
    print(f"  {'sum':40s} {r.balance['sum'] / d:8.4f}")
    left = r.info["set_liquid_end_mL"]
    print(f"Liquid left in the set at the end: {left['total']:.2f} mL ("
          + ", ".join(f"{k} {v:.2f}" for k, v in left.items() if k != "total") + ")")
    if r.alarms:
        print("Alarms:", ", ".join(f"{t / 60:.1f} min {name}" for t, name in r.alarms))
    if r.est:
        print(f"Readings at the end (true volume through the cannula tip {r.v_del[-1]:.2f} mL):")
        for name, e in r.est.items():
            print(f"  {name:40s} {e['v'][-1]:8.2f} mL")
    print(NOTE)
    if a.plot:
        plot_run(r, a.plot, sc.name)
        print("Plot written to", a.plot)
    if a.csv:
        Path(a.csv).parent.mkdir(parents=True, exist_ok=True)
        cols = ("t", "v_del", "m_del", "v_dripped", "n_drops", "n_detected", "q_can", "q_drip", "p_ven", "valve_mm", "gap_um")
        data = [getattr(r, c) for c in cols]
        for name, e in r.est.items():
            cols += (f"v_{name}", f"q_{name}")
            data += [e["v"], e["q"]]
        if r.hook_g is not None:
            cols += ("hook_g",)
            data.append(r.hook_g)
        np.savetxt(a.csv, np.column_stack(data), delimiter=",", header=",".join(cols), comments="")
        print("Time series written to", a.csv)
    return 0


def cmd_view(a) -> int:
    from .view import load_setups, record, record_setup, serve, write_view
    if a.list_setups:
        cat = load_setups()
        for k, v in cat["setups"].items():
            mark = "  [not run by the simulator alone: needs a local Dripito v3 bench]" if v.get("needs") else ""
            print(f"{k:20s} {v['label']}{mark}\n{'':20s} {v['about']}")
        print("Disturbance sets: " + ", ".join(cat["disturbances"]))
        return 0
    if a.setup:
        if a.scenario:
            raise SystemExit("give a scenario file or --setup, not both")
        from .adapters.dripito_v3 import AdapterUnavailable
        try:
            trace = record_setup(a.setup, a.disturbances, a.rate, seed=a.seed, frame_s=a.frame_s)
        except AdapterUnavailable as e:
            print(e, file=sys.stderr)
            return 2
    else:
        sc = _scenario(a.scenario)
        trace = record(sc.params.nominal(), events=sc.build_events(), device=sc.device, seed=a.seed,
                       frame_s=a.frame_s, name=sc.name, monitors=sc.monitors)
    index = write_view(trace, a.out)
    print(f"View written to {index.parent} ({len(trace['frames'])} frames, {len(trace['drops']['t'])} drops)")
    if a.no_serve:
        print("Serve that folder over http to open it (a browser does not load it from file://), for example:")
        print(f"  python -m http.server --directory {index.parent} 8765")
        return 0
    serve(index.parent, port=a.port)
    return 0


def cmd_mc(a) -> int:
    from .uq import format_ranking, monte_carlo, rank_inputs
    sc = _scenario(a.scenario)
    mc = monte_carlo(sc.params, n=a.n, events=sc.build_events(), device=sc.device, seed=a.seed, workers=a.workers)
    print(f"Scenario: {sc.name}, {a.n} samples, {len(mc.names)} uncertain inputs")
    print(f"{'output':40s}   2.5 %     25 %   median     75 %   97.5 %")
    for k in ("delivered_fraction_at_intended_end", "delivered_fraction_end", "volume_ratio_at_intended_end",
              "t_bag_empty_h", "frac_tubing", "frac_chamber_pool", "frac_priming_waste"):
        print(f"{k:40s} " + " ".join(f"{x:8.3f}" for x in mc.quantiles(k)))
    for out in ("delivered_fraction_at_intended_end", "delivered_fraction_end"):
        print(f"\nRanked causes of the spread of {out}:")
        print(format_ranking(rank_inputs(mc, out), top=a.top))
    print("\n" + NOTE)
    return 0


def cmd_params(a) -> int:
    """Every parameter with value, distribution, label, source and where it comes from."""
    files = a.files or ["params_base"]
    if len(files) == 1 and Path(files[0]).is_file() and _is_scenario(files[0]):
        ps = load_scenario(files[0]).params
    else:
        ps = ParamSet.from_package(*files)
    print(ps.table())
    counts = ps.label_counts()
    print("\nLabels: " + ", ".join(f"{n} {k}" for k, n in counts.items()) + f" ({len(ps)} entries).")
    return 0


def _is_scenario(path: str) -> bool:
    """True if the YAML file is a scenario (it has scenario keys) and not a parameter file."""
    import yaml
    with open(path, encoding="utf-8") as f:
        raw = yaml.safe_load(f) or {}
    return any(k in raw for k in ("params", "line", "set", "events", "device", "monitors"))


def cmd_components(a) -> int:
    from .components import table
    print(table(a.kind))
    return 0


def cmd_disturbances(a) -> int:
    print("| Name | Changes | Magnitude | Range | Time course (rise, hold, fall s) | Label | Source |")
    print("|---|---|---|---|---|---|---|")
    for name, s in load_disturbances().items():
        rep = f", x{s['repeats']} every {s['period']} s" if s.get("repeats", 1) > 1 else ""
        print(f"| {name} | {s['kind']} | {s['magnitude']} | {s.get('range', '')} | {s.get('rise', 0)}, {s.get('hold', 0)}, "
              f"{s.get('fall', 0)}{rep} | {s['label']} | {s['source']} |")
    return 0


def main(argv=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(prog="infusionsim", description="Gravity infusion line simulator (research tool, not for clinical dosing decisions).")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("run", help="run one scenario with nominal parameters")
    p.add_argument("scenario", nargs="?")
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--plot")
    p.add_argument("--csv")
    p.set_defaults(func=cmd_run)
    p = sub.add_parser("view", help="3D view of one run in the browser (plays back model output)")
    p.add_argument("scenario", nargs="?")
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--out", default="out/view")
    p.add_argument("--frame-s", type=float, default=20.0, help="time between stored frames, s")
    p.add_argument("--port", type=int, default=8765)
    p.add_argument("--no-serve", action="store_true", help="write the files only")
    p.add_argument("--setup", help="start with a setup of data/setups.yaml instead of a scenario file "
                                   "(the page can switch between all of them)")
    p.add_argument("--disturbances", default="none", help="disturbance set of data/setups.yaml, with --setup")
    p.add_argument("--rate", type=float, default=None, help="rate in mL/h, with --setup")
    p.add_argument("--list-setups", action="store_true", help="print the setups and stop")
    p.set_defaults(func=cmd_view)
    p = sub.add_parser("mc", help="Monte Carlo over the uncertain parameters, with ranking")
    p.add_argument("scenario", nargs="?")
    p.add_argument("-n", type=int, default=200)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--workers", type=int, default=None)
    p.add_argument("--top", type=int, default=10)
    p.set_defaults(func=cmd_mc)
    p = sub.add_parser("params", help="print every parameter with label and source (of parameter files, or of "
                                       "one scenario file with its components and overrides)")
    p.add_argument("files", nargs="*")
    p.set_defaults(func=cmd_params)
    p = sub.add_parser("components", help="print the component library (sets, cannulas, bags, fluids, extensions)")
    p.add_argument("kind", nargs="?", choices=["set", "cannula", "bag", "fluid", "extension"])
    p.set_defaults(func=cmd_components)
    p = sub.add_parser("disturbances", help="print the disturbance library")
    p.set_defaults(func=cmd_disturbances)
    a = ap.parse_args(argv)
    try:
        return a.func(a)
    except ScenarioError as e:
        print(f"Scenario file not usable: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
