# EcoPCC-Bench report: `sample_synthetic`

> **SYNTHETIC DATA AND MOCK CODECS.** These numbers come from the self-test of the framework (simulated codecs, simulated energy counter). They are NOT results about G-PCC or V-PCC.

Self-test of the framework on SYNTHETIC data with MOCK codecs and a SIMULATED energy counter.

## 1. Set-up

- Machine: Intel(R) Xeon(R) Processor @ 2.30GHz (intel), kernel 6.18.44-fc-v310
- gpcc: TMC13 release-v23.0-rc2 (commit ?)
- vpcc: TMC2 release-v25.0 (commit ?)
- Machine state at start: governor [], boost None, AC online None, load 0.26
- **Energy domain used for all figures: `powercap:package-0` - CPU package (SoC) energy from RAPL counters. NOT whole-laptop energy.**
- Repetitions per configuration: 3; order randomised: True; warm-up chains per codec: 1

## 2. Measurement validity

- Chains completed: 288, failed: 0 (failures are listed in `raw/failures.jsonl`; none were discarded silently)
- Idle power per window (W): 4.65, 4.38, 4.76, 4.70, 4.65, 4.35, 4.44, 4.52, 4.25, 4.84, 4.34, 4.98, 4.59, 4.51, 4.58, 4.46, 4.55, 4.69, 4.52, 4.32, 4.39; drift start->end -5.6 %
- Pooled idle baseline used for 'above idle': 4.55 W (sd 0.31 W); windows deviating > 25 % from the median and excluded as contaminated by background activity: 0 (kept in raw/idle.jsonl)
- Energy windows flagged below counter resolution: 5120 of 5895 (indicative only)
- Sum of stage energies vs measured pipeline total: median gap 16.1 % (orchestrator, file-system and pauses between stages)
- Operating points whose bitstream differed between repetitions: 0
- Lossless operating points bit-exact after decoding: {'gpcc/capsule_dense_0101': True, 'gpcc/capsule_dense_0100': True, 'gpcc/capsule_0101': True, 'gpcc/capsule_0100': True}

## 3. Rate, quality, time and energy (per sequence)

Values are the MEAN ACROSS FRAMES of the per-frame MEDIAN over repetitions; `__between_frames_std` columns in `tables/sequence_summary.csv` give the spread across frames.

