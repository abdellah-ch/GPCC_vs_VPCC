"""KITTI-style LiDAR scans (.bin, float32 x y z intensity) -> integer-voxel PLY.

G-PCC codes integer positions, so a LiDAR scan must be quantised first. This is
a lossy preprocessing step: the voxelised cloud becomes the REFERENCE for the
quality metrics, and the step is reported as part of input preparation.

The intensity value is stored as 'reflectance' (uint16). It is NOT colour.
Never compare reflectance PSNR with colour (Y) PSNR. V-PCC (TMC2) targets dense
coloured content and is not run on LiDAR in the default configs.
"""
from __future__ import annotations

import numpy as np

from .ply import PointCloud


def read_kitti_bin(path: str) -> tuple[np.ndarray, np.ndarray]:
    a = np.fromfile(path, dtype=np.float32).reshape(-1, 4)
    return a[:, :3].astype(np.float64), a[:, 3].astype(np.float64)


def voxelize(xyz: np.ndarray, attr: np.ndarray | None, step_m: float,
             merge: str = "first") -> PointCloud:
    """Quantise metric coordinates to an integer grid of `step_m` metres.

    Points falling in the same voxel are merged (attribute = mean, or first).
    Coordinates are shifted so that the minimum is 0.
    """
    q = np.floor((xyz - xyz.min(axis=0)) / step_m).astype(np.int64)
    uniq, inv = np.unique(q, axis=0, return_inverse=True)
    inv = inv.ravel()
    refl = None
    if attr is not None:
        if merge == "mean":
            s = np.bincount(inv, weights=attr, minlength=len(uniq))
            c = np.bincount(inv, minlength=len(uniq))
            vals = s / c
        else:
            first = np.full(len(uniq), -1)
            first[inv[::-1]] = np.arange(len(inv))[::-1]
            vals = attr[first]
        # KITTI intensity is in [0,1]; scale to 16-bit like MPEG LiDAR content
        if vals.max(initial=0) <= 1.0:
            vals = vals * 65535.0
        refl = np.clip(np.rint(vals), 0, 65535).astype(np.uint16)
    return PointCloud(uniq.astype(np.float64), None, refl)
