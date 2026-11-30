"""V-PCC via TMC2 (PccAppEncoder / PccAppDecoder).

TMC2 codes a SEQUENCE: it reads `uncompressedDataFolder` + `uncompressedDataPath`
(a printf pattern with %04d) for frames startFrameNumber .. startFrameNumber+frameCount-1,
turns each frame into 2D patches packed into occupancy / geometry / attribute
images, and compresses those with an HEVC encoder (HM, linked into TMC2).

Configuration = an ordered list of cfg files (common, condition, sequence, rate),
"parameters set in one configuration file override the same parameter in earlier
files" (TMC2 README), followed by command-line overrides.

Two frame modes:
  per_frame   frameCount=1 for each selected frame (all-intra). Comparable with
              G-PCC, which codes each frame independently. DEFAULT.
  sequence    frameCount=N contiguous frames (e.g. random access). Uses temporal
              prediction; compare only with care (see docs/methodology.md).

The prepared input file is exposed to TMC2 through a per-job staging folder with
a symlink named <sequence>_%04d.ply, so G-PCC and V-PCC read the SAME bytes.
"""
from __future__ import annotations

import glob
import os

from .base import Codec, DecodePlan, EncodePlan, fmt


class VPCC(Codec):
    key = "vpcc"

    def _p(self, s):
        return fmt(s, source_dir=self.source_dir, cfg_root=self.cfg_root())

    def cfg_root(self) -> str:
        return fmt(self.cfg.get("cfg_root", "{source_dir}/cfg"), source_dir=self.source_dir)

    def binaries(self):
        return [self._p(self.cfg["encoder"]), self._p(self.cfg["decoder"])]

    def _cfg_list(self, seq: dict, op: dict) -> list[str]:
        if not seq.get("vpcc_sequence_cfg"):
            raise ValueError("datasets.yaml: sequence needs 'vpcc_sequence_cfg' for V-PCC")
        files = [self.cfg["common_cfg"], op["condition"], seq["vpcc_sequence_cfg"]]
        if op.get("rate"):
            files.append(op["rate"])
        return [os.path.join(self.cfg_root(), f) for f in files]

    def required_files(self, frame, seq, op_name, op):
        req = self._cfg_list(seq, op)
        for a in list(self.cfg.get("decoder_extra_args") or []):
            if "=" in a and a.endswith(".cfg"):
                req.append(self._p(a.split("=", 1)[1]))
        return req

    def encode_plan(self, frame, seq, op_name, op, input_ply, workdir, variant):
        stage = os.path.join(workdir, "input")
        os.makedirs(stage, exist_ok=True)
        inputs = input_ply if isinstance(input_ply, list) else [input_ply]
        for i, src in enumerate(inputs):
            link = os.path.join(stage, f"{frame.sequence}_{frame.frame + i:04d}.ply")
            if os.path.lexists(link):
                os.remove(link)
            os.symlink(os.path.abspath(src), link)
        bit = os.path.join(workdir, "stream.bin")
        cmd = [self._p(self.cfg["encoder"]), f"--configurationFolder={self.cfg_root()}/"]
        cmd += [f"--config={c}" for c in self._cfg_list(seq, op)]
        cmd += [f"--uncompressedDataFolder={stage}/",
                f"--uncompressedDataPath={frame.sequence}_%04d.ply",
                f"--startFrameNumber={frame.frame}",
                f"--frameCount={int(op.get('frame_count', 1))}",
                f"--compressedStreamPath={bit}"]
        if self.cfg.get("threads") is not None:
            cmd.append(f"--nbThread={int(self.cfg['threads'])}")
        cmd += [self._p(a) for a in (self.cfg.get("encoder_extra_args") or [])]
        cmd += [self._p(a) for a in (op.get("extra_args") or [])]
        if variant == "geometry_only":
            cmd += [self._p(a) for a in ((self.cfg.get("differential") or {}).get("geometry_only_encoder_args") or [])]
        return EncodePlan(cmd, bit, workdir)

    def decode_plan(self, frame, seq, op_name, op, bitstream, workdir, variant):
        outdir = os.path.join(workdir, "decoded")
        os.makedirs(outdir, exist_ok=True)
        cmd = [self._p(self.cfg["decoder"]), f"--compressedStreamPath={bitstream}",
               f"--reconstructedDataPath={outdir}/dec_%04d.ply",
               f"--startFrameNumber={frame.frame}"]
        if self.cfg.get("threads") is not None:
            cmd.append(f"--nbThread={int(self.cfg['threads'])}")
        cmd += [self._p(a) for a in (self.cfg.get("decoder_extra_args") or [])]
        return DecodePlan(cmd, os.path.join(outdir, "dec_*.ply"), workdir)


def find_decoded(pattern: str) -> list[str]:
    return sorted(glob.glob(pattern))
