"""Small statistics helpers (no hidden assumptions)."""
from __future__ import annotations

import math

import numpy as np

try:
    from scipy import stats as _st
except ImportError:  # pragma: no cover
    _st = None


def t95(n: int) -> float:
    if n < 2:
        return float("nan")
    if _st is not None:
        return float(_st.t.ppf(0.975, n - 1))
    return 1.96


def describe(x) -> dict:
    """n, mean, median, std (ddof=1), min, max, 95% Student-t CI of the mean, CV%."""
    a = np.asarray([v for v in x if v is not None and not (isinstance(v, float) and math.isnan(v))], dtype=float)
    n = len(a)
    if n == 0:
        return {"n": 0, "mean": np.nan, "median": np.nan, "std": np.nan, "min": np.nan, "max": np.nan,
                "ci95_lo": np.nan, "ci95_hi": np.nan, "cv_pct": np.nan}
    with np.errstate(invalid="ignore"):          # inf values (lossless PSNR) give nan spread
        mean, sd = float(a.mean()), (float(a.std(ddof=1)) if n > 1 else float("nan"))
    hw = t95(n) * sd / math.sqrt(n) if n > 1 else float("nan")
    return {"n": n, "mean": mean, "median": float(np.median(a)), "std": sd, "min": float(a.min()),
            "max": float(a.max()), "ci95_lo": mean - hw, "ci95_hi": mean + hw,
            "cv_pct": 100 * sd / abs(mean) if n > 1 and mean else float("nan")}


def bootstrap_diff_median(a, b, n_boot: int = 4000, seed: int = 0) -> tuple[float, float, float]:
    """median(a) - median(b) with a percentile-bootstrap 95% CI (independent resampling)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    if len(a) == 0 or len(b) == 0:
        return float("nan"), float("nan"), float("nan")
    rng = np.random.default_rng(seed)
    d = (np.median(rng.choice(a, (n_boot, len(a))), axis=1) - np.median(rng.choice(b, (n_boot, len(b))), axis=1))
    return float(np.median(a) - np.median(b)), float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))
