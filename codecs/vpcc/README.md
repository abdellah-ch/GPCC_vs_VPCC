# V-PCC (TMC2)

- Source: https://github.com/MPEGGroup/mpeg-pcc-tmc2 (default tag release-v25.0, built by `scripts/build_codecs.sh`).
- Binaries: `PccAppEncoder`, `PccAppDecoder`.
- Pipeline:
  1. Patch generation: normals, segmentation into projection planes, connected components.
  2. Patch packing into a 2D atlas, which produces an occupancy map.
  3. Geometry images (near/far maps) and attribute images, with padding.
  4. Compression of the occupancy, geometry and attribute videos with a 2D video codec (HEVC/HM, linked
     into TMC2).
  5. On the reconstruction side: geometry smoothing and colour transfer.
- Configuration is a sequence of cfg files (common, condition, sequence, rate); later files override earlier
  ones.
- The adapter is `src/ecopcc/codecs/vpcc.py` and the settings are in `configs/vpcc.yaml`.
