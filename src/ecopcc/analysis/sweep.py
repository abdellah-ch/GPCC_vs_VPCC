"""Parameter sweeps (experiment 09) and the combined test (experiment 10).

Inputs (written by `ecopcc analyze`): tables/chains_wide.csv (one row per run) and
tables/stages_long.csv (every probe window, with its full parent path `stage_path`).
Operating points carry `sweeps: {parameter: value}`; the base point lists every parameter.

Outputs (tables/ and figures/ of the result folder):
  sweep_all_runs.csv          every measured run: setting, value, repetition, energy, time, quality,
                              bytes and the energy of every probed (sub-)stage  -> the single raw CSV
  sweep_points.csv            per sequence and setting: median, quartiles, min, max, n
  sweep_deltas.csv            per sequence and setting: change against the base setting, noise check,
                              acceptability (quality drop / extra bytes limits)
  sweep_ranking.csv           per parameter: best acceptable value, energy saved, quality cost, efficiency
  substep_closure.csv         do the sub-steps add up to their parent stage?
  sweep_<parameter>.png       energy | quality | file size against the parameter value (error bars = repeats)
  sweep_energy_vs_quality.png every setting as a point, base marked
  sweep_ranking.png           parameters ranked by energy saved within the limits, and J saved per dB lost
  sweep_stages_best.png       stacked encoder stage energy, base vs best value, for the best parameters
  substeps_base.png           how each large stage splits into sub-steps (base setting)
For a combined test (experiment.sweep_analysis.combined_test: true):
  combined_test.csv / combined_test.png / combined_stages.png and the summary table.

All energies are medians over repetitions of one frame; "spread" is min-max over the repetitions.
A change is called significant only when the min-max ranges of the setting and of the base do not
overlap. Nothing is extrapolated and no setting outside the tested values is suggested.
"""
from __future__ import annotations

import math
import os

import numpy as np
import pandas as pd
import yaml

DEFAULTS = {"energy_metric": "encode_energy_above_idle_j", "quality_metrics": ["d1_psnr", "d2_psnr", "y_psnr"],
            "max_quality_drop_db": 1.0, "max_bytes_increase_pct": 5.0, "top_n_stage_comparison": 3,
            "combined_test": False}
RUN_METRICS = ["encode_energy_above_idle_j", "decode_energy_above_idle_j", "codec_energy_above_idle_j",
               "pipeline_energy_above_idle_j", "encode_elapsed_s", "decode_elapsed_s", "encode_peak_rss_kb",
               "total_bytes", "bpp_total", "d1_psnr", "d2_psnr", "y_psnr"]
QLABEL = {"d1_psnr": "D1", "d2_psnr": "D2", "y_psnr": "Y"}


# ----------------------------------------------------------------------------- inputs
def _opts(cfg: dict) -> dict:
    o = dict(DEFAULTS)
    o.update(((cfg.get("experiment") or {}).get("sweep_analysis")) or {})
    return o


def _isnum(v) -> bool:
    try:
        float(v)
        return not isinstance(v, bool)
    except (TypeError, ValueError):
        return False


def value_order(values) -> list:
    """Text values first (in given order, e.g. 'off'), then numbers ascending."""
    vals = list(dict.fromkeys(values))
    txt = [v for v in vals if not _isnum(v)]
    num = sorted((v for v in vals if _isnum(v)), key=float)
    return txt + num


def settings(cfg: dict) -> pd.DataFrame:
    rows = []
    for codec in ("gpcc", "vpcc"):
        for op, spec in ((cfg.get(codec) or {}).get("operating_points") or {}).items():
            sw = (spec or {}).get("sweeps") or {}
            for par, val in sw.items():
                rows.append({"codec": codec, "operating_point": op, "parameter": par, "value": str(val),
                             "value_raw": val, "is_base": len(sw) > 1})
    return pd.DataFrame(rows)


def _stage_tables(tdir: str, dom: str | None):
    p = os.path.join(tdir, "stages_long.csv")
    if not os.path.exists(p):
        return pd.DataFrame()
    s = pd.read_csv(p, low_memory=False)
    s = s[(s["phase"] == "measured") & (s["measurement_method"] == "probe_window")]
    if dom and "energy_domain" in s:
        s = s[s["energy_domain"] == dom]
    if "stage_path" not in s:
        s["stage_path"] = s["stage"]
    s["stage_path"] = s["stage_path"].fillna(s["stage"])
    return s


def build_runs(result_dir: str, cfg: dict) -> tuple[pd.DataFrame, pd.DataFrame]:
    tdir = os.path.join(result_dir, "tables")
    w = pd.read_csv(os.path.join(tdir, "chains_wide.csv"), low_memory=False)
    w = w[(w["phase"] == "measured") & (w.get("status", "ok") == "ok")]
    if "variant" in w:
        w = w[w["variant"].fillna("full") == "full"]
    dom = w["energy_domain"].dropna().iloc[0] if "energy_domain" in w and w["energy_domain"].notna().any() else None
    st = _stage_tables(tdir, dom)
    keep = ["chain_id", "codec", "dataset", "sequence", "frame_id", "operating_point", "repetition"] + \
        [c for c in RUN_METRICS if c in w]
    runs = w[keep].copy()
    if not st.empty and "energy_above_idle_j" in st:
        per = st.groupby(["chain_id", "stage_path"]).agg(e=("energy_above_idle_j", "sum"),
                                                         t=("elapsed_s", "sum")).reset_index()
        e = per.pivot(index="chain_id", columns="stage_path", values="e").add_prefix("E:")
        t = per.pivot(index="chain_id", columns="stage_path", values="t").add_prefix("T:")
        runs = runs.merge(e, left_on="chain_id", right_index=True, how="left")
        runs = runs.merge(t, left_on="chain_id", right_index=True, how="left")
    return runs, st


# ----------------------------------------------------------------------------- statistics
def point_stats(runs: pd.DataFrame) -> pd.DataFrame:
    rows = []
    mets = [c for c in RUN_METRICS if c in runs]
    for k, g in runs.groupby(["codec", "sequence", "frame_id", "operating_point"]):
        r = dict(zip(["codec", "sequence", "frame_id", "operating_point"], k))
        r["n"] = len(g)
        for m in mets:
            x = g[m].dropna()
            if x.empty:
                continue
            r[f"{m}"] = float(x.median())
            r[f"{m}__q25"], r[f"{m}__q75"] = float(x.quantile(.25)), float(x.quantile(.75))
            r[f"{m}__min"], r[f"{m}__max"] = float(x.min()), float(x.max())
        rows.append(r)
    return pd.DataFrame(rows)


