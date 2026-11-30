"""Objective quality metrics, implemented to follow the MPEG pc_error conventions.

Conventions (cross-check every number with `ecopcc validate-metrics` against the
official pc_error before trusting it):

* D1 (point-to-point): for each point of B, squared distance to its nearest
  neighbour in A, averaged (MSE B->A); same for A->B. Symmetric MSE = max of the two.
  PSNR = 10 log10( 3 * peak^2 / MSE ). The factor 3 (number of coordinates) is the
  pc_error definition; omitting it lowers PSNR by exactly 4.77 dB.
* D2 (point-to-plane): the error vector is projected on the normal of the matched
  point. Normals of the reference come from the file, or are estimated by local
  PCA (k neighbours). Normals for B are taken from B's nearest point in A.
  CTC normals are computed by a separate tool, so expect small differences from pc_error.
* Colour: nearest-neighbour matching in both directions (works for lossy geometry,
  which V-PCC and lossy G-PCC produce). Points at identical positions are first
  merged with their colours averaged (pc_error --dropdups=2 behaviour). RGB is
  converted to YCbCr BT.709 (pc_error --mseSpace=1); PSNR peak = 255; per channel
  the worse direction (max MSE) is reported. YUV-PSNR = (6Y + U + V) / 8.
* Reflectance: same as colour, single channel, peak configurable (65535 for 16-bit).
"""
from __future__ import annotations

import math

import numpy as np
from scipy.spatial import cKDTree

from ..datasets.ply import PointCloud


def psnr(mse: float, peak: float, dim_factor: float = 1.0) -> float:
    if mse <= 0:
        return float("inf")
    return 10.0 * math.log10(dim_factor * peak * peak / mse)


def merge_duplicates(xyz: np.ndarray, attr: np.ndarray | None):
    """Unique positions; attributes averaged over duplicates."""
    uniq, inv, cnt = np.unique(xyz, axis=0, return_inverse=True, return_counts=True)
    inv = inv.ravel()
    if attr is None:
        return uniq, None
    a = attr.astype(np.float64)
    if a.ndim == 1:
        a = a[:, None]
    s = np.zeros((len(uniq), a.shape[1]))
    np.add.at(s, inv, a)
    return uniq, (s / cnt[:, None]).squeeze()


def estimate_normals(xyz: np.ndarray, k: int = 12, tree: cKDTree | None = None) -> np.ndarray:
    """Unoriented normals by PCA of the k nearest neighbours (smallest eigenvector)."""
    tree = tree or cKDTree(xyz)
    k = min(k, len(xyz))
    _, idx = tree.query(xyz, k=k, workers=-1)
    nb = xyz[idx]                                     # (N,k,3)
    nb = nb - nb.mean(axis=1, keepdims=True)
    cov = np.einsum("nki,nkj->nij", nb, nb) / k
    w, v = np.linalg.eigh(cov)                        # ascending eigenvalues
    return v[:, :, 0]


def geometry_metrics(A: PointCloud, B: PointCloud, peak: float, normals_A: np.ndarray | None = None,
                     want_d2: bool = True, k_normals: int = 12) -> dict:
    ta, tb = cKDTree(A.xyz), cKDTree(B.xyz)
    dBA, iBA = ta.query(B.xyz, k=1, workers=-1)       # B -> A
    dAB, iAB = tb.query(A.xyz, k=1, workers=-1)       # A -> B
    mse_ba, mse_ab = float(np.mean(dBA ** 2)), float(np.mean(dAB ** 2))
    out = {
        "d1_mse_ab": mse_ab, "d1_mse_ba": mse_ba,
        "d1_psnr_ab": psnr(mse_ab, peak, 3), "d1_psnr_ba": psnr(mse_ba, peak, 3),
        "d1_psnr": psnr(max(mse_ab, mse_ba), peak, 3),
        "hausdorff": float(max(dBA.max(initial=0), dAB.max(initial=0))),
        "original_points": len(A), "decoded_points": len(B),
    }
    if want_d2:
        nA = normals_A if normals_A is not None else (A.normals if A.normals is not None
                                                      else estimate_normals(A.xyz, k_normals, ta))
        e_ba = B.xyz - A.xyz[iBA]                     # error vectors B->A, normal of A match
        p_ba = np.einsum("ij,ij->i", e_ba, nA[iBA]) ** 2
        e_ab = A.xyz - B.xyz[iAB]                     # A->B, B inherits normals from A
        nB = nA[ta.query(B.xyz, k=1, workers=-1)[1]]
        p_ab = np.einsum("ij,ij->i", e_ab, nB[iAB]) ** 2
        m_ba, m_ab = float(np.mean(p_ba)), float(np.mean(p_ab))
        out.update({"d2_mse_ab": m_ab, "d2_mse_ba": m_ba, "d2_psnr_ab": psnr(m_ab, peak, 3),
                    "d2_psnr_ba": psnr(m_ba, peak, 3), "d2_psnr": psnr(max(m_ab, m_ba), peak, 3)})
    return out


