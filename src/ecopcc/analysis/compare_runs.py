"""Compare two experiments run with identical settings (e.g. original vs probe builds).

For each (codec, operating point) and each quantity, report the median of A and B,
the relative difference, and a bootstrap 95 % CI of the difference of medians.
'Within noise' = the CI contains 0. Used to show that probes do not change the
energy/time of the codec (configs/experiments/07a + 07b).
"""
from __future__ import annotations

import os

import pandas as pd

from .aggregate import analyze
from .stats import bootstrap_diff_median

QUANTITIES = ["encode_energy_above_idle_j", "decode_energy_above_idle_j", "encode_elapsed_s", "decode_elapsed_s",
              "encode_peak_rss_kb", "decode_peak_rss_kb"]


def compare(dir_a: str, dir_b: str) -> pd.DataFrame:
    wa = analyze(dir_a)["wide"]
    wb = analyze(dir_b)["wide"]
    rows = []
    for (codec, op), ga in wa[wa["variant"] == "full"].groupby(["codec", "operating_point"]):
        gb = wb[(wb["codec"] == codec) & (wb["operating_point"] == op) & (wb["variant"] == "full")]
        if gb.empty:
            continue
        for q in QUANTITIES:
            if q not in ga or q not in gb or ga[q].isna().all() or gb[q].isna().all():
                continue
            a, b = ga[q].dropna(), gb[q].dropna()
            d, lo, hi = bootstrap_diff_median(b, a)
            ma = float(a.median())
            rows.append({"codec": codec, "operating_point": op, "quantity": q, "median_A": ma,
                         "median_B": float(b.median()), "diff_B_minus_A": d,
                         "diff_pct": 100 * d / ma if ma else float("nan"), "ci95_lo": lo, "ci95_hi": hi,
                         "n_A": len(a), "n_B": len(b), "within_noise": bool(lo <= 0 <= hi)})
    return pd.DataFrame(rows)


def write(dir_a: str, dir_b: str, out_csv: str | None = None) -> pd.DataFrame:
    df = compare(dir_a, dir_b)
    out_csv = out_csv or os.path.join(dir_b, "tables", "compare_with_" + os.path.basename(os.path.normpath(dir_a)) + ".csv")
    df.to_csv(out_csv, index=False)
    return df