def deltas(pts: pd.DataFrame, sets: pd.DataFrame, opt: dict) -> pd.DataFrame:
    em = opt["energy_metric"]
    qm = [q for q in opt["quality_metrics"] if q in pts]
    df = sets.merge(pts, on=["codec", "operating_point"], how="inner")
    rows = []
    for (codec, seq, par), g in df.groupby(["codec", "sequence", "parameter"]):
        base = g[g["is_base"]]
        if base.empty:
            continue
        b = base.iloc[0]
        for _, x in g.iterrows():
            r = {"codec": codec, "sequence": seq, "parameter": par, "value": x["value"],
                 "operating_point": x["operating_point"], "is_base": bool(x["is_base"]), "n": x["n"]}
            for m in (em, "decode_energy_above_idle_j", "codec_energy_above_idle_j", "encode_elapsed_s",
                      "total_bytes", "encode_peak_rss_kb"):
                if m in x and pd.notna(x.get(m)) and pd.notna(b.get(m)) and b[m]:
                    r[f"d_{m}_pct"] = 100 * (x[m] / b[m] - 1)
            r["energy_j"], r["energy_base_j"] = x.get(em), b.get(em)
            r["energy_saved_j"] = (b.get(em) - x.get(em)) if pd.notna(x.get(em)) else np.nan
            lo, hi, blo, bhi = x.get(f"{em}__min"), x.get(f"{em}__max"), b.get(f"{em}__min"), b.get(f"{em}__max")
            r["energy_rel_spread_pct"] = 100 * (hi - lo) / x[em] if x.get(em) else np.nan
            r["significant"] = bool(not x["is_base"] and pd.notna(lo) and pd.notna(blo) and (hi < blo or lo > bhi))
            for q in qm:
                if pd.notna(x.get(q)) and pd.notna(b.get(q)):
                    r[f"d_{q}_db"] = x[q] - b[q]
            r["worst_quality_change_db"] = min([r[f"d_{q}_db"] for q in qm if f"d_{q}_db" in r] or [np.nan])
            r["bytes_change_pct"] = r.get("d_total_bytes_pct", np.nan)
            r["acceptable"] = bool((r["worst_quality_change_db"] >= -opt["max_quality_drop_db"] - 1e-9) and
                                   (pd.isna(r["bytes_change_pct"]) or
                                    r["bytes_change_pct"] <= opt["max_bytes_increase_pct"] + 1e-9))
            rows.append(r)
    out = pd.DataFrame(rows)
    for c in (f"d_{em}_pct", "d_encode_elapsed_s_pct", "energy_saved_j", "energy_rel_spread_pct", "bytes_change_pct"):
        if c not in out:
            out[c] = np.nan
    return out


def ranking(dl: pd.DataFrame, opt: dict) -> pd.DataFrame:
    """Per parameter: the acceptable value with the largest mean energy saving (over sequences)."""
    if dl.empty:
        return pd.DataFrame()
    em = opt["energy_metric"]
    agg = dl[~dl["is_base"]].groupby(["codec", "parameter", "value", "operating_point"]).agg(
        energy_change_pct=(f"d_{em}_pct", "mean"), energy_saved_j=("energy_saved_j", "mean"),
        time_change_pct=("d_encode_elapsed_s_pct", "mean"),
        worst_quality_change_db=("worst_quality_change_db", "min"), bytes_change_pct=("bytes_change_pct", "max"),
        acceptable=("acceptable", "all"), significant=("significant", "all"),
        significant_any=("significant", "any"), spread_pct=("energy_rel_spread_pct", "max")).reset_index()
    for q in opt["quality_metrics"]:
        c = f"d_{q}_db"
        if c in dl:
            agg = agg.merge(dl[~dl["is_base"]].groupby(["codec", "parameter", "value"])[c].min().reset_index(),
                            on=["codec", "parameter", "value"], how="left")
    out = []
    for (codec, par), g in agg.groupby(["codec", "parameter"]):
        cand = g[g["acceptable"] & (g["energy_change_pct"] < 0)].sort_values("energy_change_pct")
        r = {"codec": codec, "parameter": par, "values_tested": len(g) + 1}
        if cand.empty:
            r.update({"best_value": None, "energy_saved_pct": 0.0, "energy_saved_j": 0.0,
                      "note": "no tested value saves energy within the quality / size limits"})
        else:
            b = cand.iloc[0]
            loss = max(0.0, -float(b["worst_quality_change_db"]))
            extra = max(0.0, float(b["bytes_change_pct"])) if pd.notna(b["bytes_change_pct"]) else 0.0
            r.update({"best_value": b["value"], "operating_point": b["operating_point"],
                      "energy_saved_pct": -float(b["energy_change_pct"]), "energy_saved_j": float(b["energy_saved_j"]),
                      "time_change_pct": float(b["time_change_pct"]) if pd.notna(b["time_change_pct"]) else np.nan,
                      "worst_quality_change_db": float(b["worst_quality_change_db"]),
                      "bytes_change_pct": float(b["bytes_change_pct"]) if pd.notna(b["bytes_change_pct"]) else np.nan,
                      "significant_all_sequences": bool(b["significant"]),
                      "significant_some_sequence": bool(b["significant_any"]),
                      "j_saved_per_db_lost": (float(b["energy_saved_j"]) / loss) if loss > 0.01 else math.inf,
                      "pct_saved_per_pct_extra_bytes": (-float(b["energy_change_pct"]) / extra) if extra > 0.1 else math.inf,
                      "note": "" if b["significant"] else "change within the measurement spread on at least one sequence"})
            for q in opt["quality_metrics"]:
                if f"d_{q}_db" in b:
                    r[f"d_{q}_db"] = float(b[f"d_{q}_db"])
        # largest saving at any value (even if not acceptable) to show the trade-off
        mx = g.sort_values("energy_change_pct").iloc[0]
        r["max_saving_any_value_pct"] = -float(mx["energy_change_pct"])
        r["max_saving_value"] = mx["value"]
        r["max_saving_quality_change_db"] = float(mx["worst_quality_change_db"])
        r["max_saving_bytes_change_pct"] = float(mx["bytes_change_pct"]) if pd.notna(mx["bytes_change_pct"]) else np.nan
        out.append(r)
    rk = pd.DataFrame(out)
    for c in ("significant_all_sequences", "significant_some_sequence"):
        if c not in rk:
            rk[c] = False
    rk["rank_key"] = rk["energy_saved_pct"].fillna(0) + 1000 * rk["significant_all_sequences"].fillna(False).astype(float)
    return rk.sort_values(["codec", "rank_key"], ascending=[True, False]).drop(columns="rank_key")


