import os

import pytest
import yaml

from ecopcc.core.config import ConfigError, config_hash, load_config, require_valid, validate_benchmark

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def test_shipped_configs_are_valid():
    for f in ["configs/benchmark.yaml"] + [os.path.join("configs/experiments", x)
                                           for x in os.listdir(os.path.join(ROOT, "configs/experiments"))]:
        cfg = load_config(os.path.join(ROOT, f))
        assert validate_benchmark(cfg) == [], f


def test_include_and_override(tmp_path):
    (tmp_path / "a.yaml").write_text("x: {a: 1, b: 2}\nlst: [1]\n")
    (tmp_path / "b.yaml").write_text("include: [a.yaml]\nx: {b: 3}\n")
    c = load_config(tmp_path / "b.yaml")
    assert c["x"] == {"a": 1, "b": 3} and c["lst"] == [1]


def test_include_cycle(tmp_path):
    (tmp_path / "a.yaml").write_text("include: [b.yaml]\n")
    (tmp_path / "b.yaml").write_text("include: [a.yaml]\n")
    with pytest.raises(ConfigError):
        load_config(tmp_path / "a.yaml")


def test_validation_reports_problems():
    cfg = load_config(os.path.join(ROOT, "configs/benchmark.yaml"))
    cfg["experiment"]["codecs"] = ["gpcc", "draco"]
    cfg["experiment"]["repetitions"] = 0
    cfg["experiment"]["frames"].append({"dataset": "nope", "sequence": "x"})
    cfg["experiment"]["operating_points"]["gpcc"].append("does_not_exist")
    probs = validate_benchmark(cfg)
    joined = "\n".join(probs)
    assert "draco" in joined and "repetitions" in joined and "nope" in joined and "does_not_exist" in joined
    with pytest.raises(ConfigError):
        require_valid(cfg)


def test_config_hash_ignores_private_keys():
    a = {"experiment": {"id": "x"}, "_sources": ["a"]}
    b = {"experiment": {"id": "x"}, "_sources": ["b"]}
    assert config_hash(a) == config_hash(b)
    assert config_hash(a) != config_hash({"experiment": {"id": "y"}})
