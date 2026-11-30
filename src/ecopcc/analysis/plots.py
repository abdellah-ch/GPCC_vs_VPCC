"""Publication-quality figures (matplotlib, PNG + PDF).

Colour encodes the CODEC (fixed order: G-PCC blue, V-PCC orange); line style /
marker encodes the operating-point family. Every figure is per sequence: frame
values are averaged across frames (markers) and the spread across frames is
shown as error bars (min-max), so between-frame variability is never hidden.
"""
from __future__ import annotations

import os

import numpy as np
import pandas as pd

CODEC_COLORS = {"gpcc": "#2a78d6", "vpcc": "#eb6834"}
EXTRA = ["#1baf7a", "#eda100", "#e87ba4", "#6250d6"]
STYLES = ["-", "--", ":", "-."]
MARKERS = ["o", "s", "^", "D", "v"]
INK, INK2, GRID = "#0b0b0b", "#52514e", "#e4e3df"
LABELS = {
    "bpp_total": "Bits per input point (bpp)", "d1_psnr": "D1 PSNR (dB)", "d2_psnr": "D2 PSNR (dB)",
    "y_psnr": "Y PSNR (dB)", "encode_elapsed_s": "Encode wall time (s)", "decode_elapsed_s": "Decode wall time (s)",
    "encode_energy_above_idle_j": "Encode energy above idle (J)",
    "decode_energy_above_idle_j": "Decode energy above idle (J)",
    "codec_energy_above_idle_j": "Encode+decode energy above idle (J)",
    "pipeline_energy_above_idle_j": "Pipeline energy above idle (J)",
    "encode_peak_rss_kb": "Encoder peak RSS (kB)", "decode_peak_rss_kb": "Decoder peak RSS (kB)",
}


def _plt():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 9, "axes.titlesize": 10, "axes.labelcolor": INK2, "xtick.color": INK2,
                         "ytick.color": INK2, "axes.edgecolor": GRID, "figure.dpi": 150})
    return plt


def _style(ax, x, y, title):
    ax.set_xlabel(LABELS.get(x, x))
    ax.set_ylabel(LABELS.get(y, y))
    ax.set_title(title, loc="left", color=INK)
    ax.grid(True, color=GRID, lw=0.7)
    ax.set_axisbelow(True)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)


def _save(fig, out, name):
    os.makedirs(out, exist_ok=True)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(out, f"{name}.{ext}"), bbox_inches="tight")
    import matplotlib.pyplot as plt
    plt.close(fig)
    return os.path.join(out, f"{name}.png")


def _series(f: pd.DataFrame):
    """(codec, family) -> aggregated across frames with min/max of per-frame medians."""
    fam = f["op_family"].fillna("default") if "op_family" in f else "default"
    for i, ((codec, family), g) in enumerate(f.assign(_fam=fam).groupby(["codec", "_fam"])):
        yield codec, family, g


def xy_figure(f: pd.DataFrame, x: str, y: str, out: str, name: str, title: str, logx: bool = False,
              logy: bool = False):
    if f.empty or x not in f or y not in f or f[y].isna().all():
        return None
    plt = _plt()
    seqs = list(f.groupby(["dataset", "sequence"]))
    fig, axes = plt.subplots(1, len(seqs), figsize=(4.2 * len(seqs), 3.4), squeeze=False)
    fam_idx: dict = {}
    for ax, ((ds, seq), g) in zip(axes[0], seqs):
        for codec, family, h in _series(g[g.get("op_kind", "lossy") != "lossless"]):
            agg = h.groupby("operating_point").agg(x=(x, "mean"), y=(y, "mean"), ylo=(y, "min"), yhi=(y, "max"),
                                                   nf=("frame_id", "nunique")).sort_values("x")
            if agg["y"].isna().all():
                continue
            j = fam_idx.setdefault((codec, family), len([k for k in fam_idx if k[0] == codec]))
            yerr = np.vstack([agg["y"] - agg["ylo"], agg["yhi"] - agg["y"]])
            ax.errorbar(agg["x"], agg["y"], yerr=np.nan_to_num(yerr), color=CODEC_COLORS.get(codec, EXTRA[0]),
                        ls=STYLES[j % 4], marker=MARKERS[j % 5], ms=5, lw=1.6, capsize=2, elinewidth=0.8,
                        mec="white", mew=1, label=f"{codec.upper()} {family}")
        _style(ax, x, y, f"{seq} ({g['frame_id'].nunique()} frames)")
        if logx:
            ax.set_xscale("log")
        if logy:
            ax.set_yscale("log")
    h, l = axes[0][0].get_legend_handles_labels()
    if h:
        fig.legend(h, l, loc="upper center", ncol=min(4, len(l)), frameon=False, bbox_to_anchor=(0.5, 1.08))
    fig.suptitle(title, x=0.01, ha="left", y=1.14, color=INK)
    return _save(fig, out, name)


