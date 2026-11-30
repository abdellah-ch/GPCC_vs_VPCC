"""Turn raw JSONL measurements into traceable tables.

What is averaged, explicitly:
  1. repetitions of one (codec, frame, operating point, variant)  -> per-frame statistics
     (median is the headline value, mean/std/CI/min/max kept);
  2. frames of one sequence -> per-sequence statistics of the PER-FRAME MEDIANS
     (mean and std ACROSS FRAMES, plus min/max), so repetition noise and
     between-frame (content) variability are reported separately.
Every summary row lists the chain ids it comes from.
"""
from __future__ import annotations

import json
import math
import os

import numpy as np
import pandas as pd

from ..energy.integrate import IdleBaseline, combine_idle
from .stats import describe


def _read_jsonl(path):
    if not os.path.exists(path):
        return pd.DataFrame()
    rows = []
    for line in open(path):
        line = line.strip()
        if line:
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                pass
    return pd.DataFrame(rows)


def _num(df, cols):
    for c in cols:
        if c in df:
            df[c] = pd.to_numeric(df[c].replace({"inf": np.inf, "-inf": -np.inf}), errors="coerce")
    return df


def load(result_dir: str) -> dict:
    raw = os.path.join(result_dir, "raw")
    d = {k: _read_jsonl(os.path.join(raw, k + ".jsonl")) for k in ("stages", "chains", "idle", "failures")}
    cfgp = os.path.join(result_dir, "config_used.yaml")
    import yaml
    d["config"] = yaml.safe_load(open(cfgp)) if os.path.exists(cfgp) else {}
    return d


def pooled_idle(idle: pd.DataFrame) -> IdleBaseline | None:
    if idle.empty:
        return None
    bl = [IdleBaseline({k: float(v) for k, v in r["power_w"].items()},
                       {k: float(v) if v is not None else float("nan") for k, v in r["power_std_w"].items()},
                       float(r["duration_s"]), r.get("label", "")) for _, r in idle.iterrows()]
    return combine_idle(bl)


def primary_domain(stages: pd.DataFrame, cfg: dict) -> str | None:
    want = (cfg.get("energy") or {}).get("primary_domain")
    doms = [d for d in stages.get("energy_domain", pd.Series(dtype=str)).dropna().unique() if d != "unavailable"]
    if want and want in doms:
        return want
    pk = sorted(d for d in doms if "package" in d)
    return pk[0] if pk else (doms[0] if doms else None)


def enrich_stages(d: dict) -> pd.DataFrame:
    s = d["stages"].copy()
    if s.empty:
        return s
    s = _num(s, ["elapsed_s", "cpu_user_s", "cpu_sys_s", "peak_rss_kb", "energy_j", "energy_boundary_unc_j"])
    idle = pooled_idle(d["idle"])
    s["idle_power_w"] = s["energy_domain"].map((idle.power_w if idle else {})).astype(float)
    s["idle_power_std_w"] = s["energy_domain"].map((idle.power_std_w if idle else {})).astype(float)
    s["energy_above_idle_j"] = s["energy_j"] - s["idle_power_w"] * s["elapsed_s"]
    s["energy_uncertainty_j"] = np.sqrt(s["energy_boundary_unc_j"].fillna(0) ** 2 +
                                        (s["idle_power_std_w"].fillna(0) * s["elapsed_s"].fillna(0)) ** 2)
    s.loc[s["energy_j"].isna(), "energy_uncertainty_j"] = np.nan
    s["mean_power_w"] = s["energy_j"] / s["elapsed_s"]
    return s


def ok_chains(d: dict) -> pd.DataFrame:
    c = d["chains"]
    if c.empty:
        return c
    c = c[c["status"] == "ok"].copy()
    return _num(c, [col for col in c.columns if col.startswith(("own_", "pcerror_", "enc_log_", "dec_log_"))] +
                ["total_bytes", "original_points", "decoded_points", "chain_elapsed_s"])