| sequence | codec | operating_point | n_frames | bpp_total | d1_psnr | d2_psnr | y_psnr | encode_elapsed_s | decode_elapsed_s | encode_energy_above_idle_j | decode_energy_above_idle_j | pipeline_energy_above_idle_j | encode_peak_rss_kb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| capsule | gpcc | lossless | 2 | 57.62 | inf (lossless) | inf (lossless) | inf (lossless) | 0.18 | 0.12 | 1.94 | 1.25 | 14.30 | 91116.00 |
| capsule | gpcc | lossygeom_raht_r01 | 2 | 11.73 | 52.82 | 56.87 | 25.34 | 0.18 | 0.09 | 2.21 | 0.89 | 13.37 | 91116.00 |
| capsule | gpcc | lossygeom_raht_r02 | 2 | 21.67 | 58.45 | 63.13 | 31.34 | 0.24 | 0.10 | 2.56 | 1.05 | 14.18 | 91116.00 |
| capsule | gpcc | lossygeom_raht_r03 | 2 | 30.54 | 62.36 | 67.08 | 36.48 | 0.23 | 0.11 | 2.50 | 1.24 | 14.68 | 91244.00 |
| capsule | gpcc | lossygeom_raht_r04 | 2 | 37.50 | 63.25 | 68.05 | 40.96 | 0.22 | 0.12 | 2.41 | 1.28 | 15.26 | 90860.00 |
| capsule | gpcc | lossygeom_raht_r05 | 2 | 46.83 | 67.99 | 72.84 | 46.97 | 0.19 | 0.12 | 2.10 | 1.42 | 15.86 | 91180.00 |
| capsule | gpcc | lossygeom_raht_r06 | 2 | 51.83 | 69.72 | 74.47 | 51.50 | 0.19 | 0.11 | 2.24 | 1.24 | 14.66 | 91116.00 |
| capsule | vpcc | ai_r1 | 2 | 41.81 | 60.43 | 65.24 | 30.13 | 0.28 | 0.11 | 3.10 | 1.37 | 15.20 | 91052.00 |
| capsule | vpcc | ai_r2 | 2 | 47.22 | 62.36 | 67.17 | 34.73 | 0.28 | 0.11 | 3.18 | 1.12 | 15.89 | 91180.00 |
| capsule | vpcc | ai_r3 | 2 | 52.23 | 63.25 | 68.12 | 38.21 | 0.27 | 0.10 | 3.21 | 1.24 | 15.33 | 91180.00 |
| capsule | vpcc | ai_r4 | 2 | 57.33 | 67.99 | 72.85 | 42.88 | 0.27 | 0.10 | 3.22 | 1.20 | 15.24 | 90988.00 |
| capsule | vpcc | ai_r5 | 2 | 61.86 | inf (lossless) | inf (lossless) | 48.47 | 0.27 | 0.11 | 3.07 | 1.13 | 15.58 | 90732.00 |
| capsule_dense | gpcc | lossless | 2 | 54.88 | inf (lossless) | inf (lossless) | inf (lossless) | 0.26 | 0.15 | 3.07 | 1.69 | 19.85 | 91180.00 |
| capsule_dense | gpcc | lossygeom_raht_r01 | 2 | 7.18 | 52.83 | 56.49 | 25.19 | 0.22 | 0.10 | 2.72 | 1.05 | 17.23 | 90924.00 |
| capsule_dense | gpcc | lossygeom_raht_r02 | 2 | 17.15 | 58.45 | 62.99 | 31.07 | 0.33 | 0.13 | 3.99 | 1.58 | 20.10 | 91180.00 |
| capsule_dense | gpcc | lossygeom_raht_r03 | 2 | 26.05 | 62.35 | 67.08 | 36.03 | 0.33 | 0.14 | 4.11 | 1.74 | 18.52 | 91180.00 |
| capsule_dense | gpcc | lossygeom_raht_r04 | 2 | 32.88 | 63.23 | 67.99 | 39.75 | 0.33 | 0.14 | 3.86 | 1.57 | 18.53 | 91180.00 |
| capsule_dense | gpcc | lossygeom_raht_r05 | 2 | 43.09 | 67.99 | 72.84 | 45.69 | 0.31 | 0.16 | 3.61 | 1.87 | 20.28 | 91116.00 |
| capsule_dense | gpcc | lossygeom_raht_r06 | 2 | 48.68 | 69.73 | 74.57 | 49.91 | 0.29 | 0.15 | 3.28 | 1.53 | 18.17 | 90988.00 |
| capsule_dense | vpcc | ai_r1 | 2 | 41.33 | 60.44 | 65.23 | 30.14 | 0.47 | 0.13 | 5.30 | 1.24 | 21.38 | 90988.00 |
| capsule_dense | vpcc | ai_r2 | 2 | 46.61 | 62.35 | 67.25 | 34.72 | 0.46 | 0.13 | 5.54 | 1.45 | 20.73 | 91180.00 |
| capsule_dense | vpcc | ai_r3 | 2 | 51.67 | 63.23 | 68.10 | 37.81 | 0.46 | 0.15 | 5.54 | 1.68 | 21.21 | 91180.00 |
| capsule_dense | vpcc | ai_r4 | 2 | 56.81 | 67.99 | 72.85 | 42.55 | 0.46 | 0.13 | 5.83 | 1.52 | 22.07 | 91244.00 |
| capsule_dense | vpcc | ai_r5 | 2 | 61.36 | inf (lossless) | inf (lossless) | 48.54 | 0.45 | 0.12 | 5.28 | 1.52 | 20.27 | 90860.00 |

## 4. Pipeline-stage energy

Methods: **process_window / probe_window = direct measurements** of the selected energy domain; **estimated_differential** and **estimated_time_share = estimates** (see docs/energy_measurement.md).

### 4.1 Direct, per process (median energy above idle, J)

| codec | operating_point | prep.process | enc.process | dec.process | eval.process | eval.pc_error | pipeline.total |
|---|---|---|---|---|---|---|---|
| gpcc | lossless | 1.06 | 2.50 | 1.47 | 5.19 | 4.87 | 17.07 |
| gpcc | lossygeom_raht_r01 | 0.96 | 2.46 | 0.97 | 4.32 | 4.28 | 15.30 |
| gpcc | lossygeom_raht_r02 | 0.89 | 3.28 | 1.32 | 4.92 | 4.91 | 17.14 |
| gpcc | lossygeom_raht_r03 | 0.95 | 3.31 | 1.49 | 4.45 | 4.38 | 16.60 |
| gpcc | lossygeom_raht_r04 | 0.96 | 3.13 | 1.43 | 4.52 | 4.61 | 16.89 |
| gpcc | lossygeom_raht_r05 | 0.98 | 2.86 | 1.65 | 5.04 | 5.22 | 18.07 |
| gpcc | lossygeom_raht_r06 | 1.04 | 2.76 | 1.39 | 4.61 | 4.45 | 16.41 |
| vpcc | ai_r1 | 1.02 | 4.20 | 1.30 | 4.91 | 5.01 | 18.29 |
| vpcc | ai_r2 | 1.03 | 4.36 | 1.28 | 4.93 | 4.84 | 18.31 |
| vpcc | ai_r3 | 0.74 | 4.37 | 1.46 | 4.92 | 4.60 | 18.27 |
| vpcc | ai_r4 | 0.92 | 4.52 | 1.36 | 4.72 | 4.99 | 18.66 |
| vpcc | ai_r5 | 0.87 | 4.18 | 1.33 | 4.51 | 4.61 | 17.93 |