def stage_breakdown_figure(stage_summary: pd.DataFrame, probes: pd.DataFrame, out: str, dom: str | None):
    """Stacked bars: median energy above idle per pipeline stage, per codec x operating point."""
    if stage_summary.empty or not dom:
        return None
    s = stage_summary[(stage_summary["measurement_method"] == "process_window") &
                      (stage_summary["energy_domain"] == dom) & (stage_summary["variant"] == "full")]
    stages = [("prep.process", "Input preparation"), ("enc.process", "Encoding"), ("dec.process", "Decoding"),
              ("eval.process", "Quality (ecopcc)"), ("eval.pc_error", "Quality (pc_error)")]
    s = s[s["stage"].isin([k for k, _ in stages])]
    if s.empty:
        return None
    piv = s.groupby(["codec", "operating_point", "stage"])["energy_above_idle_j_median"].mean().unstack("stage")
    piv = piv[[k for k, _ in stages if k in piv]]
    plt = _plt()
    fig, ax = plt.subplots(figsize=(max(5, 0.45 * len(piv) + 2), 3.8))
    cols = ["#9ec5f4", "#2a78d6", "#184f95", "#1baf7a", "#eda100"]
    bottom = np.zeros(len(piv))
    for i, st in enumerate(piv.columns):
        v = piv[st].fillna(0).to_numpy()
        ax.bar(np.arange(len(piv)), v, 0.75, bottom=bottom, color=cols[i % 5], edgecolor="white", lw=1,
               label=dict(stages)[st])
        bottom += v
    ax.set_xticks(np.arange(len(piv)), [f"{c.upper()}\n{o}" for c, o in piv.index], rotation=90, fontsize=7)
    _style(ax, "", "Energy above idle (J, median, mean over frames)", "Pipeline-stage energy breakdown")
    ax.set_xlabel("")
    ax.legend(frameon=False, fontsize=7, ncol=3, loc="upper left")
    return _save(fig, out, "stage_energy_breakdown")


def probe_figure(probes: pd.DataFrame, out: str):
    """Internal codec stages measured with probes (only if a patched codec was used)."""
    if probes.empty:
        return None
    p = probes[(probes["variant"] == "full") & probes["stage_group"].isin(["encode", "decode"])]
    p = p[p["nesting_depth"] == p.groupby(["codec", "stage_group"])["nesting_depth"].transform("min")]
    if p.empty:
        return None
    piv = p.groupby(["codec", "stage_group", "stage"])["energy_above_idle_j_median"].mean()
    plt = _plt()
    fig, ax = plt.subplots(figsize=(6, 0.3 * len(piv) + 1.5))
    labels = [f"{c.upper()} {g}: {s}" for c, g, s in piv.index]
    colors = [CODEC_COLORS.get(c, EXTRA[0]) for c, _, _ in piv.index]
    ax.barh(np.arange(len(piv)), piv.values, color=colors)
    ax.set_yticks(np.arange(len(piv)), labels, fontsize=7)
    _style(ax, "", "", "Codec-internal stages (probe windows, direct)")
    ax.set_xlabel("Energy above idle (J, median)")
    return _save(fig, out, "codec_internal_stages")


