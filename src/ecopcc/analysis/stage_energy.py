"""Stage-level energy: three methods, kept separate and labelled.

1. probe_window (DIRECT): the codec (patched with ecopcc_probe.h) or a Python
   stage marks the begin/end of each stage; energy is integrated over exactly
   that window from the continuously sampled counter. Limits: counter scope
   (package), sampling/update resolution (flagged per window), and work of
   other threads that overlaps the window.

2. estimated_differential (ESTIMATE): attribute cost ~ full run - geometry-only
   run. The two runs are different programs: the geometry-only run skips attribute
   coding but may also skip e.g. recolouring or write a smaller bitstream; caches,
   frequency and temperature differ. The difference of two large noisy numbers
   can be small and uncertain. We report median difference with a bootstrap 95%
   CI and mark it 'not resolved' when the CI includes 0.

3. estimated_time_share (ESTIMATE): the codec's own per-stage CPU times (printed
   in its log) split the process energy above idle proportionally. Assumes equal
   average power across stages (not true if stages differ in parallelism/
   memory intensity), and does not cover time the codec does not attribute.

When two methods are available for the same stage the report shows both; their
agreement (or not) is itself a result.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .stats import bootstrap_diff_median, describe

KEYS = ["codec", "dataset", "sequence", "frame_id", "operating_point"]


def _measured(s, dom):
    m = s[s["phase"] == "measured"]
    return m[m["energy_domain"] == dom] if dom else m.iloc[0:0]


def differential_estimates(s: pd.DataFrame, dom: str | None) -> pd.DataFrame:
    if s.empty or not dom or "variant" not in s:
        return pd.DataFrame()
    m = _measured(s, dom)
    rows = []
    for stage, label in (("enc.process", "attribute_encoding"), ("dec.process", "attribute_decoding")):
        sub = m[m["stage"] == stage]
        for k, g in sub.groupby([c for c in KEYS if c in sub], dropna=False):
            full = g[g["variant"] == "full"]
            geo = g[g["variant"] == "geometry_only"]
            if full.empty or geo.empty:
                continue
            r = dict(zip([c for c in KEYS if c in sub], k))
            for col, nm in (("energy_above_idle_j", "energy_j"), ("elapsed_s", "time_s")):
                est, lo, hi = bootstrap_diff_median(full[col].dropna(), geo[col].dropna())
                r[f"{label}_{nm}"] = est
                r[f"{label}_{nm}_ci95_lo"] = lo
                r[f"{label}_{nm}_ci95_hi"] = hi
            r["full_energy_j_median"] = float(full["energy_above_idle_j"].median())
            r["geometry_only_energy_j_median"] = float(geo["energy_above_idle_j"].median())
            r["n_full"], r["n_geometry_only"] = len(full), len(geo)
            lo, hi = r[f"{label}_energy_j_ci95_lo"], r[f"{label}_energy_j_ci95_hi"]
            r["resolved"] = bool(np.isfinite(lo) and (lo > 0 or hi < 0))
            r["stage_estimated"] = label
            r["measurement_method"] = "estimated_differential"
            r["caveat"] = ("difference of two separate runs; includes every behavioural difference between "
                           "full and geometry-only modes, not only attribute coding")
            rows.append(r)
    return pd.DataFrame(rows)


def timeshare_estimates(s: pd.DataFrame, dom: str | None) -> pd.DataFrame:
    if s.empty or not dom:
        return pd.DataFrame()
    m = s[s["phase"] == "measured"]
    internal = m[m["measurement_method"] == "codec_internal_cpu_time"]
    if internal.empty:
        return pd.DataFrame()
    proc = _measured(s, dom)
    proc = proc[proc["stage"].isin(["enc.process", "dec.process"])].set_index(["chain_id", "stage"])
    rows = []
    for (cid, pref), g in internal.assign(pref=internal["stage"].str.split(".").str[0]).groupby(["chain_id", "pref"]):
        key = (cid, f"{pref}.process")
        if key not in proc.index:
            continue
        p = proc.loc[key]
        e = float(p["energy_above_idle_j"])
        tot_cpu = float(p["cpu_user_s"]) if pd.notna(p.get("cpu_user_s")) else np.nan
        # stage names like enc.internal.geometry_time ; codec totals (processing_time*) are not stages
        st = g[~g["stage"].str.contains(r"total|processing_time", regex=True)]
        for _, r in st.iterrows():
            share = float(r["cpu_user_s"]) / tot_cpu if tot_cpu and tot_cpu > 0 else np.nan
            rows.append({**{k: r.get(k) for k in KEYS + ["variant", "repetition"]}, "chain_id": cid,
                         "stage": r["stage"].replace(".internal.", ".est."), "stage_cpu_s": r["cpu_user_s"],
                         "process_cpu_user_s": tot_cpu, "share": share,
                         "energy_above_idle_j_est": e * share if np.isfinite(share) else np.nan,
                         "measurement_method": "estimated_time_share",
                         "caveat": "assumes the same average power in every stage"})
    return pd.DataFrame(rows)


def probe_breakdown(s: pd.DataFrame, dom: str | None) -> pd.DataFrame:
    """Direct stage energies from probe windows, summarised per (codec, frame, op, stage)."""
    if s.empty:
        return pd.DataFrame()
    m = s[(s["phase"] == "measured") & (s["measurement_method"] == "probe_window")]
    if dom:
        m = m[m["energy_domain"] == dom]
    if m.empty:
        return pd.DataFrame()
    rows = []
    # several windows with the same name in one chain (e.g. one per frame/slice) are summed first
    per_chain = m.groupby(KEYS + ["variant", "chain_id", "stage", "stage_group", "nesting_depth"], dropna=False).agg(
        elapsed_s=("elapsed_s", "sum"), energy_j=("energy_j", "sum"),
        energy_above_idle_j=("energy_above_idle_j", "sum"), below=("below_resolution", "max")).reset_index()
    for k, g in per_chain.groupby(KEYS + ["variant", "stage", "stage_group", "nesting_depth"], dropna=False):
        r = dict(zip(KEYS + ["variant", "stage", "stage_group", "nesting_depth"], k))
        for col in ("elapsed_s", "energy_j", "energy_above_idle_j"):
            dsc = describe(g[col])
            r[f"{col}_median"], r[f"{col}_std"], r[f"{col}_n"] = dsc["median"], dsc["std"], dsc["n"]
        r["any_below_resolution"] = bool(g["below"].fillna(False).astype(bool).any())
        r["measurement_method"] = "probe_window"
        rows.append(r)
    return pd.DataFrame(rows)
