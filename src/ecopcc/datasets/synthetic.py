"""Small synthetic voxelised point clouds (10-bit grid, RGB) for tests and demos.

Each frame is a textured, slowly rotating closed surface (a "capsule body" made
of a cylinder and two hemispheres), voxelised to integer coordinates on a
1024^3 grid. NOT a substitute for real content.
"""
from __future__ import annotations

import os

import numpy as np

from .ply import PointCloud, write_ply


def make_frame(points: int = 20000, t: float = 0.0, seed: int = 0) -> PointCloud:
    rng = np.random.default_rng(seed)
    n = points * 2
    u = rng.random(n)
    th = rng.random(n) * 2 * np.pi
    r, h = 120.0, 360.0
    # cylinder part
    z = (u - 0.5) * h
    x, y = r * np.cos(th), r * np.sin(th)
    # bend the body over time (deformation)
    x = x + 25 * np.sin(z / 80 + t)
    pts = np.stack([x, y, z], 1)
    # caps
    cap = rng.normal(size=(n // 4, 3))
    cap = cap / np.linalg.norm(cap, axis=1, keepdims=True) * r
    cap[:, 2] = np.abs(cap[:, 2]) + h / 2
    cap2 = cap.copy()
    cap2[:, 2] *= -1
    pts = np.concatenate([pts, cap, cap2])
    rot = np.array([[np.cos(t), -np.sin(t), 0], [np.sin(t), np.cos(t), 0], [0, 0, 1]])
    pts = pts @ rot.T + 512
    vox = np.unique(np.clip(np.rint(pts), 0, 1023), axis=0)
    if len(vox) > points:
        vox = vox[rng.choice(len(vox), points, replace=False)]
    zz = (vox[:, 2] - vox[:, 2].min()) / max(1, np.ptp(vox[:, 2]))
    stripes = (np.sin(vox[:, 0] / 9.0) > 0).astype(float)
    rgb = np.stack([200 * zz + 40 * stripes, 120 + 80 * np.sin(vox[:, 1] / 30), 220 - 180 * zz], 1)
    rgb = np.clip(rgb + rng.normal(0, 4, rgb.shape), 0, 255).astype(np.uint8)
    return PointCloud(vox.astype(np.float64), rgb)


def make_dataset(out_dir: str, sequences=("capsule", "capsule_dense"), n_frames: int = 4,
                 points: int = 20000, first_frame: int = 100) -> list[str]:
    paths = []
    for si, seq in enumerate(sequences):
        npts = points * (2 if "dense" in seq else 1)
        for i in range(n_frames):
            f = first_frame + i
            pc = make_frame(npts, t=0.15 * i, seed=1000 * si + i)
            p = os.path.join(out_dir, seq, f"{seq}_vox10_{f:04d}.ply")
            write_ply(p, pc, binary=False)   # ASCII like the 8i originals
            paths.append(p)
    return paths
