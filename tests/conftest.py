import os
import subprocess
import sys

import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "src"))


@pytest.fixture
def mock_env(tmp_path):
    """A complete mock environment (synthetic data + mock codecs), energy disabled by default."""
    d = tmp_path / "env"
    subprocess.run([sys.executable, os.path.join(ROOT, "tests", "mocks", "setup_selftest.py"), str(d),
                    "--frames", "2", "--points", "3000", "--reps", "2"], check=True, capture_output=True)
    import yaml
    cfg_path = d / "selftest.yaml"
    cfg = yaml.safe_load(open(cfg_path))
    cfg["energy"]["backend"] = "none"
    cfg["energy"]["idle_baseline_s"] = 0
    cfg["experiment"]["cooldown_s"] = 0
    cfg["experiment"]["noop_repetitions"] = 1
    yaml.safe_dump(cfg, open(cfg_path, "w"), sort_keys=False)
    return d, cfg_path
