"""Common codec interface used by the pipeline."""
from __future__ import annotations

import os
import re
from dataclasses import dataclass, field

from ..core.config import expand_path
from ..core.proc import run_capture
from ..datasets.registry import FrameRef


@dataclass
class EncodePlan:
    cmd: list[str]
    bitstream: str
    workdir: str
    env: dict = field(default_factory=dict)
    notes: list[str] = field(default_factory=list)


@dataclass
class DecodePlan:
    cmd: list[str]
    decoded_glob: str          # where to find the reconstructed PLY after decoding
    workdir: str
    env: dict = field(default_factory=dict)


class CodecError(RuntimeError):
    pass


def fmt(s: str, **kw) -> str:
    """str.format that leaves unknown {placeholders} untouched."""
    class D(dict):
        def __missing__(self, k):
            return "{" + k + "}"
    return expand_path(str(s).format_map(D(**kw)))


class Codec:
    key = "base"

    def __init__(self, cfg: dict, full_cfg: dict):
        self.cfg = cfg
        self.full = full_cfg
        self.source_dir = expand_path(cfg.get("source_dir", ""))

    # -- identity -----------------------------------------------------------
    def version(self) -> dict:
        v = {"implementation": self.cfg.get("implementation"), "declared_version": self.cfg.get("version")}
        if self.source_dir and os.path.isdir(os.path.join(self.source_dir, ".git")):
            _, c = run_capture(["git", "-C", self.source_dir, "rev-parse", "HEAD"])
            _, d = run_capture(["git", "-C", self.source_dir, "describe", "--tags", "--always", "--dirty"])
            v["git_commit"], v["git_describe"] = c.strip(), d.strip()
        return v

    def version_label(self) -> str:
        v = self.version()
        return v.get("git_describe") or v.get("declared_version") or "unknown"

    # -- operating points ---------------------------------------------------
    def operating_points(self) -> dict:
        ops = self.cfg.get("operating_points") or {}
        wanted = (self.full["experiment"].get("operating_points") or {}).get(self.key)
        if wanted:
            return {k: ops[k] for k in wanted}
        return {k: v for k, v in ops.items() if v.get("enabled", True)}

    def applicable(self, frame: FrameRef) -> tuple[bool, str]:
        ds = self.full["datasets"][frame.dataset]
        allowed = ds.get("codecs")
        if allowed is not None and self.key not in allowed:
            return False, f"{self.key} disabled for dataset {frame.dataset} (datasets.yaml 'codecs')"
        return True, ""

    # -- to implement ------------------------------------------------------
    def binaries(self) -> list[str]:
        raise NotImplementedError

    def encode_plan(self, frame: FrameRef, seq: dict, op_name: str, op: dict, input_ply: str,
                    workdir: str, variant: str) -> EncodePlan:
        raise NotImplementedError

    def decode_plan(self, frame: FrameRef, seq: dict, op_name: str, op: dict, bitstream: str,
                    workdir: str, variant: str) -> DecodePlan:
        raise NotImplementedError

    def variants(self) -> list[str]:
        v = ["full"]
        if (self.cfg.get("differential") or {}).get("enabled"):
            v.append("geometry_only")
        return v

    def required_files(self, frame: FrameRef, seq: dict, op_name: str, op: dict) -> list[str]:
        return []

    # -- log parsing --------------------------------------------------------
    def parse_log(self, log_path: str, which: str) -> dict:
        """Apply the regexes of <codec>.log_patterns.<which> (encode/decode) to a log."""
        pats = (self.cfg.get("log_patterns") or {}).get(which) or {}
        try:
            txt = open(log_path, errors="replace").read()
        except OSError:
            return {}
        out = {}
        for k, rx in pats.items():
            vals = re.findall(rx, txt, flags=re.M)
            if vals:
                # several frames/attributes: sum sizes and times
                nums = [float(v if isinstance(v, str) else v[0]) for v in vals]
                out[k] = sum(nums) if k.endswith(("_bytes", "_s")) else nums[-1]
        return out
