"""Python pipeline stages, each executed as its OWN subprocess.

Running them as separate processes gives clean energy/time/peak-memory windows
that never mix with the orchestrator, and makes the cost of the surrounding
Python explicit (the 'noop' stage measures interpreter start-up alone).

Each stage writes sub-stage probe markers (see pipeline/probe.py) and a JSON
result file. Usage:

  python -m ecopcc.pipeline.stages prep    --input X --output Y [--repeat N]
  python -m ecopcc.pipeline.stages quality --ref R --dec D --out J [--peak 1023] [--attr rgb] [--repeat N]
  python -m ecopcc.pipeline.stages write   --input D --output Y            (output-writing proxy)
  python -m ecopcc.pipeline.stages noop
"""
from __future__ import annotations

import argparse
import json
import os
import sys

from .probe import probe


def _json_safe(d):
    """JSON has no NaN/inf: NaN -> null, +inf (lossless PSNR) -> "inf"."""
    import math
    out = {}
    for k, v in d.items():
        if isinstance(v, float) and math.isnan(v):
            v = None
        elif isinstance(v, float) and math.isinf(v):
            v = "inf"
        out[k] = v
    return out


def stage_prep(a):
    """Input preparation: read+parse original PLY -> canonical binary PLY (same file for every codec)."""
    from ..datasets.ply import read_ply, write_ply, read_header
    info = {}
    if len(a.input) != len(a.output):
        raise SystemExit("prep: --input and --output must be given the same number of times")
    for i in range(a.repeat):
      for inp, outp in zip(a.input, a.output):
        a_input, a_output = inp, outp
        with probe("prep.read_parse"):
            if a_input.endswith(".bin"):           # KITTI-style LiDAR scan
                from ..datasets.kitti import read_kitti_bin
                from ..datasets.ply import PointCloud
                xyz, inten = read_kitti_bin(a_input)
                pc, fmt = PointCloud(xyz, None, inten), "kitti_bin"
            else:
                pc, fmt = read_ply(a_input), read_header(a_input).fmt
        with probe("prep.convert"):
            if a.voxel_step:
                from ..datasets.kitti import voxelize
                pc = voxelize(pc.xyz, pc.reflectance, a.voxel_step)
            # canonical: float32 x y z, uchar r g b (+ reflectance); positions untouched
            pc.normals = None
        with probe("prep.write"):
            write_ply(a_output, pc, binary=True, xyz_type=a.xyz_type)
        info = {"input_format": fmt, "points": len(pc), "files": len(a.input), "has_rgb": pc.rgb is not None,
                "has_reflectance": pc.reflectance is not None, "repeat": a.repeat}
    if a.result:
        json.dump(info, open(a.result, "w"))


def stage_quality(a):
    """Metrics for one or several (ref, dec) pairs. With several frames, PSNRs are the
    MEAN OVER FRAMES of per-frame PSNRs (MPEG CTC practice); per-frame values are kept."""
    import math
    from ..datasets.ply import read_ply
    from ..quality import metrics as M
    if len(a.ref) != len(a.dec):
        raise SystemExit("quality: --ref and --dec must be given the same number of times")
    per = []
    for i in range(a.repeat):
        per = []
        for ref, dec in zip(a.ref, a.dec):
            res = {}
            with probe("eval.load"):
                A = read_ply(ref)
                B = read_ply(dec)
            if "d1" in a.metrics or "d2" in a.metrics:
                normals = None
                if "d2" in a.metrics and A.normals is None:
                    with probe("eval.normals"):
                        normals = M.estimate_normals(A.xyz, a.k_normals)
                with probe("eval.geometry_d1_d2" if "d2" in a.metrics else "eval.geometry_d1"):
                    res.update(M.geometry_metrics(A, B, a.peak, normals, want_d2="d2" in a.metrics))
            if "color" in a.metrics and a.attr in ("rgb", "reflectance"):
                with probe("eval.attribute"):
                    res.update(M.attribute_metrics(A, B, a.attr, a.attr_peak))
            if "exact" in a.metrics:
                with probe("eval.lossless_check"):
                    res["lossless_exact"] = M.is_lossless(A, B)
                    if A.rgb is not None and B.rgb is not None:
                        res.update(M.y_psnr_exact_match(A, B))
            per.append(res)
    out = {}
    for k in per[0]:
        vals = [r[k] for r in per if k in r]
        if all(isinstance(v, bool) for v in vals):
            out[k] = all(vals)
        elif k in ("original_points", "decoded_points"):
            out[k] = int(sum(vals))
        else:
            fv = [float(v) for v in vals]
            out[k] = float("inf") if all(math.isinf(v) for v in fv) else sum(v for v in fv if not math.isinf(v)) / max(1, sum(not math.isinf(v) for v in fv))
    out["frames_evaluated"] = len(per)
    out["repeat"] = a.repeat
    with open(a.out, "w") as f:
        json.dump(_json_safe(out), f, indent=1)


def stage_write(a):
    """Proxy for 'output-file writing' cost: re-write a decoded cloud in the same format."""
    from ..datasets.ply import read_ply, write_ply
    pc = read_ply(a.input)
    for i in range(a.repeat):
        with probe("write.output_proxy"):
            write_ply(a.output, pc, binary=True, xyz_type=a.xyz_type)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="ecopcc-stage")
    sub = ap.add_subparsers(dest="stage", required=True)
    p = sub.add_parser("prep")
    p.add_argument("--input", required=True, action="append")
    p.add_argument("--output", required=True, action="append")
    p.add_argument("--result")
    p.add_argument("--repeat", type=int, default=1)
    p.add_argument("--xyz-type", default="float")
    p.add_argument("--voxel-step", type=float, default=None)
    q = sub.add_parser("quality")
    q.add_argument("--ref", required=True, action="append")
    q.add_argument("--dec", required=True, action="append")
    q.add_argument("--out", required=True)
    q.add_argument("--peak", type=float, default=1023.0)
    q.add_argument("--attr", default="rgb")
    q.add_argument("--attr-peak", type=float, default=255.0)
    q.add_argument("--metrics", default="d1,d2,color")
    q.add_argument("--k-normals", type=int, default=12)
    q.add_argument("--repeat", type=int, default=1)
    w = sub.add_parser("write")
    w.add_argument("--input", required=True)
    w.add_argument("--output", required=True)
    w.add_argument("--repeat", type=int, default=1)
    w.add_argument("--xyz-type", default="float")
    sub.add_parser("noop")
    a = ap.parse_args(argv)
    if a.stage == "prep":
        stage_prep(a)
    elif a.stage == "quality":
        a.metrics = set(a.metrics.split(","))
        stage_quality(a)
    elif a.stage == "write":
        stage_write(a)
    return 0


if __name__ == "__main__":
    sys.exit(main())
