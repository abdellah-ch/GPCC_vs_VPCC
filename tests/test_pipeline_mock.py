"""Integration tests on MOCK codecs (always runnable) + real-codec checks (skipped if absent)."""
import json
import os
import shutil
import subprocess
import sys

import pandas as pd
import pytest
import yaml

from ecopcc.codecs.options import unknown_options
from ecopcc.core.config import load_config
from ecopcc.experiments.store import ResultStore, StoreError
from ecopcc.pipeline.runner import Benchmark, validate_environment

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def test_validate_env_and_option_check(mock_env):
    d, cfgp = mock_env
    cfg = load_config(cfgp)
    rep = validate_environment(cfg)
    assert rep["errors"] == [], rep["errors"]
    tmc3 = str(d / "mpeg-pcc-tmc13" / "build" / "tmc3" / "tmc3")
    assert unknown_options(tmc3, [tmc3, "--qp=1", "--notAnOption=2"]) == ["notAnOption"]
    cfg["gpcc"]["operating_points"]["lossygeom_raht_r01"]["extra_args"] = ["--invented=1"]
    rep = validate_environment(cfg)
    assert any("invented" in e for e in rep["errors"])


def test_full_run_store_and_analysis(mock_env, tmp_path):
    d, cfgp = mock_env
    cfg = load_config(cfgp)
    cfg["experiment"]["operating_points"] = {"gpcc": ["lossygeom_raht_r02", "lossygeom_raht_r05", "lossless"],
                                             "vpcc": ["ai_r1", "ai_r4"]}
    cfg["gpcc"]["differential"]["enabled"] = False
    cfg["vpcc"]["differential"]["enabled"] = False
    store = ResultStore(str(tmp_path / "res"), cfg)
    out = Benchmark(cfg, store, log=lambda *a: None).run()
    # 2 sequences x 2 frames x (3 G-PCC + 2 V-PCC operating points) x 2 repetitions
    assert out["failed"] == 0 and out["ok"] == 4 * 5 * 2
    chains = store.read("chains")
    assert all(c["status"] == "ok" for c in chains)
    # same input bytes for both codecs: prepared sha identical per frame
    by_frame = {}
    for c in chains:
        by_frame.setdefault(c["frame_id"], set()).add(c["prepared_sha256"])
    assert all(len(v) == 1 for v in by_frame.values())
    # energy disabled -> recorded as unavailable, never invented
    st = store.read("stages")
    assert st and all(r["energy_domain"] == "unavailable" and r["energy_j"] is None for r in st)
    # lossless chain decodes bit-exactly in the mock
    ll = [c for c in chains if c["operating_point"] == "lossless"]
    assert ll and all(c["own_lossless_exact"] for c in ll)
    # analysis writes CSVs with traceable chain ids
    from ecopcc.analysis.aggregate import analyze
    res = analyze(store.dir)
    for f in ("chains_wide.csv", "frame_summary.csv", "sequence_summary.csv", "stage_summary.csv"):
        assert os.path.getsize(os.path.join(store.dir, "tables", f)) > 0
    fs = pd.read_csv(os.path.join(store.dir, "tables", "frame_summary.csv"))
    assert fs["chain_ids"].str.contains("|", regex=False).all()
    assert set(fs["codec"]) == {"gpcc", "vpcc"}
    # resume: nothing re-run
    out2 = Benchmark(cfg, ResultStore(str(tmp_path / "res"), cfg), log=lambda *a: None).run()
    assert out2["ok"] == 0 and out2["skipped_already_done"] == len(chains)


def test_failure_is_recorded_and_others_continue(mock_env, tmp_path):
    d, cfgp = mock_env
    cfg = load_config(cfgp)
    cfg["gpcc"]["operating_points"]["broken"] = {"cfg": "octree-raht/lossy-geom-lossy-attrs/{gpcc_cfg_name}/r01",
                                                 "extra_args": ["--qp=not_an_int"], "kind": "lossy"}
    cfg["experiment"]["codecs"] = ["gpcc"]
    cfg["experiment"]["operating_points"] = {"gpcc": ["broken", "lossygeom_raht_r03"]}
    cfg["experiment"]["repetitions"] = 1
    cfg["experiment"]["warmup_chains_per_codec"] = 0
    cfg["gpcc"]["differential"]["enabled"] = False
    store = ResultStore(str(tmp_path / "res"), cfg)
    out = Benchmark(cfg, store, log=lambda *a: None).run()
    assert out["failed"] == 4 and out["ok"] == 4
    fl = store.read("failures")
    assert len(fl) == 4 and all("encoder failed" in f["error"] for f in fl)


