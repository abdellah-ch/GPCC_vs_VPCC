"""External power meter support (whole-system energy).

Any meter that can log timestamped power readings works (USB-C power meter with
PC logging, smart plug with a local API, lab power analyser). Export its log as
CSV with columns:

    timestamp_unix_s,power_w

The benchmark stores the wall-clock (realtime) start/end of every measured window,
so after the run `ecopcc attach-external` integrates the meter log over each
window and adds rows with scope 'whole_system_external'. Clock offset between the
meter and the laptop must be small relative to the window (sync both with NTP, or
give `offset_s`).
"""
from __future__ import annotations

import csv

import numpy as np


def load_meter_csv(path: str) -> tuple[np.ndarray, np.ndarray]:
    t, p = [], []
    with open(path) as f:
        for row in csv.DictReader(f):
            t.append(float(row["timestamp_unix_s"]))
            p.append(float(row["power_w"]))
    o = np.argsort(t)
    return np.asarray(t)[o], np.asarray(p)[o]


def integrate_power(t: np.ndarray, p: np.ndarray, t0: float, t1: float) -> tuple[float, int]:
    """Trapezoidal energy (J) between t0 and t1 (unix seconds) and number of readings inside."""
    if len(t) < 2 or t1 <= t0 or t0 < t[0] or t1 > t[-1]:
        return float("nan"), 0
    grid = np.concatenate([[t0], t[(t > t0) & (t < t1)], [t1]])
    pg = np.interp(grid, t, p)
    return float(np.trapezoid(pg, grid) if hasattr(np, "trapezoid") else np.trapz(pg, grid)), int(len(grid) - 2)