Python interpreter start-up per stage (overhead): median 0.035 s, 0.224 J above idle. It is included in prep/eval process energies.

### 4.2 Direct, inside processes (probe windows)

| codec | operating_point | stage | nesting_depth | elapsed_s_median | energy_above_idle_j_median | any_below_resolution |
|---|---|---|---|---|---|---|
| gpcc | lossless | dec.attribute | 0.000 | 0.025 | 0.295 | True |
| gpcc | lossless | dec.geometry | 0.000 | 0.012 | 0.147 | True |
| gpcc | lossless | dec.read_bitstream | 0.000 | 0.000 | 0.001 | True |
| gpcc | lossless | dec.write_output | 0.000 | 0.001 | 0.011 | True |
| gpcc | lossless | enc.attribute | 0.000 | 0.053 | 0.590 | True |
| gpcc | lossless | enc.geometry | 0.000 | 0.040 | 0.397 | True |
| gpcc | lossless | enc.read_input | 0.000 | 0.001 | 0.006 | True |
| gpcc | lossless | enc.write_bitstream | 0.000 | 0.000 | 0.001 | True |
| gpcc | lossless | eval.attribute | 0.000 | 0.022 | 0.296 | True |
| gpcc | lossless | eval.geometry_d1_d2 | 0.000 | 0.021 | 0.290 | True |
| gpcc | lossless | eval.load | 0.000 | 0.001 | 0.017 | True |
| gpcc | lossless | eval.lossless_check | 0.000 | 0.026 | 0.292 | True |
| gpcc | lossless | eval.normals | 0.000 | 0.039 | 0.677 | True |
| gpcc | lossless | prep.convert | 0.000 | 0.000 | 0.000 | True |
| gpcc | lossless | prep.read_parse | 0.000 | 0.004 | 0.061 | True |
| gpcc | lossless | prep.write | 0.000 | 0.000 | 0.002 | True |
| gpcc | lossless | write.output_proxy | 0.000 | 0.000 | 0.003 | True |
| gpcc | lossless | dec.geometry | 0.000 | 0.012 | 0.125 | True |
| gpcc | lossless | dec.read_bitstream | 0.000 | 0.000 | 0.000 | True |
| gpcc | lossless | dec.write_output | 0.000 | 0.000 | 0.004 | True |
| gpcc | lossless | enc.geometry | 0.000 | 0.039 | 0.361 | True |
| gpcc | lossless | enc.read_input | 0.000 | 0.001 | 0.009 | True |
| gpcc | lossless | enc.write_bitstream | 0.000 | 0.000 | 0.001 | True |
| gpcc | lossless | prep.convert | 0.000 | 0.000 | 0.000 | True |
| gpcc | lossless | prep.read_parse | 0.000 | 0.005 | 0.030 | True |
| gpcc | lossless | prep.write | 0.000 | 0.000 | 0.002 | True |
| gpcc | lossless | write.output_proxy | 0.000 | 0.000 | 0.002 | True |
| gpcc | lossygeom_raht_r01 | dec.attribute | 0.000 | 0.012 | 0.113 | True |
| gpcc | lossygeom_raht_r01 | dec.geometry | 0.000 | 0.006 | 0.057 | True |
| gpcc | lossygeom_raht_r01 | dec.read_bitstream | 0.000 | 0.000 | 0.000 | True |
| gpcc | lossygeom_raht_r01 | dec.write_output | 0.000 | 0.000 | 0.004 | True |
| gpcc | lossygeom_raht_r01 | enc.attribute | 0.000 | 0.030 | 0.331 | True |
| gpcc | lossygeom_raht_r01 | enc.geometry | 0.000 | 0.067 | 0.684 | True |
| gpcc | lossygeom_raht_r01 | enc.read_input | 0.000 | 0.001 | 0.006 | True |
| gpcc | lossygeom_raht_r01 | enc.write_bitstream | 0.000 | 0.000 | 0.001 | True |
| gpcc | lossygeom_raht_r01 | eval.attribute | 0.000 | 0.020 | 0.308 | True |
| gpcc | lossygeom_raht_r01 | eval.geometry_d1_d2 | 0.000 | 0.015 | 0.279 | True |
| gpcc | lossygeom_raht_r01 | eval.load | 0.000 | 0.001 | 0.011 | True |
| gpcc | lossygeom_raht_r01 | eval.normals | 0.000 | 0.036 | 0.598 | True |
| gpcc | lossygeom_raht_r01 | prep.convert | 0.000 | 0.000 | 0.000 | True |
| gpcc | lossygeom_raht_r01 | prep.read_parse | 0.000 | 0.005 | 0.040 | True |
| gpcc | lossygeom_raht_r01 | prep.write | 0.000 | 0.000 | 0.003 | True |
| gpcc | lossygeom_raht_r01 | write.output_proxy | 0.000 | 0.000 | 0.004 | True |
| gpcc | lossygeom_raht_r01 | dec.geometry | 0.000 | 0.006 | 0.051 | True |
| gpcc | lossygeom_raht_r01 | dec.read_bitstream | 0.000 | 0.000 | 0.000 | True |
| gpcc | lossygeom_raht_r01 | dec.write_output | 0.000 | 0.000 | 0.002 | True |
| gpcc | lossygeom_raht_r01 | enc.geometry | 0.000 | 0.068 | 0.805 | True |
| gpcc | lossygeom_raht_r01 | enc.read_input | 0.000 | 0.001 | 0.008 | True |
| gpcc | lossygeom_raht_r01 | enc.write_bitstream | 0.000 | 0.000 | 0.001 | True |
| gpcc | lossygeom_raht_r01 | prep.convert | 0.000 | 0.000 | 0.000 | True |
| gpcc | lossygeom_raht_r01 | prep.read_parse | 0.000 | 0.005 | 0.054 | True |
| gpcc | lossygeom_raht_r01 | prep.write | 0.000 | 0.000 | 0.004 | True |
| gpcc | lossygeom_raht_r01 | write.output_proxy | 0.000 | 0.000 | 0.004 | True |
| gpcc | lossygeom_raht_r02 | dec.attribute | 0.000 | 0.020 | 0.312 | True |
| gpcc | lossygeom_raht_r02 | dec.geometry | 0.000 | 0.010 | 0.078 | True |
| gpcc | lossygeom_raht_r02 | dec.read_bitstream | 0.000 | 0.000 | 0.000 | True |
| gpcc | lossygeom_raht_r02 | dec.write_output | 0.000 | 0.000 | 0.005 | True |
| gpcc | lossygeom_raht_r02 | enc.attribute | 0.000 | 0.047 | 0.599 | True |
| gpcc | lossygeom_raht_r02 | enc.geometry | 0.000 | 0.102 | 1.088 | True |
| gpcc | lossygeom_raht_r02 | enc.read_input | 0.000 | 0.001 | 0.009 | True |