def rate_quality(d: dict) -> pd.DataFrame:
    c = ok_chains(d)
    if c.empty:
        return c
    cfg = d["config"]
    ds_cfg = cfg.get("datasets") or {}
    c["bpp_total"] = 8 * c["total_bytes"] / c["original_points"]
    for part in ("geometry", "attribute"):
        col = f"enc_log_{part}_bytes"
        c[f"{part}_bytes"] = c[col] if col in c else np.nan
        c[f"bpp_{part}"] = 8 * c[f"{part}_bytes"] / c["original_points"]

    def raw_bpp(r):
        ds = ds_cfg.get(r["dataset"], {})
        seq = (ds.get("sequences") or {}).get(r["sequence"], {})
        if seq.get("raw_bits_per_point") or ds.get("raw_bits_per_point"):
            return float(seq.get("raw_bits_per_point") or ds.get("raw_bits_per_point"))
        bd = seq.get("geometry_bitdepth", ds.get("geometry_bitdepth", 10))
        attr = seq.get("attribute", ds.get("attribute", "rgb"))
        return 3 * bd + (24 if attr == "rgb" else 16 if attr == "reflectance" else 0)
    c["raw_bits_per_point"] = c.apply(raw_bpp, axis=1)
    c["compression_ratio"] = c["raw_bits_per_point"] / c["bpp_total"]
    # bitrate only when the run covers a real time span (sequence mode, >= 2 frames)
    def bitrate(r):
        codec_cfg = cfg.get(r["codec"], {})
        op = (codec_cfg.get("operating_points") or {}).get(r["operating_point"], {})
        n = int(op.get("frame_count", 1))
        fps = (ds_cfg.get(r["dataset"], {}) or {}).get("frame_rate")
        return 8 * r["total_bytes"] / (n / fps) / 1e6 if n >= 2 and fps else np.nan
    c["bitrate_mbps"] = c.apply(bitrate, axis=1)
    # one quality source for plots: official pc_error if present, else own implementation
    for m in ("d1_psnr", "d2_psnr", "y_psnr", "u_psnr", "v_psnr", "yuv_psnr", "reflectance_psnr"):
        pe, own = f"pcerror_{m}", f"own_{m}"
        c[m] = c[pe] if pe in c and c[pe].notna().any() else (c[own] if own in c else np.nan)
        c[m + "_source"] = "pc_error" if pe in c and c[pe].notna().any() else "ecopcc"
    return c


STAGE_GROUP_TOTALS = {"prep": "prep.process", "encode": "enc.process", "decode": "dec.process",
                      "evaluation_own": "eval.process", "evaluation_pcerror": "eval.pc_error",
                      "pipeline": "pipeline.total"}


def chains_wide(d: dict, s: pd.DataFrame, dom: str | None) -> pd.DataFrame:
    """One row per measured chain: the flat schema requested for the project."""
    rq = rate_quality(d)
    if rq.empty:
        return rq
    m = s[(s["phase"] == "measured") & (s["measurement_method"].isin(["process_window", "chain_window"]))]
    if dom:
        m = m[m["energy_domain"] == dom]
    piv = {}
    for name, stage in STAGE_GROUP_TOTALS.items():
        sub = m[m["stage"] == stage].set_index("chain_id")
        for col, out in (("elapsed_s", "elapsed_s"), ("energy_j", "energy_j"),
                         ("energy_above_idle_j", "energy_above_idle_j"), ("energy_uncertainty_j", "energy_unc_j"),
                         ("peak_rss_kb", "peak_rss_kb"), ("below_resolution", "below_resolution")):
            if col in sub:
                piv[f"{name}_{out}"] = sub[col]
    w = rq.set_index("chain_id").join(pd.DataFrame(piv), how="left").reset_index()
    codec_part = [f"{g}_energy_above_idle_j" for g in ("encode", "decode")]
    w["codec_energy_above_idle_j"] = w[[c for c in codec_part if c in w]].sum(axis=1, min_count=1)
    parts = [f"{g}_energy_j" for g in ("prep", "encode", "decode", "evaluation_own", "evaluation_pcerror")]
    w["sum_of_stage_energy_j"] = w[[c for c in parts if c in w]].sum(axis=1, min_count=1)
    if "pipeline_energy_j" in w:
        w["orchestration_gap_j"] = w["pipeline_energy_j"] - w["sum_of_stage_energy_j"]
    w["energy_domain"] = dom or "unavailable"
    w["energy_scope"] = s.loc[s["energy_domain"] == dom, "energy_scope"].iloc[0] if dom and "energy_scope" in s and (s["energy_domain"] == dom).any() else None
    return w


