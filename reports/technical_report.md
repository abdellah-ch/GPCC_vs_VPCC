# EcoPCC-Bench: technical report on methodology and limitations

*S2 — EcoPCC-Bench: compromis qualité–débit–temps–énergie des codecs PCC.*
This report describes the benchmark as built. It contains **no experimental results on real codecs**: those
are produced on the reference laptop by `python -m ecopcc run` and written to
`results/<experiment>/report.md`. The synthetic self-test in `reports/sample_synthetic/` only demonstrates
the output format. Its numbers come from mock codecs and a simulated counter.

## 1. Objective and question

The benchmark compares MPEG G-PCC (reference software TMC13) and V-PCC (TMC2) on the same point clouds.
- **What is measured.** Rate, geometry quality (D1, D2), colour quality (Y/U/V PSNR), encode/decode time,
  peak memory, and energy for each pipeline stage and for the whole pipeline.
- **Question.** Is the codec preferred on rate–quality also preferred on time–quality and energy–quality? Does
  the preference depend on the content (sequence, frame) and on the operating point?

## 2. Systems under test

| | G-PCC | V-PCC |
|---|---|---|
| Implementation | TMC13 release-v23.0-rc2 (a3d15c5e) | TMC2 release-v25.0 (default; commit recorded) |
| Principle | 3D octree geometry; RAHT or Predicting/Lifting attribute transforms | 3D→2D patch projection; occupancy, geometry and attribute images coded with HEVC (HM) |
| Configurations | MPEG CTC via `gen-cfg.sh`: lossy-geom-lossy-attrs r01–r06, lossless | MPEG CTC: all-intra r1–r5 (random access as an extension) |
| Threads | single-threaded | `--nbThread=1` |

## 3. Data and frames

- **Content.** 8i Voxelized Full Bodies v2 (10-bit voxels, RGB, 30 fps): Longdress and Soldier for the
  minimum viable experiment (MVE); Loot and Red&Black in the extended experiment. Outdoor LiDAR is an optional
  G-PCC-only extension (reflectance).
- **Frame selection.** Frames are chosen by deterministic rules: uniform over the available range, point-count
  quantiles, a seeded random draw, explicit lists, or the CTC frame. The selection and SHA-256 of every input
  are stored. Both codecs receive the same prepared binary file in every chain.

## 4. Measurement

- **Time.** Wall time from CLOCK_MONOTONIC around each process; CPU user/system time and peak resident
  memory from `wait4()`.
- **Energy.**
  - The RAPL package counter (Linux powercap) is sampled continuously every 20 ms, with wrap-around
    correction, and integrated over windows.
  - On the AMD Ryzen 5 5625U it is the AMD RAPL *model estimate* of the CPU package (no DRAM domain), so it is
    labelled `cpu_package` and never reported as laptop energy.
  - Whole-system energy is optional: the battery gauge, or an external meter attached after the run.
  - Idle power is measured at the start and end, interleaved every N chains, and subtracted. Its spread
    enters the uncertainty.
- **Stages** (direct unless stated):
  - input preparation (read/parse, convert, write);
  - encoder and decoder processes;
  - codec-internal stages through probe markers in instrumented builds;
  - quality evaluation (load, normals, D1/D2, colour) and `pc_error`;
  - Python start-up overhead;
  - the complete pipeline.
  - Estimates, always labelled: codec-reported CPU-time shares, full minus geometry-only differences with a
    bootstrap CI, and an output-write proxy.
- **Protocol.**
  - Pre-flight state check: governor, AC, load, temperature.
  - Environment fingerprint.
  - Warm-up chain per codec.
  - Seeded random order of all chains.
  - Repetitions (5 in the MVE).
  - Cooldowns.
  - Failures recorded rather than discarded.
  - Resumable, append-only storage.

## 5. Quality and rate

- **Geometry.** D1 and D2 follow the `pc_error` conventions: symmetric, peak 1023, factor 3.
- **Colour.** Nearest-neighbour matching in both directions, BT.709 YCbCr, duplicates averaged.
- **Cross-check.** `pc_error` is run alongside when enabled, and `validate-metrics` compares the tools on any
  pair of clouds.
- **Rate.**
  - Bits per input point. Mbit/s is reported only for multi-frame runs.
  - The geometry/attribute split comes from the codec log where available. For V-PCC it is not compared
    across codecs, because occupancy and metadata bits belong to neither part.
- **Lossless.** Reported separately as compression ratio and cost.

## 6. Analysis

- **Per frame.** Median over repetitions, with mean, std, 95 % CI and CV.
- **Per sequence.** Mean over frames of the per-frame medians, with between-frame std, min and max.
- **BD-rate and BD-PSNR.** PCHIP over the shared quality range only (≥ 4 points, ≥ 30 % overlap). The same
  procedure applied to energy and time gives "BD-energy" and "BD-time", a project-specific derived measure.
- **Preference table.** Per quality band, the configuration that minimises each cost.
- **Figures.**
  - rate–distortion (D1, D2, Y);
  - time, energy and memory vs rate;
  - quality vs time and vs energy;
  - stage breakdown and probe stages;
  - frame variability;
  - lossless comparison.

## 7. Limitations (to be repeated in the thesis)

1. RAPL covers the CPU package only, and on AMD it is a model estimate with known under-reporting of memory
   activity. Results are relative comparisons on one machine.
2. Stage energies inside the codecs are direct only with probe-instrumented builds. Without them,
   codec-internal stages are estimates whose assumptions are stated.
3. Windows shorter than ~0.2 s are flagged below resolution. Batching changes cold-start costs into warm
   costs.
4. Per-frame all-intra V-PCC under-uses V-PCC's temporal prediction. Random access is reported separately.
5. D2 depends on the reference normals. The same normals are used for both codecs.
6. Codec versions differ from the reference paper (TMC13 v7, TMC2 v8), so absolute values are not
   comparable with its figures.
7. Results depend on the laptop (power policy, thermal limits), compiler and configuration files. All of
   these are recorded with each experiment.
