"""Bjøntegaard deltas, restricted to the SHARED quality range (never extrapolated).

bd_rate(rA, qA, rB, qB): average % rate difference of B relative to A at equal
quality. Negative = B needs fewer bits. Monotone PCHIP interpolation of
log10(rate) as a function of quality (as in the original plot_color.py), integrated
over [max(min qA, min qB), min(max qA, max qB)].

The same function applied to (energy, quality) gives a "BD-energy": average %
energy difference at equal quality. That is a derived measure proposed by this
project, not an MPEG metric; name it so in the report.

Validity rules (otherwise the result is NaN with a reason):
  * each curve has >= min_points distinct operating points (default 4);
  * quality strictly increases with rate along each curve (after sorting by rate);
  * the shared quality interval covers >= min_overlap_frac of the narrower curve.
"""
from __future__ import annotations

import numpy as np
from scipy.interpolate import PchipInterpolator


def _prep(r, q):
    r, q = np.asarray(r, float), np.asarray(q, float)
    ok = np.isfinite(r) & np.isfinite(q) & (r > 0)
    r, q = r[ok], q[ok]
    o = np.argsort(r)
    return r[o], q[o]


def bd_metric(rA, qA, rB, qB, min_points: int = 4, min_overlap_frac: float = 0.3,
              require_monotone: bool = True) -> dict:
    """require_monotone=True for rate (RD curve); False for costs such as energy,
    which need not grow with quality (points are then ordered by quality)."""
    rA, qA = _prep(rA, qA)
    rB, qB = _prep(rB, qB)
    if not require_monotone:
        oA, oB = np.argsort(qA), np.argsort(qB)
        rA, qA, rB, qB = rA[oA], qA[oA], rB[oB], qB[oB]
    res = {"value_pct": float("nan"), "q_lo": float("nan"), "q_hi": float("nan"), "reason": ""}
    if len(rA) < min_points or len(rB) < min_points:
        res["reason"] = f"need >= {min_points} points per curve (have {len(rA)}, {len(rB)})"
        return res
    if np.any(np.diff(qA) <= 0) or np.any(np.diff(qB) <= 0):
        res["reason"] = ("quality is not strictly increasing with rate on one curve" if require_monotone
                         else "two operating points have identical quality")
        return res
    lo, hi = max(qA.min(), qB.min()), min(qA.max(), qB.max())
    span = min(qA.max() - qA.min(), qB.max() - qB.min())
    if hi <= lo or (hi - lo) < min_overlap_frac * span:
        res["reason"] = f"quality ranges overlap too little ([{lo:.2f}, {hi:.2f}])"
        res.update(q_lo=lo, q_hi=hi)
        return res
    fA = PchipInterpolator(qA, np.log10(rA))
    fB = PchipInterpolator(qB, np.log10(rB))
    avg = (fB.integrate(lo, hi) - fA.integrate(lo, hi)) / (hi - lo)
    res.update(value_pct=float((10 ** avg - 1) * 100), q_lo=float(lo), q_hi=float(hi), reason="ok")
    return res


def bd_quality(rA, qA, rB, qB, min_points: int = 4) -> dict:
    """BD-PSNR: average quality difference (dB) of B vs A over the shared log-rate range."""
    rA, qA = _prep(rA, qA)
    rB, qB = _prep(rB, qB)
    if len(rA) < min_points or len(rB) < min_points:
        return {"value_db": float("nan"), "reason": "too few points"}
    lA, lB = np.log10(rA), np.log10(rB)
    lo, hi = max(lA.min(), lB.min()), min(lA.max(), lB.max())
    if hi <= lo:
        return {"value_db": float("nan"), "reason": "no shared rate range"}
    fA, fB = PchipInterpolator(lA, qA), PchipInterpolator(lB, qB)
    return {"value_db": float((fB.integrate(lo, hi) - fA.integrate(lo, hi)) / (hi - lo)), "reason": "ok"}