def rgb_to_ycbcr709(rgb: np.ndarray) -> np.ndarray:
    r, g, b = (rgb[:, i].astype(np.float64) for i in range(3))
    y = 0.2126 * r + 0.7152 * g + 0.0722 * b
    cb = (b - y) / 1.8556 + 128.0
    cr = (r - y) / 1.5748 + 128.0
    return np.stack([y, cb, cr], axis=1)


def attribute_metrics(A: PointCloud, B: PointCloud, kind: str = "rgb", peak: float = 255.0) -> dict:
    if kind == "rgb":
        if A.rgb is None or B.rgb is None:
            return {}
        ax, aa = merge_duplicates(A.xyz, rgb_to_ycbcr709(A.rgb))
        bx, ba = merge_duplicates(B.xyz, rgb_to_ycbcr709(B.rgb))
        names = ["y", "u", "v"]
    else:
        if A.reflectance is None or B.reflectance is None:
            return {}
        ax, aa = merge_duplicates(A.xyz, A.reflectance)
        bx, ba = merge_duplicates(B.xyz, B.reflectance)
        aa, ba = aa[:, None], ba[:, None]
        names = ["reflectance"]
    aa, ba = np.atleast_2d(aa.T).T, np.atleast_2d(ba.T).T
    iBA = cKDTree(ax).query(bx, k=1, workers=-1)[1]
    iAB = cKDTree(bx).query(ax, k=1, workers=-1)[1]
    out = {}
    for c, n in enumerate(names):
        m_ba = float(np.mean((ba[:, c] - aa[iBA, c]) ** 2))
        m_ab = float(np.mean((aa[:, c] - ba[iAB, c]) ** 2))
        out[f"{n}_mse"] = max(m_ab, m_ba)
        out[f"{n}_psnr"] = psnr(max(m_ab, m_ba), peak)
    if kind == "rgb":
        out["yuv_psnr"] = (6 * out["y_psnr"] + out["u_psnr"] + out["v_psnr"]) / 8.0
    return out


def y_psnr_exact_match(A: PointCloud, B: PointCloud) -> dict:
    """The legacy y_psnr.py method: match by identical position. ONLY valid for lossless geometry."""
    ka = {tuple(p): i for i, p in enumerate(np.round(A.xyz).astype(np.int64))}
    idx = [ka.get(tuple(p), -1) for p in np.round(B.xyz).astype(np.int64)]
    idx = np.asarray(idx)
    ok = idx >= 0
    if not ok.any():
        return {"y_psnr_exact": float("nan"), "exact_match_fraction": 0.0}
    ya = rgb_to_ycbcr709(A.rgb)[idx[ok], 0]
    yb = rgb_to_ycbcr709(B.rgb)[ok, 0]
    return {"y_psnr_exact": psnr(float(np.mean((ya - yb) ** 2)), 255.0),
            "exact_match_fraction": float(ok.mean())}


def is_lossless(A: PointCloud, B: PointCloud) -> bool:
    from ..datasets.ply import canonical_digest
    return len(A) == len(B) and canonical_digest(A) == canonical_digest(B)
