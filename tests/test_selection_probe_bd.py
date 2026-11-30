import os

import numpy as np
import pytest

from ecopcc.analysis.bd import bd_metric, bd_quality
from ecopcc.datasets.ply import PointCloud, write_ply
from ecopcc.datasets.registry import DatasetError, select_frames
from ecopcc.pipeline.probe import parse_probe_file


@pytest.fixture
def ds_cfg(tmp_path):
    for f in range(10, 30):
        n = 10 + f      # point count grows with frame number
        write_ply(str(tmp_path / f"s_{f:04d}.ply"), PointCloud(np.arange(n * 3, dtype=float).reshape(n, 3)))
    return {"datasets": {"D": {"root": str(tmp_path), "sequences": {"s": {
        "path_pattern": "s_{frame:04d}.ply", "frame_range": [10, 29], "ctc_frame": 20,
        "files": {99: str(tmp_path / "s_0010.ply")}}}}}}


def test_explicit_and_ctc(ds_cfg):
    assert [f.frame for f in select_frames(ds_cfg, {"dataset": "D", "sequence": "s", "frames": [12, 13]})] == [12, 13]
    assert [f.frame for f in select_frames(ds_cfg, {"dataset": "D", "sequence": "s", "strategy": "ctc"})] == [20]
    fr = select_frames(ds_cfg, {"dataset": "D", "sequence": "s", "frames": [99]})[0]
    assert fr.path.endswith("s_0010.ply") and fr.frame_id == "s_0099"


def test_uniform_includes_ends(ds_cfg):
    f = [x.frame for x in select_frames(ds_cfg, {"dataset": "D", "sequence": "s", "strategy": "uniform", "count": 3})]
    assert f == [10, 20, 29]


def test_random_is_seeded(ds_cfg):
    sel = {"dataset": "D", "sequence": "s", "strategy": "random", "count": 4, "seed": 7}
    a = [x.frame for x in select_frames(ds_cfg, sel)]
    assert a == [x.frame for x in select_frames(ds_cfg, sel)] and len(set(a)) == 4


def test_stratified_by_points(ds_cfg):
    f = [x.frame for x in select_frames(ds_cfg, {"dataset": "D", "sequence": "s", "strategy": "stratified_points",
                                                 "count": 4})]
    assert len(f) == 4 and f == sorted(f) and f[0] <= 13 and f[-1] >= 26


def test_include_ctc_and_errors(ds_cfg):
    f = [x.frame for x in select_frames(ds_cfg, {"dataset": "D", "sequence": "s", "strategy": "uniform", "count": 2,
                                                 "include_ctc_frame": True})]
    assert 20 in f
    with pytest.raises(DatasetError):
        select_frames(ds_cfg, {"dataset": "D", "sequence": "s", "strategy": "uniform", "count": 500})


def test_probe_parsing(tmp_path):
    p = tmp_path / "p"
    p.write_text("B outer 100\nB inner 120\nE inner 150\nE outer 200\nB x 300\nE y 310\ngarbage\nB lost 400\n")
    wins, problems = parse_probe_file(str(p))
    d = {w.name: w for w in wins}
    assert d["outer"].t0_ns == 100 and d["inner"].depth == 1 and d["outer"].depth == 0
    assert any("without matching" in x for x in problems) and any("malformed" in x for x in problems)
    assert any("never ended" in x for x in problems)


def test_bd_rate_known_values():
    q = np.array([30, 33, 36, 39, 42.0])
    r = np.array([1, 2, 4, 8, 16.0])
    assert abs(bd_metric(r, q, r, q)["value_pct"]) < 1e-9
    assert abs(bd_metric(r, q, r / 2, q)["value_pct"] + 50) < 1e-9
    assert abs(bd_quality(r, q, r, q + 1)["value_db"] - 1) < 1e-9


def test_bd_refuses_to_extrapolate():
    r = np.array([1, 2, 4, 8.0])
    res = bd_metric(r, [30, 31, 32, 33], r, [40, 41, 42, 43])
    assert np.isnan(res["value_pct"]) and "overlap" in res["reason"]
    res = bd_metric(r[:3], [30, 31, 32], r, [30, 31, 32, 33])
    assert np.isnan(res["value_pct"]) and "points" in res["reason"]
    res = bd_metric(r, [30, 32, 31, 33], r, [30, 31, 32, 33])
    assert np.isnan(res["value_pct"])


def test_bd_energy_non_monotone_cost():
    q = np.array([30, 33, 36, 39.0])
    e1 = np.array([10, 9, 11, 12.0])            # energy need not grow with quality
    r = bd_metric(e1, q, e1 * 1.1, q, require_monotone=False)
    assert abs(r["value_pct"] - 10) < 1e-9
