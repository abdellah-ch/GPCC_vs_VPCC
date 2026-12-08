#!/usr/bin/env python3
"""Build a complete MOCK environment for the synthetic self-test.

  python3 tests/mocks/setup_selftest.py <dir> [--frames 3] [--points 15000]

Creates in <dir>: synthetic data, a fake TMC13 tree (build/tmc3/tmc3 + cfg/ in the
gen-cfg.sh layout), a fake TMC2 tree (bin/ + cfg/ in the TMC2 layout), a fake
pc_error, and selftest.yaml. Pair it with tests/mocks/fake_rapl.py for energy.
Everything is clearly marked synthetic: experiment.synthetic = true.
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.realpath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "src"))

import yaml  # noqa: E402

from ecopcc.datasets.synthetic import make_dataset  # noqa: E402

SEQS = ("capsule", "capsule_dense")


def w(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(text)


def link(target, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if os.path.lexists(path):
        os.remove(path)
    os.symlink(target, path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dir")
    ap.add_argument("--frames", type=int, default=3)
    ap.add_argument("--points", type=int, default=15000)
    ap.add_argument("--powercap-root", default=None)
    ap.add_argument("--reps", type=int, default=3)
    a = ap.parse_args()
    d = os.path.abspath(a.dir)
    make_dataset(os.path.join(d, "data"), SEQS, a.frames, a.points, first_frame=100)

    # ---- fake TMC13 -------------------------------------------------------------
    t13 = os.path.join(d, "mpeg-pcc-tmc13")
    link(os.path.join(HERE, "mock_tmc3.py"), os.path.join(t13, "build", "tmc3", "tmc3"))
    qps = [51, 46, 40, 34, 28, 22]
    scales = [0.125, 0.25, 0.375, 0.5, 0.75, 0.875]
    for s in SEQS:
        name = f"{s}_vox10_0100"
        for i in range(6):
            r = f"r0{i + 1}"
            w(os.path.join(t13, "cfg", "octree-raht", "lossy-geom-lossy-attrs", name, r, "encoder.cfg"),
              f"mode: 0\npositionQuantizationScale: {scales[i]}\nqp: {qps[i]}\ntransformType: 0\n")
            w(os.path.join(t13, "cfg", "octree-raht", "lossy-geom-lossy-attrs", name, r, "decoder.cfg"), "mode: 1\n")
            w(os.path.join(t13, "cfg", "octree-raht", "lossless-geom-lossy-attrs", name, r, "encoder.cfg"),
              f"mode: 0\npositionQuantizationScale: 1\nqp: {qps[i]}\ntransformType: 0\n")
            w(os.path.join(t13, "cfg", "octree-raht", "lossless-geom-lossy-attrs", name, r, "decoder.cfg"), "mode: 1\n")
        w(os.path.join(t13, "cfg", "octree-predlift", "lossless-geom-lossless-attrs", name, "encoder.cfg"),
          "mode: 0\npositionQuantizationScale: 1\nqp: 4\ntransformType: 1\n")
        w(os.path.join(t13, "cfg", "octree-predlift", "lossless-geom-lossless-attrs", name, "decoder.cfg"), "mode: 1\n")

    # ---- fake TMC2 ----------------------------------------------------------------
    t2 = os.path.join(d, "mpeg-pcc-tmc2")
    link(os.path.join(HERE, "mock_tmc2.py"), os.path.join(t2, "bin", "PccAppEncoder"))
    link(os.path.join(HERE, "mock_tmc2.py"), os.path.join(t2, "bin", "PccAppDecoder"))
    w(os.path.join(t2, "cfg", "common", "ctc-common.cfg"), "# mock\n")
    w(os.path.join(t2, "cfg", "condition", "ctc-all-intra.cfg"),
      "# mock all-intra\ngeometryConfig: hm/ctc-hm-geometry-ai.cfg\nattributeConfig: hm/ctc-hm-attribute-ai.cfg\n")
    for kind in ("geometry", "attribute"):
        w(os.path.join(t2, "cfg", "hm", f"ctc-hm-{kind}-ai.cfg"),
          "MaxPartitionDepth             : 4           # Maximum coding unit depth\n"
          "QuadtreeTUMaxDepthIntra       : 3\nRDOQ                          : 1           # RDOQ\n"
          "RDOQTS                        : 1\nSAO                           : 1\n")
    w(os.path.join(t2, "cfg", "hdrconvert", "yuv420torgb444.cfg"), "# mock\n")
    for s in SEQS:
        w(os.path.join(t2, "cfg", "sequence", f"{s}_vox10.cfg"), "geometry3dCoordinatesBitdepth: 10\n")
    for i, (g, at) in enumerate([(32, 42), (28, 37), (24, 32), (20, 27), (16, 22)], 1):
        w(os.path.join(t2, "cfg", "rate", f"ctc-r{i}.cfg"), f"geometryQP: {g}\nattributeQP: {at}\n")
    link(os.path.join(HERE, "mock_pcerror.py"), os.path.join(d, "bin", "pc_error"))

    # ---- configuration ---------------------------------------------------------------
    base = yaml.safe_load(open(os.path.join(ROOT, "configs", "gpcc.yaml")))
    base_v = yaml.safe_load(open(os.path.join(ROOT, "configs", "vpcc.yaml")))
    energy = yaml.safe_load(open(os.path.join(ROOT, "configs", "energy.yaml")))
    quality = yaml.safe_load(open(os.path.join(ROOT, "configs", "quality.yaml")))
    base["gpcc"]["source_dir"] = t13
    base_v["vpcc"]["source_dir"] = t2
    base_v["vpcc"]["differential"]["enabled"] = True
    base["gpcc"]["differential"]["enabled"] = True
    energy["energy"].update({"powercap_root": a.powercap_root or os.path.join(d, "powercap"),
                             "vendor_override": "amd", "idle_baseline_s": 4, "idle_every_n_chains": 15,
                             "idle_interleaved_s": 2, "min_reliable_window_s": 0.1,
                             "preflight": {"on_fail": "warn"}})
    quality["quality"]["pc_error"].update({"enabled": True, "executable": os.path.join(d, "bin", "pc_error")})
    ds = {"datasets": {"synthetic": {
        "description": "SYNTHETIC capsule surfaces (tests only)", "root": os.path.join(d, "data"),
        "attribute": "rgb", "geometry_bitdepth": 10, "frame_rate": 30, "codecs": ["gpcc", "vpcc"],
        "sequences": {s: {"path_pattern": f"{s}/{s}_vox10_{{frame:04d}}.ply", "frame_range": [100, 100 + a.frames - 1],
                          "ctc_frame": 100, "gpcc_cfg_name": f"{s}_vox10_0100",
                          "vpcc_sequence_cfg": f"sequence/{s}_vox10.cfg", "geometry_peak": 1023} for s in SEQS}}}}
    exp = {"experiment": {
        "id": "sample_synthetic", "synthetic": True,
        "description": "Self-test of the framework on SYNTHETIC data with MOCK codecs and a SIMULATED energy counter.",
        "codecs": ["gpcc", "vpcc"], "repetitions": a.reps, "randomize_order": True, "seed": 2627,
        "warmup_chains_per_codec": 1, "cooldown_s": 0.2, "noop_repetitions": 3,
        "measure_output_write_proxy": True, "proxy_repeat": 2,
        "frames": [{"dataset": "synthetic", "sequence": s, "strategy": "uniform", "count": a.frames} for s in SEQS],
        "operating_points": {
            "gpcc": [f"lossygeom_raht_r0{i}" for i in range(1, 7)] + ["lossless"],
            "vpcc": [f"ai_r{i}" for i in range(1, 6)]}}}
    cfg = {}
    for part in (ds, base, base_v, energy, quality, exp):
        cfg.update(part)
    cfg["results_dir"] = os.path.join(d, "results")
    with open(os.path.join(d, "selftest.yaml"), "w") as f:
        yaml.safe_dump(cfg, f, sort_keys=False)
    print(os.path.join(d, "selftest.yaml"))


if __name__ == "__main__":
    main()
