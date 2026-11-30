# G-PCC (TMC13)

- Source: https://github.com/MPEGGroup/mpeg-pcc-tmc13, used at release-v23.0-rc2 (commit a3d15c5e), already built in `~/ecopcc`.
- One binary `tmc3`: `--mode=0` encodes and `--mode=1` decodes (the mode is set in the generated encoder.cfg/decoder.cfg).
- Pipeline: octree geometry coding (or trisoup), optional recolouring after lossy geometry, then attribute
  transforms (RAHT with or without transform-domain prediction, Predicting/Lifting), then arithmetic coding.
- Configurations: `cfg/gen-cfg.sh` (needs liblist-moreutils-perl and libyaml-perl). The adapter is
  `src/ecopcc/codecs/gpcc.py`, the settings are in `configs/gpcc.yaml`, and probe insertion is described in
  `docs/codec_instrumentation.md`.