# ----------------------------------------------------------------------------- sub-steps
def _parent(path: str) -> str | None:
    return path.rsplit("/", 1)[0] if "/" in path else None


def closure(st: pd.DataFrame) -> pd.DataFrame:
    """For every probed stage that has sub-steps: share of its energy and time covered by the sub-steps."""
    if st.empty:
        return pd.DataFrame()
    per = st.groupby(["codec", "chain_id", "stage_path"]).agg(e=("energy_above_idle_j", "sum"),
                                                               t=("elapsed_s", "sum")).reset_index()
    per["parent"] = per["stage_path"].map(_parent)
    kids = per.dropna(subset=["parent"]).groupby(["codec", "chain_id", "parent"]).agg(
        ke=("e", "sum"), kt=("t", "sum"), n_children=("stage_path", "nunique")).reset_index()
    par = per[["codec", "chain_id", "stage_path", "e", "t"]].rename(columns={"stage_path": "parent", "e": "pe", "t": "pt"})
    m = kids.merge(par, on=["codec", "chain_id", "parent"], how="left")
    m["energy_closure_pct"] = 100 * m["ke"] / m["pe"]
    m["time_closure_pct"] = 100 * m["kt"] / m["pt"]
    out = m.groupby(["codec", "parent"]).agg(
        children=("n_children", "max"), parent_energy_j=("pe", "median"), children_energy_j=("ke", "median"),
        energy_closure_pct=("energy_closure_pct", "median"), time_closure_pct=("time_closure_pct", "median"),
        time_closure_min_pct=("time_closure_pct", "min"), time_closure_max_pct=("time_closure_pct", "max"),
        chains=("chain_id", "nunique")).reset_index()
    return out


def leaf_energies(runs: pd.DataFrame, prefix: str = "enc.") -> pd.DataFrame:
    """Split the encoder energy of every run into non-overlapping leaves:
    stages without sub-steps, '(other)' remainders of stages with sub-steps, and the part of the
    encoder process outside every probe ('outside probes')."""
    cols = [c for c in runs.columns if c.startswith("E:") and c[2:].split("/")[0].startswith(prefix)]
    paths = [c[2:] for c in cols]
    children = {p: [q for q in paths if _parent(q) == p] for p in paths}
    out = pd.DataFrame(index=runs.index)
    for p in paths:
        v = runs[f"E:{p}"].fillna(0)
        if children[p]:
            out[f"{p}/(other)"] = v - sum(runs[f"E:{q}"].fillna(0) for q in children[p])
        else:
            out[p] = v
    top = [p for p in paths if "/" not in p]
    proc = "encode_energy_above_idle_j" if prefix == "enc." else "decode_energy_above_idle_j"
    if proc in runs:
        out[f"{prefix}(outside probes)"] = runs[proc] - sum(runs[f"E:{p}"].fillna(0) for p in top)
    return out


NICE = {"enc.patch_generation": "patch generation", "enc.video_geometry": "geometry video",
        "enc.video_attribute": "attribute video", "enc.video_occupancy": "occupancy video",
        "hm.mode_decision": "HEVC mode decision (RDO)", "hm.entropy_coding": "HEVC entropy coding",
        "hm.loop_filter": "HEVC deblocking", "hm.sao": "HEVC SAO"}


def nice(path: str) -> str:
    parts = path.split("/")
    leaf = parts[-1]
    top = NICE.get(parts[0], parts[0].replace("enc.", ""))
    if leaf == "(other)":
        inner = parts[-2]
        return f"{top}: other" if len(parts) == 2 else f"{top}: {NICE.get(inner, inner.split('.')[-1])} other"
    if len(parts) == 1:
        return top
    name = NICE.get(leaf, leaf.split(".")[-1].replace("_", " "))
    if "hevc" in parts[-2] and leaf.startswith("hm."):
        return f"{top}: {name}"
    return f"{top}: {name}"


# ----------------------------------------------------------------------------- figures
def _plt():
    from .plots import _plt as p
    return p()


def _save(fig, out, name):
    from .plots import _save as s
    return s(fig, out, name)


SEQ_COLORS = ["#2a78d6", "#eb6834", "#1baf7a", "#6250d6"]


def fig_parameter(pts: pd.DataFrame, sets: pd.DataFrame, par: str, codec: str, opt: dict, out: str):
    plt = _plt()
    em = opt["energy_metric"]
    d = sets[(sets["parameter"] == par) & (sets["codec"] == codec)].merge(pts, on=["codec", "operating_point"])
    if d["operating_point"].nunique() < 2:
        return None
    order = value_order(d["value"])
    pos = {v: i for i, v in enumerate(order)}
    base_v = d[d["is_base"]]["value"].iloc[0] if d["is_base"].any() else None
    fig, axes = plt.subplots(1, 3, figsize=(13.5, 3.7))
    for j, (seq, g) in enumerate(sorted(d.groupby("sequence"), key=lambda t: t[0])):
        g = g.assign(x=g["value"].map(pos)).sort_values("x")
        c = SEQ_COLORS[j % len(SEQ_COLORS)]
        if em in g and g[em].notna().any():
            yerr = np.vstack([g[em] - g[f"{em}__min"], g[f"{em}__max"] - g[em]])
            axes[0].errorbar(g["x"], g[em], yerr=yerr, color=c, marker="o", capsize=3, lw=1.5, label=seq)
        else:
            axes[0].text(0.5, 0.5, "no energy data", transform=axes[0].transAxes, ha="center", color="#888888")
        for q, ls, mk in zip(opt["quality_metrics"], ["-", "--", ":"], ["o", "s", "^"]):
            if q in g:
                axes[1].plot(g["x"], g[q], ls=ls, marker=mk, color=c, lw=1.3, ms=4,
                             label=f"{QLABEL.get(q, q)} {seq}")
        if "total_bytes" in g:
            axes[2].plot(g["x"], g["total_bytes"] / 1e3, marker="o", color=c, lw=1.5, label=seq)
    titles = ["Encode energy above idle (J)" if em.startswith("encode") else em, "Quality (dB)",
              "Compressed size (kB)"]
    for ax, t in zip(axes, titles):
        ax.set_xticks(range(len(order)), [str(v) for v in order], rotation=0 if len(order) < 8 else 45)
        ax.set_title(t, loc="left", fontsize=9)
        ax.set_xlabel(par)
        ax.grid(True, color="#e4e3df", lw=0.7)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        if base_v is not None:
            ax.axvline(pos[base_v], color="#888888", ls="--", lw=0.9)
    if base_v is not None:
        axes[0].annotate("base", (pos[base_v], 1.0), xycoords=("data", "axes fraction"), ha="center", va="bottom",
                         fontsize=7, color="#666666")
    axes[0].legend(fontsize=7, frameon=False)
    axes[1].legend(fontsize=6, frameon=False, ncol=2)
    n = int(d["n"].min()) if "n" in d else 0
    fig.suptitle(f"{codec.upper()} - {par}  (median of {n}+ repeats; error bars = min-max)", x=0.01, ha="left",
                 fontsize=10)
    return _save(fig, out, f"sweep_{codec}_{par.replace('.', '_')}")


