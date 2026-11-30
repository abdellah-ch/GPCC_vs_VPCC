import json
import os

import numpy as np
import pandas as pd

from ecopcc.analysis.aggregate import analyze
from ecopcc.analysis.stats import bootstrap_diff_median, describe
from ecopcc.legacy.import_legacy import import_legacy


def w(path, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")


def test_describe_and_bootstrap():
    d = describe([1, 2, 3, 4, None, float("nan")])
    assert d["n"] == 4 and d["median"] == 2.5 and d["ci95_lo"] < 2.5 < d["ci95_hi"]
    est, lo, hi = bootstrap_diff_median([10, 11, 10, 11], [5, 6, 5, 6])
    assert est == 5 and lo > 0


def test_aggregation_math(tmp_path):
    """Hand-made raw rows: check above-idle energy, per-frame medians, across-frame means."""
    root = tmp_path / "exp"
    (root / "raw").mkdir(parents=True)
    import yaml
    yaml.safe_dump({"experiment": {"id": "t"}, "datasets": {"D": {"geometry_bitdepth": 10, "attribute": "rgb",
                                                                 "sequences": {"s": {}}}}},
                   open(root / "config_used.yaml", "w"))
    w(str(root / "raw" / "idle.jsonl"), [{"label": "start", "duration_s": 60, "power_w": {"pk": 5.0},
                                          "power_std_w": {"pk": 0.1}}])
    chains, stages = [], []
    for fr, base in (("s_0001", 10.0), ("s_0002", 20.0)):
        for rep, extra in enumerate((0.0, 1.0, 2.0)):
            cid = f"gpcc|D|{fr}|op1|full|r{rep}"
            chains.append({"chain_id": cid, "status": "ok", "codec": "gpcc", "codec_version": "v", "dataset": "D",
                           "sequence": "s", "frame_id": fr, "operating_point": "op1", "op_kind": "lossy",
                           "op_family": "f", "rate_index": 1, "variant": "full", "repetition": rep,
                           "total_bytes": 1000, "original_points": 8000, "own_d1_psnr": 60.0,
                           "bitstream_sha256": "x"})
            for stage, j in (("enc.process", base + extra), ("pipeline.total", base + extra + 5)):
                stages.append({"chain_id": cid, "phase": "measured", "codec": "gpcc", "codec_version": "v",
                               "dataset": "D", "sequence": "s", "frame_id": fr, "operating_point": "op1",
                               "variant": "full", "stage": stage, "stage_group": "x",
                               "measurement_method": "process_window" if stage != "pipeline.total" else "chain_window",
                               "elapsed_s": 1.0, "energy_domain": "pk", "energy_scope": "cpu_package",
                               "energy_j": j, "energy_boundary_unc_j": 0.0, "below_resolution": False})
    w(str(root / "raw" / "chains.jsonl"), chains)
    w(str(root / "raw" / "stages.jsonl"), stages)
    res = analyze(str(root))
    wide = res["wide"]
    assert np.allclose(sorted(wide["encode_energy_above_idle_j"]), [5, 6, 7, 15, 16, 17])
    assert np.allclose(wide["bpp_total"], 1.0) and np.allclose(wide["compression_ratio"], 54.0)
    fs = res["frames"].set_index("frame_id")
    assert fs.loc["s_0001", "encode_energy_above_idle_j"] == 6 and fs.loc["s_0002", "encode_energy_above_idle_j"] == 16
    ss = res["sequences"].iloc[0]
    assert ss["encode_energy_above_idle_j"] == 11 and abs(ss["encode_energy_above_idle_j__between_frames_std"] -
                                                         np.std([6, 16], ddof=1)) < 1e-9
    assert ss["n_frames"] == 2
    for f in ("chains_wide.csv", "stage_summary.csv", "checks.json"):
        assert os.path.exists(root / "tables" / f)


def test_legacy_import_preserves_and_maps(tmp_path):
    src = tmp_path / "ecopcc"
    (src / "results" / "color").mkdir(parents=True)
    (src / "scripts").mkdir()
    (src / "scripts" / "d1.py").write_text("print(1)\n")
    (src / "env.txt").write_text("tmc13 a3d15c5e\n")
    pd.DataFrame([{"content": "longdress_1300", "coder": "raht", "rate": "r01", "qp": 51, "rep": 0,
                   "orig_points": 857966, "geom_bytes": 79970, "color_bytes": 1000, "total_bytes": 80970,
                   "total_bpp": 0.75, "color_bpp": 0.01, "y_psnr_db": 30.0, "max_pos_err": 0, "enc_s": 5.0,
                   "dec_s": 3.0, "enc_j": 80.0, "dec_j": 50.0, "idle_w": 4.0, "enc_maxrss_kb": 1,
                   "dec_maxrss_kb": 1}]).to_csv(src / "results" / "color" / "color_sweep.csv", index=False)
    (src / "results" / "gpcc.csv").write_text("a,b\n1,2\n")
    out = tmp_path / "legacy"
    rep = import_legacy(str(src), str(out))
    u = pd.read_csv(out / "tables" / "legacy_color_sweep_unified.csv")
    assert u.loc[0, "encode_energy_above_idle_j"] == 60.0 and u.loc[0, "measurement_method"] == "legacy_before_after_rapl"
    assert (out / "original" / "scripts" / "d1.py").exists()
    assert (src / "results" / "color" / "color_sweep.csv").exists()          # original untouched
    assert len(rep["raw_copied"]) == 1
    prov = json.load(open(out / "provenance.json"))
    assert any(k.endswith("d1.py") for k in prov["files"])
