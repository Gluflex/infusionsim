"""Uncertainty propagation and ranking of the inputs.

    mc = monte_carlo(param_set, n=500, device=None, events=(), seed=0)
    table = rank_inputs(mc, "delivered_fraction_end")

Sampling: Latin hypercube over every parameter that has a distribution (params.ParamSet.sample). Each sample is a
full simulation. Ranking: two measures per input, (a) the squared standardised rank regression coefficient and
(b) a first-order index from binning (variance of the bin means of the output over its total variance). They
agree when the model is close to additive and monotonic; a large difference points to interactions or to a
non-monotonic effect. With n samples and b bins an input without any effect still shows about (b - 1) / n.

Outputs that not every run reports: the output names are the union over all runs, in the order in which they are
first seen. A run that does not report an output has NaN there, and MCResult.missing says for each such output
how many runs lacked it (monte_carlo also warns once). The statistics leave NaN out: quantiles are taken over
the runs that have a value (NaN if none has), and rank_inputs uses only the runs in which the output is finite,
with n and the noise floor counted over those runs. When all runs report the same outputs nothing changes.
"""
from __future__ import annotations

import math
import os
import warnings
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, field

import numpy as np

from .params import ParamSet
from .sim import run


@dataclass
class MCResult:
    inputs: list[dict]                 # one dict of sampled values per run
    names: list[str]                   # names of the sampled inputs
    out: dict                          # output name -> array over runs (NaN where a run did not report it)
    t_grid: np.ndarray                 # s
    m_frac: np.ndarray                 # runs x times: delivered drug mass / dose
    v_del: np.ndarray                  # runs x times: delivered volume, mL
    info: list[dict] = field(default_factory=list)
    missing: dict = field(default_factory=dict)   # output name -> number of runs that did not report it (if any)

    def band(self, what: str = "m_frac", q=(2.5, 25, 50, 75, 97.5)) -> np.ndarray:
        return np.percentile(getattr(self, what), q, axis=0)

    def quantiles(self, name: str, q=(2.5, 25, 50, 75, 97.5)) -> np.ndarray:
        """Percentiles of one output over the runs that have a value for it (NaN is left out; all NaN gives NaN)."""
        y = np.asarray(self.out[name], dtype=float)
        return np.nanpercentile(y, q)

    def n_valid(self, name: str) -> int:
        """Number of runs with a finite value of this output."""
        return int(np.isfinite(np.asarray(self.out[name], dtype=float)).sum())


def collect_outputs(summaries: list[dict]) -> tuple[dict, dict]:
    """Arrays over the runs from the summary dicts of the runs: (out, missing).

    The names are the union over all runs in first-seen order. A run without a name gets NaN; missing maps each
    name that at least one run lacked to the number of runs that lacked it."""
    names: dict[str, None] = {}
    for s in summaries:
        for k in s:
            names.setdefault(k)
    out, missing = {}, {}
    for k in names:
        out[k] = np.array([s.get(k, math.nan) for s in summaries], dtype=float)
        lacking = sum(1 for s in summaries if k not in s)
        if lacking:
            missing[k] = lacking
    return out, missing


def _one(args):
    p, events, device, seed, t_grid = args
    r = run(p, events=events, device=device, seed=seed)
    s = r.summary()
    s["n_alarms"] = float(len(r.alarms))
    s["restarts"] = float(r.info.get("restarts", 0))
    m = np.interp(t_grid, r.t, r.m_del) / r.info["dose"]
    v = np.interp(t_grid, r.t, r.v_del)
    keep = {k: r.info[k] for k in ("mode_end", "flush_done", "flush_too_late", "rate_reachable")}
    return s, m, v, keep


