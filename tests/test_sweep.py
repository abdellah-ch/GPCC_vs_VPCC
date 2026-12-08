"""V-PCC sweep (experiment 09): fine probes, HM cfg edits, sweep analysis and the combined test."""
import os
import shutil
import sys

import pandas as pd
import pytest
import yaml

from conftest import ROOT

INST = os.path.join(ROOT, "codecs", "instrumentation")
sys.path.insert(0, os.path.join(ROOT, "src"))

from ecopcc.analysis import sweep  # noqa: E402
from ecopcc.pipeline.probe import parse_probe_file  # noqa: E402


def test_probe_paths_record_parents(tmp_path):
    p = tmp_path / "p.txt"
    p.write_text("B a 1\nB a.x 2\nB hm.y 3\nE hm.y 4\nE a.x 5\nB a.z 6\nE a.z 7\nE a 8\n")
    wins, problems = parse_probe_file(str(p))
    assert not problems
    paths = {w.path for w in wins}
    assert paths == {"a", "a/a.x", "a/a.x/hm.y", "a/a.z"}


def test_fine_probe_script_refuses_without_coarse_probes(tmp_path):
    sys.path.insert(0, INST)
    import apply_tmc2_fine_probes as f
    for rel in f.TMC2_EDITS:
        q = tmp_path / rel
        q.parent.mkdir(parents=True, exist_ok=True)
        q.write_text("// not the expected source\n")
    before = {rel: (tmp_path / rel).read_bytes() for rel in f.TMC2_EDITS}
    with pytest.raises(SystemExit):
        f.main(["x", str(tmp_path)])
    assert all((tmp_path / rel).read_bytes() == b for rel, b in before.items())


def test_fine_probe_hm_wrapping_keeps_control_flow(tmp_path):
    sys.path.insert(0, INST)
    import apply_tmc2_fine_probes as f
    hm = tmp_path / f.HM_FILE
    hm.parent.mkdir(parents=True)
    hm.write_text('#include "TEncGOP.h"\nvoid g(){\n  if (x)\n    m_pcLoopFilter->loopFilterPic( pcPic );\n'
                  '        m_pcSliceEncoder->compressSlice   ( pcPic, false, false );\n}\n')
    new, notes = f.patch_hm(str(tmp_path))
    txt = next(iter(new.values()))
    assert '{ ECOPCC_STAGE( "hm.loop_filter" ); m_pcLoopFilter->loopFilterPic( pcPic ); }' in txt
    assert '{ ECOPCC_STAGE( "hm.mode_decision" );' in txt
    assert any("hm.sao" in n and "not found" in n for n in notes)


def _src(default):
    p = os.path.expanduser(os.environ.get("ECOPCC_TMC2_SRC", default))
    return p if os.path.isdir(p) else None


@pytest.mark.skipif(not _src("~/ecopcc/mpeg-pcc-tmc2"), reason="TMC2 source not present")
def test_fine_probes_apply_to_your_source(tmp_path):
    src = _src("~/ecopcc/mpeg-pcc-tmc2")
    shutil.copytree(os.path.join(src, "source"), tmp_path / "source")
    sys.path.insert(0, INST)
    import apply_tmc2_probes
    import apply_tmc2_fine_probes
    assert apply_tmc2_probes.main(str(tmp_path)) == 0
    assert apply_tmc2_fine_probes.main(["x", str(tmp_path)]) == 0
    txt = (tmp_path / "source/lib/PccLibEncoder/source/PCCPatchSegmenter.cpp").read_text()
    for st in ("normals", "refine_segmentation", "adjacency", "patch_extraction"):   # balanced B/E
        assert txt.count(f'ECOPCC_BEGIN( "enc.patch_generation.{st}" )') == 1
        assert txt.count(f'ECOPCC_END( "enc.patch_generation.{st}" )') == 1


def test_vpcc_hm_cfg_edits_are_written_relative_to_cfg_root(mock_env, tmp_path):
    from ecopcc.codecs.vpcc import VPCC
    from ecopcc.core.config import load_config
    from ecopcc.datasets.registry import FrameRef
    d, cfgp = mock_env
    cfg = load_config(cfgp)
    v = VPCC(cfg["vpcc"], cfg)
    seq = cfg["datasets"]["synthetic"]["sequences"]["capsule"]
    op = dict(cfg["vpcc"]["operating_points"]["ai_r3"], hm_cfg_edits={"MaxPartitionDepth": 2})
    f = FrameRef("synthetic", "capsule", 100, "/in.ply")
    e = v.encode_plan(f, seq, "x", op, str(tmp_path / "in.ply"), str(tmp_path / "w"), "full")
    a = [x for x in e.cmd if x.startswith("--geometryConfig=")][0].split("=", 1)[1]
    full = os.path.join(v.cfg_root(), a)
    assert os.path.exists(full) and "MaxPartitionDepth: 2" in open(full).read()
    assert not os.path.isabs(a)


