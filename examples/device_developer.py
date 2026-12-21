"""Worked example for someone who builds a drip monitor or a drip controller.

    python examples/device_developer.py

Two small devices are written here as subclasses of infusionsim.Device, with nothing but what
docs/device_interface.md documents:

  FixedDropMonitor   counts the drops it is shown and multiplies by one fixed drop volume
  StepController     the same reading, and it moves the pinch valve by one small fixed step when the drop rate
                     is off target

Both are registered under a name and then run on the same disturbed infusion (crying, an arm raised, an elbow
flexed) and the same seed as two things the package provides: the roller clamp alone and the built-in
drop_rate_controller. The printed table sets the true volume at the cannula against what each device believes.
The figure out/examples/device_developer.png shows the flow at the cannula and the error of each reading.

The controller here is a teaching device. It is not a design, and its numbers (step, band, alarm time) are
choices made for this example.

Research tool. Model results, not measurements. Nothing here is fit for clinical dosing decisions.
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

import numpy as np

import infusionsim as isim

NOTICE = "Research tool. Model results, not measurements. Nothing here is fit for clinical dosing decisions."
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out" / "examples"

# reference palette (dataviz skill, light mode): categorical slots 1 to 3, neutral for the set rate and bands
C1, C2, C3, C_SET, C_BAND = "#257de0", "#f47230", "#00b894", "#8c8c8c", "#e6e6e6"
C_TEXT, C_TEXT2, C_GRID = "#191919", "#666666", "#e7e7e7"


# ------------------------------------------------------------------------------------------- the two devices
class FixedDropMonitor(isim.Device):
    """A monitor: volume = detected drops x one fixed drop volume, rate from the last few drop intervals.

    It sees only Observation.t and Observation.drop_times, as a device with one light barrier would.
    """
    name = "fixed_drop_monitor"
    period_s = 0.1                      # the simulator calls step() every period_s of simulated time

    def __init__(self, drop_uL: float = 50.0, n_rate: int = 5):
        self.drop_mL = drop_uL / 1000.0     # 50 uL is the nominal drop of a 20 drops/mL set
        self.n_rate = n_rate                # the rate is the mean over this many drop intervals
        self.n_drops = 0
        self.recent: list[float] = []       # times of the last n_rate + 1 drops
        self.t_now = 0.0

    def start(self, t, target_drops_per_min, valve_position_mm):
        # Called at the start and again when a person restarts the device after an alarm.
        # The drop count is kept, so the volume does not fall back to zero on a restart.
        self.target_drops_per_min = target_drops_per_min

    def see(self, obs: isim.Observation) -> int:
        """Book the drops of this call; returns how many there were."""
        self.t_now = obs.t
        for t_drop in obs.drop_times:
            self.n_drops += 1
            self.recent.append(t_drop)
        del self.recent[:-(self.n_rate + 1)]
        return len(obs.drop_times)

    def step(self, obs: isim.Observation) -> isim.Command:
        self.see(obs)
        return isim.Command()               # a monitor commands nothing

    @property
    def volume_mL(self) -> float:
        return self.n_drops * self.drop_mL

    @property
    def rate_mLh(self) -> float:
        if len(self.recent) < 2:
            return 0.0
        span = max(self.recent[-1] - self.recent[0], self.t_now - self.recent[0] - self.mean_interval())
        return 3600.0 * (len(self.recent) - 1) / span * self.drop_mL

    def mean_interval(self) -> float:
        return (self.recent[-1] - self.recent[0]) / (len(self.recent) - 1)


class StepController(FixedDropMonitor):
    """A controller: after every n_avg drops it compares their mean interval with the target interval and moves
    the pincher by one fixed step, open when the drops come too slowly and closed when they come too fast.

    A larger valve position is a wider opening (docs/device_interface.md: the gap of the pinched tube is
    pinch_c * (position - valve_x_occ_mm)). After alarm_intervals target intervals without a drop it raises
    "no_drops" and closes; the simulator then lets a person restart it after alarm_response_min.
    """
    name = "step_controller"

    def __init__(self, step_mm: float = 0.0005, band: float = 0.03, n_avg: int = 3, alarm_intervals: float = 10.0,
                 settle_s: float = 60.0, drop_uL: float = 50.0):
        super().__init__(drop_uL=drop_uL)
        self.step_mm, self.band, self.n_avg = step_mm, band, n_avg
        self.alarm_intervals, self.settle_s = alarm_intervals, settle_s

    def start(self, t, target_drops_per_min, valve_position_mm):
        super().start(t, target_drops_per_min, valve_position_mm)
        self.t_target = 60.0 / target_drops_per_min     # s between two drops at the target rate
        self.x = valve_position_mm                      # the position a person has set
        self.t_hold = t + self.settle_s                 # only watch for a while after a start or restart
        self.t_last_drop = t
        self.block: list[float] = []                    # drops since the last decision
        self.stopped = False

    def step(self, obs: isim.Observation) -> isim.Command:
        self.see(obs)
        cmd = isim.Command()
        if self.stopped:
            return cmd
        for t_drop in obs.drop_times:
            self.t_last_drop = t_drop
            if t_drop < self.t_hold:
                continue
            self.block.append(t_drop)
            if len(self.block) > self.n_avg:
                interval = (self.block[-1] - self.block[0]) / self.n_avg
                if interval > self.t_target * (1.0 + self.band):
                    self.x += self.step_mm              # too slow: open one step
                    cmd.valve_target_mm = self.x
                elif interval < self.t_target * (1.0 - self.band):
                    self.x -= self.step_mm              # too fast: close one step
                    cmd.valve_target_mm = self.x
                self.block = self.block[-1:]
        if obs.t - self.t_last_drop > self.alarm_intervals * self.t_target:
            self.stopped = True
            return isim.Command(alarm="no_drops", close=True)
        return cmd


# Register both under a name, so that a scenario file or a dictionary can refer to them by `type`.
isim.DEVICES["fixed_drop_monitor"] = FixedDropMonitor
isim.DEVICES["step_controller"] = StepController


# ------------------------------------------------------------------------------------------------- the runs
def scenarios(quick: bool) -> tuple[list[isim.Scenario], list[dict], float]:
    """The three setups on the same disturbed infusion: (scenarios, events, simulated time in s)."""
    if quick:
        events, t_end = [{"name": "crying", "t_min": 5}, {"name": "arm_raised", "t_min": 10},
                         {"name": "elbow_flexed", "t_min": 16}], 26 * 60.0
    else:
        events, t_end = [{"name": "crying", "t_min": 20}, {"name": "arm_raised", "t_min": 40},
                         {"name": "elbow_flexed", "t_min": 70}], 120 * 60.0
    watcher = {"type": "fixed_drop_monitor", "name": "fixed_drop_monitor"}
    builtin = {"type": "drop_rate_controller"}
    mine = {"type": "step_controller"}
    # check_interval_min 0: the roller clamp is set once and nobody resets it. The base file would have a nurse
    # reset it every hour with a random error, which hides what the clamp alone does.
    return [
        isim.Scenario("roller clamp alone", isim.make_params(overrides={"check_interval_min": 0}), events,
                      device=None, monitors=[watcher]),
        isim.Scenario("built-in drop_rate_controller", isim.make_params(device=builtin), events, device=builtin,
                      monitors=[watcher]),
        isim.Scenario("step_controller (this example)", isim.make_params(device=mine), events, device=mine),
    ], events, t_end


def flow_60s(r: isim.Result) -> tuple[np.ndarray, np.ndarray]:
    """Mean flow at the cannula over the last 60 s, mL/h, from the delivered volume."""
    g = np.arange(60.0, r.t[-1] + 1e-6, 10.0)
    return g, (np.interp(g, r.t, r.v_del) - np.interp(g - 60.0, r.t, r.v_del)) * 60.0


def style(ax):
    ax.grid(True, color=C_GRID, lw=0.6)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(C_TEXT2)
    ax.tick_params(colors=C_TEXT2, labelsize=8)
    ax.xaxis.label.set_color(C_TEXT)
    ax.yaxis.label.set_color(C_TEXT)


def figure(runs: list[tuple[str, isim.Result]], readings: list[dict], events: list[isim.Event], rate: float,
           path: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, (ax, bx) = plt.subplots(2, 1, figsize=(9.5, 7.6), sharex=True)
    colours = (C1, C2, C3)
    for (label, r), c in zip(runs, colours):
        g, q = flow_60s(r)
        ax.plot(g / 60.0, q, color=c, lw=1.8, label=label)
    ax.axhline(rate, color=C_SET, lw=1.2, ls="--", label=f"set rate {rate:g} mL/h")
    top = ax.get_ylim()[1]
    for k, e in enumerate(events):
        for a in (ax, bx):
            a.axvspan(e.t0 / 60.0, e.t_end / 60.0, color=C_BAND, lw=0)
        ax.text(e.t0 / 60.0, top * (1.07 if k % 2 == 0 else 1.01), e.name.replace("_", " "), fontsize=8,
                color=C_TEXT2, va="bottom")
    ax.set_ylim(0, top * 1.16)
    ax.set_ylabel("flow at the cannula, 60 s mean (mL/h)")
    ax.set_title("Model: flow at the cannula with three setups on the same disturbed infusion", fontsize=10,
                 loc="left", color=C_TEXT)
    ax.legend(fontsize=8, frameon=False, labelcolor=C_TEXT, loc="lower left", ncol=2)
    for row in readings:
        r = row["result"]
        bx.plot(r.t / 60.0, r.est[row["key"]]["v"] - r.v_del, color=row["colour"], lw=1.0, ls=row["ls"],
                label=f"{row['device']} on: {row['setup']}")
    bx.axhline(0.0, color=C_SET, lw=1.0)
    bx.set_ylabel("volume the device believes minus\ntrue volume at the cannula (mL)")
    bx.set_xlabel("time since the start of the infusion (min)")
    bx.set_title("Model: error of each volume reading", fontsize=10, loc="left", color=C_TEXT)
    bx.legend(fontsize=8, frameon=False, labelcolor=C_TEXT, loc="lower left")
    for a in (ax, bx):
        style(a)
    fig.suptitle("Simulation only. Model results, not measurements. Not for clinical dosing decisions.",
                 fontsize=9, color=C_TEXT2, x=0.01, y=0.995, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.985))
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main(quick: bool = False, out_dir: str | Path | None = None, seed: int = 1) -> dict:
    """Run the three setups, print the table, write the figure. quick=True simulates 26 min, otherwise 2 h."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    out = Path(out_dir) if out_dir is not None else OUT
    scs, _, t_end = scenarios(quick)
    t0 = time.perf_counter()
    runs = [(sc.name, sc.run(seed=seed, t_max_s=t_end, dt_out=5.0)) for sc in scs]
    wall = time.perf_counter() - t0
    events = scs[0].build_events()
    rate = scs[0].params["rate_mLh"].value

    print(f"The same infusion ({rate:g} mL/h, 20 drops/mL set, seed {seed}) for {t_end / 60:.0f} simulated minutes")
    print("Disturbances: " + ", ".join(f"{e.name} from minute {e.t0 / 60:.0f} to {e.t_end / 60:.1f}" for e in events))
    print()
    print(f"{'Setup':<32}{'Reading of':<24}{'True mL':>9}{'Believed mL':>13}{'Difference':>12}  Alarms")
    rows, readings = [], []
    styles = {"fixed_drop_monitor": "-", "drop_rate_controller": "--", "step_controller": "-"}
    for (label, r), colour in zip(runs, (C1, C2, C3)):
        true_mL = float(r.v_del[-1])
        alarms = ", ".join(f"{name} at {t / 60:.1f} min" for t, name in r.alarms) or "none"
        for key, est in r.est.items():
            believed = float(est["v"][-1])
            rel = (believed - true_mL) / true_mL
            print(f"{label:<32}{key:<24}{true_mL:>9.2f}{believed:>13.2f}{100 * rel:>10.1f} %  {alarms}")
            rows.append({"setup": label, "device": key, "true_mL": true_mL, "believed_mL": believed,
                         "relative_difference": rel, "alarms": list(r.alarms), "restarts": r.info.get("restarts", 0)})
            if not (key == "fixed_drop_monitor" and len(r.est) > 1):     # one error line per setup in the figure
                readings.append({"setup": label, "device": key, "key": key, "result": r, "colour": colour,
                                 "ls": styles.get(key, "-")})
    planned = rate * t_end / 3600.0
    print(f"\nVolume planned for this time at the set rate: {planned:.2f} mL.")
    print("How to read it: 'True mL' is the net volume through the cannula tip in the model. 'Believed mL' is the")
    print("property volume_mL of the device at the end. A drop counter with a fixed drop volume is off by the ratio")
    print("of the true mean drop volume to the assumed one, and by whatever is held or released between the drip")
    print("chamber and the cannula. The disturbance magnitudes are estimates (src/infusionsim/data/disturbances.yaml),")
    print("so the table compares devices on one assumed scenario. It says nothing about how often this happens.")
    path = out / "device_developer.png"
    figure(runs, readings, events, rate, path)
    print(f"\nFigure: {path.relative_to(ROOT).as_posix() if path.is_relative_to(ROOT) else path}")
    print(f"Run time: {wall:.1f} s for {len(runs)} runs.")
    print(NOTICE)
    return {"rows": rows, "figure": path, "t_end_s": t_end, "planned_mL": planned,
            "results": {label: r for label, r in runs}}


if __name__ == "__main__":
    main()
