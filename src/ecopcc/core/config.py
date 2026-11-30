"""Configuration loading and validation.

A benchmark configuration (configs/benchmark.yaml or configs/experiments/*.yaml)
may `include:` other YAML files (datasets, codecs, energy). Later keys override
earlier ones (deep merge). Paths may use `~`, environment variables, and the
placeholder `${ECOPCC_HOME}` (the project root).
"""
from __future__ import annotations

import copy
import json
import os
import re
from pathlib import Path
from typing import Any

import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[3]


class ConfigError(ValueError):
    """Raised with a list of human-readable problems."""

    def __init__(self, problems: list[str]):
        self.problems = problems
        super().__init__("Invalid configuration:\n  - " + "\n  - ".join(problems))


def deep_merge(base: dict, over: dict) -> dict:
    out = copy.deepcopy(base)
    for k, v in (over or {}).items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = deep_merge(out[k], v)
        else:
            out[k] = copy.deepcopy(v)
    return out


_VAR = re.compile(r"\$\{([A-Za-z_][A-Za-z0-9_]*)\}")


def expand_path(p: str | None) -> str | None:
    if p is None:
        return None
    s = str(p)
    env = dict(os.environ)
    env.setdefault("ECOPCC_HOME", str(PROJECT_ROOT))
    s = _VAR.sub(lambda m: env.get(m.group(1), m.group(0)), s)
    return os.path.expanduser(os.path.expandvars(s))


def load_yaml(path: str | Path) -> dict:
    with open(path) as f:
        data = yaml.safe_load(f) or {}
    if not isinstance(data, dict):
        raise ConfigError([f"{path}: top level must be a mapping"])
    return data


def load_config(path: str | Path, _seen: set | None = None) -> dict:
    """Load a YAML file, resolving `include:` (relative to the including file)."""
    path = Path(path).resolve()
    _seen = _seen or set()
    if path in _seen:
        raise ConfigError([f"include cycle at {path}"])
    _seen.add(path)
    data = load_yaml(path)
    merged: dict = {}
    for inc in data.pop("include", []) or []:
        ip = Path(expand_path(inc))
        if not ip.is_absolute():
            ip = path.parent / ip
        merged = deep_merge(merged, load_config(ip, _seen))
    merged = deep_merge(merged, data)
    merged.setdefault("_sources", [])
    merged["_sources"] = list(merged["_sources"]) + [str(path)]
    return merged


def config_hash(cfg: dict) -> str:
    import hashlib
    clean = {k: v for k, v in cfg.items() if not k.startswith("_")}
    return hashlib.sha256(json.dumps(clean, sort_keys=True, default=str).encode()).hexdigest()[:16]


# --------------------------------------------------------------------------- validation
_KNOWN_CODECS = {"gpcc", "vpcc"}
_KNOWN_STRATEGIES = {"explicit", "ctc", "uniform", "random", "stratified_points", "contiguous"}


def validate_benchmark(cfg: dict) -> list[str]:
    """Return a list of problems (empty = valid). Does not touch the filesystem."""
    p: list[str] = []
    exp = cfg.get("experiment")
    if not isinstance(exp, dict):
        p.append("missing 'experiment' section")
        return p
    if not re.fullmatch(r"[A-Za-z0-9_.-]+", str(exp.get("id", ""))):
        p.append("experiment.id must be non-empty and contain only letters, digits, _ . -")
    codecs = exp.get("codecs") or []
    if not codecs:
        p.append("experiment.codecs is empty")
    for c in codecs:
        if c not in _KNOWN_CODECS:
            p.append(f"unknown codec '{c}' (known: {sorted(_KNOWN_CODECS)})")
        elif c not in cfg:
            p.append(f"codec '{c}' selected but no '{c}:' section (include configs/{c}.yaml)")
    reps = exp.get("repetitions", 1)
    if not isinstance(reps, int) or reps < 1:
        p.append("experiment.repetitions must be an integer >= 1")
    datasets = cfg.get("datasets") or {}
    sel = exp.get("frames") or []
    if not sel:
        p.append("experiment.frames is empty: list at least one frame selection")
    for i, s in enumerate(sel):
        where = f"experiment.frames[{i}]"
        ds, seq = s.get("dataset"), s.get("sequence")
        if ds not in datasets:
            p.append(f"{where}: dataset '{ds}' not defined in datasets")
            continue
        if seq not in (datasets[ds].get("sequences") or {}):
            p.append(f"{where}: sequence '{seq}' not defined in dataset '{ds}'")
        st = s.get("strategy", "explicit")
        if st not in _KNOWN_STRATEGIES:
            p.append(f"{where}: unknown strategy '{st}'")
        if st == "explicit" and not s.get("frames"):
            p.append(f"{where}: strategy 'explicit' needs 'frames: [...]'")
        if st in ("uniform", "random", "stratified_points") and not s.get("count"):
            p.append(f"{where}: strategy '{st}' needs 'count'")
    for c in codecs:
        ops = (cfg.get(c) or {}).get("operating_points") or {}
        wanted = (exp.get("operating_points") or {}).get(c)
        if wanted:
            for op in wanted:
                if op not in ops:
                    p.append(f"{c}: operating point '{op}' not defined in {c}.operating_points")
        elif not ops:
            p.append(f"{c}: no operating_points defined")
    en = cfg.get("energy") or {}
    if en.get("backend", "auto") not in ("auto", "powercap", "perf", "hwmon", "battery", "external_csv", "none"):
        p.append(f"energy.backend '{en.get('backend')}' unknown")
    return p


def require_valid(cfg: dict) -> dict:
    probs = validate_benchmark(cfg)
    if probs:
        raise ConfigError(probs)
    return cfg