def fig_energy_vs_quality(dl: pd.DataFrame, opt: dict, out: str, codec: str):
    plt = _plt()
    em = opt["energy_metric"]
    d = dl[dl["codec"] == codec]
    if d.empty:
        return None
    m = d.groupby(["parameter", "value", "is_base"]).agg(
        de=(f"d_{em}_pct", "mean"), **{f"q_{q}": (f"d_{q}_db", "mean") for q in opt["quality_metrics"] if f"d_{q}_db" in d},
        bytes=("bytes_change_pct", "mean")).reset_index()
    qs = [q for q in ("d1_psnr", "y_psnr") if f"q_{q}" in m] or [q for q in opt["quality_metrics"] if f"q_{q}" in m][:2]
    fig, axes = plt.subplots(1, len(qs), figsize=(6.2 * len(qs), 4.8), squeeze=False)
    pars = sorted(m[~m["is_base"]]["parameter"].unique())
    cmap = plt.get_cmap("tab20")
    lim = opt["max_quality_drop_db"]
    for ax, q in zip(axes[0], qs):
        ax.axhspan(-lim, max(1.0, m[f"q_{q}"].max() + .5), xmin=0, xmax=1, color="#1baf7a", alpha=.06)
        ax.axvline(0, color="#999999", lw=.8)
        ax.axhline(0, color="#999999", lw=.8)
        ax.axhline(-lim, color="#1baf7a", lw=.8, ls="--")
        for k, p in enumerate(pars):
            g = m[(m["parameter"] == p) & (~m["is_base"])]
            over = g["bytes"] > opt["max_bytes_increase_pct"]
            ax.scatter(g.loc[~over, "de"], g.loc[~over, f"q_{q}"], color=cmap(k % 20), s=26, label=p, zorder=3)
            ax.scatter(g.loc[over, "de"], g.loc[over, f"q_{q}"], color=cmap(k % 20), s=30, marker="x", zorder=3)
        ax.scatter([0], [0], marker="*", s=220, color="black", zorder=4, label="base")
        ax.set_xlabel(f"Encode energy change vs base (%)")
        ax.set_ylabel(f"{QLABEL.get(q, q)} PSNR change vs base (dB)")
        ax.set_title(f"Energy vs {QLABEL.get(q, q)} quality (mean of sequences)", loc="left", fontsize=9)
        ax.grid(True, color="#e4e3df", lw=.7)
        lo = m[f"q_{q}"].min()
        ax.set_ylim(max(lo - .5, -15), max(1.0, m[f"q_{q}"].max() + .5))
    axes[0][-1].legend(fontsize=6, frameon=False, bbox_to_anchor=(1.01, 1), loc="upper left")
    fig.text(0.01, -0.02, f"Green band: quality drop <= {lim} dB. 'x' = file grows by more than "
             f"{opt['max_bytes_increase_pct']} %. Left of 0 = less energy.", fontsize=7, color="#555555")
    return _save(fig, out, f"sweep_{codec}_energy_vs_quality")


def fig_ranking(rk: pd.DataFrame, opt: dict, out: str, codec: str):
    plt = _plt()
    d = rk[rk["codec"] == codec].copy()
    if d.empty:
        return None
    d = d.sort_values("energy_saved_pct")
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 0.42 * len(d) + 1.6), gridspec_kw={"width_ratios": [1.5, 1]})
    y = np.arange(len(d))
    col = ["#1baf7a" if s else "#b8b6af" for s in d.get("significant_all_sequences", pd.Series(False, index=d.index)).fillna(False)]
    axes[0].barh(y, d["energy_saved_pct"], color=col)
    for i, (_, r) in enumerate(d.iterrows()):
        if r["best_value"] is None or (isinstance(r["best_value"], float) and math.isnan(r["best_value"])):
            txt = "none within limits"
        else:
            txt = (f"= {r['best_value']}  |  quality {r['worst_quality_change_db']:+.2f} dB  |  size "
                   f"{r['bytes_change_pct']:+.1f} %")
        axes[0].text(max(r["energy_saved_pct"], 0) + 0.3, i, txt, va="center", fontsize=7)
    axes[0].set_yticks(y, d["parameter"])
    axes[0].set_xlabel("Encode energy saved by the best acceptable value (%)")
    axes[0].set_title(f"Ranking (limits: quality drop <= {opt['max_quality_drop_db']} dB, size <= "
                      f"+{opt['max_bytes_increase_pct']} %); green = beyond measurement spread", loc="left", fontsize=9)
    xmax = max(5.0, float(d["energy_saved_pct"].max()) * 1.9)
    axes[0].set_xlim(0, xmax)
    eff = d["j_saved_per_db_lost"].replace(math.inf, np.nan) if "j_saved_per_db_lost" in d else pd.Series(np.nan, index=d.index)
    cap = float(np.nanmax(eff)) * 1.3 if eff.notna().any() else 100.0
    vals = [cap if (r.get("energy_saved_pct", 0) > 0 and (pd.isna(e) or math.isinf(r.get("j_saved_per_db_lost", 0))))
            else (0 if pd.isna(e) else e) for e, (_, r) in zip(eff, d.iterrows())]
    axes[1].barh(y, vals, color="#2a78d6")
    for i, (v, (_, r)) in enumerate(zip(vals, d.iterrows())):
        if r.get("energy_saved_pct", 0) > 0 and math.isinf(r.get("j_saved_per_db_lost", 0) or 0):
            axes[1].text(v, i, " no quality loss", va="center", fontsize=7)
    axes[1].set_yticks(y, [""] * len(d))
    axes[1].set_xlabel("Joules saved per dB of quality lost")
    axes[1].set_title("Efficiency of the saving", loc="left", fontsize=9)
    for ax in axes:
        ax.grid(True, axis="x", color="#e4e3df", lw=.7)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
    return _save(fig, out, f"sweep_{codec}_ranking")


