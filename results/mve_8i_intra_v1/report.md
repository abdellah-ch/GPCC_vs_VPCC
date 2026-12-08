# EcoPCC-Bench report: `mve_8i_intra_v1`

G-PCC (TMC13, lossy geometry + lossy colour, RAHT, CTC r01-r06, plus lossless) vs V-PCC (TMC2, all-intra, CTC r1-r5) on 3 frames of Longdress and 3 of Soldier, 5 repetitions, full pipeline energy (prep, encode, decode, evaluation).


## 1. Set-up

- Machine: AMD Ryzen 5 5625U with Radeon Graphics (amd), kernel 7.0.0-43-generic
- gpcc: TMC13 release-v23.0-rc2 (commit a3d15c5e73ba)
- vpcc: TMC2 release-v25.0 (commit d47e6ce87920)
- Machine state at start: governor ['performance'], boost enabled, AC online True, load 0.11
- **Energy domain used for all figures: `powercap:package-0` - CPU package (SoC) energy from RAPL counters. NOT whole-laptop energy.**
- Repetitions per configuration: 5; order randomised: True; warm-up chains per codec: 1

## 2. Measurement validity

- Chains completed: 360, failed: 0 (failures are listed in `raw/failures.jsonl`; none were discarded silently)
- Idle power per window (W): 6.08, 2.18, 2.32, 2.36, 2.35, 2.30, 2.14, 2.32, 2.31, 2.33, 2.33, 2.30, 2.12, 2.33, 2.32, 2.33, 2.17, 2.33, 2.32; drift start->end -61.8 %
- Pooled idle baseline used for 'above idle': 2.29 W (sd 0.09 W); windows deviating > 25 % from the median and excluded as contaminated by background activity: 1 (kept in raw/idle.jsonl)
- Energy windows flagged below counter resolution: 1985 of 5795 (indicative only)
- Sum of stage energies vs measured pipeline total: median gap 1.6 % (orchestrator, file-system and pauses between stages)
- Longest gap between energy samples: 0.027 s; chains where a gap could hide a counter wrap-around: 0 (must be 0)
- Operating points whose bitstream differed between repetitions: 0
- Lossless operating points bit-exact after decoding: {'gpcc/longdress_1300': True, 'gpcc/longdress_1350': True, 'gpcc/longdress_1349': True, 'gpcc/soldier_0834': True, 'gpcc/soldier_0690': True, 'gpcc/soldier_0835': True}

## 3. Rate, quality, time and energy (per sequence)

Values are the MEAN ACROSS FRAMES of the per-frame MEDIAN over repetitions; `__between_frames_std` columns in `tables/sequence_summary.csv` give the spread across frames.