def stage_summary(s: pd.DataFrame) -> pd.DataFrame:
    m = s[s["phase"] == "measured"]
    keys = ["codec", "codec_version", "dataset", "sequence", "frame_id", "operating_point", "variant",
            "stage", "stage_group", "measurement_method", "energy_domain"]
    keys = [k for k in keys if k in m]
    rows = []
    for k, g in m.groupby(keys, dropna=False, sort=True):
        r = dict(zip(keys, k))
        for col in ("elapsed_s", "cpu_user_s", "energy_j", "energy_above_idle_j", "peak_rss_kb"):
            if col in g:
                for st, v in describe(g[col]).items():
                    r[f"{col}_{st}"] = v
        r["energy_uncertainty_j_median"] = float(g["energy_uncertainty_j"].median()) if "energy_uncertainty_j" in g else np.nan
        r["below_resolution_any"] = bool(g.get("below_resolution", pd.Series([False])).fillna(False).astype(bool).any())
        r["chain_ids"] = ";".join(sorted(g["chain_id"].astype(str).unique()))
        rows.append(r)
    return pd.DataFrame(rows)


FRAME_METRICS = ["total_bytes", "bpp_total", "bpp_geometry", "bpp_attribute", "compression_ratio",
                 "d1_psnr", "d2_psnr", "y_psnr", "yuv_psnr", "reflectance_psnr", "decoded_points",
                 "prep_elapsed_s", "encode_elapsed_s", "decode_elapsed_s", "evaluation_own_elapsed_s",
                 "pipeline_elapsed_s", "prep_energy_above_idle_j", "encode_energy_above_idle_j",
                 "decode_energy_above_idle_j", "evaluation_own_energy_above_idle_j",
                 "evaluation_pcerror_energy_above_idle_j", "pipeline_energy_above_idle_j",
                 "codec_energy_above_idle_j", "encode_energy_j", "decode_energy_j", "pipeline_energy_j",
                 "encode_peak_rss_kb", "decode_peak_rss_kb", "orchestration_gap_j"]


def frame_summary(w: pd.DataFrame) -> pd.DataFrame:
    if w.empty:
        return w
    keys = ["codec", "codec_version", "dataset", "sequence", "frame_id", "operating_point", "op_kind",
            "op_family", "rate_index", "variant"]
    keys = [k for k in keys if k in w]
    rows = []
    for k, g in w.groupby(keys, dropna=False):
        r = dict(zip(keys, k))
        r["n_reps"] = len(g)
        for m in FRAME_METRICS:
            if m in g and g[m].notna().any():
                dsc = describe(g[m])
                r[m] = dsc["median"]
                for st in ("mean", "std", "min", "max", "ci95_lo", "ci95_hi", "cv_pct"):
                    r[f"{m}__{st}"] = dsc[st]
        if "bitstream_sha256" in g:
            r["bitstream_deterministic"] = g["bitstream_sha256"].nunique() == 1
        r["chain_ids"] = ";".join(sorted(g["chain_id"]))
        rows.append(r)
    return pd.DataFrame(rows)