_1232 more rows in the CSV._

### 4.3 Estimates

Differential (full minus geometry-only):

| codec | frame_id | operating_point | stage_estimated | attribute_encoding_energy_j | attribute_encoding_energy_j_ci95_lo | attribute_encoding_energy_j_ci95_hi | attribute_decoding_energy_j | resolved |
|---|---|---|---|---|---|---|---|---|
| gpcc | capsule_0100 | lossless | attribute_encoding | 0.47 | 0.12 | 0.97 | - | True |
| gpcc | capsule_0100 | lossygeom_raht_r01 | attribute_encoding | 0.58 | 0.03 | 0.86 | - | True |
| gpcc | capsule_0100 | lossygeom_raht_r02 | attribute_encoding | 0.50 | 0.24 | 0.99 | - | True |
| gpcc | capsule_0100 | lossygeom_raht_r03 | attribute_encoding | 0.66 | 0.43 | 1.09 | - | True |
| gpcc | capsule_0100 | lossygeom_raht_r04 | attribute_encoding | 0.49 | -0.66 | 1.03 | - | False |
| gpcc | capsule_0100 | lossygeom_raht_r05 | attribute_encoding | 0.74 | 0.45 | 0.82 | - | True |
| gpcc | capsule_0100 | lossygeom_raht_r06 | attribute_encoding | 1.01 | 0.55 | 1.38 | - | True |
| gpcc | capsule_0101 | lossless | attribute_encoding | 0.68 | 0.52 | 1.38 | - | True |
| gpcc | capsule_0101 | lossygeom_raht_r01 | attribute_encoding | 0.64 | 0.48 | 1.11 | - | True |
| gpcc | capsule_0101 | lossygeom_raht_r02 | attribute_encoding | 0.17 | -0.11 | 1.03 | - | False |
| gpcc | capsule_0101 | lossygeom_raht_r03 | attribute_encoding | 0.80 | 0.19 | 1.45 | - | True |
| gpcc | capsule_0101 | lossygeom_raht_r04 | attribute_encoding | 0.53 | 0.11 | 0.82 | - | True |
| gpcc | capsule_0101 | lossygeom_raht_r05 | attribute_encoding | 0.30 | 0.16 | 0.78 | - | True |
| gpcc | capsule_0101 | lossygeom_raht_r06 | attribute_encoding | 0.61 | 0.50 | 1.20 | - | True |
| gpcc | capsule_dense_0100 | lossless | attribute_encoding | 1.21 | 0.50 | 1.81 | - | True |
| gpcc | capsule_dense_0100 | lossygeom_raht_r01 | attribute_encoding | 0.55 | -0.26 | 0.80 | - | False |
| gpcc | capsule_dense_0100 | lossygeom_raht_r02 | attribute_encoding | 0.89 | 0.18 | 1.84 | - | True |
| gpcc | capsule_dense_0100 | lossygeom_raht_r03 | attribute_encoding | 1.54 | 0.97 | 1.95 | - | True |
| gpcc | capsule_dense_0100 | lossygeom_raht_r04 | attribute_encoding | 1.34 | 0.92 | 1.92 | - | True |
| gpcc | capsule_dense_0100 | lossygeom_raht_r05 | attribute_encoding | 1.54 | 0.89 | 1.79 | - | True |
| gpcc | capsule_dense_0100 | lossygeom_raht_r06 | attribute_encoding | 0.88 | 0.25 | 1.55 | - | True |
| gpcc | capsule_dense_0101 | lossless | attribute_encoding | 1.63 | 1.09 | 1.87 | - | True |
| gpcc | capsule_dense_0101 | lossygeom_raht_r01 | attribute_encoding | 0.91 | 0.15 | 1.34 | - | True |
| gpcc | capsule_dense_0101 | lossygeom_raht_r02 | attribute_encoding | 1.05 | 0.53 | 1.80 | - | True |
| gpcc | capsule_dense_0101 | lossygeom_raht_r03 | attribute_encoding | 1.24 | -0.02 | 1.76 | - | False |
| gpcc | capsule_dense_0101 | lossygeom_raht_r04 | attribute_encoding | 1.35 | 0.48 | 1.78 | - | True |
| gpcc | capsule_dense_0101 | lossygeom_raht_r05 | attribute_encoding | 1.20 | 0.84 | 1.66 | - | True |
| gpcc | capsule_dense_0101 | lossygeom_raht_r06 | attribute_encoding | 0.84 | 0.45 | 1.22 | - | True |
| vpcc | capsule_0100 | ai_r1 | attribute_encoding | 1.14 | -0.32 | 1.45 | - | False |
| vpcc | capsule_0100 | ai_r2 | attribute_encoding | 0.89 | 0.77 | 1.12 | - | True |
| vpcc | capsule_0100 | ai_r3 | attribute_encoding | 0.94 | 0.77 | 1.41 | - | True |
| vpcc | capsule_0100 | ai_r4 | attribute_encoding | 1.18 | 0.29 | 1.30 | - | True |
| vpcc | capsule_0100 | ai_r5 | attribute_encoding | 0.84 | 0.30 | 1.46 | - | True |
| vpcc | capsule_0101 | ai_r1 | attribute_encoding | 0.55 | -0.29 | 0.80 | - | False |
| vpcc | capsule_0101 | ai_r2 | attribute_encoding | 0.78 | 0.58 | 1.17 | - | True |
| vpcc | capsule_0101 | ai_r3 | attribute_encoding | 0.57 | 0.30 | 0.67 | - | True |
| vpcc | capsule_0101 | ai_r4 | attribute_encoding | 0.62 | 0.21 | 1.61 | - | True |
| vpcc | capsule_0101 | ai_r5 | attribute_encoding | 1.00 | 0.63 | 1.16 | - | True |
| vpcc | capsule_dense_0100 | ai_r1 | attribute_encoding | 1.02 | 0.35 | 1.92 | - | True |
| vpcc | capsule_dense_0100 | ai_r2 | attribute_encoding | 1.52 | 0.99 | 1.99 | - | True |
| vpcc | capsule_dense_0100 | ai_r3 | attribute_encoding | 1.86 | 1.35 | 2.17 | - | True |
| vpcc | capsule_dense_0100 | ai_r4 | attribute_encoding | 1.54 | -0.05 | 2.39 | - | False |
| vpcc | capsule_dense_0100 | ai_r5 | attribute_encoding | 1.30 | 1.11 | 1.55 | - | True |
| vpcc | capsule_dense_0101 | ai_r1 | attribute_encoding | 1.40 | 1.08 | 1.98 | - | True |
| vpcc | capsule_dense_0101 | ai_r2 | attribute_encoding | 1.38 | 0.88 | 2.14 | - | True |
| vpcc | capsule_dense_0101 | ai_r3 | attribute_encoding | 1.89 | 1.27 | 2.13 | - | True |
| vpcc | capsule_dense_0101 | ai_r4 | attribute_encoding | 1.78 | 1.26 | 2.28 | - | True |
| vpcc | capsule_dense_0101 | ai_r5 | attribute_encoding | 1.15 | 0.84 | 2.09 | - | True |
| gpcc | capsule_0100 | lossless | attribute_decoding | - | - | - | 0.25 | False |
| gpcc | capsule_0100 | lossygeom_raht_r01 | attribute_decoding | - | - | - | 0.23 | False |
| gpcc | capsule_0100 | lossygeom_raht_r02 | attribute_decoding | - | - | - | 0.36 | True |
| gpcc | capsule_0100 | lossygeom_raht_r03 | attribute_decoding | - | - | - | 0.29 | False |
| gpcc | capsule_0100 | lossygeom_raht_r04 | attribute_decoding | - | - | - | 0.19 | False |
| gpcc | capsule_0100 | lossygeom_raht_r05 | attribute_decoding | - | - | - | 0.49 | False |
| gpcc | capsule_0100 | lossygeom_raht_r06 | attribute_decoding | - | - | - | 0.55 | True |
| gpcc | capsule_0101 | lossless | attribute_decoding | - | - | - | 0.38 | False |
| gpcc | capsule_0101 | lossygeom_raht_r01 | attribute_decoding | - | - | - | -0.14 | False |
| gpcc | capsule_0101 | lossygeom_raht_r02 | attribute_decoding | - | - | - | -0.32 | False |
| gpcc | capsule_0101 | lossygeom_raht_r03 | attribute_decoding | - | - | - | 0.42 | False |
| gpcc | capsule_0101 | lossygeom_raht_r04 | attribute_decoding | - | - | - | 0.71 | True |