| sequence | codec | operating_point | n_frames | bpp_total | d1_psnr | d2_psnr | y_psnr | encode_elapsed_s | decode_elapsed_s | encode_energy_above_idle_j | decode_energy_above_idle_j | pipeline_energy_above_idle_j | encode_peak_rss_kb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| longdress | gpcc | lossless | 3 | 12.60 | inf (lossless) | inf (lossless) | inf (lossless) | 11.29 | 11.91 | 273.79 | 241.42 | 647.02 | 206322.67 |
| longdress | gpcc | lossygeom_raht_r01 | 3 | 0.02 | 52.79 | 55.67 | 19.35 | 5.95 | 0.11 | 134.13 | 2.40 | 224.63 | 79176.00 |
| longdress | gpcc | lossygeom_raht_r02 | 3 | 0.08 | 58.44 | 62.22 | 21.45 | 5.08 | 0.39 | 122.90 | 9.55 | 229.99 | 84377.33 |
| longdress | gpcc | lossygeom_raht_r03 | 3 | 0.30 | 63.21 | 68.34 | 24.42 | 7.36 | 1.47 | 169.31 | 35.86 | 317.99 | 129950.67 |
| longdress | gpcc | lossygeom_raht_r04 | 3 | 0.89 | 67.98 | 73.30 | 28.11 | 11.91 | 3.22 | 272.24 | 71.34 | 451.74 | 232921.33 |
| longdress | gpcc | lossygeom_raht_r05 | 3 | 1.73 | 69.70 | 74.65 | 31.69 | 14.44 | 4.31 | 328.78 | 92.76 | 536.77 | 289681.33 |
| longdress | gpcc | lossygeom_raht_r06 | 3 | 2.96 | 70.40 | 75.20 | 35.19 | 15.88 | 4.85 | 317.15 | 78.36 | 526.12 | 327512.00 |
| longdress | vpcc | ai_r1 | 3 | 0.20 | 66.34 | 68.24 | 26.60 | 32.01 | 2.61 | 624.88 | 36.70 | 765.74 | 444612.00 |
| longdress | vpcc | ai_r2 | 3 | 0.34 | 68.15 | 70.10 | 28.78 | 33.46 | 2.79 | 568.40 | 46.64 | 732.01 | 445917.33 |
| longdress | vpcc | ai_r3 | 3 | 0.61 | 69.42 | 71.76 | 30.92 | 35.40 | 2.85 | 767.79 | 56.82 | 970.84 | 445945.33 |
| longdress | vpcc | ai_r4 | 3 | 1.15 | 70.60 | 73.01 | 33.01 | 38.63 | 2.89 | 722.93 | 40.11 | 868.12 | 446596.00 |
| longdress | vpcc | ai_r5 | 3 | 2.04 | 71.31 | 74.73 | 34.58 | 43.22 | 2.81 | 739.00 | 39.12 | 881.44 | 446537.33 |
| soldier | gpcc | lossless | 3 | 7.73 | inf (lossless) | inf (lossless) | inf (lossless) | 14.96 | 15.75 | 332.44 | 286.47 | 796.56 | 248950.67 |
| soldier | gpcc | lossygeom_raht_r01 | 3 | 0.02 | 52.80 | 55.53 | 21.67 | 8.03 | 0.14 | 200.71 | 3.66 | 329.82 | 103002.67 |
| soldier | gpcc | lossygeom_raht_r02 | 3 | 0.07 | 58.43 | 62.11 | 24.10 | 6.85 | 0.52 | 150.01 | 11.40 | 273.69 | 109936.00 |
| soldier | gpcc | lossygeom_raht_r03 | 3 | 0.25 | 63.21 | 68.36 | 27.67 | 9.91 | 1.97 | 234.07 | 44.14 | 401.20 | 169109.33 |
| soldier | gpcc | lossygeom_raht_r04 | 3 | 0.62 | 67.98 | 73.32 | 31.69 | 15.84 | 4.27 | 360.86 | 89.74 | 588.48 | 299676.00 |
| soldier | gpcc | lossygeom_raht_r05 | 3 | 0.97 | 69.71 | 74.68 | 35.32 | 19.29 | 5.74 | 399.12 | 112.41 | 651.65 | 381714.67 |
| soldier | gpcc | lossygeom_raht_r06 | 3 | 1.46 | 70.39 | 75.19 | 38.77 | 21.20 | 6.46 | 450.33 | 112.43 | 686.01 | 428574.67 |
| soldier | vpcc | ai_r1 | 3 | 0.13 | 65.96 | 67.77 | 29.67 | 43.55 | 3.41 | 763.54 | 55.87 | 963.36 | 1039334.67 |
| soldier | vpcc | ai_r2 | 3 | 0.21 | 67.77 | 69.80 | 31.98 | 45.14 | 3.69 | 746.64 | 51.15 | 935.12 | 1039238.67 |
| soldier | vpcc | ai_r3 | 3 | 0.35 | 69.19 | 71.53 | 34.28 | 46.99 | 3.77 | 866.29 | 52.10 | 1057.26 | 1039293.33 |
| soldier | vpcc | ai_r4 | 3 | 0.59 | 70.33 | 72.80 | 36.53 | 49.84 | 3.91 | 753.09 | 54.03 | 948.32 | 1039314.67 |
| soldier | vpcc | ai_r5 | 3 | 1.04 | 71.21 | 74.67 | 38.39 | 54.12 | 3.76 | 936.50 | 51.90 | 1122.01 | 1039256.00 |

## 4. Pipeline-stage energy

Methods: **process_window / probe_window = direct measurements** of the selected energy domain; **estimated_differential** and **estimated_time_share = estimates** (see docs/energy_measurement.md).

