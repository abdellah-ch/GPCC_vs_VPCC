# Measuring energy INSIDE the codecs (probe builds)

## Why the codec source has to change

The energy counter only measures the whole CPU package. Without help, the benchmark knows when the encoder
*process* starts and stops, so it can measure "encoding" as one block. Only the codec itself knows when
geometry coding ends and colour coding begins.

So each stage gets a small **probe**: one line written at its start and one at its end, each with a
nanosecond timestamp, to the file named by `$ECOPCC_PROBE_FILE`. The benchmark samples the energy counter
every 20 ms and integrates it between the two timestamps. The same mechanism measures the Python stages
(preparation, evaluation), so every stage in the results is measured the same way.

- **What the probe code does.** `codecs/instrumentation/ecopcc_probe.h` writes the markers; nothing else in
  the codec is changed.
- **When it is off.** If `ECOPCC_PROBE_FILE` is unset, the probes do nothing.

## The stages (taken from the architectures described by Graziosi et al.)

### G-PCC (TMC13 release-v23.0-rc2, patch `tmc13_release-v23.0-rc2_probes.patch`, 18 edits)

| Stage | What it covers (source location) |
|---|---|
| `enc.read_input` | `ply::read` of the input cloud (`TMC3.cpp`) |
| `enc.colour_convert` | RGB→YCbCr conversion and attribute scaling (`TMC3.cpp`) |
| `enc.quantization` | input quantisation / partitioning (`encoder.cpp`, `quantization()`) |
| `enc.geometry` | `encodeGeometryBrick` (octree geometry coding) |
| `enc.recolour` | transfer of the original colours onto the coded geometry (`recolour()`) |
| `enc.attribute` | attribute coding (RAHT / Predicting / Lifting), the code timed by TMC13's "colors processing time" |
| `enc.write_bitstream` | writing payloads (`writeTlv`) and closing the file |
| `enc.write_recon` | writing the encoder-side reconstruction (only if requested) |
| `dec.read_bitstream` | `readTlv` |
| `dec.geometry` | `decodeGeometryBrick` |
| `dec.attribute` | `decodeAttributeBrick` |
| `dec.write_output` | writing the decoded PLY (`onOutputCloud`) |

### V-PCC (TMC2 release-v25.0, patch `tmc2_release-v25.0_probes.patch`, 31 edits)

| Stage | What it covers |
|---|---|
| `enc.read_input` | loading the input frames (`PccAppEncoder.cpp`) |
| `enc.patch_generation` | normal estimation + segmentation into patches (`generateSegments`) |
| `enc.packing` | patch placement in the 2D atlas (`placeSegments`, tiles) |
| `enc.occupancy_map` | occupancy map generation |
| `enc.geometry_image` | geometry (depth) image generation + dilation |
| `enc.video_occupancy` / `enc.video_geometry` / `enc.video_attribute` | every HEVC (HM) encode, measured inside `PCCVideoEncoder::compress` |
| `enc.geometry_reconstruction` | rebuilding the 3D geometry from the decoded images |
| `enc.attribute_image` | colour transfer to the patches + attribute image padding |
| `enc.postprocess` | geometry smoothing, recolouring, colour smoothing of the reconstruction |
| `enc.bitstream_assembly` / `enc.write_bitstream` | V3C bitstream writing |
| `enc.in_encoder_metrics` | quality metrics inside the encoder (only if `--computeMetrics=1`; disabled by default here) |
| `dec.read_bitstream`, `dec.parse_bitstream` | reading and parsing the V3C stream |
| `dec.video_occupancy` / `dec.video_geometry` / `dec.video_attribute` | every HEVC decode |
| `dec.reconstruction` | point-cloud reconstruction, smoothing, colour transfer |
| `dec.write_output` | writing the decoded PLY |

No probe window contains another, so the stages add up. The report states which share of the encoder and
decoder process they cover.

## Facts found in the codec sources (they matter for the analysis)

1. **TMC13's own timers exclude PLY reading/writing and recolouring.** On the smoke test, TMC13's
   "positions" and "colors" times covered only about 16 % of a lossy encode. `enc.recolour` is not timed by
   TMC13 at all.
2. **TMC2's own timer includes reading the input.** Self-reported times of the two codecs are therefore not
   comparable. Use the benchmark's measurements.
3. **TMC2 computes quality metrics and checksums inside the encoder by default** (`computeMetrics` and
   `computeChecksum` default to true). `configs/vpcc.yaml` passes `--computeMetrics=0 --computeChecksum=0` so
   that V-PCC encoding energy does not include quality evaluation.
4. **TMC2 always writes the decoded cloud as ASCII PLY.** `configs/gpcc.yaml` makes TMC13 write ASCII too
   (`--outputBinaryPly=0`), so decode energy includes writing the same format for both codecs.
5. **`--disableAttributeCoding` (TMC13) also skips colour conversion and recolouring.** The
   full-minus-geometry-only difference therefore estimates those three together.
6. **TMC13 option order.** `encoder.cfg` ends with `attribute: color`, which closes the attribute settings.
   Attribute options must come *before* `-c`; general options go *after* it (later values win).

## Building the probe versions

```bash
scripts/build_probe_codecs.sh          # both codecs; --only tmc13 / --only tmc2
```

For each codec, the script:
1. creates a second working copy of the pinned commit with `git worktree`
   (`~/ecopcc/mpeg-pcc-tmc13-probes`, `~/ecopcc/mpeg-pcc-tmc2-probes`);
2. applies the patch: every insertion point is checked first, and nothing is changed if the source differs;
3. builds the copy. TMC2 reuses your already-patched HM folder and gets the GCC 13 flags.

Your original builds are never modified.

`configs/experiments/03_stage_profiling.yaml` uses the probe copies. Its `cfg_root` still points to the
original TMC13 folder, where your `gen-cfg.sh` output lives.

## Validating the probes (report this)

1. **Overhead.** Run `07a_probe_overhead_reference.yaml` (original builds) and
   `07b_probe_overhead_probes.yaml` (probe builds), then:
   `python -m ecopcc compare-runs results/probe_overhead_reference_v1 results/probe_overhead_probes_v1`.
   Energy and time differences must be "within noise". On synthetic data with the real TMC13 they were
   (+1.7 % encode energy, CI including 0). Peak memory grew by about 0.6 MB, because of the probe file
   buffer.
2. **Coverage.** The report shows the share of process time covered by the probe stages. With the real
   TMC13 it was 91–98 % for the encoder and 87–97 % for the decoder.
3. **Consistency.** Compare `enc.geometry` / `enc.attribute` with TMC13's own "processing time" lines, and
   with the time-share and differential estimates.

## Verification status

| | TMC13 probes | TMC2 probes |
|---|---|---|
| Patch applies to the pinned source | yes | yes |
| Compiles (GCC 13) | yes | yes (HM not available in the build environment: compiled without the HM library) |
| Run end to end with real codec | **yes** (synthetic data) | **not yet**: first run on your machine (`03_stage_profiling.yaml --max-chains 2`) |