_36 more rows in the CSV._

Time share (codec-reported stage CPU time x process energy):

| codec | operating_point | stage | share | energy_above_idle_j_est |
|---|---|---|---|---|
| gpcc | lossless | dec.est.geometry_time | 1.006 | 1.306 |
| gpcc | lossless | enc.est.attribute_time | 0.390 | 0.931 |
| gpcc | lossless | enc.est.geometry_time | 0.337 | 0.713 |
| gpcc | lossygeom_raht_r01 | dec.est.geometry_time | 0.990 | 0.954 |
| gpcc | lossygeom_raht_r01 | enc.est.attribute_time | 0.199 | 0.488 |
| gpcc | lossygeom_raht_r01 | enc.est.geometry_time | 0.480 | 1.042 |
| gpcc | lossygeom_raht_r02 | dec.est.geometry_time | 0.989 | 1.194 |
| gpcc | lossygeom_raht_r02 | enc.est.attribute_time | 0.237 | 0.761 |
| gpcc | lossygeom_raht_r02 | enc.est.geometry_time | 0.568 | 1.690 |
| gpcc | lossygeom_raht_r03 | dec.est.geometry_time | 0.989 | 1.169 |
| gpcc | lossygeom_raht_r03 | enc.est.attribute_time | 0.256 | 0.862 |
| gpcc | lossygeom_raht_r03 | enc.est.geometry_time | 0.502 | 1.382 |
| gpcc | lossygeom_raht_r04 | dec.est.geometry_time | 1.006 | 1.184 |
| gpcc | lossygeom_raht_r04 | enc.est.attribute_time | 0.307 | 0.941 |
| gpcc | lossygeom_raht_r04 | enc.est.geometry_time | 0.490 | 1.386 |
| gpcc | lossygeom_raht_r05 | dec.est.geometry_time | 1.032 | 1.368 |
| gpcc | lossygeom_raht_r05 | enc.est.attribute_time | 0.342 | 0.944 |
| gpcc | lossygeom_raht_r05 | enc.est.geometry_time | 0.424 | 1.027 |
| gpcc | lossygeom_raht_r06 | dec.est.geometry_time | 0.989 | 1.166 |
| gpcc | lossygeom_raht_r06 | enc.est.attribute_time | 0.360 | 0.971 |
| gpcc | lossygeom_raht_r06 | enc.est.geometry_time | 0.429 | 0.992 |

