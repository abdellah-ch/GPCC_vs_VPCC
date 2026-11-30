"""Markdown experiment report generated from the analysed tables."""
from __future__ import annotations

import json
import math
import os

import pandas as pd


def _fmt(v, nd=2):
    if v is None or (isinstance(v, float) and (math.isnan(v))):
        return "-"
    if isinstance(v, float):
        if math.isinf(v):
            return "inf (lossless)"
        return f"{v:.{nd}f}"
    return str(v)


def _table(df: pd.DataFrame, cols: list[str], nd=2, max_rows=60) -> str:
    cols = [c for c in cols if c in df]
    if df.empty or not cols:
        return "_no data_\n"
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for _, r in df[cols].head(max_rows).iterrows():
        out.append("| " + " | ".join(_fmt(r[c], nd) for c in cols) + " |")
    if len(df) > max_rows:
        out.append(f"\n_{len(df) - max_rows} more rows in the CSV._")
    return "\n".join(out) + "\n"


SCOPE_TEXT = {
    "cpu_package": "CPU package (SoC) energy from RAPL counters. NOT whole-laptop energy.",
    "whole_system_battery": "Whole-laptop energy from the battery gauge (coarse).",
    "whole_system_external": "Whole-system energy from an external meter.",
}


def write_report(result_dir: str, res: dict, figures: list[str]) -> str:
    cfg = res["config"]
    exp = cfg.get("experiment", {})
    ck = res["checks"]
    env = {}
    ep = os.path.join(result_dir, "environment.json")
    if os.path.exists(ep):
        env = json.load(open(ep))
    L = []
    L.append(f"# EcoPCC-Bench report: `{exp.get('id')}`\n")
    if exp.get("synthetic"):
        L.append("> **SYNTHETIC DATA AND MOCK CODECS.** These numbers come from the self-test of the framework "
                 "(simulated codecs, simulated energy counter). They are NOT results about G-PCC or V-PCC.\n")
    L.append(f"{exp.get('description', '')}\n")
    L.append("## 1. Set-up\n")
    L.append(f"- Machine: {env.get('cpu_model', '?')} ({env.get('cpu_vendor', '?')}), kernel {env.get('kernel', '?')}")
    cv = env.get("codecs", {})
    for k, v in cv.items():
        L.append(f"- {k}: {v.get('implementation')} {v.get('git_describe') or v.get('declared_version')} "
                 f"(commit {str(v.get('git_commit', '?'))[:12]})")
    ms = env.get("machine_state", {})
    L.append(f"- Machine state at start: governor {ms.get('governors')}, boost {ms.get('boost')}, "
             f"AC online {ms.get('ac_online')}, load {_fmt(ms.get('load1'))}")
    dom = res["domain"]
    scope = None
    if not res["stages"].empty and dom and "energy_scope" in res["stages"]:
        sc = res["stages"].loc[res["stages"]["energy_domain"] == dom, "energy_scope"].dropna()
        scope = sc.iloc[0] if len(sc) else None
    L.append(f"- **Energy domain used for all figures: `{dom}` - {SCOPE_TEXT.get(scope, scope or 'no energy counter')}**")
    L.append(f"- Repetitions per configuration: {exp.get('repetitions')}; order randomised: "
             f"{exp.get('randomize_order', True)}; warm-up chains per codec: {exp.get('warmup_chains_per_codec', 1)}\n")

    L.append("## 2. Measurement validity\n")
    L.append(f"- Chains completed: {ck.get('chains_ok')}, failed: {ck.get('chains_failed')} "
             "(failures are listed in `raw/failures.jsonl`; none were discarded silently)")
    if ck.get("idle_power_w"):
        L.append(f"- Idle power per window (W): {', '.join(_fmt(p) for p in ck['idle_power_w'])}; "
                 f"drift start->end {_fmt(ck.get('idle_drift_pct'), 1)} %")
        L.append(f"- Pooled idle baseline used for 'above idle': {_fmt(ck.get('idle_pooled_w'))} W "
                 f"(sd {_fmt(ck.get('idle_pooled_std_w'))} W); windows deviating > 25 % from the median and "
                 f"excluded as contaminated by background activity: {ck.get('idle_windows_excluded', 0)} "
                 "(kept in raw/idle.jsonl)")
    L.append(f"- Energy windows flagged below counter resolution: {ck.get('n_below_resolution')} of "
             f"{ck.get('n_measured_rows')} (indicative only)")
    if ck.get("orchestration_gap_median_pct") is not None:
        L.append(f"- Sum of stage energies vs measured pipeline total: median gap "
                 f"{_fmt(ck['orchestration_gap_median_pct'], 1)} % (orchestrator, file-system and pauses between stages)")
    if ck.get("sampler_max_gap_s") is not None:
        L.append(f"- Longest gap between energy samples: {_fmt(ck['sampler_max_gap_s'], 3)} s; chains where a gap could "
                 f"hide a counter wrap-around: {ck.get('chains_with_sampler_wrap_risk', 0)} (must be 0)")
    if ck.get("nondeterministic_bitstreams") is not None:
        L.append(f"- Operating points whose bitstream differed between repetitions: {ck['nondeterministic_bitstreams']}")
    if ck.get("probe_coverage_pct"):
        L.append(f"- Share of codec process time covered by probe stages (median): {ck['probe_coverage_pct']} "
                 "(the rest is program start-up, option parsing and code without probes)")
    if ck.get("lossless_exact"):
        L.append(f"- Lossless operating points bit-exact after decoding: {ck['lossless_exact']}")
    L.append("")

    L.append("## 3. Rate, quality, time and energy (per sequence)\n")
    L.append("Values are the MEAN ACROSS FRAMES of the per-frame MEDIAN over repetitions; "
             "`__between_frames_std` columns in `tables/sequence_summary.csv` give the spread across frames.\n")
    L.append(_table(res["sequences"].sort_values(["sequence", "codec", "operating_point"]) if not res["sequences"].empty else res["sequences"],
                    ["sequence", "codec", "operating_point", "n_frames", "bpp_total", "d1_psnr", "d2_psnr", "y_psnr",
                     "encode_elapsed_s", "decode_elapsed_s", "encode_energy_above_idle_j",
                     "decode_energy_above_idle_j", "pipeline_energy_above_idle_j", "encode_peak_rss_kb"]))
    L.append("## 4. Pipeline-stage energy\n")
    L.append("Methods: **process_window / probe_window = direct measurements** of the selected energy domain; "
             "**estimated_differential** and **estimated_time_share = estimates** (see docs/energy_measurement.md).\n")
    L.append("### 4.1 Direct, per process (median energy above idle, J)\n")
    st = res["stage_summary"]
    if not st.empty and dom:
        sub = st[(st["energy_domain"] == dom) & (st["measurement_method"].isin(["process_window", "chain_window"]))
                 & (st["variant"].isin(["full", None]) | st["variant"].isna())]
        piv = sub.groupby(["codec", "operating_point", "stage"])["energy_above_idle_j_median"].mean().unstack("stage")
        L.append(_table(piv.reset_index(), ["codec", "operating_point", "prep.process", "enc.process", "dec.process",
                                            "eval.process", "eval.pc_error", "pipeline.total"]))
        oh = st[st["stage"] == "overhead.python_startup"]
        if not oh.empty:
            L.append(f"Python interpreter start-up per stage (overhead): median "
                     f"{_fmt(oh['elapsed_s_median'].mean(), 3)} s, {_fmt(oh['energy_above_idle_j_median'].mean(), 3)} J "
                     "above idle. It is included in prep/eval process energies.\n")
    L.append("### 4.2 Direct, inside processes (probe windows)\n")
    L.append(_table(res["probes"], ["codec", "operating_point", "stage", "nesting_depth", "elapsed_s_median",
                                    "energy_above_idle_j_median", "any_below_resolution"], 3))
    L.append("### 4.3 Estimates\n")
    L.append("Differential (full minus geometry-only):\n")
    L.append(_table(res["differential"], ["codec", "frame_id", "operating_point", "stage_estimated",
                                          "attribute_encoding_energy_j", "attribute_encoding_energy_j_ci95_lo",
                                          "attribute_encoding_energy_j_ci95_hi", "attribute_decoding_energy_j",
                                          "resolved"]))
    L.append("Time share (codec-reported stage CPU time x process energy):\n")
    te = res["timeshare"]
    if not te.empty:
        te = te.groupby(["codec", "operating_point", "stage"])[["share", "energy_above_idle_j_est"]].median().reset_index()
    L.append(_table(te, ["codec", "operating_point", "stage", "share", "energy_above_idle_j_est"], 3))
    L.append("## 5. Codec comparison at equal quality\n")
    bd = res["bd"]
    if not bd.empty:
        bd = bd[bd["reference"].str.split(":").str[0] != bd["test"].str.split(":").str[0]]
    L.append(_table(bd, ["sequence", "reference", "test", "quality", "metric", "value_pct", "shared_q_lo",
                         "shared_q_hi", "status"]))
    L.append("BD values are computed only over the shared quality range (never extrapolated). "
             "'BD-energy'/'BD-time' apply the Bjøntegaard procedure to energy/time instead of rate: "
             "a project-specific measure, not an MPEG metric.\n")
    L.append("### Preferred configuration per criterion and quality band\n")
    pref = res["preference"]
    L.append(_table(pref, list(pref.columns) if not pref.empty else []))
    L.append("## 6. Figures\n")
    for fpath in figures:
        rel = os.path.relpath(fpath, result_dir)
        L.append(f"![{os.path.basename(fpath)}]({rel})\n")
    L.append("## 7. Limitations\n")
    L.append("- RAPL energy covers the CPU package only (on AMD: an on-die model estimate, no DRAM); "
             "storage, display, PSU losses and the rest of the laptop are excluded.")
    L.append("- Stage energies inside the codecs require a probe-patched build; without it only process-level "
             "energies (direct) and estimates are available.")
    L.append("- Absolute numbers depend on this machine, compiler, codec versions and configuration files; "
             "relative comparisons on the same machine are the defensible output.")
    fl = res["failures"]
    if not fl.empty:
        L.append("\n## 8. Failures\n")
        L.append(_table(fl, ["chain_id", "error", "time"]))
    path = os.path.join(result_dir, "report.md")
    with open(path, "w") as f:
        f.write("\n".join(L) + "\n")
    return path
