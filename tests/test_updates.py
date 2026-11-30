"""Tests for the fixes made after the first real runs (smoke test, codec source reading)."""
import os
import subprocess
import sys

import pytest

from ecopcc.codecs.gpcc import GPCC
from ecopcc.datasets.registry import FrameRef
from ecopcc.experiments.store import ResultStore

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
INST = os.path.join(ROOT, "codecs", "instrumentation")


def test_store_reuses_folder_without_measurements(tmp_path):
    ResultStore(str(tmp_path), {"experiment": {"id": "x", "repetitions": 1}})          # attempt 1: stops early
    s = ResultStore(str(tmp_path), {"experiment": {"id": "x", "repetitions": 2}})      # config changed: allowed
    s.append("stages", {"chain_id": "a"})
    with pytest.raises(Exception):                                                     # now it holds data: locked
        ResultStore(str(tmp_path), {"experiment": {"id": "x", "repetitions": 3}})


def test_cli_prints_clean_error_instead_of_traceback(tmp_path):
    cfg = tmp_path / "c.yaml"
    cfg.write_text(f"""
datasets:
  D: {{root: {tmp_path}, sequences: {{s: {{path_pattern: "s_{{frame:04d}}.ply", frame_range: [0, 9]}}}}}}
gpcc: {{operating_points: {{a: {{cfg: x}}}}}}
experiment:
  id: t
  codecs: [gpcc]
  frames: [{{dataset: D, sequence: s, strategy: uniform, count: 3}}]
""")
    r = subprocess.run([sys.executable, "-m", "ecopcc", "select-frames", str(cfg)], capture_output=True, text=True,
                       env=dict(os.environ, PYTHONPATH=os.path.join(ROOT, "src")))
    assert r.returncode == 2 and "ERROR:" in r.stderr and "Traceback" not in r.stderr


def test_gpcc_option_order():
    """Attribute overrides BEFORE -c, general decoder options AFTER -c (verified with real tmc3)."""
    cfg = {"source_dir": "/x", "executable": "{source_dir}/tmc3", "cfg_root": "/cfg",
           "decoder_extra_args": ["--outputBinaryPly=0"]}
    full = {"experiment": {}, "datasets": {}}
    g = GPCC(cfg, full)
    f = FrameRef("D", "s", 1, "/in.ply")
    op = {"cfg": "c/{gpcc_cfg_name}", "extra_args": ["--rahtPredictionEnabled=0"]}
    e = g.encode_plan(f, {"gpcc_cfg_name": "n"}, "o", op, "/in.ply", "/w", "full")
    assert e.cmd.index("--rahtPredictionEnabled=0") < e.cmd.index("-c")
    d = g.decode_plan(f, {"gpcc_cfg_name": "n"}, "o", op, "/w/s.bin", "/w", "full")
    assert d.cmd.index("--outputBinaryPly=0") > d.cmd.index("-c")


@pytest.mark.parametrize("script", ["apply_tmc13_probes.py", "apply_tmc2_probes.py"])
def test_probe_scripts_refuse_unknown_sources(tmp_path, script):
    """On a source tree that is not the pinned release, nothing may be modified."""
    sys.path.insert(0, INST)
    mod = __import__(script[:-3])
    for rel in mod.EDITS:
        p = tmp_path / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("// not the expected source\r\n")
    before = {rel: (tmp_path / rel).read_bytes() for rel in mod.EDITS}
    assert mod.main(str(tmp_path)) == 2
    assert all((tmp_path / rel).read_bytes() == b for rel, b in before.items())


def _src(env, default):
    p = os.path.expanduser(os.environ.get(env, default))
    return p if os.path.isdir(p) else None


@pytest.mark.skipif(not _src("ECOPCC_TMC13_SRC", "~/ecopcc/mpeg-pcc-tmc13"), reason="TMC13 source not present")
def test_tmc13_patch_applies_to_your_source(tmp_path):
    import shutil
    src = _src("ECOPCC_TMC13_SRC", "~/ecopcc/mpeg-pcc-tmc13")
    shutil.copytree(os.path.join(src, "tmc3"), tmp_path / "tmc3")
    sys.path.insert(0, INST)
    import apply_tmc13_probes
    assert apply_tmc13_probes.main(str(tmp_path)) == 0


@pytest.mark.skipif(not _src("ECOPCC_TMC2_SRC", "~/ecopcc/mpeg-pcc-tmc2"), reason="TMC2 source not present")
def test_tmc2_patch_applies_to_your_source(tmp_path):
    import shutil
    src = _src("ECOPCC_TMC2_SRC", "~/ecopcc/mpeg-pcc-tmc2")
    shutil.copytree(os.path.join(src, "source"), tmp_path / "source")
    sys.path.insert(0, INST)
    import apply_tmc2_probes
    assert apply_tmc2_probes.main(str(tmp_path)) == 0
    # line endings preserved: a CRLF file stays CRLF
    enc = (tmp_path / "source/app/PccAppEncoder/PccAppEncoder.cpp").read_bytes()
    orig = open(os.path.join(src, "source/app/PccAppEncoder/PccAppEncoder.cpp"), "rb").read()
    assert (b"\r\n" in enc) == (b"\r\n" in orig)
