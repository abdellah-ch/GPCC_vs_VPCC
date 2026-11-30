"""Codec comparisons that answer the research question.

* bd_tables: per sequence (curve = operating points of one family, per-frame
  medians averaged over frames), BD-rate for D1 and Y-PSNR, and BD-energy
  (encode, decode, codec total) at equal quality, for every pair of curves
  with enough shared quality range.
* preference_table: for each sequence and each criterion, which configuration
  is preferred (rate-quality vs time-quality vs energy-quality), so a change of
  preference becomes visible.
"""
from __future__ import annotations

import itertools

import numpy as np
import pandas as pd

from .bd import bd_metric


def curves(f: pd.DataFrame):
    """Yield (sequence_key, curve_label, df) with per-op values averaged across frames."""
    if f.empty:
        return
    lossy = f[f.get("op_kind", "lossy") != "lossless"]
    for (ds, seq), g in lossy.groupby(["dataset", "sequence"]):
        for (codec, fam), h in g.groupby(["codec", g["op_family"].fillna("default")]):
            agg = h.groupby("operating_point").mean(numeric_only=True).reset_index()
            agg["n_frames"] = h.groupby("operating_point")["frame_id"].nunique().values
            yield (ds, seq), f"{codec}:{fam}", agg


def bd_tables(f: pd.DataFrame) -> pd.DataFrame:
    rows = []
    by_seq = {}
    for sk, lab, agg in curves(f):
        by_seq.setdefault(sk, []).append((lab, agg))
    for (ds, seq), lst in by_seq.items():
        for (la, a), (lb, b) in itertools.permutations(lst, 2):
            if la > lb:
                continue
            for q in ("d1_psnr", "d2_psnr", "y_psnr"):
                if q not in a or q not in b or a[q].isna().all() or b[q].isna().all():
                    continue
                for cost, mono, nm in (("bpp_total", True, "BD-rate"),
                                       ("encode_energy_above_idle_j", False, "BD-energy (encode)"),
                                       ("decode_energy_above_idle_j", False, "BD-energy (decode)"),
                                       ("codec_energy_above_idle_j", False, "BD-energy (encode+decode)"),
                                       ("encode_elapsed_s", False, "BD-time (encode)"),
                                       ("decode_elapsed_s", False, "BD-time (decode)")):
                    if cost not in a or cost not in b:
                        continue
                    r = bd_metric(a[cost], a[q], b[cost], b[q], require_monotone=mono)
                    rows.append({"dataset": ds, "sequence": seq, "reference": la, "test": lb, "quality": q,
                                 "metric": nm, "value_pct": r["value_pct"], "shared_q_lo": r["q_lo"],
                                 "shared_q_hi": r["q_hi"], "status": r["reason"],
                                 "interpretation": f"{lb} vs {la}: negative = {lb} needs less {cost.split('_')[0]} "
                                                   f"at equal {q}"})
    return pd.DataFrame(rows)


def preference_table(ss: pd.DataFrame) -> pd.DataFrame:
    """Within each sequence and quality band, which codec/op minimises each cost."""
    if ss.empty or "d1_psnr" not in ss:
        return pd.DataFrame()
    rows = []
    lossy = ss[ss.get("op_kind", "lossy") != "lossless"]
    for (ds, seq), g in lossy.groupby(["dataset", "sequence"]):
        g = g.dropna(subset=["d1_psnr"])
        if g.empty or g["codec"].nunique() < 2:
            continue
        # quality bands = terciles of the D1 range shared by all codecs
        lo = g.groupby("codec")["d1_psnr"].min().max()
        hi = g.groupby("codec")["d1_psnr"].max().min()
        if not np.isfinite(lo) or hi <= lo:
            rows.append({"dataset": ds, "sequence": seq, "band": "none",
                         "note": "codecs do not share a D1 quality range; no preference at equal quality"})
            continue
        edges = np.linspace(lo, hi, 4)
        for i in range(3):
            band = g[(g["d1_psnr"] >= edges[i]) & (g["d1_psnr"] <= edges[i + 1])]
            if band.empty:
                continue
            r = {"dataset": ds, "sequence": seq, "band": f"D1 {edges[i]:.1f}-{edges[i + 1]:.1f} dB"}
            for crit in ("bpp_total", "encode_elapsed_s", "decode_elapsed_s", "encode_energy_above_idle_j",
                         "decode_energy_above_idle_j", "codec_energy_above_idle_j", "pipeline_energy_above_idle_j"):
                if crit in band and band[crit].notna().any():
                    best = band.loc[band[crit].idxmin()]
                    r[f"best_{crit}"] = f"{best['codec']}:{best['operating_point']}"
            rows.append(r)
    return pd.DataFrame(rows)