def test_store_refuses_to_mix_configs(tmp_path):
    cfg = {"experiment": {"id": "x", "repetitions": 1}}
    ResultStore(str(tmp_path), cfg).append("stages", {"chain_id": "a"})     # holds a measurement
    with pytest.raises(StoreError):
        ResultStore(str(tmp_path), {"experiment": {"id": "x", "repetitions": 2}})
    s = ResultStore(str(tmp_path), {"experiment": {"id": "x", "repetitions": 2}}, new_id=True)
    assert s.dir != os.path.join(str(tmp_path), "x")


def test_store_ignores_truncated_line(tmp_path):
    s = ResultStore(str(tmp_path), {"experiment": {"id": "y"}})
    s.append("chains", {"chain_id": "a", "status": "ok"})
    with open(s.path("raw", "chains.jsonl"), "a") as f:
        f.write('{"chain_id": "b", "sta')
    assert s.done_chains() == {"a"}


def test_probe_header_compiles(tmp_path):
    if not shutil.which("g++"):
        pytest.skip("g++ not available")
    src = tmp_path / "t.cpp"
    src.write_text('#include "%s"\nint main(){ECOPCC_STAGE("a");return 0;}\n' %
                   os.path.join(ROOT, "codecs", "instrumentation", "ecopcc_probe.h"))
    subprocess.run(["g++", "-std=c++11", "-pthread", str(src), "-o", str(tmp_path / "t")], check=True)
    env = dict(os.environ, ECOPCC_PROBE_FILE=str(tmp_path / "p"))
    subprocess.run([str(tmp_path / "t")], check=True, env=env)
    lines = (tmp_path / "p").read_text().split()
    assert lines[0] == "B" and lines[1] == "a" and lines[3] == "E"


# ------------------------------------------------------------------ real codecs (skipped if absent)
def _real(path):
    p = os.path.expanduser(path)
    return p if os.path.isfile(p) and os.access(p, os.X_OK) else None


@pytest.mark.skipif(not _real(os.environ.get("ECOPCC_TMC3", "~/ecopcc/mpeg-pcc-tmc13/build/tmc3/tmc3")),
                    reason="real tmc3 not installed")
def test_real_tmc3_accepts_configured_options():
    exe = _real(os.environ.get("ECOPCC_TMC3", "~/ecopcc/mpeg-pcc-tmc13/build/tmc3/tmc3"))
    cmd = [exe, "--uncompressedDataPath=a", "--compressedStreamPath=b", "--reconstructedDataPath=c",
           "--rahtPredictionEnabled=0", "--disableAttributeCoding=1"]
    assert unknown_options(exe, cmd) == []


@pytest.mark.skipif(not _real(os.environ.get("ECOPCC_TMC2_ENC", "~/ecopcc/mpeg-pcc-tmc2/bin/PccAppEncoder")),
                    reason="real TMC2 not installed")
def test_real_tmc2_accepts_configured_options():
    exe = _real(os.environ.get("ECOPCC_TMC2_ENC", "~/ecopcc/mpeg-pcc-tmc2/bin/PccAppEncoder"))
    cmd = [exe, "--configurationFolder=a", "--config=b", "--uncompressedDataFolder=c", "--uncompressedDataPath=d",
           "--startFrameNumber=1", "--frameCount=1", "--compressedStreamPath=e", "--nbThread=1"]
    assert unknown_options(exe, cmd) == []


def test_run_refuses_without_readable_energy_counter(mock_env, tmp_path):
    """Regression: after a reboot RAPL is root-only again; a run must not silently go time-only."""
    d, cfgp = mock_env
    cfg = load_config(cfgp)
    cfg["energy"]["backend"] = "auto"
    cfg["energy"]["powercap_root"] = str(tmp_path / "no_powercap")
    cfg["energy"]["hwmon_root"] = str(tmp_path / "no_hwmon")
    rep = validate_environment(cfg)
    assert any("no readable energy counter" in e for e in rep["errors"])
    cfg["energy"]["require_energy"] = False
    rep = validate_environment(cfg)
    assert not any("no readable energy counter" in e for e in rep["errors"])
    assert any("no readable energy counter" in w for w in rep["warnings"])