### 4.1 Direct, per process (median energy above idle, J)

| codec | operating_point | prep.process | enc.process | dec.process | eval.process | pipeline.total |
|---|---|---|---|---|---|---|
| gpcc | lossless | 11.13 | 303.12 | 263.95 | 135.28 | 721.79 |
| gpcc | lossygeom_raht_r01 | 11.20 | 167.42 | 3.03 | 90.02 | 277.23 |
| gpcc | lossygeom_raht_r02 | 11.06 | 136.46 | 10.48 | 87.44 | 251.84 |
| gpcc | lossygeom_raht_r03 | 11.22 | 201.69 | 40.00 | 103.29 | 359.59 |
| gpcc | lossygeom_raht_r04 | 11.10 | 316.55 | 80.54 | 104.24 | 520.11 |
| gpcc | lossygeom_raht_r05 | 10.98 | 363.95 | 102.58 | 115.48 | 594.21 |
| gpcc | lossygeom_raht_r06 | 10.96 | 383.74 | 95.39 | 92.78 | 606.07 |
| vpcc | ai_r1 | 11.23 | 694.21 | 46.28 | 100.08 | 864.55 |
| vpcc | ai_r2 | 10.60 | 657.52 | 48.90 | 106.44 | 833.56 |
| vpcc | ai_r3 | 11.24 | 817.04 | 54.46 | 114.35 | 1014.05 |
| vpcc | ai_r4 | 11.05 | 738.01 | 47.07 | 103.62 | 908.22 |
| vpcc | ai_r5 | 11.16 | 837.75 | 45.51 | 100.16 | 1001.73 |

Python interpreter start-up per stage (overhead): median 0.044 s, 0.766 J above idle. It is included in prep/eval process energies.

### 4.2 Direct, inside processes (probe windows)

