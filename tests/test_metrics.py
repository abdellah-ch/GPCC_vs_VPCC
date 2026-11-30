import math

import numpy as np

from ecopcc.datasets.ply import PointCloud
from ecopcc.quality import metrics as M
from ecopcc.quality.pcerror import build_cmd, parse_output


def plane(n=40):
    g = np.stack(np.meshgrid(np.arange(n), np.arange(n), indexing="ij"), -1).reshape(-1, 2).astype(float)
    xyz = np.column_stack([g, np.full(len(g), 100.0)])        # plane z = 100, normal = z
    rgb = np.column_stack([g[:, 0] * 3 % 256, g[:, 1] * 5 % 256, np.full(len(g), 128)]).astype(np.uint8)
    return PointCloud(xyz, rgb)


def test_identical_is_infinite():
    A = plane()
    g = M.geometry_metrics(A, A, 1023)
    assert math.isinf(g["d1_psnr"]) and math.isinf(g["d2_psnr"])
    c = M.attribute_metrics(A, A)
    assert math.isinf(c["y_psnr"])
    assert M.is_lossless(A, A)


def test_d1_known_value_and_factor_three():
    A = plane()
    B = PointCloud(A.xyz + [0, 0, 1.0], A.rgb)                 # every point moved by 1 along the normal
    g = M.geometry_metrics(A, B, 1023, normals_A=np.tile([0, 0, 1.0], (len(A), 1)))
    expect = 10 * math.log10(3 * 1023 ** 2 / 1.0)
    assert abs(g["d1_psnr"] - expect) < 1e-9
    assert abs(g["d2_psnr"] - expect) < 1e-9                 # displacement is along the normal
    # without the factor 3 the PSNR is 4.77 dB lower: the classic mismatch
    assert abs((expect - 10 * math.log10(1023 ** 2)) - 10 * math.log10(3)) < 1e-12


def test_d2_ignores_tangential_shift():
    A = plane()
    B = PointCloud(A.xyz + [0.4, 0, 0], A.rgb)                 # shift inside the plane
    g = M.geometry_metrics(A, B, 1023, normals_A=np.tile([0, 0, 1.0], (len(A), 1)))
    assert g["d2_psnr"] > 200 or math.isinf(g["d2_psnr"])
    assert g["d1_psnr"] < 80


def test_estimated_normals_of_plane():
    A = plane()
    n = M.estimate_normals(A.xyz, 8)
    assert np.allclose(np.abs(n[:, 2]), 1, atol=1e-6)


def test_colour_offset_known_psnr():
    A = plane()
    B = PointCloud(A.xyz.copy(), np.clip(A.rgb.astype(int) + 4, 0, 255).astype(np.uint8))
    c = M.attribute_metrics(A, B)
    # +4 on R,G,B -> Y changes by 4*(0.2126+0.7152+0.0722)=4 except where clipped at 255
    assert 30 < c["y_psnr"] <= 10 * math.log10(255 ** 2 / 16) + 1e-6
    assert abs(c["yuv_psnr"] - (6 * c["y_psnr"] + c["u_psnr"] + c["v_psnr"]) / 8) < 1e-12


def test_bt709_white_and_black():
    y = M.rgb_to_ycbcr709(np.array([[255, 255, 255], [0, 0, 0]], dtype=np.uint8))
    assert np.allclose(y, [[255, 128, 128], [0, 128, 128]])


def test_duplicates_are_averaged():
    xyz = np.array([[0, 0, 0], [0, 0, 0], [1, 0, 0]], float)
    u, a = M.merge_duplicates(xyz, np.array([[10.0], [20.0], [5.0]]))
    assert len(u) == 2 and sorted(a.tolist()) == [5.0, 15.0]


def test_exact_match_legacy_method():
    A = plane()
    r = M.y_psnr_exact_match(A, A)
    assert r["exact_match_fraction"] == 1.0 and math.isinf(r["y_psnr_exact"])


def test_pcerror_parse_and_cmd():
    out = """mse1,PSNR (p2point): 60.1
   mseF,PSNR (p2point): 59.5
   mseF,PSNR (p2plane): 63.25
   c[0],PSNRF         : 33.5
   c[1],PSNRF         : 40
   c[2],PSNRF         : 41.25"""
    r = parse_output(out)
    assert r == {"d1_psnr": 59.5, "d2_psnr": 63.25, "y_psnr": 33.5, "u_psnr": 40.0, "v_psnr": 41.25}
    cmd = build_cmd("pc_error", "a.ply", "b.ply", 1023, True, "n.ply", 1, 2)
    assert "--fileA=a.ply" in cmd and "--resolution=1023" in cmd and "--inputNorm=n.ply" in cmd
