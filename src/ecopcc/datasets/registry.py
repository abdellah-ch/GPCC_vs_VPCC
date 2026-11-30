"""Datasets, sequences, frames and frame selection.

Vocabulary (used everywhere in the project and in the CSVs):
  dataset         a published collection (e.g. 8i Voxelized Full Bodies v2)
  sequence        one captured object/scene inside a dataset (e.g. longdress)
  frame           one point cloud of a sequence, identified by its number (e.g. 1300)
  frame_id        canonical string "<sequence>_<frame:04d>", identical for every codec
  operating_point a codec configuration (e.g. G-PCC RAHT r03, V-PCC AI r3)
"""
from __future__ import annotations

import json
import os
import random
from dataclasses import dataclass, asdict

from ..core.config import expand_path
from .ply import count_points, sha256_file


@dataclass(frozen=True)
class FrameRef:
    dataset: str
    sequence: str
    frame: int
    path: str

    @property
    def frame_id(self) -> str:
        return f"{self.sequence}_{self.frame:04d}"


class DatasetError(ValueError):
    pass


def seq_spec(cfg: dict, dataset: str, sequence: str) -> dict:
    ds = (cfg.get("datasets") or {}).get(dataset)
    if ds is None:
        raise DatasetError(f"dataset '{dataset}' not defined")
    seq = (ds.get("sequences") or {}).get(sequence)
    if seq is None:
        raise DatasetError(f"sequence '{sequence}' not defined in '{dataset}'")
    merged = {k: v for k, v in ds.items() if k != "sequences"}
    merged.update(seq)
    return merged


def frame_path(spec: dict, frame: int) -> str:
    files = spec.get("files") or {}
    if frame in files or str(frame) in files:
        p = files.get(frame, files.get(str(frame)))
    else:
        pat = spec.get("path_pattern")
        if not pat:
            raise DatasetError("sequence needs 'path_pattern' or 'files'")
        p = pat.format(frame=frame)
    p = expand_path(p)
    if not os.path.isabs(p):
        p = os.path.join(expand_path(spec.get("root", ".")), p)
    return p


def available_frames(spec: dict) -> list[int]:
    lo, hi = spec.get("frame_range", [None, None])
    if lo is None:
        files = spec.get("files") or {}
        return sorted(int(k) for k in files)
    return [f for f in range(int(lo), int(hi) + 1) if os.path.exists(frame_path(spec, f))]


def select_frames(cfg: dict, sel: dict) -> list[FrameRef]:
    """Expand one entry of experiment.frames into FrameRefs (deterministic)."""
    ds, sq = sel["dataset"], sel["sequence"]
    spec = seq_spec(cfg, ds, sq)
    st = sel.get("strategy", "explicit")
    if st == "explicit":
        frames = [int(f) for f in sel["frames"]]
    elif st == "ctc":
        if "ctc_frame" not in spec:
            raise DatasetError(f"{ds}/{sq}: no ctc_frame defined")
        frames = [int(spec["ctc_frame"])]
    elif st == "contiguous":
        start = int(sel.get("start", spec.get("frame_range", [0])[0]))
        frames = list(range(start, start + int(sel.get("count", 1))))
    else:
        pool = sel.get("range") or spec.get("frame_range")
        cand = [f for f in available_frames(spec) if pool is None or pool[0] <= f <= pool[1]]
        n = int(sel["count"])
        if len(cand) < n:
            raise DatasetError(f"{ds}/{sq}: need {n} frames, only {len(cand)} available on disk")
        if st == "uniform":
            # evenly spaced over the available range, including both ends
            idx = [round(i * (len(cand) - 1) / max(1, n - 1)) for i in range(n)] if n > 1 else [len(cand) // 2]
            frames = [cand[i] for i in idx]
        elif st == "random":
            frames = sorted(random.Random(int(sel.get("seed", 0))).sample(cand, n))
        elif st == "stratified_points":
            # sort by point count and take the frames at evenly spaced quantiles
            counts = sorted((count_points(frame_path(spec, f)), f) for f in cand)
            idx = [round((i + 0.5) * len(counts) / n - 0.5) for i in range(n)]
            frames = sorted(counts[i][1] for i in idx)
        else:
            raise DatasetError(f"unknown strategy {st}")
    if spec.get("ctc_frame") is not None and sel.get("include_ctc_frame") and int(spec["ctc_frame"]) not in frames:
        frames = sorted(frames + [int(spec["ctc_frame"])])
    return [FrameRef(ds, sq, f, frame_path(spec, f)) for f in dict.fromkeys(frames)]


def select_all(cfg: dict) -> list[FrameRef]:
    out: list[FrameRef] = []
    for sel in cfg["experiment"]["frames"]:
        out.extend(select_frames(cfg, sel))
    seen, uniq = set(), []
    for f in out:
        if (f.dataset, f.frame_id) not in seen:
            seen.add((f.dataset, f.frame_id))
            uniq.append(f)
    return uniq


def check_frames(frames: list[FrameRef]) -> list[str]:
    return [f"missing input: {f.dataset}/{f.frame_id} -> {f.path}" for f in frames if not os.path.exists(f.path)]


def write_manifest(frames: list[FrameRef], path: str, with_hash: bool = True) -> list[dict]:
    """Record exactly which input files were used (sha256 = proof both codecs saw the same data)."""
    rows = []
    for f in frames:
        r = asdict(f)
        r["frame_id"] = f.frame_id
        if os.path.exists(f.path):
            r["original_points"] = count_points(f.path)
            r["bytes"] = os.path.getsize(f.path)
            if with_hash:
                r["sha256"] = sha256_file(f.path)
        rows.append(r)
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w") as fh:
        json.dump(rows, fh, indent=2)
    return rows
