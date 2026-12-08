#!/usr/bin/env python3
"""Add FINE (nested) probes inside the three largest V-PCC encoder stages.

    python3 apply_tmc2_fine_probes.py <path/to/mpeg-pcc-tmc2-probes>

Run it on a TMC2 tree that already has the coarse probes (apply_tmc2_probes.py).
Only the stages that carry most of the encoder energy are split; small stages are left alone.

  enc.patch_generation                      (generateSegments)
    enc.patch_generation.voxelize           grid-based segmentation: points -> voxels (only if enabled)
    enc.patch_generation.normals            kd-tree + normal estimation (nnNormalEstimation)
    enc.patch_generation.initial_segmentation  projection plane per point from its normal
    enc.patch_generation.refine_segmentation   smoothing of the plane choice (iterationCount..., maxNN..., voxelDim...)
    enc.patch_generation.apply_voxels       grid-based segmentation: voxels -> points (only if enabled)
    enc.patch_generation.patch_segmentation  segmentPatches():
      enc.patch_generation.adjacency           k-NN adjacency of every point
      enc.patch_generation.patch_extraction    connected components, depth maps D0/D1, raw points, distances

  enc.video_geometry / enc.video_attribute / enc.video_occupancy   (PCCVideoEncoder::compress)
    <stage>.convert_in                      source colour/format conversion (RGB444->YUV420, 444->420)
    <stage>.hevc                            HEVC encoding by the HM library
      hm.mode_decision                      TEncSlice::compressSlice  (CU/PU/TU rate-distortion search,
                                            intra prediction, transform, quantisation, reconstruction)
      hm.loop_filter                        deblocking filter
      hm.sao                                sample adaptive offset
      hm.entropy_coding                     TEncSlice::encodeSlice    (CABAC bitstream writing)
    <stage>.convert_out                     reconstructed video conversion back (YUV420->444 / RGB)

The hm.* probes are written into the HM sources that TMC2 builds as a library
(dependencies/HM-16.20+SCM-8.8, a private copy inside the -probes tree). They are matched by
pattern (whitespace-insensitive) and each call is wrapped in its own { } block, so control flow
cannot change. If HM is absent or a call is not found, the TMC2 part is still applied and the
missing hm.* stage is reported; the analysis then shows the <stage>.hevc total only.

Every child lies strictly inside its parent: the analysis checks that the children add up to the
parent and reports the unexplained remainder as "(other)".
"""
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
INC = '#include "ecopcc_probe.h"\n'
P = "enc.patch_generation."

