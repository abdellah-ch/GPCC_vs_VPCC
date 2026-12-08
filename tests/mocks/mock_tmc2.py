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
           "computeMetrics", "computeChecksum", "nnNormalEstimation", "iterationCountRefineSegmentation",
           "maxNNCountRefineSegmentation", "voxelDimensionRefineSegmentation", "searchRadiusRefineSegmentation",
           "gridBasedSegmentation", "voxelDimensionGridBasedSegmentation", "occupancyPrecision",
           "occupancyResolution", "mapCountMinus1", "minimumImageWidth", "minimumImageHeight", "surfaceThickness",
           "geometryConfig", "attributeConfig", "occupancyMapConfig"]


def hm_param(o, kind, key, default):
    """Read a key from the HM cfg (path relative to --configurationFolder, as TMC2 does)."""
    rel = o.get(f"{kind}Config")
    if not rel:
        return default
    path = o.get("configurationFolder", "") + rel
    if not os.path.exists(path):
        return default
    for line in open(path):
        line = line.split("#")[0]
        if ":" in line and line.split(":", 1)[0].strip() == key:
            return float(line.split(":", 1)[1])
    return default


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
    """Mimics the TMC2 encoder structure, including the FINE probes of apply_tmc2_fine_probes.py.
    Work (busy time) depends on the parameters the way the real stages do, roughly."""
    start, n = int(o["startFrameNumber"]), int(o.get("frameCount", 1))
    gqp, aqp = int(o.get("geometryQP", 24)), int(o.get("attributeQP", 32))
    nn = int(o.get("nnNormalEstimation", 16))
    it = int(o.get("iterationCountRefineSegmentation", 10))
    maps = int(o.get("mapCountMinus1", 1)) + 1
    img = int(o.get("minimumImageWidth", 1280)) * int(o.get("minimumImageHeight", 1280)) / 1280.0 ** 2
    depth = hm_param(o, "geometry", "MaxPartitionDepth", 4) / 4.0
    occ = int(o.get("occupancyPrecision", 4))
    P = "enc.patch_generation."
    blobs = []
    for f in range(start, start + n):
        path = os.path.join(o["uncompressedDataFolder"], o["uncompressedDataPath"] % f)
        with probe("enc.read_input"):
            pc = read_ply(path)
        if maps == 1:      # one depth layer: points hidden behind the first layer are lost
            keep = np.arange(len(pc)) % 6 != 0
            pc = PointCloud(pc.xyz[keep], pc.rgb[keep] if pc.rgb is not None else None)
        k = len(pc)
        with probe("enc.patch_generation"):
            with probe(P + "voxelize"):
                pass
            with probe(P + "normals"):
                burn(1.5e-7 * k * nn)
            with probe(P + "initial_segmentation"):
                burn(2e-7 * k)
            with probe(P + "refine_segmentation"):
                burn(1e-7 * k * it)
            with probe(P + "apply_voxels"):
                pass
            with probe(P + "patch_segmentation"):
                with probe(P + "adjacency"):
                    burn(4e-7 * k)
                with probe(P + "patch_extraction"):
                    burn(6e-7 * k)
        step = max(1.0, (gqp - 12) / 6.0) * (1.0 + 0.05 * max(0, occ - 4))
        with probe("enc.video_geometry"):
            with probe("enc.video_geometry.convert_in"):
                burn(2e-7 * k)
            with probe("enc.video_geometry.hevc"):
                with probe("hm.mode_decision"):
                    g = np.rint(pc.xyz / step).astype(np.int32)
                    burn(5e-6 * k * maps / 2 * img * depth)
                with probe("hm.entropy_coding"):
                    gb = zlib.compress(g.tobytes(), 6)
            with probe("enc.video_geometry.convert_out"):
                burn(1e-7 * k)
        ab = b""
        st = 2 ** ((aqp - 4) / 6.0) / 6.0
        if o.get("noAttributes", "0") != "1":
            with probe("enc.video_attribute"):
                with probe("enc.video_attribute.convert_in"):
                    burn(3e-7 * k)
                with probe("enc.video_attribute.hevc"):
                    with probe("hm.mode_decision"):
                        c = np.rint(pc.rgb.astype(float) / st).astype(np.int16)
                        c[:, 1:] = (c[:, 1:] // 2) * 2           # crude "chroma subsampling"
                        burn(4e-6 * k * maps / 2 * img * depth)
                    with probe("hm.entropy_coding"):
                        ab = zlib.compress(c.tobytes(), 6)
                with probe("enc.video_attribute.convert_out"):
                    burn(1e-7 * k)
        blobs.append(struct.pack("<iffii", f, step, st, len(gb), len(ab)) + gb + ab)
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
        with probe("dec.video_geometry"):
            g = np.frombuffer(zlib.decompress(data[off:off + lg]), dtype=np.int32).reshape(-1, 3) * step
            burn(2e-6 * len(g))
        off += lg
        rgb = None
        if la:
            with probe("dec.video_attribute"):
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
