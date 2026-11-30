"""G-PCC via TMC13 (`tmc3`).

Command templates are those of the existing ~/ecopcc scripts (technical log, s.7):

  encode: tmc3 [overrides...] -c <cfg>/encoder.cfg --uncompressedDataPath=<in> --compressedStreamPath=<out>
  decode: tmc3 -c <cfg>/decoder.cfg --compressedStreamPath=<in> --reconstructedDataPath=<out>

Option order (verified with tmc3 release-v23.0-rc2): options are read left to right and a
later value wins, EXCEPT attribute options: encoder.cfg ends with `attribute: color`, which
closes that attribute's settings, so an attribute option placed after `-c` is ignored (the
first colour sweep, technical log s.9). Hence: attribute/encoder overrides (extra_args) go
BEFORE -c; general decoder options (decoder_extra_args, e.g. --outputBinaryPly=0) go AFTER -c. The config folders are the ones
produced by TMC13's cfg/gen-cfg.sh; `{gpcc_cfg_name}` comes from datasets.yaml
(e.g. longdress_vox10_1300). Frames other than the CTC frame of a sequence reuse
that sequence's CTC configuration (same content type and bit depth).
"""
from __future__ import annotations

import os

from .base import Codec, DecodePlan, EncodePlan, fmt


class GPCC(Codec):
    key = "gpcc"

    def exe(self) -> str:
        return fmt(self.cfg["executable"], source_dir=self.source_dir)

    def binaries(self) -> list[str]:
        return [self.exe()]

    def _cfg_dir(self, seq: dict, op: dict) -> str:
        name = seq.get("gpcc_cfg_name")
        if not name:
            raise ValueError("datasets.yaml: sequence needs 'gpcc_cfg_name' for G-PCC")
        root = fmt(self.cfg.get("cfg_root", "{source_dir}/cfg"), source_dir=self.source_dir)
        return os.path.join(root, fmt(op["cfg"], gpcc_cfg_name=name))

    def required_files(self, frame, seq, op_name, op):
        d = self._cfg_dir(seq, op)
        return [os.path.join(d, "encoder.cfg"), os.path.join(d, "decoder.cfg")]

    def encode_plan(self, frame, seq, op_name, op, input_ply, workdir, variant):
        d = self._cfg_dir(seq, op)
        if isinstance(input_ply, list):
            if len(input_ply) != 1:
                raise ValueError("G-PCC operating points code one frame per run")
            input_ply = input_ply[0]
        bit = os.path.join(workdir, "stream.bin")
        overrides = list(op.get("extra_args") or [])
        if variant == "geometry_only":
            overrides += list((self.cfg.get("differential") or {}).get("geometry_only_encoder_args") or [])
        enc_cfg = os.path.join(d, "encoder.cfg")
        if op.get("cfg_edits"):
            enc_cfg = edit_cfg(enc_cfg, op["cfg_edits"], os.path.join(workdir, "encoder_edited.cfg"))
        cmd = [self.exe(), *overrides, "-c", enc_cfg,
               f"--uncompressedDataPath={input_ply}", f"--compressedStreamPath={bit}"]
        return EncodePlan(cmd, bit, workdir)

    def decode_plan(self, frame, seq, op_name, op, bitstream, workdir, variant):
        d = self._cfg_dir(seq, op)
        out = os.path.join(workdir, "decoded.ply")
        # general decoder options go AFTER -c so that they override decoder.cfg (later wins)
        dargs = list(self.cfg.get("decoder_extra_args") or []) + list(op.get("extra_decoder_args") or [])
        cmd = [self.exe(), "-c", os.path.join(d, "decoder.cfg"),
               f"--compressedStreamPath={bitstream}", f"--reconstructedDataPath={out}", *dargs]
        return DecodePlan(cmd, out, workdir)

def edit_cfg(src: str, edits: dict, dst: str) -> str:
    """Copy a TMC13 encoder.cfg with some `key: value` lines changed (sensitivity sweeps).

    Editing the file is used instead of command-line overrides because the option order of
    tmc3 makes overrides unreliable (see module docstring). Every key must appear exactly once
    in the file; otherwise the run stops with an error instead of silently using the CTC value."""
    import re
    if not os.path.isfile(src):
        raise FileNotFoundError(src)
    text = open(src).read()
    for key, val in edits.items():
        pat = re.compile(rf"^(\s*){re.escape(str(key))}\s*:.*$", re.M)
        n = len(pat.findall(text))
        if n != 1:
            raise ValueError(f"cfg_edits: '{key}' found {n} times in {src} (must be exactly once)")
        text = pat.sub(lambda m: f"{m.group(1)}{key}: {val}", text)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with open(dst, "w") as f:
        f.write(text)
    return dst