def variability_figure(f: pd.DataFrame, y: str, out: str, name: str):
    """Per-frame values (each dot = median over repetitions of one frame)."""
    if f.empty or y not in f or f[y].isna().all():
        return None
    plt = _plt()
    g = f[f.get("op_kind", "lossy") != "lossless"]
    keys = list(g.groupby(["sequence", "codec"]).groups)
    fig, ax = plt.subplots(figsize=(max(5, 0.8 * len(keys) + 1), 3.4))
    for i, (seq, codec) in enumerate(keys):
        h = g[(g["sequence"] == seq) & (g["codec"] == codec)]
        jit = (np.random.default_rng(i).random(len(h)) - 0.5) * 0.3
        ax.scatter(i + jit, h[y], s=14, color=CODEC_COLORS.get(codec, EXTRA[0]), alpha=0.8, edgecolor="white", lw=0.5)
    ax.set_xticks(range(len(keys)), [f"{s}\n{c.upper()}" for s, c in keys], fontsize=7)
    _style(ax, "", y, "Per-frame variability (all operating points)")
    return _save(fig, out, name)


def lossless_figure(f: pd.DataFrame, out: str):
    if f.empty or "op_kind" not in f:
        return None
    ll = f[f["op_kind"] == "lossless"]
    if ll.empty:
        return None
    plt = _plt()
    fig, axes = plt.subplots(1, 2, figsize=(8, 3.2))
    for ax, col, lab in ((axes[0], "compression_ratio", "Compression ratio (raw bits / coded bits)"),
                         (axes[1], "codec_energy_above_idle_j", "Encode+decode energy above idle (J)")):
        if col not in ll:
            continue
        agg = ll.groupby(["sequence", "codec"])[col].mean().unstack("codec")
        for j, codec in enumerate(agg.columns):
            ax.bar(np.arange(len(agg)) + j * 0.38, agg[codec], 0.36, color=CODEC_COLORS.get(codec, EXTRA[j]),
                   label=codec.upper())
        ax.set_xticks(np.arange(len(agg)) + 0.19, agg.index)
        _style(ax, "", lab, "Lossless operating points")
        ax.legend(frameon=False)
    return _save(fig, out, "lossless_comparison")


def all_figures(res: dict, out: str) -> list[str]:
    f = res["frames"]
    figs = []
    if not f.empty and "d1_psnr" in f:
        figs.append(xy_figure(f, "bpp_total", "d1_psnr", out, "rd_geometry_d1", "Rate-distortion: geometry (D1)"))
        figs.append(xy_figure(f, "bpp_total", "d2_psnr", out, "rd_geometry_d2", "Rate-distortion: geometry (D2)"))
        figs.append(xy_figure(f, "bpp_total", "y_psnr", out, "rd_colour_y", "Rate-distortion: colour (Y)"))
        for x, nm in (("encode_elapsed_s", "time_encode"), ("decode_elapsed_s", "time_decode"),
                      ("encode_energy_above_idle_j", "energy_encode"), ("decode_energy_above_idle_j", "energy_decode"),
                      ("codec_energy_above_idle_j", "energy_codec_total"),
                      ("pipeline_energy_above_idle_j", "energy_pipeline_total")):
            figs.append(xy_figure(f, "bpp_total", x, out, f"{nm}_vs_bpp", f"{LABELS[x]} vs rate", logy=True))
            figs.append(xy_figure(f, x, "d1_psnr", out, f"d1_vs_{nm}", f"Geometry quality vs {LABELS[x].lower()}",
                                  logx=True))
        figs.append(xy_figure(f, "bpp_total", "encode_peak_rss_kb", out, "memory_encode_vs_bpp", "Encoder peak memory"))
        figs.append(xy_figure(f, "bpp_total", "decode_peak_rss_kb", out, "memory_decode_vs_bpp", "Decoder peak memory"))
        figs.append(variability_figure(f, "encode_energy_above_idle_j", out, "variability_encode_energy"))
        figs.append(variability_figure(f, "bpp_total", out, "variability_bpp"))
        figs.append(lossless_figure(f, out))
    figs.append(stage_breakdown_figure(res["stage_summary"], res["probes"], out, res["domain"]))
    figs.append(probe_figure(res["probes"], out))
    return [x for x in figs if x]