| codec | operating_point | stage | nesting_depth | elapsed_s_median | energy_above_idle_j_median | any_below_resolution |
|---|---|---|---|---|---|---|
| gpcc | lossless | eval.attribute | 0.000 | 1.913 | 29.353 | False |
| gpcc | lossless | eval.geometry_d1_d2 | 0.000 | 0.719 | 13.037 | False |
| gpcc | lossless | eval.load | 0.000 | 0.343 | 6.340 | False |
| gpcc | lossless | eval.lossless_check | 0.000 | 2.270 | 27.499 | False |
| gpcc | lossless | eval.normals | 0.000 | 2.002 | 31.507 | False |
| gpcc | lossless | prep.convert | 0.000 | 0.000 | 0.000 | True |
| gpcc | lossless | prep.read_parse | 0.000 | 0.299 | 7.379 | False |
| gpcc | lossless | prep.write | 0.000 | 0.011 | 0.219 | True |
| gpcc | lossless | write.output_proxy | 0.000 | 0.039 | 0.371 | True |
| gpcc | lossygeom_raht_r01 | eval.attribute | 0.000 | 0.966 | 24.559 | False |
| gpcc | lossygeom_raht_r01 | eval.geometry_d1_d2 | 0.000 | 0.313 | 7.731 | False |
| gpcc | lossygeom_raht_r01 | eval.load | 0.000 | 0.042 | 0.918 | True |
| gpcc | lossygeom_raht_r01 | eval.normals | 0.000 | 1.965 | 46.093 | False |
| gpcc | lossygeom_raht_r01 | prep.convert | 0.000 | 0.000 | 0.000 | True |
| gpcc | lossygeom_raht_r01 | prep.read_parse | 0.000 | 0.297 | 7.573 | False |
| gpcc | lossygeom_raht_r01 | prep.write | 0.000 | 0.011 | 0.231 | True |
| gpcc | lossygeom_raht_r01 | write.output_proxy | 0.000 | 0.001 | 0.038 | True |
| gpcc | lossygeom_raht_r02 | eval.attribute | 0.000 | 1.021 | 26.127 | False |
| gpcc | lossygeom_raht_r02 | eval.geometry_d1_d2 | 0.000 | 0.351 | 8.551 | False |
| gpcc | lossygeom_raht_r02 | eval.load | 0.000 | 0.058 | 1.213 | True |
| gpcc | lossygeom_raht_r02 | eval.normals | 0.000 | 1.961 | 45.969 | False |
| gpcc | lossygeom_raht_r02 | prep.convert | 0.000 | 0.000 | 0.000 | True |
| gpcc | lossygeom_raht_r02 | prep.read_parse | 0.000 | 0.300 | 7.108 | False |
| gpcc | lossygeom_raht_r02 | prep.write | 0.000 | 0.011 | 0.211 | True |
| gpcc | lossygeom_raht_r02 | write.output_proxy | 0.000 | 0.004 | 0.102 | True |
| gpcc | lossygeom_raht_r03 | eval.attribute | 0.000 | 1.217 | 28.583 | False |
| gpcc | lossygeom_raht_r03 | eval.geometry_d1_d2 | 0.000 | 0.456 | 10.787 | False |
| gpcc | lossygeom_raht_r03 | eval.load | 0.000 | 0.120 | 2.673 | True |
| gpcc | lossygeom_raht_r03 | eval.normals | 0.000 | 2.006 | 46.352 | False |
| gpcc | lossygeom_raht_r03 | prep.convert | 0.000 | 0.000 | 0.000 | True |
| gpcc | lossygeom_raht_r03 | prep.read_parse | 0.000 | 0.304 | 7.943 | False |
| gpcc | lossygeom_raht_r03 | prep.write | 0.000 | 0.011 | 0.233 | True |
| gpcc | lossygeom_raht_r03 | write.output_proxy | 0.000 | 0.009 | 0.179 | True |
| gpcc | lossygeom_raht_r04 | eval.attribute | 0.000 | 1.515 | 23.800 | False |
| gpcc | lossygeom_raht_r04 | eval.geometry_d1_d2 | 0.000 | 0.580 | 10.537 | False |
| gpcc | lossygeom_raht_r04 | eval.load | 0.000 | 0.226 | 5.024 | False |
| gpcc | lossygeom_raht_r04 | eval.normals | 0.000 | 1.948 | 37.737 | False |
| gpcc | lossygeom_raht_r04 | prep.convert | 0.000 | 0.000 | 0.000 | True |
| gpcc | lossygeom_raht_r04 | prep.read_parse | 0.000 | 0.299 | 7.462 | False |
| gpcc | lossygeom_raht_r04 | prep.write | 0.000 | 0.011 | 0.222 | True |
| gpcc | lossygeom_raht_r04 | write.output_proxy | 0.000 | 0.022 | 0.235 | True |
| gpcc | lossygeom_raht_r05 | eval.attribute | 0.000 | 1.728 | 39.383 | False |
| gpcc | lossygeom_raht_r05 | eval.geometry_d1_d2 | 0.000 | 0.691 | 16.090 | False |
| gpcc | lossygeom_raht_r05 | eval.load | 0.000 | 0.293 | 6.608 | False |
| gpcc | lossygeom_raht_r05 | eval.normals | 0.000 | 2.024 | 45.430 | False |
| gpcc | lossygeom_raht_r05 | prep.convert | 0.000 | 0.000 | 0.000 | True |
| gpcc | lossygeom_raht_r05 | prep.read_parse | 0.000 | 0.301 | 7.672 | False |
| gpcc | lossygeom_raht_r05 | prep.write | 0.000 | 0.011 | 0.228 | True |
| gpcc | lossygeom_raht_r05 | write.output_proxy | 0.000 | 0.029 | 0.612 | True |
| gpcc | lossygeom_raht_r06 | eval.attribute | 0.000 | 1.798 | 25.867 | False |
| gpcc | lossygeom_raht_r06 | eval.geometry_d1_d2 | 0.000 | 0.700 | 12.872 | False |
| gpcc | lossygeom_raht_r06 | eval.load | 0.000 | 0.319 | 5.695 | False |
| gpcc | lossygeom_raht_r06 | eval.normals | 0.000 | 1.991 | 31.620 | False |
| gpcc | lossygeom_raht_r06 | prep.convert | 0.000 | 0.000 | 0.000 | True |
| gpcc | lossygeom_raht_r06 | prep.read_parse | 0.000 | 0.300 | 7.421 | False |
| gpcc | lossygeom_raht_r06 | prep.write | 0.000 | 0.011 | 0.190 | True |
| gpcc | lossygeom_raht_r06 | write.output_proxy | 0.000 | 0.035 | 0.360 | True |
| gpcc | lossless | eval.attribute | 0.000 | 1.853 | 28.945 | False |
| gpcc | lossless | eval.geometry_d1_d2 | 0.000 | 0.695 | 12.544 | False |
| gpcc | lossless | eval.load | 0.000 | 0.336 | 7.580 | False |

