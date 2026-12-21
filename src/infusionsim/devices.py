"""Device plug-in point: what a device clipped onto the drip chamber senses and commands.

Interface (documented in docs/device_interface.md):

    device.start(t, target_drops_per_min, valve_position_mm)
    command = device.step(observation)          called every device.period_s of simulated time

The simulator owns the line, the valve mechanics, the drop sensor faults and the truth. A device sees only
Observation and returns only Command, as the real device would.

Every device also reports what it believes has been infused: volume_mL and rate_mLh. The simulator records both
next to the truth, so a monitor can be judged by its reading and not only a controller by its effect.
"""
from __future__ import annotations

import math
from collections import deque
from dataclasses import dataclass
from statistics import median


@dataclass
class Observation:
    t: float                               # s, simulated time of this call
    drop_times: list[float]                # s, drops the sensor detected since the previous call
    valve_position_mm: float               # present pincher position (0 = fully closed side of the travel)
    hook_load_g: float | None = None       # g, reading of the load cell on the bag hook (devices with uses_load_cell)
    # uL, true volume of each drop in drop_times. A real device does not have this. It is here for models of a
    # sensor that sizes drops: such a model takes the true volume and applies its own measured error to it.
    drop_volumes_uL: list[float] | None = None


@dataclass
class Command:
    valve_target_mm: float | None = None   # pincher position to move to; None = leave as is
    alarm: str | None = None               # text of an alarm raised in this call
    close: bool = False                    # close the valve fully and stop regulating until restarted


class Device:
    """Base class. A drop counter that never commands anything (a pure monitor).

    Its reading: volume = drops counted / drop_factor. rate = 1 / mean drop interval over the last
    rate_window_s (at least the last three drops), divided by drop_factor; when the present wait for a drop is
    longer than that mean, the wait is counted as an interval, so the reading falls when the drops stop.
    drop_factor (drops per mL) is set by the simulator to the nominal value of the set, as a person would
    select the set type on a real device.
    """
    name = "monitor"
    period_s = 0.1
    uses_load_cell = False
    passive = True                  # never moves a valve (controllers set this to False)
    drop_factor = 20.0
    rate_window_s = 60.0
    n_counted = 0
    t_now = 0.0

    def __init__(self, rate_window_s: float = 60.0, period_s: float = 0.1):
        self.rate_window_s, self.period_s = rate_window_s, period_s

    def start(self, t: float, target_drops_per_min: float, valve_position_mm: float) -> None:
        self.target = target_drops_per_min

    def count(self, obs: Observation) -> None:
        """Book the drops of this call. Subclasses that override step() call this first."""
        if not hasattr(self, "_recent"):
            self._recent: deque = deque()
        self.t_now = obs.t
        for td in obs.drop_times:
            self._recent.append(td)
            self.n_counted += 1
        while len(self._recent) > 3 and self._recent[0] < obs.t - self.rate_window_s:
            self._recent.popleft()

    def drops_per_h(self) -> float:
        r = getattr(self, "_recent", ())
        if len(r) < 2 or r[-1] <= r[0]:
            return 0.0 if len(r) == 0 else math.nan
        n = len(r) - 1
        if (self.t_now - r[-1]) * n > r[-1] - r[0]:
            return 3600.0 * (n + 1) / (self.t_now - r[0])       # the open interval is longer than the mean
        return 3600.0 * n / (r[-1] - r[0])

    @property
    def volume_mL(self) -> float:
        return self.n_counted / self.drop_factor

    @property
    def rate_mLh(self) -> float:
        return self.drops_per_h() / self.drop_factor

    def step(self, obs: Observation) -> Command:
        self.count(obs)
        return Command()