def monte_carlo(ps: ParamSet, n: int = 200, events=(), device: dict | None = None, seed: int = 0,
                t_end_s: float | None = None, n_t: int = 241, workers: int | None = None) -> MCResult:
    samples = ps.sample(n, seed=seed)
    nominal = ps.nominal()
    if t_end_s is None:
        t_end_s = nominal.get("t_max_factor", 4.0) * nominal["bag_nominal_mL"] / nominal["rate_mLh"] * 3600.0
    t_grid = np.linspace(0.0, t_end_s, n_t)
    events = list(events)
    jobs = [(p, events, device, seed * 100003 + k, t_grid) for k, p in enumerate(samples)]
    workers = workers or max(1, min(12, (os.cpu_count() or 2) - 2))
    if workers == 1 or n < 4:
        res = [_one(j) for j in jobs]
    else:
        with ProcessPoolExecutor(max_workers=workers) as ex:
            res = list(ex.map(_one, jobs, chunksize=max(1, n // (workers * 4))))
    out, missing = collect_outputs([r[0] for r in res])
    if missing:
        warnings.warn("monte_carlo: not every run reported every output; NaN stands in. Runs without the output: "
                      + ", ".join(f"{k}: {v} of {len(res)}" for k, v in missing.items()), RuntimeWarning, stacklevel=2)
    return MCResult(inputs=samples, names=ps.uncertain_names(), out=out, t_grid=t_grid,
                    m_frac=np.array([r[1] for r in res]), v_del=np.array([r[2] for r in res]),
                    info=[r[3] for r in res], missing=missing)


def _ranks(x: np.ndarray) -> np.ndarray:
    order = np.argsort(x, kind="stable")
    r = np.empty(len(x))
    r[order] = np.arange(len(x))
    # average ranks of ties
    _, inv, cnt = np.unique(x, return_inverse=True, return_counts=True)
    sums = np.zeros(len(cnt))
    np.add.at(sums, inv, r)
    return sums[inv] / cnt[inv]


def rank_inputs(mc: MCResult, output: str, bins: int = 8) -> list[dict]:
    """Inputs sorted by their share of the variance of one output. Returns a list of rows (dicts).

    Only the runs in which the output is finite enter (a run that did not report the output has NaN there); n in
    the noise floor is the number of those runs. If some runs did not report the output at all, every row carries
    their number as 'runs_without_output'."""
    y = np.asarray(mc.out[output], dtype=float)
    ok = np.isfinite(y)
    y = y[ok]
    n = len(y)
    if n < 2:
        raise ValueError(f"rank_inputs: output {output!r} has a finite value in {n} of {len(ok)} runs; "
                         "at least 2 are needed")
    var = y.var()
    cols, cats = [], []
    for name in mc.names:
        raw = [mc.inputs[i][name] for i in range(len(mc.inputs)) if ok[i]]
        if all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in raw):
            x = np.array(raw, dtype=float)
            is_cat = len(np.unique(x)) <= 5
        else:
            is_cat = True
            x = np.array([str(v) for v in raw])
        if is_cat:
            # replace each category by the mean output of that category (then it is ordered by its effect)
            x_num = np.zeros(n)
            for c in np.unique(x):
                x_num[x == c] = y[x == c].mean()
            s1 = sum((x == c).sum() * (y[x == c].mean() - y.mean()) ** 2 for c in np.unique(x)) / (n * var) if var > 0 else 0.0
        else:
            x_num = x
            edges = np.quantile(x, np.linspace(0, 1, bins + 1))
            idx = np.clip(np.searchsorted(edges, x, side="right") - 1, 0, bins - 1)
            s1 = sum((idx == b).sum() * (y[idx == b].mean() - y.mean()) ** 2 for b in range(bins) if (idx == b).any()) / (n * var) if var > 0 else 0.0
        cols.append(_ranks(x_num))
        cats.append((name, is_cat, float(s1)))
    a = np.column_stack(cols)
    a = (a - a.mean(axis=0)) / np.where(a.std(axis=0) > 0, a.std(axis=0), 1.0)
    ry = _ranks(y)
    ry = (ry - ry.mean()) / (ry.std() if ry.std() > 0 else 1.0)
    coef, *_ = np.linalg.lstsq(a, ry, rcond=None)
    r2 = 1.0 - float(np.sum((ry - a @ coef) ** 2) / np.sum(ry ** 2)) if n > a.shape[1] else math.nan
    rows = []
    for (name, is_cat, s1), c in zip(cats, coef):
        rows.append({"input": name, "srrc2": float(c * c), "sign": "+" if c > 0 else "-", "s1_binned": s1,
                     "categorical": is_cat})
    rows.sort(key=lambda r: -max(r["srrc2"], r["s1_binned"]))
    lacking = int(getattr(mc, "missing", {}).get(output, 0))
    for r in rows:
        r["r2_rank_regression"] = r2
        r["noise_floor_s1"] = (bins - 1) / n
        r["n_runs"] = n
        r["n_inputs"] = len(mc.names)
        if lacking:
            r["runs_without_output"] = lacking
    return rows


def format_ranking(rows: list[dict], top: int = 12) -> str:
    lines = ["| Rank | Input | Share (rank regression) | Share (binned) | Direction |", "|---|---|---|---|---|"]
    for i, r in enumerate(rows[:top], 1):
        d = "n/a" if r["categorical"] else ("more gives more" if r["sign"] == "+" else "more gives less")
        lines.append(f"| {i} | `{r['input']}` | {100 * r['srrc2']:.1f} % | {100 * r['s1_binned']:.1f} % | {d} |")
    if rows:
        lines.append("")
        lines.append(f"Rank regression explains {100 * rows[0]['r2_rank_regression']:.0f} % of the rank variance. "
                     f"An input without effect shows about {100 * rows[0]['noise_floor_s1']:.1f} % in the binned column.")
        n_runs, n_inputs = rows[0].get("n_runs"), rows[0].get("n_inputs")
        if n_runs is not None and n_inputs and n_runs < 10 * n_inputs:
            lines.append(f"Only {n_runs} runs for {n_inputs} sampled inputs. A ranking needs about 10 runs per input "
                         f"(here {10 * n_inputs}); with fewer the shares are mostly noise and can exceed 100 %. "
                         "Use the band of the output, not this ranking.")
        if rows[0].get("runs_without_output"):
            lines.append(f"{rows[0]['runs_without_output']} runs did not report this output and are left out.")
    return "\n".join(lines)