_522 more rows in the CSV._

### 4.3 Estimates

Differential (full minus geometry-only):

_no data_

Time share (codec-reported stage CPU time x process energy):

| codec | operating_point | stage | share | energy_above_idle_j_est |
|---|---|---|---|---|
| gpcc | lossless | dec.est.attribute_time | 0.813 | 217.468 |
| gpcc | lossless | dec.est.geometry_time | 0.070 | 18.371 |
| gpcc | lossless | enc.est.attribute_time | 0.782 | 221.236 |
| gpcc | lossless | enc.est.geometry_time | 0.173 | 48.671 |
| gpcc | lossygeom_raht_r01 | dec.est.attribute_time | 0.461 | 1.420 |
| gpcc | lossygeom_raht_r01 | dec.est.geometry_time | 0.208 | 0.614 |
| gpcc | lossygeom_raht_r01 | enc.est.attribute_time | 0.007 | 1.102 |
| gpcc | lossygeom_raht_r01 | enc.est.geometry_time | 0.005 | 0.867 |
| gpcc | lossygeom_raht_r02 | dec.est.attribute_time | 0.500 | 4.671 |
| gpcc | lossygeom_raht_r02 | dec.est.geometry_time | 0.188 | 1.837 |
| gpcc | lossygeom_raht_r02 | enc.est.attribute_time | 0.033 | 4.181 |
| gpcc | lossygeom_raht_r02 | enc.est.geometry_time | 0.025 | 3.108 |
| gpcc | lossygeom_raht_r03 | dec.est.attribute_time | 0.506 | 19.017 |
| gpcc | lossygeom_raht_r03 | dec.est.geometry_time | 0.180 | 6.712 |
| gpcc | lossygeom_raht_r03 | enc.est.attribute_time | 0.089 | 16.590 |
| gpcc | lossygeom_raht_r03 | enc.est.geometry_time | 0.068 | 13.069 |
| gpcc | lossygeom_raht_r04 | dec.est.attribute_time | 0.507 | 37.146 |
| gpcc | lossygeom_raht_r04 | dec.est.geometry_time | 0.178 | 13.069 |
| gpcc | lossygeom_raht_r04 | enc.est.attribute_time | 0.121 | 36.076 |
| gpcc | lossygeom_raht_r04 | enc.est.geometry_time | 0.097 | 28.632 |
| gpcc | lossygeom_raht_r05 | dec.est.attribute_time | 0.506 | 49.522 |
| gpcc | lossygeom_raht_r05 | dec.est.geometry_time | 0.177 | 17.617 |
| gpcc | lossygeom_raht_r05 | enc.est.attribute_time | 0.133 | 47.182 |
| gpcc | lossygeom_raht_r05 | enc.est.geometry_time | 0.106 | 36.776 |
| gpcc | lossygeom_raht_r06 | dec.est.attribute_time | 0.511 | 47.375 |
| gpcc | lossygeom_raht_r06 | dec.est.geometry_time | 0.177 | 16.702 |
| gpcc | lossygeom_raht_r06 | enc.est.attribute_time | 0.139 | 52.987 |
| gpcc | lossygeom_raht_r06 | enc.est.geometry_time | 0.109 | 41.301 |

## 5. Codec comparison at equal quality

