#!/usr/bin/env python3
"""Insert EcoPCC-Bench stage probes into a TMC2 source tree (release-v25.0).

    python3 apply_tmc2_probes.py <path/to/mpeg-pcc-tmc2>

Anchored on exact code of release-v25.0 (commit d47e6ce879206b8a7881ecabce9e1ad2e8254a38).
If an anchor is not found EXACTLY once the script stops without writing anything.

Stages (names used in the results):
  encoder app : enc.read_input, enc.bitstream_assembly, enc.write_bitstream, enc.write_recon,
                enc.in_encoder_metrics (only if --computeMetrics=1)
  encoder lib : enc.patch_generation, enc.packing, enc.occupancy_map, enc.geometry_image,
                enc.geometry_reconstruction, enc.attribute_image, enc.postprocess
  video codec : enc.video_occupancy, enc.video_geometry, enc.video_attribute   (HEVC/HM, every call)
  decoder app : dec.read_bitstream, dec.parse_bitstream, dec.write_output,
                dec.in_decoder_metrics (only if --computeMetrics=1)
  decoder lib : dec.video_occupancy, dec.video_geometry, dec.video_attribute, dec.reconstruction
No probe window contains another one, so their sum can be compared with the process total.
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
INC = '#include "ecopcc_probe.h"\n'

EDITS = {
    "source/app/PccAppEncoder/PccAppEncoder.cpp": [
        ('#include "PCCCommon.h"\n', '#include "PCCCommon.h"\n' + INC),
        ('''    if ( !sources.load( encoderParams.uncompressedDataPath_, startFrameNumber, endFrameNumber,
                        encoderParams.colorTransform_, false, encoderParams.nbThread_ ) ) {
      return -1;
    }''',
         '''    ECOPCC_BEGIN( "enc.read_input" );
    bool ecopccLoadOk = sources.load( encoderParams.uncompressedDataPath_, startFrameNumber, endFrameNumber,
                                      encoderParams.colorTransform_, false, encoderParams.nbThread_ );
    ECOPCC_END( "enc.read_input" );
    if ( !ecopccLoadOk ) { return -1; }'''),
        ('''    ret |= bitstreamWriter.encode( context, ssvu );''',
         '''    ECOPCC_BEGIN( "enc.bitstream_assembly" );
    ret |= bitstreamWriter.encode( context, ssvu );
    ECOPCC_END( "enc.bitstream_assembly" );'''),
        ('''      if ( bRunMetric ) { metrics.compute( sources, reconstructs, normals ); }''',
         '''      if ( bRunMetric ) {
        ECOPCC_STAGE( "enc.in_encoder_metrics" );
        metrics.compute( sources, reconstructs, normals );
      }'''),
        ('''      reconstructs.write( encoderParams.reconstructedDataPath_, reconstructedFrameNumber );''',
         '''      ECOPCC_BEGIN( "enc.write_recon" );
      reconstructs.write( encoderParams.reconstructedDataPath_, reconstructedFrameNumber );
      ECOPCC_END( "enc.write_recon" );'''),
        ('''  size_t headerSize = bitstreamWriter.write( ssvu, bitstream, encoderParams.forcedSsvhUnitSizePrecisionBytes_ );''',
         '''  ECOPCC_BEGIN( "enc.write_bitstream" );
  size_t headerSize = bitstreamWriter.write( ssvu, bitstream, encoderParams.forcedSsvhUnitSizePrecisionBytes_ );'''),
        ('''  bitstream.write( encoderParams.compressedStreamPath_ );''',
         '''  bitstream.write( encoderParams.compressedStreamPath_ );
  ECOPCC_END( "enc.write_bitstream" );'''),
    ],
    "source/lib/PccLibEncoder/source/PCCEncoder.cpp": [
        ('#include "PCCCommon.h"\n', '#include "PCCCommon.h"\n' + INC),
        ('''  // Segmentation
  generateSegments( sources, context );''',
         '''  // Segmentation
  ECOPCC_BEGIN( "enc.patch_generation" );
  generateSegments( sources, context );
  ECOPCC_END( "enc.patch_generation" );'''),
        ('''  // Segment Placement
  placeSegments( sources, context );''',
         '''  // Segment Placement
  ECOPCC_BEGIN( "enc.packing" );
  placeSegments( sources, context );'''),
        ('''  if ( params_.tileSegmentationType_ > 0 ) { replaceFrameContext( context ); }''',
         '''  if ( params_.tileSegmentationType_ > 0 ) { replaceFrameContext( context ); }
  ECOPCC_END( "enc.packing" );'''),
        ('''  // GENERATE OCCUPANCY MAP
  generateOccupancyMap( context, true );''',
         '''  // GENERATE OCCUPANCY MAP
  ECOPCC_BEGIN( "enc.occupancy_map" );
  generateOccupancyMap( context, true );'''),
        ('''  generateOccupancyMapVideo( sources, context );
''',
         '''  generateOccupancyMapVideo( sources, context );
  ECOPCC_END( "enc.occupancy_map" );
'''),
        ('''  // Generate GEOMETRY IMAGE & dilation
  generateGeometryVideo( sources, context );''',
         '''  // Generate GEOMETRY IMAGE & dilation
  ECOPCC_BEGIN( "enc.geometry_image" );
  generateGeometryVideo( sources, context );
  ECOPCC_END( "enc.geometry_image" );'''),
        ('''  // RECONSTRUCT POINT CLOUD GEOMETRY
''',
         '''  // RECONSTRUCT POINT CLOUD GEOMETRY
  ECOPCC_BEGIN( "enc.geometry_reconstruction" );
'''),
        ('''  auto& ai = sps.getAttributeInformation( atlasIndex );
  if ( ai.getAttributeCount() > 0 ) {
    std::cout << "Attribute Coding starts" << std::endl;''',
         '''  ECOPCC_END( "enc.geometry_reconstruction" );
  auto& ai = sps.getAttributeInformation( atlasIndex );
  if ( ai.getAttributeCount() > 0 ) {
    std::cout << "Attribute Coding starts" << std::endl;
    ECOPCC_BEGIN( "enc.attribute_image" );'''),
        ('''    // ENCODE ATTRIBUTE IMAGE
''',
         '''    ECOPCC_END( "enc.attribute_image" );
    // ENCODE ATTRIBUTE IMAGE
'''),
        ('''  }  // attribute

  if ( params_.flagGeometrySmoothing_ ) {''',
         '''  }  // attribute

  ECOPCC_BEGIN( "enc.postprocess" );
  if ( params_.flagGeometrySmoothing_ ) {'''),
        ('''  if ( !params_.keepIntermediateFiles_ && ( params_.use3dmc_ || params_.usePccRDO_ ) ) {
    remove3DMotionEstimationFiles( path.str() );
  }
  createPatchFrameDataStructure( context );''',
         '''  ECOPCC_END( "enc.postprocess" );
  if ( !params_.keepIntermediateFiles_ && ( params_.use3dmc_ || params_.usePccRDO_ ) ) {
    remove3DMotionEstimationFiles( path.str() );
  }
  createPatchFrameDataStructure( context );'''),
    ],
    "source/lib/PccLibEncoder/source/PCCVideoEncoder.cpp": [
        ('#include "PCCVideoEncoder.h"\n', '#include "PCCVideoEncoder.h"\n' + INC),
        ('''                                const bool         patchColorSubsampling ) {
''',
         '''                                const bool         patchColorSubsampling ) {
  const char* ecopccStage = bitstream.type() == VIDEO_OCCUPANCY      ? "enc.video_occupancy"
                            : bitstream.type() <= VIDEO_GEOMETRY_RAW ? "enc.video_geometry"
                                                                     : "enc.video_attribute";
  ECOPCC_STAGE( ecopccStage );
'''),
    ],
    "source/app/PccAppDecoder/PccAppDecoder.cpp": [
        ('#include "PCCCommon.h"\n', '#include "PCCCommon.h"\n' + INC),
        ('''  if ( !bitstream.initialize( decoderParams.compressedStreamPath_ ) ) { return -1; }''',
         '''  ECOPCC_BEGIN( "dec.read_bitstream" );
  bool ecopccReadOk = bitstream.initialize( decoderParams.compressedStreamPath_ );
  ECOPCC_END( "dec.read_bitstream" );
  if ( !ecopccReadOk ) { return -1; }'''),
        ('''    if ( bitstreamReader.decode( ssvu, context ) == 0 ) { return 0; }''',
         '''    ECOPCC_BEGIN( "dec.parse_bitstream" );
    auto ecopccParsed = bitstreamReader.decode( ssvu, context );
    ECOPCC_END( "dec.parse_bitstream" );
    if ( ecopccParsed == 0 ) { return 0; }'''),
        ('''        metrics.compute( sources, reconstructs, normals );''',
         '''        ECOPCC_BEGIN( "dec.in_decoder_metrics" );
        metrics.compute( sources, reconstructs, normals );
        ECOPCC_END( "dec.in_decoder_metrics" );'''),
        ('''        reconstructs.write( decoderParams.reconstructedDataPath_, frameNumber, decoderParams.nbThread_ );''',
         '''        ECOPCC_BEGIN( "dec.write_output" );
        reconstructs.write( decoderParams.reconstructedDataPath_, frameNumber, decoderParams.nbThread_ );
        ECOPCC_END( "dec.write_output" );'''),
    ],
    "source/lib/PccLibDecoder/source/PCCDecoder.cpp": [
        ('#include "PCCCommon.h"\n', '#include "PCCCommon.h"\n' + INC),
        ('''  printf( "generate point cloud of %zu frames \\n", frameCount );''',
         '''  ECOPCC_BEGIN( "dec.reconstruction" );
  printf( "generate point cloud of %zu frames \\n", frameCount );'''),
        ('''    TRACE_RECFRAME( "AtlasFrameIndex = %d\\n", frameIdx );
    auto checksum = reconstructs[frameIdx].computeChecksum( true );
    TRACE_RECFRAME( " MD5 checksum = " );
    for ( auto& c : checksum ) { TRACE_RECFRAME( "%02x", c ); }
    TRACE_RECFRAME( "\\n" );
  }
  return 0;
}''',
         '''    TRACE_RECFRAME( "AtlasFrameIndex = %d\\n", frameIdx );
    auto checksum = reconstructs[frameIdx].computeChecksum( true );
    TRACE_RECFRAME( " MD5 checksum = " );
    for ( auto& c : checksum ) { TRACE_RECFRAME( "%02x", c ); }
    TRACE_RECFRAME( "\\n" );
  }
  ECOPCC_END( "dec.reconstruction" );
  return 0;
}'''),
    ],
    "source/lib/PccLibDecoder/source/PCCVideoDecoder.cpp": [
        ('#include "PCCCommon.h"\n', '#include "PCCCommon.h"\n' + INC),
        ('''                                  const size_t       upsamplingFilter ) {
  const std::string type        = bitstream.getExtension();''',
         '''                                  const size_t       upsamplingFilter ) {
  const char* ecopccStage = bitstream.type() == VIDEO_OCCUPANCY      ? "dec.video_occupancy"
                            : bitstream.type() <= VIDEO_GEOMETRY_RAW ? "dec.video_geometry"
                                                                     : "dec.video_attribute";
  ECOPCC_STAGE( ecopccStage );
  const std::string type        = bitstream.getExtension();'''),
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
                print(f"ERROR {rel}: anchor found {n} times (expected 1):\n{old[:160]}...")
                print("Nothing was written. This source is not release-v25.0; see docs/codec_instrumentation.md.")
                return 2
            txt = txt.replace(old, rep)
        new[path] = txt.replace("\n", "\r\n") if crlf else txt
    for path, txt in new.items():
        with open(path, "w", newline="") as f:
            f.write(txt)
    shutil.copy(os.path.join(HERE, "ecopcc_probe.h"),
                os.path.join(root, "source", "lib", "PccLibCommon", "include", "ecopcc_probe.h"))
    print(f"TMC2 instrumented: {sum(len(e) for e in EDITS.values())} edits in {len(EDITS)} files + ecopcc_probe.h")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "."))