def _leaf_table(runs: pd.DataFrame, ops: list[str], codec: str) -> pd.DataFrame:
    r = runs[(runs["codec"] == codec) & runs["operating_point"].isin(ops)]
    if r.empty:
        return pd.DataFrame()
    lv = leaf_energies(r)
    lv[["operating_point", "sequence"]] = r[["operating_point", "sequence"]]
    med = lv.groupby(["operating_point", "sequence"]).median(numeric_only=True)
    return med.groupby(level=0).mean()


def fig_stack(tab: pd.DataFrame, labels: dict, title: str, out: str, name: str):
    """Stacked bars of leaf stage energies; leaves under 2 % of every bar are grouped."""
    if tab.empty:
        return None
    plt = _plt()
    tot = tab.clip(lower=0).sum(axis=1)
    big = [c for c in tab.columns if (tab[c].clip(lower=0) / tot).max() >= 0.02]
    small = [c for c in tab.columns if c not in big]
    t = tab[big].clip(lower=0).copy()
    if small:
        t["other small stages"] = tab[small].clip(lower=0).sum(axis=1)
    t = t[sorted(t.columns, key=lambda c: (c == "other small stages", c))]
    fig, ax = plt.subplots(figsize=(1.5 * len(t) + 6.5, 4.6))
    cmap = plt.get_cmap("tab20")
    bottom = np.zeros(len(t))
    x = np.arange(len(t))
    for k, c in enumerate(t.columns):
        ax.bar(x, t[c].values, bottom=bottom, color=cmap(k % 20), edgecolor="white", lw=.5,
               label=nice(c) if c != "other small stages" else c)
        bottom += t[c].values
    for i, v in enumerate(bottom):
        ax.text(i, v, f"{v:.0f} J" if v >= 10 else f"{v:.2f} J", ha="center", va="bottom", fontsize=7)
    ax.set_xticks(x, [labels.get(i, i) for i in t.index], fontsize=7)
    ax.set_ylabel("Encode energy above idle (J)")
    ax.set_title(title, loc="left", fontsize=9)
    ax.legend(fontsize=6.5, frameon=False, bbox_to_anchor=(1.01, 1), loc="upper left")
    ax.grid(True, axis="y", color="#e4e3df", lw=.7)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    return _save(fig, out, name)


def fig_substeps(runs: pd.DataFrame, base_op: str, codec: str, out: str):
    """Horizontal bars: each large encoder stage split into its sub-steps (base setting)."""
    r = runs[(runs["codec"] == codec) & (runs["operating_point"] == base_op)]
    cols = [c for c in r.columns if c.startswith("E:enc.")]
    if r.empty or not cols:
        return None
    med = r.groupby("sequence")[cols].median().mean()
    parents = [c[2:] for c in cols if "/" not in c[2:] and any(_parent(x[2:]) == c[2:] for x in cols)]
    if not parents:
        return None
    plt = _plt()
    fig, axes = plt.subplots(len(parents), 1, figsize=(10, 1.25 * len(parents) + 0.8), squeeze=False)
    cmap = plt.get_cmap("tab20")
    for ax, p in zip(axes[:, 0], sorted(parents, key=lambda p: -med.get(f"E:{p}", 0))):
        tot = med.get(f"E:{p}", np.nan)
        # one level below the stage; a child with its own children is shown split one more level
        segs = []
        for c in [x[2:] for x in cols if _parent(x[2:]) == p]:
            gk = [x[2:] for x in cols if _parent(x[2:]) == c]
            if gk:
                segs += [(g, med.get(f"E:{g}", 0)) for g in gk]
                segs.append((c + "/(other)", med.get(f"E:{c}", 0) - sum(med.get(f"E:{g}", 0) for g in gk)))
            else:
                segs.append((c, med.get(f"E:{c}", 0)))
        segs.append((p + "/(other)", tot - sum(v for _, v in segs)))
        left = 0.0
        for k, (n, v) in enumerate(segs):
            v = max(v, 0.0)
            ax.barh(0, v, left=left, color=cmap(k % 20), edgecolor="white")
            if tot and v / tot > 0.06:
                ax.text(left + v / 2, 0, f"{nice(n).split(': ', 1)[-1]}\n{100 * v / tot:.0f} %", ha="center",
                        va="center", fontsize=6.5)
            left += v
        ax.set_yticks([0], [f"{nice(p)}\n{tot:.0f} J" if tot >= 10 else f"{nice(p)}\n{tot:.2f} J"], fontsize=8)
        if max(left, tot) > 0:
            ax.set_xlim(0, max(left, tot) * 1.01)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
    axes[-1, 0].set_xlabel("Energy above idle (J), base setting, mean of the sequences")
    fig.suptitle("Sub-steps of the largest encoder stages", x=0.01, ha="left", fontsize=10)
    return _save(fig, out, f"substeps_{codec}_base")