| sequence | reference | test | quality | metric | value_pct | shared_q_lo | shared_q_hi | status |
|---|---|---|---|---|---|---|---|---|
| longdress | gpcc:lossygeom_raht | vpcc:ai | d1_psnr | BD-rate | -63.23 | 66.34 | 70.40 | ok |
| longdress | gpcc:lossygeom_raht | vpcc:ai | d1_psnr | BD-energy (encode) | 126.83 | 66.34 | 70.40 | ok |
| longdress | gpcc:lossygeom_raht | vpcc:ai | d1_psnr | BD-energy (decode) | -38.25 | 66.34 | 70.40 | ok |
| longdress | gpcc:lossygeom_raht | vpcc:ai | d1_psnr | BD-energy (encode+decode) | 94.01 | 66.34 | 70.40 | ok |
| longdress | gpcc:lossygeom_raht | vpcc:ai | d1_psnr | BD-time (encode) | 173.21 | 66.34 | 70.40 | ok |
| longdress | gpcc:lossygeom_raht | vpcc:ai | d1_psnr | BD-time (decode) | -19.42 | 66.34 | 70.40 | ok |
| longdress | gpcc:lossygeom_raht | vpcc:ai | d2_psnr | BD-rate | 0.49 | 68.24 | 74.73 | ok |
| longdress | gpcc:lossygeom_raht | vpcc:ai | d2_psnr | BD-energy (encode) | 193.96 | 68.24 | 74.73 | ok |
| longdress | gpcc:lossygeom_raht | vpcc:ai | d2_psnr | BD-energy (decode) | -20.53 | 68.24 | 74.73 | ok |
| longdress | gpcc:lossygeom_raht | vpcc:ai | d2_psnr | BD-energy (encode+decode) | 154.34 | 68.24 | 74.73 | ok |
| longdress | gpcc:lossygeom_raht | vpcc:ai | d2_psnr | BD-time (encode) | 262.68 | 68.24 | 74.73 | ok |
| longdress | gpcc:lossygeom_raht | vpcc:ai | d2_psnr | BD-time (decode) | 15.53 | 68.24 | 74.73 | ok |
| longdress | gpcc:lossygeom_raht | vpcc:ai | y_psnr | BD-rate | -58.40 | 26.60 | 34.58 | ok |
| longdress | gpcc:lossygeom_raht | vpcc:ai | y_psnr | BD-energy (encode) | 122.14 | 26.60 | 34.58 | ok |
| longdress | gpcc:lossygeom_raht | vpcc:ai | y_psnr | BD-energy (decode) | -44.49 | 26.60 | 34.58 | ok |
| longdress | gpcc:lossygeom_raht | vpcc:ai | y_psnr | BD-energy (encode+decode) | 87.68 | 26.60 | 34.58 | ok |
| longdress | gpcc:lossygeom_raht | vpcc:ai | y_psnr | BD-time (encode) | 165.64 | 26.60 | 34.58 | ok |
| longdress | gpcc:lossygeom_raht | vpcc:ai | y_psnr | BD-time (decode) | -27.10 | 26.60 | 34.58 | ok |
| soldier | gpcc:lossygeom_raht | vpcc:ai | d1_psnr | BD-rate | -62.37 | 65.96 | 70.39 | ok |
| soldier | gpcc:lossygeom_raht | vpcc:ai | d1_psnr | BD-energy (encode) | 115.52 | 65.96 | 70.39 | ok |
| soldier | gpcc:lossygeom_raht | vpcc:ai | d1_psnr | BD-energy (decode) | -42.95 | 65.96 | 70.39 | ok |
| soldier | gpcc:lossygeom_raht | vpcc:ai | d1_psnr | BD-energy (encode+decode) | 85.22 | 65.96 | 70.39 | ok |
| soldier | gpcc:lossygeom_raht | vpcc:ai | d1_psnr | BD-time (encode) | 182.13 | 65.96 | 70.39 | ok |
| soldier | gpcc:lossygeom_raht | vpcc:ai | d1_psnr | BD-time (decode) | -16.91 | 65.96 | 70.39 | ok |
| soldier | gpcc:lossygeom_raht | vpcc:ai | d2_psnr | BD-rate | -17.84 | 67.77 | 74.67 | ok |
| soldier | gpcc:lossygeom_raht | vpcc:ai | d2_psnr | BD-energy (encode) | 163.40 | 67.77 | 74.67 | ok |
| soldier | gpcc:lossygeom_raht | vpcc:ai | d2_psnr | BD-energy (decode) | -21.58 | 67.77 | 74.67 | ok |
| soldier | gpcc:lossygeom_raht | vpcc:ai | d2_psnr | BD-energy (encode+decode) | 131.52 | 67.77 | 74.67 | ok |
| soldier | gpcc:lossygeom_raht | vpcc:ai | d2_psnr | BD-time (encode) | 267.77 | 67.77 | 74.67 | ok |
| soldier | gpcc:lossygeom_raht | vpcc:ai | d2_psnr | BD-time (decode) | 20.86 | 67.77 | 74.67 | ok |
| soldier | gpcc:lossygeom_raht | vpcc:ai | y_psnr | BD-rate | -58.52 | 29.67 | 38.39 | ok |
| soldier | gpcc:lossygeom_raht | vpcc:ai | y_psnr | BD-energy (encode) | 107.29 | 29.67 | 38.39 | ok |
| soldier | gpcc:lossygeom_raht | vpcc:ai | y_psnr | BD-energy (decode) | -47.35 | 29.67 | 38.39 | ok |
| soldier | gpcc:lossygeom_raht | vpcc:ai | y_psnr | BD-energy (encode+decode) | 76.94 | 29.67 | 38.39 | ok |
| soldier | gpcc:lossygeom_raht | vpcc:ai | y_psnr | BD-time (encode) | 167.78 | 29.67 | 38.39 | ok |
| soldier | gpcc:lossygeom_raht | vpcc:ai | y_psnr | BD-time (decode) | -25.51 | 29.67 | 38.39 | ok |