def sequence_summary(f: pd.DataFrame) -> pd.DataFrame:
    if f.empty:
        return f
    keys = [k for k in ["codec", "dataset", "sequence", "operating_point", "op_kind", "op_family", "rate_index",
                        "variant"] if k in f]
    rows = []
    for k, g in f.groupby(keys, dropna=False):
        r = dict(zip(keys, k))
        r["n_frames"] = len(g)
        r["frames"] = ";".join(sorted(g["frame_id"]))
        for m in FRAME_METRICS:
            if m in g and g[m].notna().any():
                dsc = describe(g[m])          # statistics ACROSS FRAMES of per-frame medians
                r[m] = dsc["mean"]
                r[f"{m}__between_frames_std"] = dsc["std"]
                r[f"{m}__min"] = dsc["min"]
                r[f"{m}__max"] = dsc["max"]
        rows.append(r)
    return pd.DataFrame(rows)


def checks(d: dict, s: pd.DataFrame, w: pd.DataFrame, dom: str | None) -> dict:
    out = {"energy_domain": dom}
    idle = d["idle"]
    if not idle.empty and dom:
        p = [r["power_w"].get(dom) for _, r in idle.iterrows()]
        p = [x for x in p if x is not None]
        out["idle_power_w"] = p
        if len(p) >= 2:
            out["idle_drift_pct"] = 100 * (p[-1] - p[0]) / p[0] if p[0] else None
        pooled = pooled_idle(idle)
        if pooled is not None:
            out["idle_pooled_w"] = pooled.power_w.get(dom)
            out["idle_pooled_std_w"] = pooled.power_std_w.get(dom)
            out["idle_windows_excluded"] = getattr(pooled, "excluded", {}).get(dom, 0)
    m = s[(s["phase"] == "measured")]
    if dom:
        m = m[m["energy_domain"] == dom]
    out["n_measured_rows"] = int(len(m))
    out["n_below_resolution"] = int(m.get("below_resolution", pd.Series(dtype=bool)).fillna(False).astype(bool).sum())
    chains = d["chains"]
    out["chains_ok"] = int((chains.get("status") == "ok").sum()) if not chains.empty else 0
    if not chains.empty and "sampler_wrap_risk" in chains:
        out["chains_with_sampler_wrap_risk"] = int(chains["sampler_wrap_risk"].fillna(False).astype(bool).sum())
        out["sampler_max_gap_s"] = float(pd.to_numeric(chains["sampler_max_gap_s"], errors="coerce").max())
    out["chains_failed"] = int((chains.get("status") == "failed").sum()) if not chains.empty else 0
    if not w.empty and "orchestration_gap_j" in w and w["orchestration_gap_j"].notna().any():
        rel = (w["orchestration_gap_j"] / w["pipeline_energy_j"]).abs()
        out["orchestration_gap_median_pct"] = float(100 * rel.median())
    if not w.empty and "bitstream_sha256" in w:
        g = w.groupby(["codec", "frame_id", "operating_point", "variant"])["bitstream_sha256"].nunique()
        out["nondeterministic_bitstreams"] = int((g > 1).sum())
    if not w.empty and "own_lossless_exact" in w:
        ll = w[w["op_kind"] == "lossless"]
        out["lossless_exact"] = {f"{r.codec}/{r.frame_id}": bool(r.own_lossless_exact) for r in ll.itertuples()} if len(ll) else {}
    # probe windows vs process windows: probes must lie inside their process and not exceed it
    pr = m[m["measurement_method"] == "probe_window"]
    out["probe_rows"] = int(len(pr))
    # probe coverage: share of each codec process wall time covered by its (non-nested) probe windows
    if len(pr):
        cov = {}
        for prefix, proc_stage in (("enc.", "enc.process"), ("dec.", "dec.process")):
            pp = pr[pr["stage"].str.startswith(prefix) & (pr.get("nesting_depth", 0) == 0)]
            if pp.empty:
                continue
            ps = pp.groupby(["codec", "chain_id"])["elapsed_s"].sum()
            proc = m[m["stage"] == proc_stage].set_index(["codec", "chain_id"])["elapsed_s"]
            ratio = (ps / proc).dropna()
            for codec, r in ratio.groupby(level=0):
                cov[f"{codec}/{prefix[:-1]}"] = round(float(100 * r.median()), 1)
        out["probe_coverage_pct"] = cov
    return out