## 5. Codec comparison at equal quality

| sequence | reference | test | quality | metric | value_pct | shared_q_lo | shared_q_hi | status |
|---|---|---|---|---|---|---|---|---|
| capsule | gpcc:lossygeom_raht | vpcc:ai | d1_psnr | BD-rate | 39.57 | 60.43 | 67.99 | ok |
| capsule | gpcc:lossygeom_raht | vpcc:ai | d1_psnr | BD-energy (encode) | 37.36 | 60.43 | 67.99 | ok |
| capsule | gpcc:lossygeom_raht | vpcc:ai | d1_psnr | BD-energy (decode) | -7.38 | 60.43 | 67.99 | ok |
| capsule | gpcc:lossygeom_raht | vpcc:ai | d1_psnr | BD-energy (encode+decode) | 20.82 | 60.43 | 67.99 | ok |
| capsule | gpcc:lossygeom_raht | vpcc:ai | d1_psnr | BD-time (encode) | 29.66 | 60.43 | 67.99 | ok |
| capsule | gpcc:lossygeom_raht | vpcc:ai | d1_psnr | BD-time (decode) | -11.37 | 60.43 | 67.99 | ok |
| capsule | gpcc:lossygeom_raht | vpcc:ai | d2_psnr | BD-rate | 38.94 | 65.24 | 72.85 | ok |
| capsule | gpcc:lossygeom_raht | vpcc:ai | d2_psnr | BD-energy (encode) | 37.43 | 65.24 | 72.85 | ok |
| capsule | gpcc:lossygeom_raht | vpcc:ai | d2_psnr | BD-energy (decode) | -7.52 | 65.24 | 72.85 | ok |
| capsule | gpcc:lossygeom_raht | vpcc:ai | d2_psnr | BD-energy (encode+decode) | 20.83 | 65.24 | 72.85 | ok |
| capsule | gpcc:lossygeom_raht | vpcc:ai | d2_psnr | BD-time (encode) | 29.78 | 65.24 | 72.85 | ok |
| capsule | gpcc:lossygeom_raht | vpcc:ai | d2_psnr | BD-time (decode) | -11.39 | 65.24 | 72.85 | ok |
| capsule | gpcc:lossygeom_raht | vpcc:ai | y_psnr | BD-rate | 55.60 | 30.13 | 48.47 | ok |
| capsule | gpcc:lossygeom_raht | vpcc:ai | y_psnr | BD-energy (encode) | 33.25 | 30.13 | 48.47 | ok |
| capsule | gpcc:lossygeom_raht | vpcc:ai | y_psnr | BD-energy (decode) | -5.39 | 30.13 | 48.47 | ok |
| capsule | gpcc:lossygeom_raht | vpcc:ai | y_psnr | BD-energy (encode+decode) | 19.87 | 30.13 | 48.47 | ok |
| capsule | gpcc:lossygeom_raht | vpcc:ai | y_psnr | BD-time (encode) | 25.90 | 30.13 | 48.47 | ok |
| capsule | gpcc:lossygeom_raht | vpcc:ai | y_psnr | BD-time (decode) | -8.22 | 30.13 | 48.47 | ok |
| capsule_dense | gpcc:lossygeom_raht | vpcc:ai | d1_psnr | BD-rate | 56.79 | 60.44 | 67.99 | ok |
| capsule_dense | gpcc:lossygeom_raht | vpcc:ai | d1_psnr | BD-energy (encode) | 44.92 | 60.44 | 67.99 | ok |
| capsule_dense | gpcc:lossygeom_raht | vpcc:ai | d1_psnr | BD-energy (decode) | -9.80 | 60.44 | 67.99 | ok |
| capsule_dense | gpcc:lossygeom_raht | vpcc:ai | d1_psnr | BD-energy (encode+decode) | 29.48 | 60.44 | 67.99 | ok |
| capsule_dense | gpcc:lossygeom_raht | vpcc:ai | d1_psnr | BD-time (encode) | 41.32 | 60.44 | 67.99 | ok |
| capsule_dense | gpcc:lossygeom_raht | vpcc:ai | d1_psnr | BD-time (decode) | -6.88 | 60.44 | 67.99 | ok |
| capsule_dense | gpcc:lossygeom_raht | vpcc:ai | d2_psnr | BD-rate | 55.43 | 65.23 | 72.85 | ok |
| capsule_dense | gpcc:lossygeom_raht | vpcc:ai | d2_psnr | BD-energy (encode) | 44.97 | 65.23 | 72.85 | ok |
| capsule_dense | gpcc:lossygeom_raht | vpcc:ai | d2_psnr | BD-energy (decode) | -10.11 | 65.23 | 72.85 | ok |
| capsule_dense | gpcc:lossygeom_raht | vpcc:ai | d2_psnr | BD-energy (encode+decode) | 29.44 | 65.23 | 72.85 | ok |
| capsule_dense | gpcc:lossygeom_raht | vpcc:ai | d2_psnr | BD-time (encode) | 41.39 | 65.23 | 72.85 | ok |
| capsule_dense | gpcc:lossygeom_raht | vpcc:ai | d2_psnr | BD-time (decode) | -7.06 | 65.23 | 72.85 | ok |
| capsule_dense | gpcc:lossygeom_raht | vpcc:ai | y_psnr | BD-rate | 71.15 | 30.14 | 48.54 | ok |
| capsule_dense | gpcc:lossygeom_raht | vpcc:ai | y_psnr | BD-energy (encode) | 45.08 | 30.14 | 48.54 | ok |
| capsule_dense | gpcc:lossygeom_raht | vpcc:ai | y_psnr | BD-energy (decode) | -11.74 | 30.14 | 48.54 | ok |
| capsule_dense | gpcc:lossygeom_raht | vpcc:ai | y_psnr | BD-energy (encode+decode) | 28.63 | 30.14 | 48.54 | ok |
| capsule_dense | gpcc:lossygeom_raht | vpcc:ai | y_psnr | BD-time (encode) | 41.71 | 30.14 | 48.54 | ok |
| capsule_dense | gpcc:lossygeom_raht | vpcc:ai | y_psnr | BD-time (decode) | -9.60 | 30.14 | 48.54 | ok |