BD values are computed only over the shared quality range (never extrapolated). 'BD-energy'/'BD-time' apply the Bjøntegaard procedure to energy/time instead of rate: a project-specific measure, not an MPEG metric.

### Preferred configuration per criterion and quality band

| dataset | sequence | band | best_bpp_total | best_encode_elapsed_s | best_decode_elapsed_s | best_encode_energy_above_idle_j | best_decode_energy_above_idle_j | best_codec_energy_above_idle_j | best_pipeline_energy_above_idle_j |
|---|---|---|---|---|---|---|---|---|---|
| 8iVFBv2 | longdress | D1 66.3-67.7 dB | vpcc:ai_r1 | vpcc:ai_r1 | vpcc:ai_r1 | vpcc:ai_r1 | vpcc:ai_r1 | vpcc:ai_r1 | vpcc:ai_r1 |
| 8iVFBv2 | longdress | D1 67.7-69.1 dB | vpcc:ai_r2 | gpcc:lossygeom_raht_r04 | vpcc:ai_r2 | gpcc:lossygeom_raht_r04 | vpcc:ai_r2 | gpcc:lossygeom_raht_r04 | gpcc:lossygeom_raht_r04 |
| 8iVFBv2 | longdress | D1 69.1-70.4 dB | vpcc:ai_r3 | gpcc:lossygeom_raht_r05 | vpcc:ai_r3 | gpcc:lossygeom_raht_r06 | vpcc:ai_r3 | gpcc:lossygeom_raht_r06 | gpcc:lossygeom_raht_r06 |
| 8iVFBv2 | soldier | D1 66.0-67.4 dB | vpcc:ai_r1 | vpcc:ai_r1 | vpcc:ai_r1 | vpcc:ai_r1 | vpcc:ai_r1 | vpcc:ai_r1 | vpcc:ai_r1 |
| 8iVFBv2 | soldier | D1 67.4-68.9 dB | vpcc:ai_r2 | gpcc:lossygeom_raht_r04 | vpcc:ai_r2 | gpcc:lossygeom_raht_r04 | vpcc:ai_r2 | gpcc:lossygeom_raht_r04 | gpcc:lossygeom_raht_r04 |
| 8iVFBv2 | soldier | D1 68.9-70.4 dB | vpcc:ai_r3 | gpcc:lossygeom_raht_r05 | vpcc:ai_r3 | gpcc:lossygeom_raht_r05 | vpcc:ai_r3 | gpcc:lossygeom_raht_r05 | gpcc:lossygeom_raht_r05 |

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

## 7. Limitations

- RAPL energy covers the CPU package only (on AMD: an on-die model estimate, no DRAM); storage, display, PSU losses and the rest of the laptop are excluded.
- Stage energies inside the codecs require a probe-patched build; without it only process-level energies (direct) and estimates are available.
- Absolute numbers depend on this machine, compiler, codec versions and configuration files; relative comparisons on the same machine are the defensible output.