def _dedupe(d: dict, s: pd.DataFrame) -> tuple[dict, pd.DataFrame]:
    """A chain that was interrupted and re-run can leave two records with the same chain_id.
    Keep the LAST (most recent) record of each chain and of each process-level stage, and say so."""
    c = d.get("chains")
    if c is not None and not c.empty and "chain_id" in c:
        dup = c["chain_id"].duplicated(keep="last")
        if dup.any():
            print(f"[analyze] note: {int(dup.sum())} repeated chain record(s) found; kept the latest of each: "
                  f"{sorted(set(c.loc[dup, 'chain_id']))[:5]}")
            d["chains"] = c[~dup].copy()
    if not s.empty and "measurement_method" in s:
        keys = [k for k in ("chain_id", "phase", "stage", "measurement_method", "energy_domain") if k in s]
        proc = s["measurement_method"].isin(["process_window", "chain_window"])
        dup = proc & s.duplicated(subset=keys, keep="last")
        if dup.any():
            print(f"[analyze] note: {int(dup.sum())} repeated process-level stage record(s) removed (kept the latest)")
            s = s[~dup].copy()
    return d, s


def analyze(result_dir: str) -> dict:
    d = load(result_dir)
    s = enrich_stages(d)
    d, s = _dedupe(d, s)
    dom = primary_domain(s, d["config"]) if not s.empty else None
    w = chains_wide(d, s, dom) if not s.empty else pd.DataFrame()
    fs = frame_summary(w[w["variant"] == "full"]) if not w.empty else pd.DataFrame()
    ss = sequence_summary(fs)
    st = stage_summary(s) if not s.empty else pd.DataFrame()
    tdir = os.path.join(result_dir, "tables")
    os.makedirs(tdir, exist_ok=True)
    s.to_csv(os.path.join(tdir, "stages_long.csv"), index=False)
    w.to_csv(os.path.join(tdir, "chains_wide.csv"), index=False)
    fs.to_csv(os.path.join(tdir, "frame_summary.csv"), index=False)
    ss.to_csv(os.path.join(tdir, "sequence_summary.csv"), index=False)
    st.to_csv(os.path.join(tdir, "stage_summary.csv"), index=False)
    from .stage_energy import differential_estimates, timeshare_estimates, probe_breakdown
    de = differential_estimates(s, dom)
    de.to_csv(os.path.join(tdir, "estimate_differential.csv"), index=False)
    te = timeshare_estimates(s, dom)
    te.to_csv(os.path.join(tdir, "estimate_timeshare.csv"), index=False)
    pb = probe_breakdown(s, dom)
    pb.to_csv(os.path.join(tdir, "probe_breakdown.csv"), index=False)
    from .compare import bd_tables, preference_table
    bd = bd_tables(fs)
    bd.to_csv(os.path.join(tdir, "bd_metrics.csv"), index=False)
    pref = preference_table(ss)
    pref.to_csv(os.path.join(tdir, "preference_table.csv"), index=False)
    ck = checks(d, s, w, dom)
    with open(os.path.join(tdir, "checks.json"), "w") as f:
        json.dump(ck, f, indent=2, default=str)
    return {"stages": s, "wide": w, "frames": fs, "sequences": ss, "stage_summary": st, "differential": de,
            "timeshare": te, "probes": pb, "bd": bd, "preference": pref, "checks": ck, "domain": dom,
            "config": d["config"], "failures": d["failures"], "idle": d["idle"]}
