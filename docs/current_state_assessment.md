# Assessment of the existing G-PCC work (from the technical log)

This assessment is based on *Technical_Log_G-PCC_Project.docx*. I did not have access to the scripts,
CSV files or logs in `~/ecopcc`. Points marked **verify** must be checked on the machine:
`python -m ecopcc import-legacy` copies everything into `results/legacy/` so it can be inspected.

## 1. What is done and valid

| Item | Status | Comment |
|---|---|---|
| TMC13 build (release-v23.0-rc2, commit a3d15c5e, `-DCMAKE_POLICY_VERSION_MINIMUM=3.5`) | valid | Kept as is; `gpcc.yaml` points to `~/ecopcc/mpeg-pcc-tmc13`. |
| CTC configurations from `gen-cfg.sh` | valid | Reused directly (`{gpcc_cfg_name}` folders). |
| Overrides placed **before** `-c` | valid and important | Kept in the G-PCC adapter. The first colour sweep that ignored the flag is correctly preserved as `color_sweep_v1_flag_ignored.csv`. |
| Binary input instead of ASCII | valid | It removed an input-parsing cost that is not codec work. The framework now measures parsing explicitly as the **input preparation** stage instead of hiding it. |
| Reading colour channels by name (decoded order G, B, R) | valid | The new PLY reader only reads by name and has a unit test for the G,B,R order. |
| Pre-flight check (governor, charger) | valid | Extended: load average, temperature, boost/EPP state recorded, re-checked during the campaign. |
| Repetitions, median and range | valid | Extended: mean, std, 95 % CI and CV, plus between-frame statistics. |
| Geometry/colour byte split from the encoder log | valid | Same log lines, now in `gpcc.yaml: log_patterns`. |
| BD-rate with PCHIP over the common range | valid | Same method, plus a minimum-points and minimum-overlap rule, so nothing is extrapolated. |
| Keeping the faulty first sweep | good practice | Raw data is never discarded; the new store is append-only. |

## 2. What needs verification

1. **The energy counter on the AMD Ryzen 5 5625U** (detailed in `energy_measurement.md`).
   - `/sys/class/powercap/intel-rapl:0/energy_uj` is **not** an Intel-only file. Linux kept the historical
     `intel-rapl` name when AMD Zen support was added to the powercap driver: Zen 1/2 first, then Family 19h
     (Zen 3, which includes the 5625U), queued for Linux 5.11.
   - So the path is legitimate on your machine. However, AMD's package value is produced by an on-die power
     model, not a physical sensor. An independent study of Zen 2 found it misses part of the memory energy and
     has no DRAM domain.
   - **Verdict:** valid for *comparing configurations on the same machine*, reported as "CPU package energy (AMD
     RAPL estimate)". It is never laptop energy.
   - **Verify:** run `python -m ecopcc detect-energy`. It checks readability, the update period, and that power
     rises under load.
2. **Counter wrap-around.** A single before/after read is only correct if a run is shorter than one wrap
   period (`max_energy_range_uj` divided by power). The framework samples continuously, which removes this
   risk for long V-PCC runs.
3. **Your D1 implementation (`d1.py`, "peak 1023").**
   - MPEG `pc_error` computes PSNR = 10 log10(3 · peak² / MSE). If `d1.py` omits the factor 3, your D1 values
     are **exactly 4.77 dB lower** than the official ones.
   - **Verify:** `python -m ecopcc validate-metrics --ref <orig> --dec <decoded> --pc-error <pc_error>`, then
     compare the result with `d1.py` on the same pair.
4. **Your Y-PSNR (`y_psnr.py`) matches points by exact position.**
   - This is correct only because geometry was lossless.
   - V-PCC and lossy G-PCC move, add and remove points, so they need nearest-neighbour matching in both
     directions. That is the `pc_error` method, implemented in `quality/metrics.py`.
   - The exact-match variant is kept as `y_psnr_exact` for continuity.
5. **The idle baseline** (5 s per session; 3.7 to 7.0 W across sessions).
   - 5 s is too short to separate background spikes from idle.
   - The 2x spread between sessions is larger than many of the effects you want to measure.
   - New protocol: 60 s idle windows at the start and end, short interleaved windows every N chains, the
     spread recorded as uncertainty, and the drift reported.
