"""One-factor-at-a-time sensitivity of energy to codec parameters (experiment 08).

Every operating point of a sensitivity experiment carries `sweeps: {parameter: value}` in the
config; the base point lists every parameter (it belongs to every sweep). For each
(codec, sequence, parameter) this module lines up the points of that sweep and reports:

* how much encode / decode energy changes across the sweep (span, % of the base value),
* the log-log slope (elasticity) of encode energy vs a numeric parameter,
* what the same change costs in rate (bpp) and quality (D1, Y),
* which internal stage (probe windows) absorbs most of the change.

The ranking table answers "which parameter controls the energy?". Values are medians over
repetitions, per frame; nothing is extrapolated.
"""
from __future__ import annotations

import os

import numpy as np
import pandas as pd
import yaml

ENERGY = ["encode_energy_above_idle_j", "decode_energy_above_idle_j", "codec_energy_above_idle_j"]
OTHER = ["bpp_total", "d1_psnr", "y_psnr", "encode_elapsed_s", "decode_elapsed_s", "encode_peak_rss_kb"]


def sweep_map(cfg: dict) -> pd.DataFrame:
    rows = []
    for codec in ("gpcc", "vpcc"):
        for op, spec in ((cfg.get(codec) or {}).get("operating_points") or {}).items():
            for par, val in ((spec or {}).get("sweeps") or {}).items():
                rows.append({"codec": codec, "operating_point": op, "parameter": par, "value": val,
                             "is_base": len((spec or {}).get("sweeps") or {}) > 1})
    return pd.DataFrame(rows)


def _num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return np.nan