BD values are computed only over the shared quality range (never extrapolated). 'BD-energy'/'BD-time' apply the Bjøntegaard procedure to energy/time instead of rate: a project-specific measure, not an MPEG metric.

### Preferred configuration per criterion and quality band

| dataset | sequence | band | best_bpp_total | best_encode_elapsed_s | best_decode_elapsed_s | best_encode_energy_above_idle_j | best_decode_energy_above_idle_j | best_codec_energy_above_idle_j | best_pipeline_energy_above_idle_j |
|---|---|---|---|---|---|---|---|---|---|
| synthetic | capsule | D1 60.4-63.5 dB | gpcc:lossygeom_raht_r03 | gpcc:lossygeom_raht_r04 | vpcc:ai_r3 | gpcc:lossygeom_raht_r04 | vpcc:ai_r2 | gpcc:lossygeom_raht_r04 | gpcc:lossygeom_raht_r03 |
| synthetic | capsule | D1 66.6-69.7 dB | gpcc:lossygeom_raht_r05 | gpcc:lossygeom_raht_r05 | vpcc:ai_r4 | gpcc:lossygeom_raht_r05 | vpcc:ai_r4 | gpcc:lossygeom_raht_r05 | gpcc:lossygeom_raht_r06 |
| synthetic | capsule_dense | D1 60.4-63.5 dB | gpcc:lossygeom_raht_r03 | gpcc:lossygeom_raht_r04 | vpcc:ai_r1 | gpcc:lossygeom_raht_r04 | vpcc:ai_r1 | gpcc:lossygeom_raht_r04 | gpcc:lossygeom_raht_r03 |
| synthetic | capsule_dense | D1 66.6-69.7 dB | gpcc:lossygeom_raht_r05 | gpcc:lossygeom_raht_r06 | vpcc:ai_r4 | gpcc:lossygeom_raht_r06 | vpcc:ai_r4 | gpcc:lossygeom_raht_r06 | gpcc:lossygeom_raht_r06 |