# ----------------------------------------------------------------------------- combined test
def combined_analysis(runs: pd.DataFrame, pts: pd.DataFrame, cfg: dict, opt: dict, out: str, codec: str):
    ops = (cfg.get(codec) or {}).get("operating_points") or {}
    role = {k: (v or {}).get("combo_role") for k, v in ops.items() if (v or {}).get("combo_role")}
    if not role:
        return pd.DataFrame(), []
    base = [k for k, v in role.items() if v == "base"]
    if not base:
        return pd.DataFrame(), []
    base = base[0]
    em = opt["energy_metric"]
    qm = [q for q in opt["quality_metrics"] if q in pts]
    rows = []
    for op in role:
        for seq, g in pts[(pts["codec"] == codec) & (pts["operating_point"] == op)].groupby("sequence"):
            b = pts[(pts["codec"] == codec) & (pts["operating_point"] == base) & (pts["sequence"] == seq)]
            if b.empty:
                continue
            b, x = b.iloc[0], g.iloc[0]
            r = {"setting": op, "role": role[op], "label": (ops[op] or {}).get("combo_label", op), "sequence": seq,
                 "energy_j": x[em], "energy_min_j": x[f"{em}__min"], "energy_max_j": x[f"{em}__max"],
                 "energy_change_pct": 100 * (x[em] / b[em] - 1),
                 "time_change_pct": 100 * (x["encode_elapsed_s"] / b["encode_elapsed_s"] - 1),
                 "bytes_change_pct": 100 * (x["total_bytes"] / b["total_bytes"] - 1),
                 "significant": bool(op != base and (x[f"{em}__max"] < b[f"{em}__min"] or x[f"{em}__min"] > b[f"{em}__max"]))}
            for q in qm:
                r[f"d_{q}_db"] = x[q] - b[q]
            rows.append(r)
    t = pd.DataFrame(rows)
    if t.empty:
        return t, []
    singles = t[t["role"] == "single"].groupby("sequence")["energy_change_pct"]
    pred_add = singles.sum()
    pred_mul = singles.apply(lambda s: 100 * (np.prod(1 + s / 100) - 1))
    t["predicted_additive_pct"] = t["sequence"].map(pred_add).where(t["role"] == "combined")
    t["predicted_multiplicative_pct"] = t["sequence"].map(pred_mul).where(t["role"] == "combined")
    t["worst_quality_change_db"] = t[[f"d_{q}_db" for q in qm]].min(axis=1)
    t["acceptable"] = (t["worst_quality_change_db"] >= -opt["max_quality_drop_db"] - 1e-9) & \
                      (t["bytes_change_pct"] <= opt["max_bytes_increase_pct"] + 1e-9)
    figs = []
    plt = _plt()
    order = [base] + [k for k, v in role.items() if v == "single"] + [k for k, v in role.items() if v == "combined"]
    lab = {k: (ops[k] or {}).get("combo_label", k) for k in order}
    fig, axes = plt.subplots(1, 3, figsize=(14, 4))
    for j, (seq, g) in enumerate(sorted(t.groupby("sequence"), key=lambda a: a[0])):
        g = g.set_index("setting").reindex(order)
        x = np.arange(len(order)) + (j - 0.5) * 0.35
        c = SEQ_COLORS[j % len(SEQ_COLORS)]
        axes[0].bar(x, g["energy_j"], width=0.35, color=c, label=seq,
                    yerr=np.vstack([g["energy_j"] - g["energy_min_j"], g["energy_max_j"] - g["energy_j"]]), capsize=2)
        axes[1].bar(x, g["worst_quality_change_db"], width=0.35, color=c)
        axes[2].bar(x, g["bytes_change_pct"], width=0.35, color=c)
    axes[1].axhline(-opt["max_quality_drop_db"], color="#d33", ls="--", lw=.8)
    axes[2].axhline(opt["max_bytes_increase_pct"], color="#d33", ls="--", lw=.8)
    for ax, ttl in zip(axes, ["Encode energy above idle (J)", "Worst quality change vs base (dB)",
                              "Size change vs base (%)"]):
        ax.set_xticks(range(len(order)), [lab[k] for k in order], rotation=35, ha="right", fontsize=7)
        ax.set_title(ttl, loc="left", fontsize=9)
        ax.grid(True, axis="y", color="#e4e3df", lw=.7)
    axes[0].legend(fontsize=7, frameon=False)
    figs.append(_save(fig, out, f"combined_{codec}_test"))
    lt = _leaf_table(runs, order, codec)
    if not lt.empty:
        figs.append(fig_stack(lt.reindex(order), lab, "Encoder stage energy: base, single best values, combined",
                              out, f"combined_{codec}_stages"))
    return t, [f for f in figs if f]


def combined_summary(ct: pd.DataFrame) -> pd.DataFrame:
    """One row per setting (sequences pooled): the conclusion table."""
    rows = []
    base = ct[ct["role"] == "base"].set_index("sequence")["energy_j"]
    for (op, label, role), g in ct[ct["role"] != "base"].groupby(["setting", "label", "role"], sort=False):
        rows.append({"setting": label, "role": role,
                     "energy_saved_pct": float(-g["energy_change_pct"].mean()),
                     "energy_saved_j": float((g["sequence"].map(base) - g["energy_j"]).mean()),
                     "encode_time_change_pct": float(g["time_change_pct"].mean()),
                     "worst_quality_change_db": float(g["worst_quality_change_db"].min()),
                     "size_change_pct": float(g["bytes_change_pct"].max()),
                     "significant_all_sequences": bool(g["significant"].all()),
                     "acceptable_all_sequences": bool(g["acceptable"].all()),
                     "predicted_additive_pct": float(-g["predicted_additive_pct"].mean()) if g["predicted_additive_pct"].notna().any() else np.nan})
    sm = pd.DataFrame(rows)
    sm["recommended"] = sm["significant_all_sequences"] & sm["acceptable_all_sequences"] & (sm["energy_saved_pct"] > 0)
    return sm.sort_values("energy_saved_pct", ascending=False)


# ----------------------------------------------------------------------------- driver
def _fmt(v, f="{:+.1f}"):
    try:
        if v is None or (isinstance(v, float) and (math.isnan(v))):
            return "-"
        if isinstance(v, float) and math.isinf(v):
            return "no loss"
        return f.format(v)
    except (TypeError, ValueError):
        return str(v)


