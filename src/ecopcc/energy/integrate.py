"""Integrate an energy trace over time windows, with idle correction and uncertainty.

window_energy() interpolates the cumulative-energy curve linearly at both window
boundaries. The boundary uncertainty is half the energy accumulated in the
sampling interval that straddles each boundary (we do not know where inside that
interval the energy was spent). Windows that are too short with respect to the
counter's update period are flagged instead of being reported as if precise.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

from .sampler import Trace


@dataclass
class WindowEnergy:
    t0_ns: int
    t1_ns: int
    joules: dict[str, float]
    boundary_unc_j: dict[str, float]
    samples_inside: int
    below_resolution: bool
    notes: list[str] = field(default_factory=list)

    @property
    def duration_s(self) -> float:
        return (self.t1_ns - self.t0_ns) / 1e9


def _cum_at(t: np.ndarray, c: np.ndarray, x: int) -> tuple[float, float]:
    """Interpolated cumulative value at x, and energy of the straddling interval."""
    if len(t) == 0:
        return float("nan"), float("nan")
    if x <= t[0]:
        return float(c[0]), float("nan") if len(t) < 2 else float(c[1] - c[0])
    if x >= t[-1]:
        return float(c[-1]), float("nan") if len(t) < 2 else float(c[-1] - c[-2])
    i = int(np.searchsorted(t, x, "right"))
    t0, t1, c0, c1 = t[i - 1], t[i], c[i - 1], c[i]
    f = (x - t0) / (t1 - t0) if t1 > t0 else 0.0
    return float(c0 + f * (c1 - c0)), float(c1 - c0)


def window_energy(tr: Trace, t0_ns: int, t1_ns: int, min_window_s: float = 0.0) -> WindowEnergy:
    notes = []
    if len(tr) < 2:
        return WindowEnergy(t0_ns, t1_ns, {}, {}, 0, True, ["no energy trace"])
    covered = tr.t_mono[0] <= t0_ns and tr.t_mono[-1] >= t1_ns
    if not covered:
        notes.append("window not fully covered by the trace (edge extrapolated as flat)")
    out, unc = {}, {}
    for j, k in enumerate(tr.keys):
        c = tr.cum_j[:, j]
        a, da = _cum_at(tr.t_mono, c, t0_ns)
        b, db = _cum_at(tr.t_mono, c, t1_ns)
        out[k] = b - a
        unc[k] = 0.5 * ((0 if math.isnan(da) else abs(da)) + (0 if math.isnan(db) else abs(db)))
    inside = int(np.sum((tr.t_mono > t0_ns) & (tr.t_mono < t1_ns)))
    dur = (t1_ns - t0_ns) / 1e9
    below = dur < min_window_s or inside < 2
    if below:
        notes.append(f"window {dur:.3f}s with {inside} samples is below the reliable resolution "
                     f"({min_window_s:.3f}s); report as indicative only or batch the stage")
    return WindowEnergy(t0_ns, t1_ns, out, unc, inside, below, notes)


@dataclass
class IdleBaseline:
    power_w: dict[str, float]          # mean idle power per domain
    power_std_w: dict[str, float]      # std across idle sub-windows (drift/noise)
    duration_s: float
    label: str = ""


def idle_from_trace(tr: Trace, t0_ns: int, t1_ns: int, n_sub: int = 6, label: str = "") -> IdleBaseline:
    """Idle power from a quiet window, with its variability over n_sub sub-windows."""
    edges = np.linspace(t0_ns, t1_ns, n_sub + 1).astype(np.int64)
    subs = [window_energy(tr, int(a), int(b)) for a, b in zip(edges[:-1], edges[1:])]
    whole = window_energy(tr, t0_ns, t1_ns)
    dur = (t1_ns - t0_ns) / 1e9
    p, s = {}, {}
    for k in tr.keys:
        p[k] = whole.joules.get(k, float("nan")) / dur
        vals = [w.joules[k] / w.duration_s for w in subs if k in w.joules]
        s[k] = float(np.std(vals, ddof=1)) if len(vals) > 1 else float("nan")
    return IdleBaseline(p, s, dur, label)


def combine_idle(baselines: list[IdleBaseline], max_rel_dev: float = 0.25) -> IdleBaseline:
    """Pool several idle windows (start, interleaved, end).

    Robust: per domain, windows whose power deviates from the MEDIAN by more than
    max_rel_dev (default 25 %) are treated as contaminated by background activity
    and left out of the pooled baseline. They stay in raw/idle.jsonl and are
    counted in `excluded` so the report can show them. The spread of the kept
    windows (between) and their internal noise (within) form the uncertainty.
    """
    if not baselines:
        return IdleBaseline({}, {}, 0.0, "none")
    keys = baselines[0].power_w.keys()
    p, s, excl = {}, {}, {}
    for k in keys:
        vals = np.array([b.power_w[k] for b in baselines], dtype=float)
        med = float(np.median(vals))
        keep = np.abs(vals - med) <= max_rel_dev * abs(med) if med else np.ones(len(vals), bool)
        kept = [b for b, ok in zip(baselines, keep) if ok]
        excl[k] = int((~keep).sum())
        p[k] = float(np.mean([b.power_w[k] for b in kept]))
        within = [b.power_std_w[k] for b in kept if not math.isnan(b.power_std_w[k])]
        between = float(np.std([b.power_w[k] for b in kept], ddof=1)) if len(kept) > 1 else 0.0
        s[k] = float(math.sqrt((np.mean(np.square(within)) if within else 0.0) + between ** 2))
    out = IdleBaseline(p, s, sum(b.duration_s for b in baselines), "pooled")
    out.excluded = excl
    return out


def above_idle(w: WindowEnergy, idle: IdleBaseline | None) -> dict[str, dict[str, float]]:
    """Per domain: gross J, idle J, above-idle J and combined 1-sigma uncertainty."""
    res = {}
    for k, e in w.joules.items():
        p = idle.power_w.get(k) if idle else None
        ps = idle.power_std_w.get(k) if idle else None
        idle_j = p * w.duration_s if p is not None else float("nan")
        u_idle = (ps or 0.0) * w.duration_s if ps is not None and not math.isnan(ps) else 0.0
        u = math.sqrt(w.boundary_unc_j.get(k, 0.0) ** 2 + u_idle ** 2)
        res[k] = {"gross_j": e, "idle_power_w": p if p is not None else float("nan"),
                  "idle_j": idle_j, "above_idle_j": e - idle_j if p is not None else float("nan"),
                  "uncertainty_j": u}
    return res
