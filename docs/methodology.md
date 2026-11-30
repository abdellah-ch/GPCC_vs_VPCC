# Methodology and experimental design

## Research question

> Does the codec with the best rate–quality trade-off remain the most efficient when encoding time, decoding
> time and energy are counted, and does the answer depend on the content and the operating point?

## Vocabulary

| Term | Meaning | Example |
|---|---|---|
| dataset | a published collection | 8i Voxelized Full Bodies v2 |
| sequence | one captured subject or scene | longdress |
| frame | one point cloud of a sequence | 1300 → `frame_id = longdress_1300` |
| operating point | one codec configuration | G-PCC `lossygeom_raht_r03`, V-PCC `ai_r3` |
| variant | full run or geometry-only run (stage estimate) | `full`, `geometry_only` |
| repetition | identical re-run, to measure noise | r0 … r4 |
| chain | prep → encode → decode → evaluate for one of the above | |

## Fair comparison of G-PCC and V-PCC

| Aspect | Decision |
|---|---|
| Input | the **same prepared binary PLY** for both codecs (SHA-256 recorded per chain) |
| Geometry precision | 8i content is already voxelised on a 10-bit grid; neither codec re-quantises the input |
| Coding mode | default: **intra, one frame per run** for both (G-PCC intra; V-PCC all-intra, `frameCount=1`). V-PCC's temporal prediction is studied separately (`05_vpcc_random_access.yaml`), because per-frame all-intra under-uses it |
| Operating points | each codec's own MPEG CTC rate points (G-PCC r01–r06, V-PCC r1–r5). Internal parameters (qp, QP, scale) are **not** matched across codecs; they mean different things. Comparisons are made **at equal quality** (BD over the shared range) or at equal rate |
| Geometry condition | **lossy geometry + lossy attributes** for G-PCC in the cross-codec comparison (V-PCC geometry is always lossy) |
| Colour space | both codecs convert RGB internally (G-PCC: YCbCr; V-PCC: YUV 4:2:0 video). Quality is always computed by the same tool on RGB → YCbCr BT.709 |
| Threads | 1 for both (tmc3 is single-threaded; TMC2 `--nbThread=1`) |
| Work inside the codec process | TMC2 computes metrics/checksums inside encoder and decoder by default: disabled (`--computeMetrics=0 --computeChecksum=0`) so codec energy is codec work only |
| Decoded output format | TMC2 always writes ASCII PLY; TMC13 is set to ASCII too (`--outputBinaryPly=0`) so decode includes writing the same format |
| Self-reported codec times | not comparable (TMC13 excludes PLY I/O and recolouring, TMC2 includes input reading): only the benchmark's own measurements are used |
| Rate | bits per *input* point (bpp) for single frames; Mbit/s only for multi-frame runs (frame rate known) |
| Lossless | interpreted separately: compression ratio (raw 54 bit/pt for 10-bit RGB) and cost, not on RD curves |

## Experiments

| Config | Purpose | Approx. size |
|---|---|---|
| `experiments/01_smoke_one_frame.yaml` | first real run: everything works on longdress 1300 | 2 reps, ~3 ops → < 1 h |
| `benchmark.yaml` (**MVE**) | minimum viable experiment: 2 sequences × (3 uniform + CTC) frames, G-PCC lossy-geom r01–r06 + lossless, V-PCC AI r1–r5, 5 reps | G-PCC ≈ 280 chains, V-PCC ≈ 200 chains |
| `experiments/02_gpcc_attribute_coders.yaml` | your RAHT / RAHT-no-pred / Lifting study on 3 frames × 2 sequences (Fig. 20-style) | 18 ops × 6 frames × 3 reps |
| `experiments/03_stage_profiling.yaml` | stage energies: differential runs, write proxy, 10 reps (with probe builds for direct internal stages) | CTC frames only |
| `experiments/04_extended.yaml` | 4 sequences × 5 stratified frames, `pc_error` on | days |
| `experiments/05_vpcc_random_access.yaml` | V-PCC with temporal prediction (32 frames) | long encodes |
| `experiments/06_lidar_gpcc.yaml` | optional outdoor LiDAR, G-PCC only | small |

**Duration.** G-PCC chains take seconds to tens of seconds (prep + encode + decode + D2 normals on ~800k
points). TMC2 single-frame encodes take far longer, typically minutes per frame at one thread.
- Run the smoke test first, then `python -m ecopcc run CONFIG --dry-run` to see the number of chains.
- Multiply by the measured chain time before committing to a campaign.
- If the MVE is too long, lower V-PCC to 3 repetitions. That still gives a CI.

## Frames: selection and reporting

- Strategies (see `datasets/registry.py`):
  - **uniform** over the available frames (the default; both ends included);
  - **stratified_points** (quantiles of the point count, so easy and hard frames are both present);
  - **random** with a seed;
  - **explicit**;
  - **ctc** (the MPEG CTC frame).
- The selection and the input SHA-256s are saved in `frames_manifest.json`.
- Never pick frames after seeing results.
- **Report both levels:**
  - per frame: `frame_summary.csv` gives the median over repetitions, with its spread;
  - per sequence: `sequence_summary.csv` gives the mean over frames of the per-frame medians, plus the
    between-frame std/min/max.
- The figures show the per-sequence mean, with min–max bars across frames.
- A single frame is reported as "frame X", never as "the sequence".

## Statistics

- **Repetitions.** Repetitions estimate measurement noise. The median is the headline value; mean, std, 95 %
  Student-t CI, CV, min and max are kept.
- **Gains.** Every relative gain is given with its absolute values and their variability.
- **BD.** BD-rate and BD-PSNR use monotone PCHIP interpolation over the shared range only, with ≥ 4 points
  per curve and ≥ 30 % overlap; otherwise the result is NaN with a reason.
- **BD-energy / BD-time.** The same procedure applied to energy or time at equal quality. This is a
  project-specific derived measure, so name it as such.
- **Preference table.** For three D1 quality bands, it lists the configuration that minimises each cost
  (rate, time, energy). This directly shows whether the preferred codec changes with the criterion.

## Validation checklist (in the report)

- idle drift start→end;
- CV per stage;
- number of below-resolution windows;
- bitstream determinism across repetitions;
- lossless bit-exactness;
- sum of stages vs measured pipeline total;
- failures listed;
- own metrics vs `pc_error` (`validate-metrics`).
