#!/usr/bin/env python3
"""Insert EcoPCC-Bench stage probes into a TMC13 source tree (release-v23.0-rc2).

    python3 apply_tmc13_probes.py <path/to/mpeg-pcc-tmc13>

Every edit is anchored on an exact code fragment of release-v23.0-rc2
(commit a3d15c5e73bae20fbe2ec79be60994038a66dc8d). If an anchor is not found
EXACTLY once, the script stops without writing anything: on another version,
re-check the insertion points by hand (docs/codec_instrumentation.md).

Stages (names used in the results):
  encoder: enc.read_input, enc.colour_convert, enc.quantization, enc.geometry,
           enc.recolour, enc.attribute, enc.write_bitstream, enc.write_recon
  decoder: dec.read_bitstream, dec.geometry, dec.attribute, dec.write_output
enc.geometry / enc.attribute / dec.geometry / dec.attribute cover the same code as
TMC13's own "positions/colors processing time" timers (so both can be compared);
enc.recolour is NOT covered by any TMC13 timer.
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

EDITS = {
    "tmc3/TMC3.cpp": [
        ('#include "TMC3.h"\n', '#include "TMC3.h"\n#include "ecopcc_probe.h"\n'),
        ('''  PCCPointSet3 pointCloud;
  if (
    !ply::read(srcName, _plyAttrNames, params->inputScale, pointCloud)
    || pointCloud.getPointCount() == 0) {''',
         '''  PCCPointSet3 pointCloud;
  ECOPCC_BEGIN("enc.read_input");
  bool ecopccReadOk =
    ply::read(srcName, _plyAttrNames, params->inputScale, pointCloud);
  ECOPCC_END("enc.read_input");
  if (!ecopccReadOk || pointCloud.getPointCount() == 0) {'''),
        ('''  clock->start();

  if (params->convertColourspace)
    convertFromGbr(params->encoder.sps.attributeSets, pointCloud);

  scaleAttributesForInput(params->encoder.sps.attributeSets, pointCloud);
''',
         '''  clock->start();

  ECOPCC_BEGIN("enc.colour_convert");
  if (params->convertColourspace)
    convertFromGbr(params->encoder.sps.attributeSets, pointCloud);

  scaleAttributesForInput(params->encoder.sps.attributeSets, pointCloud);
  ECOPCC_END("enc.colour_convert");
'''),
        ('''  if (!params->reconstructedDataPath.empty())
    writeOutputFrame(params->reconstructedDataPath, {}, recon, recon.cloud);
''',
         '''  if (!params->reconstructedDataPath.empty()) {
    ECOPCC_STAGE("enc.write_recon");
    writeOutputFrame(params->reconstructedDataPath, {}, recon, recon.cloud);
  }
'''),
        ('''  std::cout << "Total bitstream size " << bytestreamFile.tellp() << " B\\n";
  bytestreamFile.close();''',
         '''  std::cout << "Total bitstream size " << bytestreamFile.tellp() << " B\\n";
  ECOPCC_BEGIN("enc.write_bitstream");
  bytestreamFile.close();
  ECOPCC_END("enc.write_bitstream");'''),
        ('''  writeTlv(buf, bytestreamFile);''',
         '''  ECOPCC_STAGE("enc.write_bitstream");
  writeTlv(buf, bytestreamFile);'''),
        ('''    readTlv(fin, &buf);''',
         '''    ECOPCC_BEGIN("dec.read_bitstream");
    readTlv(fin, &buf);
    ECOPCC_END("dec.read_bitstream");'''),
        ('''SequenceDecoder::onOutputCloud(const CloudFrame& frame)
{
  clock->stop();
''',
         '''SequenceDecoder::onOutputCloud(const CloudFrame& frame)
{
  clock->stop();
  ECOPCC_STAGE("dec.write_output");
'''),
    ],
    "tmc3/encoder.cpp": [
        ('#include "PCCTMC3Encoder.h"\n', '#include "PCCTMC3Encoder.h"\n#include "ecopcc_probe.h"\n'),
        ('''  SrcMappedPointSet quantizedInput = quantization(inputPointCloud);''',
         '''  ECOPCC_BEGIN("enc.quantization");
  SrcMappedPointSet quantizedInput = quantization(inputPointCloud);
  ECOPCC_END("enc.quantization");'''),
        ('''    encodeGeometryBrick(params, &payload);''',
         '''    ECOPCC_BEGIN("enc.geometry");
    encodeGeometryBrick(params, &payload);
    ECOPCC_END("enc.geometry");'''),
        ('''  // recolouring
  // NB: recolouring is required if points are added / removed
  if (_gps->geom_unique_points_flag || _gps->trisoup_enabled_flag) {''',
         '''  // recolouring
  // NB: recolouring is required if points are added / removed
  ECOPCC_BEGIN("enc.recolour");
  if (_gps->geom_unique_points_flag || _gps->trisoup_enabled_flag) {'''),
        ('''  // dump recoloured point cloud
  // todo(df): this needs to work with partitioned clouds
  callback->onPostRecolour(pointCloud);''',
         '''  ECOPCC_END("enc.recolour");

  // dump recoloured point cloud
  // todo(df): this needs to work with partitioned clouds
  callback->onPostRecolour(pointCloud);'''),
        ('''    clock_user.start();

    // todo(df): move elsewhere?
    AttributeBrickHeader abh;''',
         '''    clock_user.start();
    ECOPCC_BEGIN("enc.attribute");

    // todo(df): move elsewhere?
    AttributeBrickHeader abh;'''),
        ('''    clock_user.stop();

    int coded_size = int(payload.size());''',
         '''    clock_user.stop();
    ECOPCC_END("enc.attribute");

    int coded_size = int(payload.size());'''),
    ],
    "tmc3/decoder.cpp": [
        ('#include "PCCTMC3Decoder.h"\n', '#include "PCCTMC3Decoder.h"\n#include "ecopcc_probe.h"\n'),
        ('''  assert(buf.type == PayloadType::kGeometryBrick);''',
         '''  assert(buf.type == PayloadType::kGeometryBrick);
  ECOPCC_STAGE("dec.geometry");'''),
        ('''  assert(buf.type == PayloadType::kAttributeBrick);''',
         '''  assert(buf.type == PayloadType::kAttributeBrick);
  ECOPCC_STAGE("dec.attribute");'''),
    ],
}


def main(root: str) -> int:
    new = {}
    for rel, edits in EDITS.items():
        path = os.path.join(root, rel)
        with open(path, newline="") as fh:          # keep the file's own line endings
            raw = fh.read()
        crlf = "\r\n" in raw
        txt = raw.replace("\r\n", "\n")
        if "ecopcc_probe.h" in txt:
            print(f"{rel}: already instrumented, nothing to do")
            return 1
        for old, rep in edits:
            n = txt.count(old)
            if n != 1:
                print(f"ERROR {rel}: anchor found {n} times (expected 1):\n{old[:120]}...")
                print("Nothing was written. This source is not release-v23.0-rc2; see docs/codec_instrumentation.md.")
                return 2
            txt = txt.replace(old, rep)
        new[path] = txt.replace("\n", "\r\n") if crlf else txt
    for path, txt in new.items():
        with open(path, "w", newline="") as f:
            f.write(txt)
    shutil.copy(os.path.join(HERE, "ecopcc_probe.h"), os.path.join(root, "tmc3", "ecopcc_probe.h"))
    print(f"TMC13 instrumented: {sum(len(e) for e in EDITS.values())} edits in {len(EDITS)} files + ecopcc_probe.h")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "."))
