"""Import the existing ~/ecopcc G-PCC results without modifying them.

* Copies (never moves) scripts/, results/, env.txt into <out>/original/ and
  records a sha256 for every copied file (provenance.json).
* Converts the known CSVs to the unified wide schema with
  measurement_method = 'legacy_before_after_rapl' (energy counter read before and
  after the whole process; time from /usr/bin/time, 0.01 s resolution).
* Unknown CSV layouts are imported column-for-column into legacy_raw_<name>.csv
  so that nothing is lost; map them by hand if needed.

Known layout (technical log, s.6): results/color/color_sweep.csv with columns
content, coder, rate, qp, rep, orig_points, geom_bytes, color_bytes, total_bytes,
total_bpp, color_bpp, y_psnr_db, max_pos_err, enc_s, dec_s, enc_j, dec_j, idle_w,
enc_maxrss_kb, dec_maxrss_kb.
"""
from __future__ import annotations

import json
import os
import shutil

import pandas as pd

from ..datasets.ply import sha256_file

COLOR_SWEEP_MAP = {
    "content": "frame_id", "coder": "operating_point_family", "rate": "operating_point", "qp": "qp_or_configuration",
    "rep": "repetition", "orig_points": "original_points", "geom_bytes": "geometry_bytes",
    "color_bytes": "attribute_bytes", "total_bytes": "total_bytes", "total_bpp": "bits_per_point",
    "color_bpp": "bits_per_point_attribute", "y_psnr_db": "attribute_quality_y_psnr_exact_match",
    "max_pos_err": "max_position_error", "enc_s": "encode_elapsed_s", "dec_s": "decode_elapsed_s",
    "enc_j": "encode_energy_j", "dec_j": "decode_energy_j", "idle_w": "idle_power_w",
    "enc_maxrss_kb": "encode_peak_rss_kb", "dec_maxrss_kb": "decode_peak_rss_kb",
}


def import_legacy(ecopcc_dir: str, out_dir: str) -> dict:
    ecopcc_dir = os.path.expanduser(ecopcc_dir)
    orig = os.path.join(out_dir, "original")
    os.makedirs(orig, exist_ok=True)
    prov = {"source": ecopcc_dir, "files": {}}
    for item in ("scripts", "results", "env.txt"):
        src = os.path.join(ecopcc_dir, item)
        if not os.path.exists(src):
            continue
        dst = os.path.join(orig, item)
        if os.path.isdir(src):
            # skip bulky streams/decoded clouds; keep CSV, logs, figures, scripts
            shutil.copytree(src, dst, dirs_exist_ok=True,
                            ignore=shutil.ignore_patterns("*.ply", "*.bin", "streams"))
        else:
            shutil.copy2(src, dst)
    for root, _, files in os.walk(orig):
        for fn in files:
            p = os.path.join(root, fn)
            prov["files"][os.path.relpath(p, orig)] = sha256_file(p)
    tables = os.path.join(out_dir, "tables")
    os.makedirs(tables, exist_ok=True)
    report = {"converted": [], "raw_copied": []}
    cs = os.path.join(orig, "results", "color", "color_sweep.csv")
    if os.path.exists(cs):
        df = pd.read_csv(cs)
        u = df.rename(columns=COLOR_SWEEP_MAP)
        u.insert(0, "codec", "gpcc")
        u.insert(1, "codec_version", "TMC13 release-v23.0-rc2 (a3d15c5e)")
        u.insert(2, "dataset", "8iVFBv2")
        u.insert(3, "sequence", u["frame_id"].astype(str).str.split("_").str[0])
        for k in ("encode", "decode"):
            if f"{k}_energy_j" in u and "idle_power_w" in u:
                u[f"{k}_energy_above_idle_j"] = u[f"{k}_energy_j"] - u["idle_power_w"] * u[f"{k}_elapsed_s"]
        u["measurement_method"] = "legacy_before_after_rapl"
        u["energy_scope"] = "cpu_package"
        u["measurement_notes"] = ("imported from ~/ecopcc color_sweep.csv; Y-PSNR matched by exact position "
                                  "(valid only because geometry was lossless); time from /usr/bin/time (0.01 s)")
        u.to_csv(os.path.join(tables, "legacy_color_sweep_unified.csv"), index=False)
        report["converted"].append(cs)
    for root, _, files in os.walk(os.path.join(orig, "results")):
        for fn in files:
            if fn.endswith(".csv"):
                p = os.path.join(root, fn)
                if p == cs:
                    continue
                name = os.path.relpath(p, os.path.join(orig, "results")).replace(os.sep, "__")
                pd.read_csv(p).to_csv(os.path.join(tables, f"legacy_raw_{name}"), index=False)
                report["raw_copied"].append(p)
    with open(os.path.join(out_dir, "provenance.json"), "w") as f:
        json.dump(prov, f, indent=2)
    with open(os.path.join(out_dir, "import_report.json"), "w") as f:
        json.dump(report, f, indent=2)
    return report