def analyze_sensitivity(result_dir: str) -> dict:
    cfgp = os.path.join(result_dir, "config_used.yaml")
    tdir = os.path.join(result_dir, "tables")
    fsp = os.path.join(tdir, "frame_summary.csv")
    if not (os.path.exists(cfgp) and os.path.exists(fsp)):
        return {}
    sm = sweep_map(yaml.safe_load(open(cfgp)) or {})
    if sm.empty:
        return {}
    fs = pd.read_csv(fsp)
    if "variant" in fs:
        fs = fs[fs["variant"] == "full"]
    keep = ["codec", "sequence", "frame_id", "operating_point"] + [c for c in ENERGY + OTHER if c in fs]
    pts = sm.merge(fs[keep], on=["codec", "operating_point"], how="inner")
    if pts.empty:
        return {}
    pts["value_num"] = pts["value"].map(_num)

    # internal stages (probe windows), full variant, depth 0 only (no double counting)
    pbp = os.path.join(tdir, "probe_breakdown.csv")
    stages = pd.DataFrame()
    if os.path.exists(pbp):
        pb = pd.read_csv(pbp)
        pb = pb[(pb.get("variant", "full") == "full") & pb["stage_group"].isin(["encode", "decode"])]
        if "nesting_depth" in pb:
            pb = pb[pb["nesting_depth"] == pb.groupby(["codec", "stage_group"])["nesting_depth"].transform("min")]
        stages = sm.merge(pb[["codec", "sequence", "frame_id", "operating_point", "stage", "stage_group",
                              "energy_above_idle_j_median"]], on=["codec", "operating_point"], how="inner")

    rows = []
    for (codec, seq, frame, par), g in pts.groupby(["codec", "sequence", "frame_id", "parameter"]):
        g = g.sort_values("value_num" if g["value_num"].notna().all() else "value")
        base = g[g["is_base"]]
        if len(g) < 2 or base.empty:
            continue
        b = base.iloc[0]
        r = {"codec": codec, "sequence": seq, "frame_id": frame, "parameter": par, "n_values": len(g),
             "values": ", ".join(str(v) for v in g["value"]), "base_value": b["value"]}
        for m in ENERGY + ["encode_elapsed_s", "decode_elapsed_s", "encode_peak_rss_kb", "bpp_total"]:
            if m not in g or pd.isna(b.get(m)) or b[m] == 0:
                continue
            r[f"{m}__min"], r[f"{m}__max"], r[f"{m}__base"] = g[m].min(), g[m].max(), b[m]
            r[f"{m}__span_pct"] = 100 * (g[m].max() - g[m].min()) / abs(b[m])
        for m in ("d1_psnr", "y_psnr"):
            if m in g and g[m].notna().any():
                r[f"{m}__span_db"] = g[m].max() - g[m].min()
        x, y = g["value_num"], g.get("encode_energy_above_idle_j")
        if y is not None and x.notna().all() and (x > 0).all() and (y > 0).all() and x.nunique() >= 3:
            r["encode_energy_elasticity"] = float(np.polyfit(np.log(x), np.log(y), 1)[0])
        if not stages.empty:
            st = stages[(stages["codec"] == codec) & (stages["sequence"] == seq) & (stages["frame_id"] == frame)
                        & (stages["parameter"] == par)]
            if not st.empty:
                piv = st.pivot_table(index="stage", columns="operating_point", values="energy_above_idle_j_median",
                                     aggfunc="median")
                span = (piv.max(axis=1) - piv.min(axis=1)).sort_values(ascending=False)
                if len(span):
                    r["stage_most_affected"] = span.index[0]
                    r["stage_most_affected_span_j"] = float(span.iloc[0])
        rows.append(r)
    per_frame = pd.DataFrame(rows)
    os.makedirs(tdir, exist_ok=True)
    pts.to_csv(os.path.join(tdir, "sensitivity_points.csv"), index=False)
    per_frame.to_csv(os.path.join(tdir, "sensitivity.csv"), index=False)
    if not stages.empty:
        stages.to_csv(os.path.join(tdir, "sensitivity_stages.csv"), index=False)

    ranking = pd.DataFrame()
    if not per_frame.empty and "encode_energy_above_idle_j__span_pct" in per_frame:
        agg = {"encode_energy_above_idle_j__span_pct": "mean"}
        for c in ("decode_energy_above_idle_j__span_pct", "bpp_total__span_pct", "d1_psnr__span_db",
                  "y_psnr__span_db", "encode_energy_elasticity", "encode_elapsed_s__span_pct"):
            if c in per_frame:
                agg[c] = "mean"
        ranking = per_frame.groupby(["codec", "parameter"]).agg(agg).reset_index()
        if "stage_most_affected" in per_frame:
            mode = per_frame.groupby(["codec", "parameter"])["stage_most_affected"].agg(
                lambda s: s.mode().iat[0] if s.notna().any() else None)
            ranking = ranking.merge(mode.reset_index(), on=["codec", "parameter"], how="left")
        ranking = ranking.sort_values(["codec", "encode_energy_above_idle_j__span_pct"], ascending=[True, False])
        ranking.to_csv(os.path.join(tdir, "sensitivity_ranking.csv"), index=False)
    return {"points": pts, "per_frame": per_frame, "ranking": ranking, "stages": stages}


