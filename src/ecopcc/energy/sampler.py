"""Continuous energy-trace sampler.

A background thread reads every selected counter at a fixed interval and keeps
(monotonic_ns, realtime_ns, cumulative joules per domain). Wrap-around is
corrected per domain using its max range. Any time window (a whole process, a
stage marked inside a codec, an idle period) is integrated afterwards from the
trace, so all stages are measured with the same mechanism.
"""
from __future__ import annotations

import threading
import time

import numpy as np

from .backends import Domain


class Trace:
    def __init__(self, keys: list[str], t_mono: np.ndarray, t_real: np.ndarray, cum_j: np.ndarray,
                 wraps: int = 0, interval_s: float = 0.0):
        self.keys = keys
        self.t_mono = t_mono      # int64 ns
        self.t_real = t_real      # int64 ns (time.time_ns) for aligning external meters
        self.cum_j = cum_j        # (n, n_domains) float64, starts at 0
        self.wraps = wraps
        self.interval_s = interval_s

    def __len__(self):
        return len(self.t_mono)

    def save(self, path: str):
        np.savez_compressed(path, keys=np.array(self.keys), t_mono=self.t_mono, t_real=self.t_real,
                            cum_j=self.cum_j, wraps=self.wraps, interval_s=self.interval_s)

    @classmethod
    def load(cls, path: str) -> "Trace":
        z = np.load(path, allow_pickle=False)
        return cls(list(z["keys"]), z["t_mono"], z["t_real"], z["cum_j"], int(z["wraps"]), float(z["interval_s"]))

    def slice(self, t0_ns: int, t1_ns: int) -> "Trace":
        """Samples covering [t0, t1] plus one neighbour on each side (for interpolation)."""
        i0 = max(0, int(np.searchsorted(self.t_mono, t0_ns, "right")) - 1)
        i1 = min(len(self.t_mono), int(np.searchsorted(self.t_mono, t1_ns, "left")) + 1)
        return Trace(self.keys, self.t_mono[i0:i1], self.t_real[i0:i1], self.cum_j[i0:i1],
                     self.wraps, self.interval_s)


class Sampler:
    """Usage: s = Sampler(domains, 0.02); s.start(); ...; tr = s.trace(); s.stop()"""

    def __init__(self, domains: list[Domain], interval_s: float = 0.02, max_power_w: float = 200.0):
        self.domains = domains
        self.keys = [d.key for d in domains]
        # a wrap is only detectable if we sample at least once per counter range
        safe = [d.max_raw * abs(d.unit_to_j) / max_power_w / 4 for d in domains if d.max_raw]
        self.interval = min([interval_s] + safe) if safe else interval_s
        self._lock = threading.Lock()
        self._t_mono: list[int] = []
        self._t_real: list[int] = []
        self._cum: list[list[float]] = []
        self.wraps = 0
        self._thread = None
        self._stop = threading.Event()
        self.max_gap_s = 0.0           # longest time between two samples (thread starvation monitor)
        # shortest time in which a counter can wrap at max_power_w: a gap longer than
        # this may hide a wrap-around (impossible to correct afterwards)
        wr = [d.max_raw * abs(d.unit_to_j) / max_power_w for d in domains if d.max_raw]
        self.min_wrap_period_s = min(wr) if wr else float("inf")

    @property
    def active(self) -> bool:
        return bool(self.domains)

    def _read_all(self):
        vals = []
        for d in self.domains:
            try:
                vals.append(d.read_raw())
            except (OSError, ValueError):
                vals.append(None)
        return vals

    def _sample(self):
        raw = self._read_all()
        tm, tr = time.monotonic_ns(), time.time_ns()
        acc = list(self._acc)
        for i, (d, v) in enumerate(zip(self.domains, raw)):
            if v is None:
                continue
            prev = self._last[i]
            if prev is None:
                self._last[i] = v
                continue
            delta = v - prev
            if d.unit_to_j > 0 and delta < 0 and d.max_raw:
                delta += d.max_raw + 1
                self.wraps += 1
            # battery: unit_to_j < 0 because energy_now decreases while energy is consumed
            acc[i] += delta * d.unit_to_j
            self._last[i] = v
        self._acc = acc
        with self._lock:
            if self._t_mono:
                self.max_gap_s = max(self.max_gap_s, (tm - self._t_mono[-1]) / 1e9)
            self._t_mono.append(tm)
            self._t_real.append(tr)
            self._cum.append(acc)

    def _loop(self):
        nxt = time.monotonic()
        while not self._stop.is_set():
            self._sample()
            nxt += self.interval
            delay = nxt - time.monotonic()
            if delay > 0:
                self._stop.wait(delay)
            else:
                nxt = time.monotonic()

    def start(self):
        if not self.active or self._thread:
            return self
        self._acc = [0.0] * len(self.domains)
        self._last = [None] * len(self.domains)
        self._sample()
        self._thread = threading.Thread(target=self._loop, name="ecopcc-energy-sampler", daemon=True)
        self._thread.start()
        return self

    def stop(self):
        if self._thread:
            self._stop.set()
            self._thread.join()
            self._sample()
            self._thread = None

    def trace(self) -> Trace:
        with self._lock:
            return Trace(self.keys, np.array(self._t_mono, dtype=np.int64), np.array(self._t_real, dtype=np.int64),
                         np.array(self._cum, dtype=np.float64).reshape(-1, len(self.keys)),
                         self.wraps, self.interval)

    @property
    def wrap_risk(self) -> bool:
        """True if some sampling gap was long enough to hide a counter wrap-around."""
        return self.max_gap_s > self.min_wrap_period_s

    def wait_until_after(self, t_ns: int, timeout_s: float = 2.0):
        """Block until a sample newer than t_ns exists (so a window's end can be interpolated)."""
        end = time.monotonic() + timeout_s
        while self.active and time.monotonic() < end:
            with self._lock:
                if self._t_mono and self._t_mono[-1] > t_ns:
                    return
            time.sleep(self.interval / 2)

    def drop_before(self, t_ns: int):
        """Free memory for samples older than t_ns (keep one for interpolation)."""
        with self._lock:
            i = max(0, int(np.searchsorted(np.array(self._t_mono, dtype=np.int64), t_ns)) - 1)
            if i > 0:
                del self._t_mono[:i], self._t_real[:i], self._cum[:i]
