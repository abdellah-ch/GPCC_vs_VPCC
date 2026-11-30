#!/usr/bin/env python3
"""MOCK of TMC2 (PccAppEncoder / PccAppDecoder, selected by the program name).

Used ONLY for tests and the synthetic self-test. It accepts the TMC2 option
names used by EcoPCC-Bench, reads `key: value` pairs from --config files in
order (later files override earlier ones), simulates V-PCC-like distortions
(geometry rounding plus duplicated points, chroma subsampling) and writes
dec_%04d.ply. Its numbers say NOTHING about V-PCC.
"""
import os
import struct
import sys
import time
import zlib

sys.path.insert(0, os.path.join(os.path.dirname(os.path.realpath(__file__)), "..", "..", "src"))
import numpy as np  # noqa: E402

from ecopcc.datasets.ply import PointCloud, read_ply, write_ply  # noqa: E402
from ecopcc.pipeline.probe import probe  # noqa: E402

OPTIONS = ["help", "configurationFolder", "config", "uncompressedDataFolder", "uncompressedDataPath",
           "startFrameNumber", "frameCount", "compressedStreamPath", "reconstructedDataPath", "nbThread",
           "inverseColorSpaceConversionConfig", "noAttributes", "geometryQP", "attributeQP",
           "computeMetrics", "computeChecksum"]


def parse(argv):
    o = {}
    for a in argv:
        if a.startswith("--config="):
            for line in open(a.split("=", 1)[1]):
                line = line.split("#")[0].strip()
                if ":" in line:
                    k, v = line.split(":", 1)
                    o[k.strip()] = v.strip()
        elif a.startswith("--") and "=" in a:
            k, v = a[2:].split("=", 1)
            o[k] = v
    return o


def burn(s):
    t = time.perf_counter() + s
    while time.perf_counter() < t:
        pass


def encode(o):
    start, n = int(o["startFrameNumber"]), int(o.get("frameCount", 1))
    gqp, aqp = int(o.get("geometryQP", 24)), int(o.get("attributeQP", 32))
    blobs = []
    for f in range(start, start + n):
        path = os.path.join(o["uncompressedDataFolder"], o["uncompressedDataPath"] % f)
        with probe("enc.read_input"):
            pc = read_ply(path)
        with probe("enc.patch_generation"):
            burn(4e-6 * len(pc))
        with probe("enc.geometry_video"):
            step = max(1.0, (gqp - 12) / 6.0)
            g = np.rint(pc.xyz / step).astype(np.int32)
            gb = zlib.compress(g.tobytes(), 6)
            burn(6e-6 * len(pc))
        ab = b""
        if o.get("noAttributes", "0") != "1":
            with probe("enc.attribute_video"):
                st = 2 ** ((aqp - 4) / 6.0) / 6.0
                c = np.rint(pc.rgb.astype(float) / st).astype(np.int16)
                c[:, 1:] = (c[:, 1:] // 2) * 2           # crude "chroma subsampling"
                ab = zlib.compress(c.tobytes(), 6)
                burn(5e-6 * len(pc))
        blobs.append(struct.pack("<iffii", f, step, 2 ** ((aqp - 4) / 6.0) / 6.0, len(gb), len(ab)) + gb + ab)
    with probe("enc.write_bitstream"):
        with open(o["compressedStreamPath"], "wb") as fh:
            fh.write(struct.pack("<i", len(blobs)) + b"".join(blobs))
    print(f"Processing time = {time.process_time():.3f} s")


def decode(o):
    data = open(o["compressedStreamPath"], "rb").read()
    (nf,), off = struct.unpack("<i", data[:4]), 4
    for _ in range(nf):
        f, step, st, lg, la = struct.unpack("<iffii", data[off:off + 20])
        off += 20
        with probe("dec.geometry_video"):
            g = np.frombuffer(zlib.decompress(data[off:off + lg]), dtype=np.int32).reshape(-1, 3) * step
            burn(2e-6 * len(g))
        off += lg
        rgb = None
        if la:
            with probe("dec.attribute_video"):
                rgb = np.clip(np.frombuffer(zlib.decompress(data[off:off + la]), dtype=np.int16).reshape(-1, 3) * st,
                              0, 255).astype(np.uint8)
            off += la
        with probe("dec.reconstruction"):
            # V-PCC-like: a few duplicated points from the second map
            dup = g[:: 50]
            xyz = np.concatenate([g, dup])
            if rgb is not None:
                rgb = np.concatenate([rgb, rgb[:: 50]])
        with probe("dec.write_output"):
            write_ply(o["reconstructedDataPath"] % f, PointCloud(xyz, rgb), binary=True, xyz_type="float")
    print(f"Processing time = {time.process_time():.3f} s")


def main():
    if "--help" in sys.argv:
        print("MOCK TMC2\n" + "\n".join(f"  --{x}" for x in OPTIONS))
        return 0
    o = parse(sys.argv[1:])
    if "Decoder" in os.path.basename(sys.argv[0]):
        decode(o)
    else:
        encode(o)
    return 0


if __name__ == "__main__":
    sys.exit(main())