def sensitivity_figures(res: dict, out: str) -> list[str]:
    if not res or res["points"].empty:
        return []
    from .plots import CODEC_COLORS, _plt, _save
    plt = _plt()
    figs = []
    pts, stages = res["points"], res["stages"]
    for (codec, par), g in pts.groupby(["codec", "parameter"]):
        if g["operating_point"].nunique() < 2:
            continue
        numeric = g["value_num"].notna().all()
        seqs = sorted(g["sequence"].unique())
        fig, axes = plt.subplots(2, len(seqs), figsize=(4.6 * len(seqs), 6.4), squeeze=False)
        for j, seq in enumerate(seqs):
            h = g[g["sequence"] == seq].groupby(["value", "value_num"], dropna=False).median(numeric_only=True)
            h = h.reset_index().sort_values("value_num" if numeric else "value")
            xs = h["value_num"] if numeric else np.arange(len(h))
            ax = axes[0][j]
            ax.plot(xs, h["encode_energy_above_idle_j"], "o-", color=CODEC_COLORS.get(codec), label="encode")
            if "decode_energy_above_idle_j" in h:
                ax.plot(xs, h["decode_energy_above_idle_j"], "s--", color="#555555", label="decode")
            ax.set_ylabel("Energy above idle (J)")
            ax.set_title(f"{codec.upper()} {par} - {seq}", fontsize=9, loc="left")
            ax.legend(fontsize=7, frameon=False)
            ax2 = axes[1][j]
            if "d1_psnr" in h:
                ax2.plot(xs, h["d1_psnr"], "o-", color="#1a9e74", label="D1 (dB)")
            ax2.set_ylabel("D1 PSNR (dB)")
            if "bpp_total" in h:
                ax3 = ax2.twinx()
                ax3.plot(xs, h["bpp_total"], "^:", color="#8a6d00", label="bpp")
                ax3.set_ylabel("bpp", fontsize=8)
            ax2.set_xlabel(par)
            if not numeric:
                for a in (ax, ax2):
                    a.set_xticks(xs, h["value"].astype(str))
            for a in (ax, ax2):
                a.grid(alpha=.3)
        fig.tight_layout()
        figs.append(_save(fig, out, f"sensitivity_{codec}_{par}"))

        st = stages[(stages["codec"] == codec) & (stages["parameter"] == par)] if not stages.empty else stages
        if not st.empty:
            st = st.merge(g[["operating_point", "value", "value_num"]].drop_duplicates(), on=["operating_point"],
                          how="left", suffixes=("", "_p"))
            st = st.assign(value=st["value"].astype(str))
            piv = st[st["stage_group"] == "encode"].pivot_table(index="value", columns="stage",
                                                                values="energy_above_idle_j_median", aggfunc="mean")
            if not piv.empty:
                order = st.drop_duplicates("value").set_index("value")["value_num"]
                piv = piv.loc[sorted(piv.index, key=lambda v: (np.isnan(order.get(v, np.nan)), order.get(v, 0), v))]
                piv = piv.loc[:, piv.max() > 0.02 * piv.sum(axis=1).max()]
                fig, ax = plt.subplots(figsize=(6.4, 3.6))
                bottom = np.zeros(len(piv))
                cmap = plt.get_cmap("tab20")
                for k, c in enumerate(piv.columns):
                    ax.bar(np.arange(len(piv)), piv[c].fillna(0).values, bottom=bottom, color=cmap(k % 20),
                           label=c, edgecolor="white", linewidth=.5)
                    bottom += piv[c].fillna(0).values
                ax.set_xticks(np.arange(len(piv)), [str(v) for v in piv.index])
                ax.set_xlabel(par)
                ax.set_ylabel("Encode energy above idle (J)")
                ax.set_title(f"{codec.upper()} encoder stages vs {par} (mean of sequences)", fontsize=9, loc="left")
                ax.legend(fontsize=6, frameon=False, bbox_to_anchor=(1.01, 1), loc="upper left")
                ax.grid(axis="y", alpha=.3)
                fig.tight_layout()
                figs.append(_save(fig, out, f"sensitivity_stages_{codec}_{par}"))
    return [f for f in figs if f]


def sensitivity_markdown(res: dict) -> str:
    if not res or res.get("ranking") is None or res["ranking"].empty:
        return ""
    r = res["ranking"].copy()
    cols = {"codec": "codec", "parameter": "parameter",
            "encode_energy_above_idle_j__span_pct": "encode energy span (% of base)",
            "decode_energy_above_idle_j__span_pct": "decode energy span (%)",
            "encode_elapsed_s__span_pct": "encode time span (%)",
            "encode_energy_elasticity": "elasticity (log-log)",
            "bpp_total__span_pct": "rate span (%)", "d1_psnr__span_db": "D1 span (dB)",
            "y_psnr__span_db": "Y span (dB)", "stage_most_affected": "stage most affected"}
    r = r[[c for c in cols if c in r]].rename(columns=cols)
    lines = ["## Sensitivity: which parameter controls the energy?", "",
             "One parameter changed at a time around the base point; spans are (max - min) / base over the "
             "values tested, averaged over frames. A large energy span with a small quality span marks a parameter "
             "that controls energy cheaply.", "",
             "| " + " | ".join(r.columns) + " |", "|" + "---|" * len(r.columns)]
    for _, x in r.iterrows():
        lines.append("| " + " | ".join(f"{v:.1f}" if isinstance(v, float) else str(v) for v in x.values) + " |")
    return "\n".join(lines) + "\n"