def test_analysis_tolerates_repeated_chain_records(mock_env, tmp_path):
    """Regression: an interrupted chain that is re-run leaves duplicate records; analysis must not crash."""
    d, cfgp = mock_env
    cfg = load_config(cfgp)
    cfg["experiment"]["operating_points"] = {"gpcc": ["lossygeom_raht_r02"], "vpcc": ["ai_r1"]}
    cfg["gpcc"]["differential"]["enabled"] = False
    cfg["vpcc"]["differential"]["enabled"] = False
    store = ResultStore(str(tmp_path / "res"), cfg)
    Benchmark(cfg, store, log=lambda *a: None).run()
    raw = os.path.join(store.dir, "raw")
    for name in ("chains", "stages"):
        p = os.path.join(raw, name + ".jsonl")
        lines = open(p).read().splitlines()
        cid = json.loads(lines[0])["chain_id"]
        again = [ln for ln in lines if json.loads(ln)["chain_id"] == cid]
        with open(p, "a") as f:
            f.write("\n".join(again) + "\n")
    from ecopcc.analysis.aggregate import analyze
    res = analyze(store.dir)
    assert not res["wide"].empty and not res["wide"]["chain_id"].duplicated().any()


def test_sensitivity_sweep_cfg_edits_and_analysis(mock_env, tmp_path):
    """Experiment 08 mechanics: G-PCC cfg_edits really change the coded parameter; V-PCC sweeps via
    extra_args; the sensitivity analysis lines the points up per parameter."""
    d, cfgp = mock_env
    cfg = load_config(cfgp)
    base = cfg["gpcc"]["operating_points"]["lossygeom_raht_r04"]["cfg"]
    g = cfg["gpcc"]["operating_points"]
    g["s_base"] = {"cfg": base, "kind": "lossy", "family": "gsens",
                   "cfg_edits": {"positionQuantizationScale": 0.75, "qp": 34},
                   "sweeps": {"positionQuantizationScale": 0.75, "qp": 34}}
    g["s_pqs_low"] = {"cfg": base, "kind": "lossy", "family": "gsens",
                      "cfg_edits": {"positionQuantizationScale": 0.25}, "sweeps": {"positionQuantizationScale": 0.25}}
    g["s_qp_hi"] = {"cfg": base, "kind": "lossy", "family": "gsens", "cfg_edits": {"qp": 46}, "sweeps": {"qp": 46}}
    g["s_bad"] = {"cfg": base, "kind": "lossy", "cfg_edits": {"notAKey": 1}}
    v = cfg["vpcc"]["operating_points"]
    vb = dict(v["ai_r3"])
    v["v_base"] = {**vb, "family": "vsens", "extra_args": [], "sweeps": {"geometryQP": 24, "attributeQP": 32}}
    v["v_gqp_32"] = {**vb, "family": "vsens", "extra_args": ["--geometryQP=32"], "sweeps": {"geometryQP": 32}}
    for c in ("gpcc", "vpcc"):
        cfg[c]["differential"]["enabled"] = False
    # an edit of a key that is not in encoder.cfg is reported by validation, not silently ignored
    cfg["experiment"]["operating_points"] = {"gpcc": ["s_bad"], "vpcc": []}
    rep = validate_environment(cfg)
    assert any("notAKey" in e for e in rep["errors"])
    cfg["experiment"]["operating_points"] = {"gpcc": ["s_base", "s_pqs_low", "s_qp_hi"], "vpcc": ["v_base", "v_gqp_32"]}
    store = ResultStore(str(tmp_path / "res"), cfg)
    out = Benchmark(cfg, store, log=lambda *a: None).run()
    assert out["failed"] == 0
    from ecopcc.analysis.aggregate import analyze
    from ecopcc.analysis.sensitivity import analyze_sensitivity, sensitivity_markdown
    analyze(store.dir)
    sres = analyze_sensitivity(store.dir)
    pf = sres["per_frame"]
    assert set(pf["parameter"]) == {"positionQuantizationScale", "qp", "geometryQP"}
    pts = sres["points"]
    low = pts[(pts["operating_point"] == "s_pqs_low")]["bpp_total"].median()
    hi = pts[(pts["operating_point"] == "s_base") & (pts["parameter"] == "positionQuantizationScale")]["bpp_total"].median()
    assert low < hi, "cfg_edits must change the coded position scale"
    assert isinstance(sensitivity_markdown(sres), str)