def markdown(res: dict) -> str:
    opt = res["opt"]
    L = []
    cl = res.get("closure")
    if cl is not None and not cl.empty:
        L += ["## Sub-steps of the largest stages", "",
              "Each stage below was split with nested probes. *closure* = share of the stage covered by its "
              "sub-steps (median over runs); the rest appears as '(other)' in the figures.", "",
              "| codec | stage | sub-steps | stage energy (J) | sub-steps (J) | energy closure | time closure (min-max) |",
              "|---|---|---|---|---|---|---|"]
        for _, r in cl.sort_values("parent_energy_j", ascending=False).iterrows():
            L.append(f"| {r['codec']} | {nice(r['parent'])} | {int(r['children'])} | {r['parent_energy_j']:.1f} | "
                     f"{r['children_energy_j']:.1f} | {r['energy_closure_pct']:.1f} % | {r['time_closure_pct']:.1f} % "
                     f"({r['time_closure_min_pct']:.1f}-{r['time_closure_max_pct']:.1f}) |")
        L.append("")
    rk = res.get("ranking")
    if rk is not None and not rk.empty:
        L += ["## Which parameters save energy within the limits", "",
              f"Limits: every quality metric ({', '.join(QLABEL.get(q, q) for q in opt['quality_metrics'])}) "
              f"drops by at most {opt['max_quality_drop_db']} dB and the compressed size grows by at most "
              f"{opt['max_bytes_increase_pct']} %, on every sequence. Energy = {opt['energy_metric']} (median of the "
              "repeats, mean of the sequences). *significant* = the min-max ranges of the repeats do not overlap "
              "with those of the base on every sequence.", "",
              "Next step: `python -m ecopcc sweep-combine <this result folder>` writes the combined test "
              "(best value of each promising parameter, alone and together).", "",
              "| rank | parameter | best value | energy saved | J saved | encode time | worst quality change | size change | J per dB lost | significant | largest saving at any value |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
        for i, (_, r) in enumerate(rk.iterrows(), 1):
            L.append(f"| {i} | {r['parameter']} | {_fmt(r.get('best_value'), '{}')} | {r['energy_saved_pct']:.1f} % | "
                     f"{_fmt(r.get('energy_saved_j'), '{:.1f}')} | {_fmt(r.get('time_change_pct'))} % | "
                     f"{_fmt(r.get('worst_quality_change_db'), '{:+.2f}')} dB | {_fmt(r.get('bytes_change_pct'))} % | "
                     f"{_fmt(r.get('j_saved_per_db_lost'), '{:.0f}')} | "
                     f"{'yes' if r.get('significant_all_sequences') is True else ('partly' if r.get('significant_some_sequence') is True else 'no')} | "
                     + (f"{r['max_saving_any_value_pct']:.1f} % at {r['max_saving_value']} "
                        f"({r['max_saving_quality_change_db']:+.2f} dB, {_fmt(r['max_saving_bytes_change_pct'])} %) |"
                        if r['max_saving_any_value_pct'] > 0 else "none: every tested value uses as much or more |"))
        L.append("")
    ct = res.get("combined")
    if ct is not None and not ct.empty:
        L += ["## Combined test", "", "Best value of each promising parameter, alone and all together, measured in the "
              "same run as the base.", "",
              "| setting | sequence | energy change | significant | predicted (additive / multiplicative) | worst quality change | size change | acceptable |",
              "|---|---|---|---|---|---|---|---|"]
        for _, r in ct.iterrows():
            pred = "-" if pd.isna(r.get("predicted_additive_pct")) else \
                f"{r['predicted_additive_pct']:+.1f} % / {r['predicted_multiplicative_pct']:+.1f} %"
            L.append(f"| {r['label']} | {r['sequence']} | {r['energy_change_pct']:+.1f} % | "
                     f"{'yes' if r['significant'] else 'no'} | {pred} | {r['worst_quality_change_db']:+.2f} dB | "
                     f"{r['bytes_change_pct']:+.1f} % | {'yes' if r['acceptable'] else 'NO'} |")
        L.append("")
    sm = res.get("summary")
    if sm is not None and not sm.empty:
        L += ["## Conclusion: recommended settings", "",
              f"Recommended = saves energy beyond the measurement spread on every sequence AND stays within the limits "
              f"(quality drop <= {opt['max_quality_drop_db']} dB on every metric, size <= +{opt['max_bytes_increase_pct']} %).", "",
              "| setting | energy saved | J saved | encode time | worst quality change | size change | significant | within limits | recommended |",
              "|---|---|---|---|---|---|---|---|---|"]
        for _, r in sm.iterrows():
            L.append(f"| {r['setting']} | {r['energy_saved_pct']:.1f} % | {r['energy_saved_j']:.1f} | "
                     f"{r['encode_time_change_pct']:+.1f} % | {r['worst_quality_change_db']:+.2f} dB | "
                     f"{r['size_change_pct']:+.1f} % | {'yes' if r['significant_all_sequences'] else 'no'} | "
                     f"{'yes' if r['acceptable_all_sequences'] else 'no'} | {'**yes**' if r['recommended'] else 'no'} |")
        c = sm[sm["role"] == "combined"]
        if not c.empty and pd.notna(c["predicted_additive_pct"].iloc[0]):
            L += ["", f"Combined saving measured: {c['energy_saved_pct'].iloc[0]:.1f} %; sum of the single savings: "
                  f"{c['predicted_additive_pct'].iloc[0]:.1f} % (a smaller measured value means the savings overlap)."]
        L.append("")
    for f in res.get("figures", []):
        L.append(f"![{os.path.basename(f)}](figures/{os.path.basename(f)})\n")
    return "\n".join(L) + "\n"


def analyze_sweep(result_dir: str) -> dict:
    cfgp = os.path.join(result_dir, "config_used.yaml")
    if not os.path.exists(cfgp) or not os.path.exists(os.path.join(result_dir, "tables", "chains_wide.csv")):
        return {}
    cfg = yaml.safe_load(open(cfgp)) or {}
    opt = _opts(cfg)
    sets = settings(cfg)
    has_combo = any((v or {}).get("combo_role") for c in ("gpcc", "vpcc")
                    for v in ((cfg.get(c) or {}).get("operating_points") or {}).values())
    if sets.empty and not has_combo:
        return {}
    tdir, fdir = os.path.join(result_dir, "tables"), os.path.join(result_dir, "figures")
    runs, st = build_runs(result_dir, cfg)
    if runs.empty:
        return {}
    if not sets.empty:
        lab = sets.groupby("operating_point").apply(
            lambda g: "base" if g["is_base"].any() else f"{g['parameter'].iloc[0]}={g['value'].iloc[0]}",
            include_groups=False)
        runs.insert(6, "setting", runs["operating_point"].map(lab))
    runs.to_csv(os.path.join(tdir, "sweep_all_runs.csv"), index=False)
    pts = point_stats(runs)
    pts.to_csv(os.path.join(tdir, "sweep_points.csv"), index=False)
    res = {"opt": opt, "runs": runs, "points": pts, "figures": []}
    cl = closure(st)
    if not cl.empty:
        cl.to_csv(os.path.join(tdir, "substep_closure.csv"), index=False)
    res["closure"] = cl
    figs = []
    codecs = sorted(runs["codec"].unique())
    if not sets.empty:
        dl = deltas(pts, sets, opt)
        dl.to_csv(os.path.join(tdir, "sweep_deltas.csv"), index=False)
        rk = ranking(dl, opt)
        rk.to_csv(os.path.join(tdir, "sweep_ranking.csv"), index=False)
        res.update({"deltas": dl, "ranking": rk})
        em = opt["energy_metric"]
        have_energy = em in pts and pts[em].notna().any()
        for codec in codecs:
            base_ops = sets[(sets["codec"] == codec) & sets["is_base"]]["operating_point"].unique()
            for par in sets[sets["codec"] == codec]["parameter"].unique():
                figs.append(fig_parameter(pts, sets, par, codec, opt, fdir))
            if not have_energy:
                continue
            if len(base_ops):
                figs.append(fig_substeps(runs, base_ops[0], codec, fdir))
            figs.append(fig_energy_vs_quality(dl, opt, fdir, codec))
            figs.append(fig_ranking(rk, opt, fdir, codec))
            top = rk[(rk["codec"] == codec) & (rk["energy_saved_pct"] > 0)].head(int(opt["top_n_stage_comparison"]))
            if len(base_ops) and not top.empty:
                order = [base_ops[0]] + list(top["operating_point"])
                labels = {base_ops[0]: "base"}
                labels.update({r["operating_point"]: f"{r['parameter']}\n= {r['best_value']}" for _, r in top.iterrows()})
                lt = _leaf_table(runs, order, codec)
                if not lt.empty:
                    figs.append(fig_stack(lt.reindex(order), labels,
                                          "Encoder stage energy: base vs best acceptable value of the top parameters",
                                          fdir, f"sweep_{codec}_stages_best"))
    if has_combo and opt["energy_metric"] in pts and pts[opt["energy_metric"]].notna().any():
        for codec in codecs:
            ct, cf = combined_analysis(runs, pts, cfg, opt, fdir, codec)
            if not ct.empty:
                ct.to_csv(os.path.join(tdir, "combined_test.csv"), index=False)
                res["combined"] = ct
                sm = combined_summary(ct)
                sm.to_csv(os.path.join(tdir, "recommendations.csv"), index=False)
                res["summary"] = sm
                figs += cf
        base_ops = [k for c in codecs for k, v in ((cfg.get(c) or {}).get("operating_points") or {}).items()
                    if (v or {}).get("combo_role") == "base"]
        if base_ops:
            figs.append(fig_substeps(runs, base_ops[0], codecs[0], fdir))
    res["figures"] = [f for f in figs if f]
    return res


# ----------------------------------------------------------------------------- combined config
def write_combined_config(result_dir: str, out: str, repetitions: int = 5, include_partly: bool = True,
                          min_saving_pct: float = 3.0) -> tuple[str, list[dict]]:
    """Experiment config that measures, in ONE run: the base, the best acceptable value of each promising
    parameter alone, and all of them together. Promising = acceptable and significant on every sequence
    (or, with include_partly, significant on one sequence and saving >= min_saving_pct)."""
    cfg = yaml.safe_load(open(os.path.join(result_dir, "config_used.yaml")))
    rk = pd.read_csv(os.path.join(result_dir, "tables", "sweep_ranking.csv"),
                     dtype={"best_value": str, "max_saving_value": str})
    rk = rk[rk["best_value"].notna() & (rk["energy_saved_pct"] > 0)]
    sig = rk["significant_all_sequences"].fillna(False).astype(bool)
    part = rk["significant_some_sequence"].fillna(False).astype(bool) & (rk["energy_saved_pct"] >= min_saving_pct)
    chosen = rk[sig | (part if include_partly else False)]
    if chosen.empty:
        raise SystemExit("no parameter saves energy beyond the measurement spread within the limits: "
                         "nothing to combine (see tables/sweep_ranking.csv)")
    codec = chosen["codec"].iloc[0]
    ops_all = cfg[codec]["operating_points"]
    base_name = [k for k, v in ops_all.items() if len((v or {}).get("sweeps") or {}) > 1][0]
    base = dict(ops_all[base_name])
    new_ops = {"comb_base": dict(base, combo_role="base", combo_label="base", sweeps=None)}
    merged_args, merged_hm, picked = {}, {}, []
    for _, r in chosen.iterrows():
        op = dict(ops_all[r["operating_point"]])
        name = "comb_" + r["operating_point"].split("_", 1)[1]
        new_ops[name] = dict(op, combo_role="single", combo_label=f"{r['parameter']}={r['best_value']}", sweeps=None)
        for a in op.get("extra_args") or []:
            merged_args[a.split("=", 1)[0]] = a
        merged_hm.update(op.get("hm_cfg_edits") or {})
        picked.append({"parameter": r["parameter"], "value": r["best_value"],
                       "energy_saved_pct": round(float(r["energy_saved_pct"]), 1)})
    comb = dict(base, combo_role="combined", combo_label="combined", extra_args=list(merged_args.values()), sweeps=None)
    if merged_hm:
        comb["hm_cfg_edits"] = merged_hm
    new_ops["comb_all"] = comb
    for v in new_ops.values():
        v.pop("sweeps", None)
    exp = dict(cfg["experiment"])
    exp.update({"id": exp["id"].replace("sweep", "combined") if "sweep" in exp["id"] else exp["id"] + "_combined",
                "description": "Combined test: base, best acceptable value of each promising parameter alone, and all together.",
                "operating_points": {codec: list(new_ops)}, "repetitions": int(repetitions)})
    exp.setdefault("sweep_analysis", {})
    exp["sweep_analysis"] = dict(exp["sweep_analysis"], combined_test=True)
    # self-contained: the same dataset, codec, energy and quality settings as the sweep run
    body = {k: v for k, v in cfg.items() if k not in ("experiment",)}
    body[codec] = dict(cfg[codec])
    body[codec]["differential"] = dict(body[codec].get("differential") or {}, enabled=False)
    body[codec]["operating_points"] = new_ops
    body["experiment"] = exp
    hdr = "# Combined test generated from " + os.path.basename(os.path.normpath(result_dir)) + \
          " by `ecopcc sweep-combine` (settings copied from that run).\n" + \
          "".join(f"#   {p['parameter']} = {p['value']}  (alone: {p['energy_saved_pct']} % saved)\n" for p in picked)
    with open(out, "w") as f:
        f.write(hdr + yaml.safe_dump(body, sort_keys=False, width=120))
    return out, picked