class DropRateController(Device):
    """Simple closed-loop drop-rate controller (not the Dripito firmware).

    After every detected drop it compares the mean of the last n_avg drop intervals with the target interval and
    moves the pincher by gain_mm * ln(target rate / measured rate), limited to max_step_mm per drop. It does not
    open the valve while no drops arrive (timeout_factor = inf; a finite value makes it open by max_step_mm every
    timeout_factor target intervals).

    Opening ceiling (anti-windup): the valve may open at most max_open_mm beyond the last position at which the
    rate was on target, plus ceiling_rate_mm_min for every minute since then. Without it the controller keeps
    opening during a partial occlusion and the flow overshoots when the occlusion clears. None switches it off.

    For settle_s after a start or restart the controller only watches (the chamber refills after a bag change and
    the drop rate then says nothing about the flow). After alarm_factor target intervals without a drop it raises
    "no_flow", closes the valve and waits to be restarted by a person.
    """
    name = "drop_rate_controller"
    passive = False

    def __init__(self, gain_mm: float = 0.006, n_avg: int = 2, max_step_mm: float = 0.01, deadband: float = 0.02,
                 timeout_factor: float = math.inf, alarm_factor: float = 6.0, period_s: float = 0.1,
                 max_open_mm: float | None = 0.03, ceiling_rate_mm_min: float = 0.002, settle_s: float = 60.0):
        self.gain, self.n_avg, self.max_step, self.deadband = gain_mm, n_avg, max_step_mm, deadband
        self.timeout_factor, self.alarm_factor = timeout_factor, alarm_factor
        self.period_s = period_s
        self.max_open = max_open_mm
        self.ceiling_rate = ceiling_rate_mm_min
        self.settle_s = settle_s

    def _limit(self, x: float, t: float) -> float:
        if self.max_open is None:
            return x
        return min(x, self.x_ok + self.max_open + self.ceiling_rate * (t - self.t_ok) / 60.0)

    def start(self, t: float, target_drops_per_min: float, valve_position_mm: float) -> None:
        self.target = target_drops_per_min
        self.t_target = 60.0 / target_drops_per_min
        self.x = valve_position_mm
        self.x_ok = valve_position_mm          # last position at which the rate was on target
        self.t_ok = t
        self.t_hold = t + self.settle_s
        self.drops: list[float] = []
        self.t_last = t
        self.t_last_action = t
        self.alarmed = False

    def step(self, obs: Observation) -> Command:
        self.count(obs)
        cmd = Command()
        if self.alarmed:
            return cmd
        for td in obs.drop_times:
            self.t_last = td
            if td < self.t_hold:
                continue
            self.drops.append(td)
            if len(self.drops) > self.n_avg:
                dt = (self.drops[-1] - self.drops[-1 - self.n_avg]) / self.n_avg
                err = math.log(dt / self.t_target)          # > 0: too slow, open
                if abs(err) > self.deadband:
                    self.x = self._limit(self.x + min(max(self.gain * err, -self.max_step), self.max_step), td)
                    cmd.valve_target_mm = self.x
                else:
                    self.x_ok, self.t_ok = self.x, td
                self.t_last_action = td
        waited = obs.t - max(self.t_last, self.t_last_action)
        if waited > self.timeout_factor * self.t_target:
            self.x = self._limit(self.x + self.max_step, obs.t)
            cmd.valve_target_mm = self.x
            self.t_last_action = obs.t
            self.drops = self.drops[-1:]
        if obs.t - self.t_last > self.alarm_factor * self.t_target and not self.alarmed:
            cmd.alarm = "no_flow"
            cmd.close = True
            cmd.valve_target_mm = None
            self.alarmed = True
        return cmd


class _Bins:
    """Load cell readings reduced to one median per bin_s (robust against single outliers)."""

    def __init__(self, bin_s: float):
        self.bin_s = bin_s
        self.buf: list[float] = []
        self.t_end = None
        self.values: list[float] = []      # one median per closed bin
        self.times: list[float] = []       # end time of each bin

    def add(self, t: float, w: float) -> bool:
        """Add a reading. True when a bin has just been closed."""
        if self.t_end is None:
            self.t_end = t + self.bin_s
        closed = False
        if t >= self.t_end - 1e-9 and self.buf:
            self.values.append(median(self.buf))
            self.times.append(self.t_end)
            self.buf = []
            self.t_end += self.bin_s
            closed = True
        self.buf.append(w)
        return closed