6. **Lossless repetitions.** The five lossless streams were not all decoded and checked (open item in the
   log). The framework now:
   - checks every lossless chain bit-exactly (`own_lossless_exact`);
   - records the SHA-256 of every bitstream, which detects non-determinism across repetitions.

## 3. Inconsistencies and risks that change the design

1. **The wrong G-PCC condition for the G-PCC vs V-PCC comparison.**
   - The colour experiment uses *lossless geometry + lossy attributes*. V-PCC geometry is always lossy, so
     those curves cannot be compared with V-PCC.
   - The cross-codec comparison therefore uses the CTC condition *lossy geometry + lossy attributes*
     (`lossygeom_raht_r01..r06`).
   - Your RAHT / RAHT-no-prediction / Lifting study stays a separate, valid **intra-G-PCC** experiment
     (`configs/experiments/02_gpcc_attribute_coders.yaml`).
2. **One frame.** Every conclusion so far is about a single frame of a single sequence. The design moves to
   several frames from at least two sequences, with between-frame variability reported.
3. **Subtraction for stage energy** (full minus geometry-only).
   - This is an estimate, not a measurement. The two runs are different programs, and the difference of two
     large noisy numbers can be smaller than its uncertainty.
   - It is implemented as `estimated_differential`, with a bootstrap confidence interval and a "resolved"
     flag. Direct probe measurements are the primary method (see `energy_measurement.md`).
4. **`/usr/bin/time` (0.01 s resolution).** It has been replaced by monotonic nanosecond timing plus
   `wait4()` rusage (CPU time and peak RSS of the child).
5. **The paper's versions.** Graziosi et al. used TMC13 v7.0 and TMC2 v8.0; you use TMC13 v23 (and the
   framework uses TMC2 v25). Your absolute numbers will differ from the paper's figures. That is expected,
   not an error (see `paper_vs_project.md`).

## 4. What was missing and is now implemented

| Missing | Where now |
|---|---|
| V-PCC (TMC2) runner | `src/ecopcc/codecs/vpcc.py`, `configs/vpcc.yaml`, build in `scripts/build_codecs.sh` |
| Multiple frames and sequences, fair frame selection | `datasets/registry.py` (explicit, ctc, uniform, random, stratified_points, contiguous) |
| Identical inputs for both codecs | one prepared file per chain; SHA-256 recorded and tested |
| Energy per pipeline stage | continuous sampler + probe windows (`energy/`, `pipeline/probe.py`, `codecs/instrumentation/ecopcc_probe.h`) |
| Separate codec, preparation, evaluation and pipeline energy | stage groups in `raw/stages.jsonl`; `pipeline.total` measured directly |
| Official `pc_error` cross-check | `quality/pcerror.py`, `ecopcc validate-metrics` |
| D2 | `quality/metrics.py` |
| Unified schema, resumable, overwrite-protected runs | `experiments/store.py` |
| Whole-system energy option | battery backend and external meter (`ecopcc attach-external`) |

## 5. Findings from the first real runs and from reading the codec sources (added later)

| Finding | Consequence |
|---|---|
| Smoke test on your laptop: G-PCC lossless = 12.30 bpp = **4.39:1** | identical to your earlier result: the new pipeline reproduces the old one |
| TMC13's own timers exclude PLY reading/writing **and recolouring**; they covered ~16 % of a lossy encode | do not use self-reported codec times; recolouring is measured by the `enc.recolour` probe |
| TMC2's own timer includes reading the input | self-reported times of the two codecs are not comparable |
| TMC2 computes metrics and checksums **inside** the encoder by default | disabled in `configs/vpcc.yaml`, otherwise V-PCC "encoding" includes quality evaluation |
| TMC2 always writes ASCII PLY; TMC13 wrote binary | TMC13 now writes ASCII too (`--outputBinaryPly=0`, placed after `-c`) |
| TMC13: attribute options must precede `-c` (the cfg ends with `attribute: color`), general options must follow it | the adapter places them accordingly (this explains the ignored flag of the first colour sweep) |
| `--disableAttributeCoding` also skips colour conversion and recolouring | the differential estimate covers those three together |
| TMC2 release-v25.0 does not compile with GCC 13 as is | flags `-include cstdint -Wno-changes-meaning` (in the build scripts) |
| Quality evaluation costs 49–83 J per chain, more than G-PCC lossy decoding | the pipeline total is strongly influenced by evaluation: always report it separately |