def _mini_sweep(d, cfgp, reps=2):
    cfg = yaml.safe_load(open(cfgp))
    real = yaml.safe_load(open(os.path.join(ROOT, "configs/experiments/09_vpcc_sweep.yaml")).read()
                          .split("results_dir:")[1].split("\n", 1)[1])
    ops = real["vpcc"]["operating_points"]
    keep = {"vswp_base", "vswp_mapCountMinus1_0", "vswp_hm_MaxPartitionDepth_2", "vswp_nnNormalEstimation_32"}
    cfg["vpcc"]["operating_points"].update({k: ops[k] for k in keep})
    cfg["vpcc"]["differential"]["enabled"] = False
    cfg["experiment"].update({"id": "t_sweep", "codecs": ["vpcc"], "operating_points": {"vpcc": sorted(keep)},
                              "repetitions": reps, "sweep_analysis": real["experiment"]["sweep_analysis"],
                              "frames": [{"dataset": "synthetic", "sequence": "capsule", "strategy": "ctc"}]})
    p = os.path.join(d, "sweep.yaml")
    yaml.safe_dump(cfg, open(p, "w"), sort_keys=False)
    return p


def test_sweep_end_to_end_and_combined_config(mock_env, tmp_path):
    """Run a mini sweep on the mock codec (no energy counter here: energy columns are empty, the
    tables, the raw CSV, closure and the plots that need no energy must still be produced)."""
    from ecopcc.core.config import load_config
    from ecopcc.experiments.store import ResultStore
    from ecopcc.pipeline.runner import Benchmark
    from ecopcc.analysis.aggregate import analyze
    d, cfgp = mock_env
    p = _mini_sweep(str(d), cfgp)
    cfg = load_config(p)
    store = ResultStore(str(tmp_path / "res"), cfg)
    out = Benchmark(cfg, store, log=lambda *a: None).run()
    assert out["failed"] == 0
    analyze(store.dir)
    res = sweep.analyze_sweep(store.dir)
    runs = pd.read_csv(os.path.join(store.dir, "tables", "sweep_all_runs.csv"))
    assert len(runs) == 4 * 2 and set(runs["setting"]) == {"base", "mapCountMinus1=0", "hm.MaxPartitionDepth=2",
                                                           "nnNormalEstimation=32"}
    assert any(c.startswith("T:enc.patch_generation/enc.patch_generation.normals") for c in runs.columns)
    dl = res["deltas"]
    # mapCountMinus1=0 in the mock codes coarser geometry: D1 must drop and be visible in the deltas
    row = dl[(dl["parameter"] == "mapCountMinus1") & (~dl["is_base"])].iloc[0]
    assert row["d_d1_psnr_db"] < 0


def test_sweep_ranking_and_acceptability_logic():
    opt = dict(sweep.DEFAULTS)
    pts = pd.DataFrame([
        # base, a value saving 20 % with -0.5 dB (acceptable), a value saving 40 % with -3 dB (not acceptable)
        {"codec": "vpcc", "sequence": "s", "frame_id": "s_1", "operating_point": "b", "n": 3,
         "encode_energy_above_idle_j": 100, "encode_energy_above_idle_j__min": 95, "encode_energy_above_idle_j__max": 105,
         "encode_elapsed_s": 10, "total_bytes": 1000, "d1_psnr": 70, "d2_psnr": 72, "y_psnr": 30},
        {"codec": "vpcc", "sequence": "s", "frame_id": "s_1", "operating_point": "p1", "n": 3,
         "encode_energy_above_idle_j": 80, "encode_energy_above_idle_j__min": 78, "encode_energy_above_idle_j__max": 82,
         "encode_elapsed_s": 8, "total_bytes": 1020, "d1_psnr": 69.5, "d2_psnr": 72, "y_psnr": 30},
        {"codec": "vpcc", "sequence": "s", "frame_id": "s_1", "operating_point": "p2", "n": 3,
         "encode_energy_above_idle_j": 60, "encode_energy_above_idle_j__min": 58, "encode_energy_above_idle_j__max": 62,
         "encode_elapsed_s": 6, "total_bytes": 900, "d1_psnr": 67, "d2_psnr": 70, "y_psnr": 30}])
    sets = pd.DataFrame([
        {"codec": "vpcc", "operating_point": "b", "parameter": "P", "value": "4", "value_raw": 4, "is_base": True},
        {"codec": "vpcc", "operating_point": "p1", "parameter": "P", "value": "2", "value_raw": 2, "is_base": False},
        {"codec": "vpcc", "operating_point": "p2", "parameter": "P", "value": "1", "value_raw": 1, "is_base": False}])
    dl = sweep.deltas(pts, sets, opt)
    rk = sweep.ranking(dl, opt)
    r = rk.iloc[0]
    assert r["best_value"] == "2" and abs(r["energy_saved_pct"] - 20) < 1e-9
    assert bool(r["significant_all_sequences"]) and abs(r["j_saved_per_db_lost"] - 40) < 1e-9
    assert abs(r["max_saving_any_value_pct"] - 40) < 1e-9 and r["max_saving_value"] == "1"


def test_value_order_and_leaf_energies():
    assert sweep.value_order(["8", "off", "2", "16"]) == ["off", "2", "8", "16"]
    runs = pd.DataFrame({"encode_energy_above_idle_j": [100.0],
                         "E:enc.a": [60.0], "E:enc.a/enc.a.x": [40.0], "E:enc.a/enc.a.y": [15.0], "E:enc.b": [30.0]})
    lv = sweep.leaf_energies(runs).iloc[0]
    assert lv["enc.a/(other)"] == 5 and lv["enc.(outside probes)"] == 10
    assert abs(lv.sum() - 100) < 1e-9          # leaves add up to the process energy