TMC2_EDITS = {
    "source/lib/PccLibEncoder/source/PCCPatchSegmenter.cpp": [
        ('#include "PCCCommon.h"\n', '#include "PCCCommon.h"\n' + INC),
        ('''  PCCPointSet3 geometryVox;
  Voxels       voxels;
  if ( params.gridBasedSegmentation_ ) {''',
         f'''  PCCPointSet3 geometryVox;
  Voxels       voxels;
  ECOPCC_BEGIN( "{P}voxelize" );
  if ( params.gridBasedSegmentation_ ) {{'''),
        ('''  std::cout << "  Computing normals for original point cloud... ";
  PCCKdTree            kdtree( geometryVox );''',
         f'''  ECOPCC_END( "{P}voxelize" );
  std::cout << "  Computing normals for original point cloud... ";
  ECOPCC_BEGIN( "{P}normals" );
  PCCKdTree            kdtree( geometryVox );'''),
        ('''  normalsGen.compute( geometryVox, kdtree, normalsGenParams, nbThread_ );
  std::cout << "[done]" << std::endl;''',
         f'''  normalsGen.compute( geometryVox, kdtree, normalsGenParams, nbThread_ );
  ECOPCC_END( "{P}normals" );
  std::cout << "[done]" << std::endl;'''),
        ('''  std::cout << "  Computing initial segmentation... ";
  std::vector<size_t> partition;''',
         f'''  std::cout << "  Computing initial segmentation... ";
  ECOPCC_BEGIN( "{P}initial_segmentation" );
  std::vector<size_t> partition;'''),
        ('''  if ( params.gridBasedRefineSegmentation_ ) {
    std::cout << "  Refining segmentation (grid-based)... ";''',
         f'''  ECOPCC_END( "{P}initial_segmentation" );
  ECOPCC_BEGIN( "{P}refine_segmentation" );
  if ( params.gridBasedRefineSegmentation_ ) {{
    std::cout << "  Refining segmentation (grid-based)... ";'''),
        ('''  if ( params.gridBasedSegmentation_ ) {
    std::cout << "  Applying voxels' data to points... ";''',
         f'''  ECOPCC_END( "{P}refine_segmentation" );
  ECOPCC_BEGIN( "{P}apply_voxels" );
  if ( params.gridBasedSegmentation_ ) {{
    std::cout << "  Applying voxels' data to points... ";'''),
        ('''  std::cout << "  Patch segmentation... ";
  PCCPointSet3        resampled;''',
         f'''  ECOPCC_END( "{P}apply_voxels" );
  std::cout << "  Patch segmentation... ";
  ECOPCC_BEGIN( "{P}patch_segmentation" );
  PCCPointSet3        resampled;'''),
        ('''                  rawPoints, resampled, subPointCloud, distanceSrcRec, normalsGen, orientations, orientationCount );
  std::cout << "[done]" << std::endl;
}''',
         f'''                  rawPoints, resampled, subPointCloud, distanceSrcRec, normalsGen, orientations, orientationCount );
  ECOPCC_END( "{P}patch_segmentation" );
  std::cout << "[done]" << std::endl;
}}'''),
        ('''  std::cout << "\\n\\t Computing adjacency info... ";''',
         f'''  std::cout << "\\n\\t Computing adjacency info... ";
  ECOPCC_BEGIN( "{P}adjacency" );'''),
        ('''  std::cout << "\\n\\t Extracting patches... " << points.getPointCount() << std::endl;''',
         f'''  ECOPCC_END( "{P}adjacency" );
  std::cout << "\\n\\t Extracting patches... " << points.getPointCount() << std::endl;
  ECOPCC_BEGIN( "{P}patch_extraction" );'''),
        ('''  distanceSrcRec = meanYAB + meanUAB + meanVAB + meanYBA + meanUBA + meanVBA;
}''',
         f'''  distanceSrcRec = meanYAB + meanUAB + meanVAB + meanYBA + meanUBA + meanVBA;
  ECOPCC_END( "{P}patch_extraction" );
}}'''),
    ],
    "source/lib/PccLibEncoder/source/PCCVideoEncoder.cpp": [
        # requires the coarse probe (ecopccStage) to be present already
        ('''  ECOPCC_STAGE( ecopccStage );
''',
         '''  ECOPCC_STAGE( ecopccStage );
  const std::string ecopccConvIn  = std::string( ecopccStage ) + ".convert_in";
  const std::string ecopccHevc    = std::string( ecopccStage ) + ".hevc";
  const std::string ecopccConvOut = std::string( ecopccStage ) + ".convert_out";
'''),
        ('''  // Convert src video
  if ( yuvVideo ) {''',
         '''  // Convert src video
  ECOPCC_BEGIN( ecopccConvIn.c_str() );
  if ( yuvVideo ) {'''),
        ('''  if ( keepIntermediateFiles ) { video.write( srcYuvFileName, nbyte ); }

  // Encode video''',
         '''  if ( keepIntermediateFiles ) { video.write( srcYuvFileName, nbyte ); }
  ECOPCC_END( ecopccConvIn.c_str() );

  // Encode video'''),
        ('''  encoder->encode( video, params, bitstream, videoRec );''',
         '''  ECOPCC_BEGIN( ecopccHevc.c_str() );
  encoder->encode( video, params, bitstream, videoRec );
  ECOPCC_END( ecopccHevc.c_str() );'''),
        ('''  // Convert rec video
  if ( yuvVideo ) {''',
         '''  // Convert rec video
  ECOPCC_BEGIN( ecopccConvOut.c_str() );
  if ( yuvVideo ) {'''),
        ('''  if ( byteStreamVideoCoder ) { bitstream.byteStreamToSampleStream(); }
  return true;
}''',
         '''  ECOPCC_END( ecopccConvOut.c_str() );
  if ( byteStreamVideoCoder ) { bitstream.byteStreamToSampleStream(); }
  return true;
}'''),
    ],
}