## 6. Figures

![rd_geometry_d1.png](figures/rd_geometry_d1.png)

![rd_geometry_d2.png](figures/rd_geometry_d2.png)

![rd_colour_y.png](figures/rd_colour_y.png)

![time_encode_vs_bpp.png](figures/time_encode_vs_bpp.png)

![d1_vs_time_encode.png](figures/d1_vs_time_encode.png)

![time_decode_vs_bpp.png](figures/time_decode_vs_bpp.png)

![d1_vs_time_decode.png](figures/d1_vs_time_decode.png)

![energy_encode_vs_bpp.png](figures/energy_encode_vs_bpp.png)

![d1_vs_energy_encode.png](figures/d1_vs_energy_encode.png)

![energy_decode_vs_bpp.png](figures/energy_decode_vs_bpp.png)

![d1_vs_energy_decode.png](figures/d1_vs_energy_decode.png)

![energy_codec_total_vs_bpp.png](figures/energy_codec_total_vs_bpp.png)

![d1_vs_energy_codec_total.png](figures/d1_vs_energy_codec_total.png)

![energy_pipeline_total_vs_bpp.png](figures/energy_pipeline_total_vs_bpp.png)

![d1_vs_energy_pipeline_total.png](figures/d1_vs_energy_pipeline_total.png)

![memory_encode_vs_bpp.png](figures/memory_encode_vs_bpp.png)

![memory_decode_vs_bpp.png](figures/memory_decode_vs_bpp.png)

![variability_encode_energy.png](figures/variability_encode_energy.png)

![variability_bpp.png](figures/variability_bpp.png)

![lossless_comparison.png](figures/lossless_comparison.png)

![stage_energy_breakdown.png](figures/stage_energy_breakdown.png)

![codec_internal_stages.png](figures/codec_internal_stages.png)

## 7. Limitations

- RAPL energy covers the CPU package only (on AMD: an on-die model estimate, no DRAM); storage, display, PSU losses and the rest of the laptop are excluded.
- Stage energies inside the codecs require a probe-patched build; without it only process-level energies (direct) and estimates are available.
- Absolute numbers depend on this machine, compiler, codec versions and configuration files; relative comparisons on the same machine are the defensible output.