class LoadCellMonitor(Device):
    """Monitor that weighs the bag and does not look at the drops.

    volume = (first weight - present weight) / density_g_mL. The readings are reduced to one median per bin_s.
    Step rejection (reject_steps): the change between two bins is compared with the trend, which is the median
    of the last trend_bins changes. A change that differs from the trend by more than the tolerance is taken as
    a disturbance (a tug, a tube that was moved) and removed from all later readings; so are the changes that
    follow it directly with the same sign and more than a third of the tolerance. If persist_bins changes in a
    row are removed, the flow itself has changed (free flow, a stop): they are put back and the trend starts
    anew, so no flow rate is too fast to be seen. The tolerance is step_tol_g, or six times the scatter of the
    recent changes where that is larger. The rule is the same in both directions. What it cannot tell apart: a lasting step of the hook load (tube draped differently,
    liquid a pump takes back after an occlusion alarm) and volume that was infused or returned.
    rate = least-squares slope of the last rate_window_s.
    density_g_mL is what the device assumes; the true density of the fluid is not known to it.
    """
    name = "load_cell_monitor"
    uses_load_cell = True

    def __init__(self, density_g_mL: float = 1.0, bin_s: float = 1.0, rate_window_s: float = 300.0,
                 reject_steps: bool = True, step_tol_g: float = 0.15, persist_bins: int = 5, trend_bins: int = 30,
                 settle_s: float = 5.0, period_s: float = 0.1):
        self.rho, self.rate_window_s, self.reject = density_g_mL, rate_window_s, reject_steps
        self.tol, self.settle_s, self.period_s = step_tol_g, settle_s, period_s
        self.persist, self.trend_bins = persist_bins, trend_bins
        self.bins = _Bins(bin_s)
        self.w0 = None
        self.offset = 0.0
        self.w_prev = None
        self.d_hist: list[float] = []      # the last changes between bins, as read
        self.run: list[tuple[int, float, float]] = []     # changes removed in a row: (bin, part removed, change)
        self.w_corr: list[float] = []
        self.n_rejected = 0
        self.n_restored = 0
        self._rate = math.nan

    def _reject_step(self, w: float) -> None:
        d = w - self.w_prev
        hist = self.d_hist
        if len(hist) >= 10:
            ref = median(hist)
            tol = max(self.tol, 6.0 * 1.4826 * median([abs(v - ref) for v in hist]))
            e = d - ref
            goes_on = bool(self.run) and (e > 0.0) == (self.run[-1][1] > 0.0) and abs(e) > tol / 3.0
            if abs(e) > tol or goes_on:
                i = len(self.w_corr)
                if not goes_on:
                    self.run = []
                self.offset += e
                self.n_rejected += 1
                self.run.append((i, e, d))
                if len(self.run) >= self.persist:
                    # the flow has changed: put these changes back and start the trend anew
                    for q in self.run:
                        self.offset -= q[1]
                        for j in range(q[0], i):
                            self.w_corr[j] += q[1]
                    self.n_rejected -= len(self.run)
                    self.n_restored += len(self.run)
                    hist[:] = [q[2] for q in self.run[:-1]]
                    self.run = []
            else:
                self.run = []
        hist.append(d)
        del hist[:-self.trend_bins]

    def step(self, obs: Observation) -> Command:
        self.count(obs)
        if obs.hook_load_g is not None and self.bins.add(obs.t, obs.hook_load_g):
            w = self.bins.values[-1]
            if self.w_prev is not None and self.reject:
                self._reject_step(w)
            self.w_prev = w
            self.w_corr.append(w - self.offset)
            n0 = max(int(round(self.settle_s / self.bins.bin_s)), 1)
            if self.w0 is None and len(self.w_corr) >= n0:
                self.w0 = median(self.w_corr[:n0])
            n = int(round(self.rate_window_s / self.bins.bin_s))
            if len(self.w_corr) >= max(n // 5, 10):
                y = self.w_corr[-n:]
                m = len(y)
                xm = 0.5 * (m - 1)
                ym = sum(y) / m
                sxy = sum((i - xm) * (v - ym) for i, v in enumerate(y))
                self._rate = -sxy / (m * (m * m - 1) / 12.0) / self.bins.bin_s * 3600.0 / self.rho
        return Command()

    @property
    def volume_mL(self) -> float:
        if self.w0 is None or not self.w_corr:
            return 0.0
        return (self.w0 - self.w_corr[-1]) / self.rho

    @property
    def rate_mLh(self) -> float:
        return self._rate


class DropWeightCalibrator:
    """Estimates the volume per detected drop from the weight lost between drops.

    The weight (one median per second) is noted at every detected drop. When a block is complete (at least
    block_s long and at least min_drops drops) a straight line weight = a + b x drop number is fitted to it. The
    block is thrown away if the scatter about the line exceeds reject_g (something other than the infusion moved
    the weight) or if the result is outside 0.5 to 2 times the nominal drop volume. The estimate is the median of
    the last n_blocks accepted blocks. A share of missed drops is calibrated in with the drop volume.
    """

    def __init__(self, nominal_mL: float, density_g_mL: float = 1.0, block_s: float = 120.0, min_drops: int = 10,
                 reject_g: float = 0.1, n_blocks: int = 15, n_min: int = 3, bin_s: float = 1.0):
        self.nominal, self.rho, self.block_s, self.min_drops = nominal_mL, density_g_mL, block_s, min_drops
        self.reject_g, self.n_blocks, self.n_min = reject_g, n_blocks, n_min
        self.bins = _Bins(bin_s)
        self.waiting: list[float] = []         # drops whose weight is not known yet
        self.block: list[tuple[float, float]] = []      # (drop time, weight at the drop) of the open block
        self.samples: list[float] = []         # accepted block results, mL per detected drop
        self.n_rejected = 0
        self.v_hat = None                      # mL per detected drop, None until n_min blocks were accepted
        self.volume = 0.0                      # mL booked for closed blocks
        self.n_open = 0                        # drops not booked yet
        self.n_uncal = 0                       # drops seen before the first estimate

    def step(self, obs: Observation) -> None:
        self.waiting.extend(obs.drop_times)
        self.n_open += len(obs.drop_times)
        if obs.hook_load_g is None or not self.bins.add(obs.t, obs.hook_load_g):
            return
        w, t_end = self.bins.values[-1], self.bins.times[-1]
        while self.waiting and self.waiting[0] <= t_end:
            self.block.append((self.waiting.pop(0), w))
        if len(self.block) >= self.min_drops and self.block[-1][0] - self.block[0][0] >= self.block_s:
            self._close_block()

    def _close_block(self) -> None:
        y = [b[1] for b in self.block]
        m = len(y)
        xm, ym = 0.5 * (m - 1), sum(y) / m
        slope = sum((i - xm) * (v - ym) for i, v in enumerate(y)) / (m * (m * m - 1) / 12.0)
        rms = math.sqrt(sum((v - ym - slope * (i - xm)) ** 2 for i, v in enumerate(y)) / max(m - 2, 1))
        v = -slope / self.rho
        if rms <= self.reject_g and 0.5 * self.nominal <= v <= 2.0 * self.nominal:
            self.samples.append(v)
            if len(self.samples) >= self.n_min:
                first = self.v_hat is None
                self.v_hat = median(self.samples[-self.n_blocks:])
                if first:
                    self.volume = self.n_uncal * self.v_hat
        else:
            self.n_rejected += 1
        # book the drops of this block (the last drop opens the next block)
        n = m - 1
        if self.v_hat is None:
            self.n_uncal += n
            self.volume += n * self.nominal
        else:
            self.volume += n * self.v_hat
        self.n_open -= n
        self.block = self.block[-1:]

    @property
    def drop_mL(self) -> float:
        return self.nominal if self.v_hat is None else self.v_hat

    @property
    def volume_mL(self) -> float:
        return self.volume + self.n_open * self.drop_mL


class FusedMonitor(Device):
    """Monitor that counts drops and weighs the bag: the drops give the fast signal, the weight calibrates the
    volume per drop (see DropWeightCalibrator). volume = sum of drops x calibrated drop volume,
    rate = drop rate x calibrated drop volume."""
    name = "fused_monitor"
    uses_load_cell = True

    def __init__(self, period_s: float = 0.1, rate_window_s: float = 60.0, **calibrator):
        self.period_s, self.rate_window_s = period_s, rate_window_s
        self._kw = calibrator
        self.cal = None

    def start(self, t: float, target_drops_per_min: float, valve_position_mm: float) -> None:
        self.target = target_drops_per_min
        if self.cal is None:
            self.cal = DropWeightCalibrator(1.0 / self.drop_factor, **self._kw)

    def step(self, obs: Observation) -> Command:
        self.count(obs)
        self.cal.step(obs)
        return Command()

    @property
    def volume_mL(self) -> float:
        return self.cal.volume_mL if self.cal is not None else 0.0

    @property
    def rate_mLh(self) -> float:
        return self.drops_per_h() * self.cal.drop_mL if self.cal is not None else math.nan


class WeightCalibratedController(DropRateController):
    """The drop-rate controller with a load cell: it holds mL/h instead of drops/min.

    The target drop rate is the wanted flow divided by the calibrated volume per drop (DropWeightCalibrator),
    limited to max_correction around the nominal drop factor. Until the calibration has its first estimate it
    behaves as the plain drop-rate controller.
    """
    name = "weight_calibrated_controller"
    uses_load_cell = True

    def __init__(self, max_correction: float = 0.25, calibrator: dict | None = None, **controller):
        super().__init__(**controller)
        self.max_corr = max_correction
        self._kw = calibrator or {}
        self.cal = None

    def start(self, t: float, target_drops_per_min: float, valve_position_mm: float) -> None:
        super().start(t, target_drops_per_min, valve_position_mm)
        if self.cal is None:
            self.cal = DropWeightCalibrator(1.0 / self.drop_factor, **self._kw)
        self.rate_mLh_wanted = target_drops_per_min * 60.0 / self.drop_factor
        self._retarget()

    def _retarget(self) -> None:
        f = self.cal.drop_mL * self.drop_factor               # true over nominal drop volume, as estimated
        f = min(max(f, 1.0 - self.max_corr), 1.0 + self.max_corr)
        self.t_target = 60.0 / self.target * f

    def step(self, obs: Observation) -> Command:
        self.cal.step(obs)
        self._retarget()
        return super().step(obs)

    @property
    def volume_mL(self) -> float:
        return self.cal.volume_mL if self.cal is not None else 0.0

    @property
    def rate_mLh(self) -> float:
        return self.drops_per_h() * self.cal.drop_mL if self.cal is not None else math.nan


DEVICES = {"monitor": Device, "drop_rate_controller": DropRateController, "load_cell_monitor": LoadCellMonitor,
           "fused_monitor": FusedMonitor, "weight_calibrated_controller": WeightCalibratedController}
PASSIVE = ("none", "monitor", "load_cell_monitor", "fused_monitor")      # devices that never move a valve


def make_device(spec: dict | None) -> Device | None:
    """Build a device from a scenario entry such as {type: drop_rate_controller, gain_mm: 0.006}."""
    if not spec or spec.get("type", "none") == "none":
        return None
    kw = {k: v for k, v in spec.items() if k not in ("type", "name")}
    dev = DEVICES[spec["type"]](**kw)
    if "name" in spec:
        dev.name = spec["name"]         # a label of the user's choice, shown in the results
    return dev
