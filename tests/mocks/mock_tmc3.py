#!/usr/bin/env python3
"""MOCK of TMC13's `tmc3` used ONLY for tests and the synthetic self-test.

It accepts the same command-line shape as the real tool
(`tmc3 [--overrides] -c cfg --uncompressedDataPath=.. --compressedStreamPath=..`),
writes a real compressed file (zlib of quantised data) so sizes vary with the
operating point, emits ecopcc probe markers, prints log lines in the TMC13
format that the parser expects, and writes the decoded PLY with the colour order
green, blue, red like the real decoder. Its numbers say NOTHING about G-PCC.
"""
import os
import struct
import sys
import time
import zlib

sys.path.insert(0, os.path.join(os.path.dirname(os.path.realpath(__file__)), "..", "..", "src"))
import numpy as np  # noqa: E402

from ecopcc.datasets.ply import read_ply  # noqa: E402
from ecopcc.pipeline.probe import probe  # noqa: E402

OPTIONS = ["help", "mode", "config", "uncompressedDataPath", "compressedStreamPath", "reconstructedDataPath",
           "positionQuantizationScale", "qp", "transformType", "rahtPredictionEnabled", "disableAttributeCoding",
           "mergeDuplicatedPoints", "convertPlyColourspace", "outputBinaryPly"]


def parse(argv):
    opts, i = {}, 0
    while i < len(argv):
        a = argv[i]
        if a == "-c":
            for line in open(argv[i + 1]):
                line = line.split("#")[0].strip()
                if ":" in line:
                    k, v = line.split(":", 1)
                    opts.setdefault(k.strip(), v.strip())   # cfg must NOT override earlier CLI overrides
            i += 2
            continue
        if a.startswith("--") and "=" in a:
            k, v = a[2:].split("=", 1)
            opts[k] = v
        i += 1
    return opts


def burn(seconds):
    t = time.perf_counter() + seconds
    x = 0
    while time.perf_counter() < t:
        x += 1


def encode(o):
    t0 = time.process_time()
    with probe("enc.read_input"):
        pc = read_ply(o["uncompressedDataPath"])
    scale = float(o.get("positionQuantizationScale", 1))
    qp = int(o.get("qp", 22))
    with probe("enc.geometry"):
        q = np.unique(np.rint(pc.xyz * scale).astype(np.int32), axis=0)
        burn(2e-6 * len(q) / max(scale, 0.25))
        q = q[np.lexsort(q.T[::-1])]
        g = zlib.compress(q.tobytes(), 9 if scale < 1 else 6)
    tg = time.process_time() - t0
    t1 = time.process_time()
    a = b""
    if o.get("disableAttributeCoding", "0") != "1" and pc.rgb is not None:
        with probe("enc.attribute"):
            step = 2 ** ((qp - 4) / 6.0) / 4.0
            idx = np.unique(np.rint(pc.xyz * scale).astype(np.int32), axis=0, return_index=True)[1]
            col = np.rint(pc.rgb[idx].astype(float) / step).astype(np.int16)
            burn(3e-6 * len(col) * (1.3 if o.get("rahtPredictionEnabled", "1") == "1" else 1.0))
            a = zlib.compress(col.tobytes(), 6)
    ta = time.process_time() - t1
    with probe("enc.write_bitstream"):
        with open(o["compressedStreamPath"], "wb") as f:
            f.write(struct.pack("<fii", scale, qp, len(g)) + g + a)
    print(f"positions bitstream size {len(g)} B ({8 * len(g) / len(pc):.4f} bpp)")
    if a:
        print(f"colors bitstream size {len(a)} B ({8 * len(a) / len(pc):.4f} bpp)")
    print(f"positions processing time (user): {tg:.3f} s")
    if a:
        print(f"colors processing time (user): {ta:.3f} s")
    print(f"Processing time (user): {time.process_time():.3f} s")


def decode(o):
    with probe("dec.read_bitstream"):
        data = open(o["compressedStreamPath"], "rb").read()
    scale, qp, lg = struct.unpack("<fii", data[:12])
    with probe("dec.geometry"):
        q = np.frombuffer(zlib.decompress(data[12:12 + lg]), dtype=np.int32).reshape(-1, 3)
        burn(1e-6 * len(q))
    rest = data[12 + lg:]
    col = None
    if rest:
        with probe("dec.attribute"):
            step = 2 ** ((qp - 4) / 6.0) / 4.0
            col = np.clip(np.frombuffer(zlib.decompress(rest), dtype=np.int16).reshape(-1, 3) * step, 0, 255)
            burn(2e-6 * len(col))
    with probe("dec.write_output"):
        xyz = q / scale
        out = o["reconstructedDataPath"]
        hdr = ["ply", "format binary_little_endian 1.0", f"element vertex {len(xyz)}",
               "property double x", "property double y", "property double z"]
        dt = [("x", "<f8"), ("y", "<f8"), ("z", "<f8")]
        if col is not None:
            hdr += ["property uchar green", "property uchar blue", "property uchar red"]
            dt += [("green", "u1"), ("blue", "u1"), ("red", "u1")]
        arr = np.empty(len(xyz), dtype=dt)
        arr["x"], arr["y"], arr["z"] = xyz[:, 0], xyz[:, 1], xyz[:, 2]
        if col is not None:
            c = np.rint(col).astype(np.uint8)
            arr["red"], arr["green"], arr["blue"] = c[:, 0], c[:, 1], c[:, 2]
        with open(out, "wb") as f:
            f.write(("\n".join(hdr + ["end_header"]) + "\n").encode())
            arr.tofile(f)
    print(f"positions processing time (user): {time.process_time():.3f} s")


def main():
    if "--help" in sys.argv:
        print("MOCK tmc3\n" + "\n".join(f"  --{o}" for o in OPTIONS))
        return 0
    o = parse(sys.argv[1:])
    if o.get("mode", "0") == "1":
        decode(o)
    else:
        encode(o)
    return 0


if __name__ == "__main__":
    sys.exit(main())