HM_FILE = "dependencies/HM-16.20+SCM-8.8/source/Lib/TLibEncoder/TEncGOP.cpp"
HM_CALLS = [   # (stage, regex of the call statement)
    ("hm.mode_decision", r"m_pcSliceEncoder\s*->\s*compressSlice\s*\([^;]*\)\s*;"),
    ("hm.loop_filter", r"m_pcLoopFilter\s*->\s*loopFilterPic\s*\([^;]*\)\s*;"),
    ("hm.sao", r"m_pcSAO\s*->\s*SAOProcess\s*\([^;]*\)\s*;"),
    ("hm.entropy_coding", r"m_pcSliceEncoder\s*->\s*encodeSlice\s*\([^;]*\)\s*;"),
]


def _read(path):
    with open(path, newline="") as fh:
        raw = fh.read()
    return raw, "\r\n" in raw


def patch_tmc2(root: str) -> dict:
    new = {}
    for rel, edits in TMC2_EDITS.items():
        path = os.path.join(root, rel)
        raw, crlf = _read(path)
        txt = raw.replace("\r\n", "\n")
        if "enc.patch_generation.normals" in txt or "ecopccConvIn" in txt:
            raise SystemExit(f"{rel}: fine probes already present, nothing to do")
        if rel.endswith("PCCVideoEncoder.cpp") and "ECOPCC_STAGE( ecopccStage );" not in txt:
            raise SystemExit("PCCVideoEncoder.cpp has no coarse probe: run apply_tmc2_probes.py first")
        for old, rep in edits:
            n = txt.count(old)
            if n != 1:
                raise SystemExit(f"ERROR {rel}: anchor found {n} times (expected 1):\n{old[:200]}\n"
                                 "Nothing was written (this source is not TMC2 release-v25.0 with coarse probes).")
            txt = txt.replace(old, rep)
        new[path] = txt.replace("\n", "\r\n") if crlf else txt
    return new


def patch_hm(root: str) -> tuple[dict, list[str]]:
    path = os.path.join(root, HM_FILE)
    if not os.path.exists(path):
        return {}, [f"HM source not found ({HM_FILE}): hm.* sub-steps skipped; build TMC2 once, then re-run with --hm-only"]
    raw, crlf = _read(path)
    txt = raw.replace("\r\n", "\n")
    if "ecopcc_probe.h" in txt:
        return {}, ["HM already instrumented"]
    notes = []
    for stage, pat in HM_CALLS:
        rx = re.compile(r"^(?P<ind>[ \t]*)(?P<stmt>" + pat + r")", re.M)
        n = len(rx.findall(txt))
        if n == 0:
            notes.append(f"HM: call for {stage} not found, stage skipped")
            continue
        txt = rx.sub(lambda m: f'{m.group("ind")}{{ ECOPCC_STAGE( "{stage}" ); {m.group("stmt")} }}', txt)
        notes.append(f"HM: {stage} wrapped at {n} call site(s)")
    first_inc = txt.find("#include")
    eol = txt.find("\n", first_inc) + 1
    txt = txt[:eol] + INC + txt[eol:]
    return {path: txt.replace("\n", "\r\n") if crlf else txt}, notes


def main(argv) -> int:
    root = argv[1] if len(argv) > 1 and not argv[1].startswith("--") else "."
    hm_only = "--hm-only" in argv
    new = {} if hm_only else patch_tmc2(root)
    hm_new, notes = patch_hm(root)
    new.update(hm_new)
    for path, txt in new.items():
        with open(path, "w", newline="") as f:
            f.write(txt)
    if hm_new:
        shutil.copy(os.path.join(HERE, "ecopcc_probe.h"), os.path.join(os.path.dirname(next(iter(hm_new))), "ecopcc_probe.h"))
    n = sum(len(e) for e in TMC2_EDITS.values())
    if not hm_only:
        print(f"TMC2 fine probes: {n} edits in {len(TMC2_EDITS)} files")
    for x in notes:
        print("  " + x)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
