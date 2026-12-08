# EcoPCC-Bench report: `stage_profiling_v1`

Stage-level energy inside TMC13/TMC2 (probe builds): CTC frame of Longdress and Soldier, 3 operating points per codec, 10 repetitions.

## 1. Set-up

- Machine: AMD Ryzen 5 5625U with Radeon Graphics (amd), kernel 7.0.0-43-generic
- gpcc: TMC13+probes release-v23.0-rc2 (commit ?)
- vpcc: TMC2+probes release-v25.0 (commit ?)
- Machine state at start: governor ['performance'], boost enabled, AC online True, load 0.56
- **Energy domain used for all figures: `powercap:package-0` - CPU package (SoC) energy from RAPL counters. NOT whole-laptop energy.**
- Repetitions per configuration: 10; order randomised: True; warm-up chains per codec: 1

## 2. Measurement validity

- Chains completed: 240, failed: 0 (failures are listed in `raw/failures.jsonl`; none were discarded silently)
- Idle power per window (W): 3.54, 2.82, 2.75, 2.75, 2.75, 2.91, 2.57, 2.78, 2.78, 2.76, 2.80, 2.86, 2.79, 2.81, 2.64; drift start->end -25.4 %
- Pooled idle baseline used for 'above idle': 2.77 W (sd 0.12 W); windows deviating > 25 % from the median and excluded as contaminated by background activity: 1 (kept in raw/idle.jsonl)
- Energy windows flagged below counter resolution: 4972 of 8117 (indicative only)
- Sum of stage energies vs measured pipeline total: median gap 3.2 % (orchestrator, file-system and pauses between stages)
- Longest gap between energy samples: 0.029 s; chains where a gap could hide a counter wrap-around: 0 (must be 0)
- Operating points whose bitstream differed between repetitions: 0
- Share of codec process time covered by probe stages (median): {'gpcc/enc': 92.1, 'vpcc/enc': 99.8, 'gpcc/dec': 98.7, 'vpcc/dec': 98.8} (the rest is program start-up, option parsing and code without probes)

## 3. Rate, quality, time and energy (per sequence)

Values are the MEAN ACROSS FRAMES of the per-frame MEDIAN over repetitions; `__between_frames_std` columns in `tables/sequence_summary.csv` give the spread across frames.

| sequence | codec | operating_point | n_frames | bpp_total | d1_psnr | d2_psnr | y_psnr | encode_elapsed_s | decode_elapsed_s | encode_energy_above_idle_j | decode_energy_above_idle_j | pipeline_energy_above_idle_j | encode_peak_rss_kb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| longdress | gpcc | lossygeom_raht_r02 | 1 | 0.08 | 58.44 | 62.24 | 21.56 | 0.64 | 0.18 | 13.28 | 3.51 | 117.29 | 86944.00 |
| longdress | gpcc | lossygeom_raht_r04 | 1 | 0.88 | 67.98 | 73.30 | 28.44 | 1.67 | 1.46 | 35.01 | 28.51 | 189.74 | 241314.00 |
| longdress | gpcc | lossygeom_raht_r06 | 1 | 2.82 | 70.38 | 75.14 | 35.52 | 2.24 | 2.18 | 47.20 | 42.87 | 231.01 | 342364.00 |
| longdress | vpcc | ai_r1 | 1 | 0.19 | 66.22 | 68.11 | 26.97 | 32.57 | 2.10 | 589.50 | 20.29 | 700.99 | 453006.00 |
| longdress | vpcc | ai_r3 | 1 | 0.59 | 69.37 | 71.64 | 31.25 | 35.43 | 2.29 | 556.78 | 22.01 | 672.29 | 452774.00 |
| longdress | vpcc | ai_r5 | 1 | 1.93 | 71.30 | 74.60 | 35.01 | 43.70 | 2.31 | 798.62 | 22.73 | 915.50 | 452966.00 |
| soldier | gpcc | lossygeom_raht_r02 | 1 | 0.07 | 58.43 | 62.16 | 24.06 | 0.82 | 0.23 | 17.60 | 4.43 | 147.18 | 108654.00 |
| soldier | gpcc | lossygeom_raht_r04 | 1 | 0.62 | 67.97 | 73.30 | 31.64 | 2.13 | 1.86 | 44.72 | 36.31 | 236.69 | 297222.00 |
| soldier | gpcc | lossygeom_raht_r06 | 1 | 1.46 | 70.42 | 75.28 | 38.81 | 2.84 | 2.78 | 59.01 | 52.07 | 288.78 | 425632.00 |
| soldier | vpcc | ai_r1 | 1 | 0.13 | 65.96 | 67.67 | 29.55 | 43.03 | 2.70 | 752.04 | 25.77 | 892.82 | 1028262.00 |
| soldier | vpcc | ai_r3 | 1 | 0.35 | 69.17 | 71.46 | 34.23 | 46.14 | 2.97 | 750.73 | 28.10 | 894.09 | 1028248.00 |
| soldier | vpcc | ai_r5 | 1 | 1.04 | 71.17 | 74.61 | 38.32 | 53.50 | 2.95 | 794.42 | 27.96 | 936.99 | 1028228.00 |

## 4. Pipeline-stage energy

Methods: **process_window / probe_window = direct measurements** of the selected energy domain; **estimated_differential** and **estimated_time_share = estimates** (see docs/energy_measurement.md).

### 4.1 Direct, per process (median energy above idle, J)

| codec | operating_point | prep.process | enc.process | dec.process | eval.process | pipeline.total |
|---|---|---|---|---|---|---|
| gpcc | lossygeom_raht_r02 | 10.28 | 15.44 | 3.97 | 96.52 | 132.24 |
| gpcc | lossygeom_raht_r04 | 10.32 | 39.86 | 32.41 | 118.89 | 213.22 |
| gpcc | lossygeom_raht_r06 | 10.19 | 53.11 | 47.47 | 134.25 | 259.89 |
| vpcc | ai_r1 | 10.32 | 670.77 | 23.03 | 84.66 | 796.91 |
| vpcc | ai_r3 | 10.22 | 653.76 | 25.05 | 85.71 | 783.19 |
| vpcc | ai_r5 | 10.17 | 796.52 | 25.34 | 84.92 | 926.24 |

Python interpreter start-up per stage (overhead): median 0.035 s, 0.565 J above idle. It is included in prep/eval process energies.

### 4.2 Direct, inside processes (probe windows)

| codec | operating_point | stage | nesting_depth | elapsed_s_median | energy_above_idle_j_median | any_below_resolution |
|---|---|---|---|---|---|---|
| gpcc | lossygeom_raht_r02 | dec.attribute | 0.000 | 0.035 | 0.679 | True |
| gpcc | lossygeom_raht_r02 | dec.geometry | 0.000 | 0.024 | 0.459 | True |
| gpcc | lossygeom_raht_r02 | dec.read_bitstream | 0.000 | 0.000 | 0.001 | True |
| gpcc | lossygeom_raht_r02 | dec.write_output | 0.000 | 0.120 | 2.297 | True |
| gpcc | lossygeom_raht_r02 | enc.attribute | 0.000 | 0.033 | 0.640 | True |
| gpcc | lossygeom_raht_r02 | enc.colour_convert | 0.000 | 0.009 | 0.186 | True |
| gpcc | lossygeom_raht_r02 | enc.geometry | 0.000 | 0.030 | 0.569 | True |
| gpcc | lossygeom_raht_r02 | enc.quantization | 0.000 | 0.067 | 1.284 | True |
| gpcc | lossygeom_raht_r02 | enc.read_input | 0.000 | 0.072 | 1.572 | True |
| gpcc | lossygeom_raht_r02 | enc.recolour | 0.000 | 0.389 | 8.335 | False |
| gpcc | lossygeom_raht_r02 | enc.write_bitstream | 0.000 | 0.000 | 0.001 | True |
| gpcc | lossygeom_raht_r02 | eval.attribute | 0.000 | 1.010 | 24.611 | False |
| gpcc | lossygeom_raht_r02 | eval.geometry_d1_d2 | 0.000 | 0.348 | 8.386 | False |
| gpcc | lossygeom_raht_r02 | eval.load | 0.000 | 0.058 | 1.166 | True |
| gpcc | lossygeom_raht_r02 | eval.normals | 0.000 | 1.942 | 45.386 | False |
| gpcc | lossygeom_raht_r02 | prep.convert | 0.000 | 0.000 | 0.000 | True |
| gpcc | lossygeom_raht_r02 | prep.read_parse | 0.000 | 0.299 | 7.025 | False |
| gpcc | lossygeom_raht_r02 | prep.write | 0.000 | 0.011 | 0.204 | True |
| gpcc | lossygeom_raht_r02 | write.output_proxy | 0.000 | 0.006 | 0.149 | True |
| gpcc | lossygeom_raht_r02 | dec.geometry | 0.000 | 0.024 | 0.433 | True |
| gpcc | lossygeom_raht_r02 | dec.read_bitstream | 0.000 | 0.000 | 0.000 | True |
| gpcc | lossygeom_raht_r02 | dec.write_output | 0.000 | 0.109 | 1.974 | True |
| gpcc | lossygeom_raht_r02 | enc.colour_convert | 0.000 | 0.000 | 0.000 | True |
| gpcc | lossygeom_raht_r02 | enc.geometry | 0.000 | 0.029 | 0.484 | True |
| gpcc | lossygeom_raht_r02 | enc.quantization | 0.000 | 0.067 | 1.243 | True |
| gpcc | lossygeom_raht_r02 | enc.read_input | 0.000 | 0.072 | 1.515 | True |
| gpcc | lossygeom_raht_r02 | enc.recolour | 0.000 | 0.000 | 0.000 | True |
| gpcc | lossygeom_raht_r02 | enc.write_bitstream | 0.000 | 0.000 | 0.001 | True |
| gpcc | lossygeom_raht_r02 | prep.convert | 0.000 | 0.000 | 0.000 | True |
| gpcc | lossygeom_raht_r02 | prep.read_parse | 0.000 | 0.298 | 6.813 | False |
| gpcc | lossygeom_raht_r02 | prep.write | 0.000 | 0.011 | 0.199 | True |
| gpcc | lossygeom_raht_r02 | write.output_proxy | 0.000 | 0.004 | 0.118 | True |
| gpcc | lossygeom_raht_r04 | dec.attribute | 0.000 | 0.331 | 6.434 | False |
| gpcc | lossygeom_raht_r04 | dec.geometry | 0.000 | 0.108 | 2.153 | True |
| gpcc | lossygeom_raht_r04 | dec.read_bitstream | 0.000 | 0.000 | 0.001 | True |
| gpcc | lossygeom_raht_r04 | dec.write_output | 0.000 | 1.003 | 19.589 | False |
| gpcc | lossygeom_raht_r04 | enc.attribute | 0.000 | 0.340 | 6.662 | False |
| gpcc | lossygeom_raht_r04 | enc.colour_convert | 0.000 | 0.009 | 0.195 | True |
| gpcc | lossygeom_raht_r04 | enc.geometry | 0.000 | 0.170 | 3.463 | True |
| gpcc | lossygeom_raht_r04 | enc.quantization | 0.000 | 0.138 | 2.630 | True |
| gpcc | lossygeom_raht_r04 | enc.read_input | 0.000 | 0.072 | 1.616 | True |
| gpcc | lossygeom_raht_r04 | enc.recolour | 0.000 | 0.880 | 19.224 | False |
| gpcc | lossygeom_raht_r04 | enc.write_bitstream | 0.000 | 0.000 | 0.002 | True |
| gpcc | lossygeom_raht_r04 | eval.attribute | 0.000 | 1.512 | 36.770 | False |
| gpcc | lossygeom_raht_r04 | eval.geometry_d1_d2 | 0.000 | 0.582 | 14.037 | False |
| gpcc | lossygeom_raht_r04 | eval.load | 0.000 | 0.221 | 4.851 | False |
| gpcc | lossygeom_raht_r04 | eval.normals | 0.000 | 1.934 | 44.442 | False |
| gpcc | lossygeom_raht_r04 | prep.convert | 0.000 | 0.000 | 0.000 | True |
| gpcc | lossygeom_raht_r04 | prep.read_parse | 0.000 | 0.299 | 7.112 | False |
| gpcc | lossygeom_raht_r04 | prep.write | 0.000 | 0.011 | 0.203 | True |
| gpcc | lossygeom_raht_r04 | write.output_proxy | 0.000 | 0.035 | 0.635 | True |
| gpcc | lossygeom_raht_r04 | dec.geometry | 0.000 | 0.104 | 1.873 | True |
| gpcc | lossygeom_raht_r04 | dec.read_bitstream | 0.000 | 0.000 | 0.001 | True |
| gpcc | lossygeom_raht_r04 | dec.write_output | 0.000 | 0.914 | 15.424 | False |
| gpcc | lossygeom_raht_r04 | enc.colour_convert | 0.000 | 0.000 | 0.000 | True |
| gpcc | lossygeom_raht_r04 | enc.geometry | 0.000 | 0.165 | 2.891 | True |
| gpcc | lossygeom_raht_r04 | enc.quantization | 0.000 | 0.136 | 2.545 | True |
| gpcc | lossygeom_raht_r04 | enc.read_input | 0.000 | 0.072 | 1.512 | True |
| gpcc | lossygeom_raht_r04 | enc.recolour | 0.000 | 0.000 | 0.000 | True |
| gpcc | lossygeom_raht_r04 | enc.write_bitstream | 0.000 | 0.000 | 0.001 | True |

_426 more rows in the CSV._

### 4.3 Estimates

Differential (full minus geometry-only):

| codec | frame_id | operating_point | stage_estimated | attribute_encoding_energy_j | attribute_encoding_energy_j_ci95_lo | attribute_encoding_energy_j_ci95_hi | attribute_decoding_energy_j | resolved |
|---|---|---|---|---|---|---|---|---|
| gpcc | longdress_1300 | lossygeom_raht_r02 | attribute_encoding | 9.61 | 9.05 | 10.25 | - | True |
| gpcc | longdress_1300 | lossygeom_raht_r04 | attribute_encoding | 27.65 | 26.14 | 28.56 | - | True |
| gpcc | longdress_1300 | lossygeom_raht_r06 | attribute_encoding | 36.78 | 34.21 | 37.98 | - | True |
| gpcc | soldier_0690 | lossygeom_raht_r02 | attribute_encoding | 12.85 | 12.26 | 13.33 | - | True |
| gpcc | soldier_0690 | lossygeom_raht_r04 | attribute_encoding | 34.52 | 29.74 | 35.56 | - | True |
| gpcc | soldier_0690 | lossygeom_raht_r06 | attribute_encoding | 46.18 | 40.37 | 47.41 | - | True |
| vpcc | longdress_1300 | ai_r1 | attribute_encoding | 161.48 | 73.73 | 265.09 | - | True |
| vpcc | longdress_1300 | ai_r3 | attribute_encoding | 137.83 | 47.99 | 270.24 | - | True |
| vpcc | longdress_1300 | ai_r5 | attribute_encoding | 366.07 | 84.30 | 490.34 | - | True |
| vpcc | soldier_0690 | ai_r1 | attribute_encoding | 130.89 | -134.99 | 228.12 | - | False |
| vpcc | soldier_0690 | ai_r3 | attribute_encoding | 279.61 | 34.71 | 477.11 | - | True |
| vpcc | soldier_0690 | ai_r5 | attribute_encoding | 173.21 | -34.24 | 444.15 | - | False |
| gpcc | longdress_1300 | lossygeom_raht_r02 | attribute_decoding | - | - | - | 1.04 | True |
| gpcc | longdress_1300 | lossygeom_raht_r04 | attribute_decoding | - | - | - | 11.06 | True |
| gpcc | longdress_1300 | lossygeom_raht_r06 | attribute_decoding | - | - | - | 14.42 | True |
| gpcc | soldier_0690 | lossygeom_raht_r02 | attribute_decoding | - | - | - | 1.30 | True |
| gpcc | soldier_0690 | lossygeom_raht_r04 | attribute_decoding | - | - | - | 11.61 | True |
| gpcc | soldier_0690 | lossygeom_raht_r06 | attribute_decoding | - | - | - | 14.80 | True |
| vpcc | longdress_1300 | ai_r1 | attribute_decoding | - | - | - | -7.18 | False |
| vpcc | longdress_1300 | ai_r3 | attribute_decoding | - | - | - | -5.82 | False |
| vpcc | longdress_1300 | ai_r5 | attribute_decoding | - | - | - | 7.84 | False |
| vpcc | soldier_0690 | ai_r1 | attribute_decoding | - | - | - | -9.90 | False |
| vpcc | soldier_0690 | ai_r3 | attribute_decoding | - | - | - | 9.23 | False |
| vpcc | soldier_0690 | ai_r5 | attribute_decoding | - | - | - | 8.92 | False |

Time share (codec-reported stage CPU time x process energy):

| codec | operating_point | stage | share | energy_above_idle_j_est |
|---|---|---|---|---|
| gpcc | lossygeom_raht_r02 | dec.est.attribute_time | 0.251 | 1.007 |
| gpcc | lossygeom_raht_r02 | dec.est.geometry_time | 0.130 | 0.424 |
| gpcc | lossygeom_raht_r02 | enc.est.attribute_time | 0.056 | 0.858 |
| gpcc | lossygeom_raht_r02 | enc.est.geometry_time | 0.069 | 0.464 |
| gpcc | lossygeom_raht_r04 | dec.est.attribute_time | 0.268 | 7.724 |
| gpcc | lossygeom_raht_r04 | dec.est.geometry_time | 0.115 | 2.738 |
| gpcc | lossygeom_raht_r04 | enc.est.attribute_time | 0.193 | 6.897 |
| gpcc | lossygeom_raht_r04 | enc.est.geometry_time | 0.253 | 3.507 |
| gpcc | lossygeom_raht_r06 | dec.est.attribute_time | 0.275 | 11.978 |
| gpcc | lossygeom_raht_r06 | dec.est.geometry_time | 0.113 | 4.173 |
| gpcc | lossygeom_raht_r06 | enc.est.attribute_time | 0.226 | 10.910 |
| gpcc | lossygeom_raht_r06 | enc.est.geometry_time | 0.301 | 5.412 |

## 5. Codec comparison at equal quality

| sequence | reference | test | quality | metric | value_pct | shared_q_lo | shared_q_hi | status |
|---|---|---|---|---|---|---|---|---|
| longdress | gpcc:lossygeom_raht | vpcc:ai | d1_psnr | BD-rate | - | - | - | need >= 4 points per curve (have 3, 3) |
| longdress | gpcc:lossygeom_raht | vpcc:ai | d1_psnr | BD-energy (encode) | - | - | - | need >= 4 points per curve (have 3, 3) |
| longdress | gpcc:lossygeom_raht | vpcc:ai | d1_psnr | BD-energy (decode) | - | - | - | need >= 4 points per curve (have 3, 3) |
| longdress | gpcc:lossygeom_raht | vpcc:ai | d1_psnr | BD-energy (encode+decode) | - | - | - | need >= 4 points per curve (have 3, 3) |
| longdress | gpcc:lossygeom_raht | vpcc:ai | d1_psnr | BD-time (encode) | - | - | - | need >= 4 points per curve (have 3, 3) |
| longdress | gpcc:lossygeom_raht | vpcc:ai | d1_psnr | BD-time (decode) | - | - | - | need >= 4 points per curve (have 3, 3) |
| longdress | gpcc:lossygeom_raht | vpcc:ai | d2_psnr | BD-rate | - | - | - | need >= 4 points per curve (have 3, 3) |
| longdress | gpcc:lossygeom_raht | vpcc:ai | d2_psnr | BD-energy (encode) | - | - | - | need >= 4 points per curve (have 3, 3) |
| longdress | gpcc:lossygeom_raht | vpcc:ai | d2_psnr | BD-energy (decode) | - | - | - | need >= 4 points per curve (have 3, 3) |
| longdress | gpcc:lossygeom_raht | vpcc:ai | d2_psnr | BD-energy (encode+decode) | - | - | - | need >= 4 points per curve (have 3, 3) |
| longdress | gpcc:lossygeom_raht | vpcc:ai | d2_psnr | BD-time (encode) | - | - | - | need >= 4 points per curve (have 3, 3) |
| longdress | gpcc:lossygeom_raht | vpcc:ai | d2_psnr | BD-time (decode) | - | - | - | need >= 4 points per curve (have 3, 3) |
| longdress | gpcc:lossygeom_raht | vpcc:ai | y_psnr | BD-rate | - | - | - | need >= 4 points per curve (have 3, 3) |
| longdress | gpcc:lossygeom_raht | vpcc:ai | y_psnr | BD-energy (encode) | - | - | - | need >= 4 points per curve (have 3, 3) |
| longdress | gpcc:lossygeom_raht | vpcc:ai | y_psnr | BD-energy (decode) | - | - | - | need >= 4 points per curve (have 3, 3) |
| longdress | gpcc:lossygeom_raht | vpcc:ai | y_psnr | BD-energy (encode+decode) | - | - | - | need >= 4 points per curve (have 3, 3) |
| longdress | gpcc:lossygeom_raht | vpcc:ai | y_psnr | BD-time (encode) | - | - | - | need >= 4 points per curve (have 3, 3) |
| longdress | gpcc:lossygeom_raht | vpcc:ai | y_psnr | BD-time (decode) | - | - | - | need >= 4 points per curve (have 3, 3) |
| soldier | gpcc:lossygeom_raht | vpcc:ai | d1_psnr | BD-rate | - | - | - | need >= 4 points per curve (have 3, 3) |
| soldier | gpcc:lossygeom_raht | vpcc:ai | d1_psnr | BD-energy (encode) | - | - | - | need >= 4 points per curve (have 3, 3) |
| soldier | gpcc:lossygeom_raht | vpcc:ai | d1_psnr | BD-energy (decode) | - | - | - | need >= 4 points per curve (have 3, 3) |
| soldier | gpcc:lossygeom_raht | vpcc:ai | d1_psnr | BD-energy (encode+decode) | - | - | - | need >= 4 points per curve (have 3, 3) |
| soldier | gpcc:lossygeom_raht | vpcc:ai | d1_psnr | BD-time (encode) | - | - | - | need >= 4 points per curve (have 3, 3) |
| soldier | gpcc:lossygeom_raht | vpcc:ai | d1_psnr | BD-time (decode) | - | - | - | need >= 4 points per curve (have 3, 3) |
| soldier | gpcc:lossygeom_raht | vpcc:ai | d2_psnr | BD-rate | - | - | - | need >= 4 points per curve (have 3, 3) |
| soldier | gpcc:lossygeom_raht | vpcc:ai | d2_psnr | BD-energy (encode) | - | - | - | need >= 4 points per curve (have 3, 3) |
| soldier | gpcc:lossygeom_raht | vpcc:ai | d2_psnr | BD-energy (decode) | - | - | - | need >= 4 points per curve (have 3, 3) |
| soldier | gpcc:lossygeom_raht | vpcc:ai | d2_psnr | BD-energy (encode+decode) | - | - | - | need >= 4 points per curve (have 3, 3) |
| soldier | gpcc:lossygeom_raht | vpcc:ai | d2_psnr | BD-time (encode) | - | - | - | need >= 4 points per curve (have 3, 3) |
| soldier | gpcc:lossygeom_raht | vpcc:ai | d2_psnr | BD-time (decode) | - | - | - | need >= 4 points per curve (have 3, 3) |
| soldier | gpcc:lossygeom_raht | vpcc:ai | y_psnr | BD-rate | - | - | - | need >= 4 points per curve (have 3, 3) |
| soldier | gpcc:lossygeom_raht | vpcc:ai | y_psnr | BD-energy (encode) | - | - | - | need >= 4 points per curve (have 3, 3) |
| soldier | gpcc:lossygeom_raht | vpcc:ai | y_psnr | BD-energy (decode) | - | - | - | need >= 4 points per curve (have 3, 3) |
| soldier | gpcc:lossygeom_raht | vpcc:ai | y_psnr | BD-energy (encode+decode) | - | - | - | need >= 4 points per curve (have 3, 3) |
| soldier | gpcc:lossygeom_raht | vpcc:ai | y_psnr | BD-time (encode) | - | - | - | need >= 4 points per curve (have 3, 3) |
| soldier | gpcc:lossygeom_raht | vpcc:ai | y_psnr | BD-time (decode) | - | - | - | need >= 4 points per curve (have 3, 3) |

BD values are computed only over the shared quality range (never extrapolated). 'BD-energy'/'BD-time' apply the Bjøntegaard procedure to energy/time instead of rate: a project-specific measure, not an MPEG metric.

### Preferred configuration per criterion and quality band

| dataset | sequence | band | best_bpp_total | best_encode_elapsed_s | best_decode_elapsed_s | best_encode_energy_above_idle_j | best_decode_energy_above_idle_j | best_codec_energy_above_idle_j | best_pipeline_energy_above_idle_j |
|---|---|---|---|---|---|---|---|---|---|
| 8iVFBv2 | longdress | D1 66.2-67.6 dB | vpcc:ai_r1 | vpcc:ai_r1 | vpcc:ai_r1 | vpcc:ai_r1 | vpcc:ai_r1 | vpcc:ai_r1 | vpcc:ai_r1 |
| 8iVFBv2 | longdress | D1 67.6-69.0 dB | gpcc:lossygeom_raht_r04 | gpcc:lossygeom_raht_r04 | gpcc:lossygeom_raht_r04 | gpcc:lossygeom_raht_r04 | gpcc:lossygeom_raht_r04 | gpcc:lossygeom_raht_r04 | gpcc:lossygeom_raht_r04 |
| 8iVFBv2 | longdress | D1 69.0-70.4 dB | vpcc:ai_r3 | gpcc:lossygeom_raht_r06 | gpcc:lossygeom_raht_r06 | gpcc:lossygeom_raht_r06 | vpcc:ai_r3 | gpcc:lossygeom_raht_r06 | gpcc:lossygeom_raht_r06 |
| 8iVFBv2 | soldier | D1 66.0-67.4 dB | vpcc:ai_r1 | vpcc:ai_r1 | vpcc:ai_r1 | vpcc:ai_r1 | vpcc:ai_r1 | vpcc:ai_r1 | vpcc:ai_r1 |
| 8iVFBv2 | soldier | D1 67.4-68.9 dB | gpcc:lossygeom_raht_r04 | gpcc:lossygeom_raht_r04 | gpcc:lossygeom_raht_r04 | gpcc:lossygeom_raht_r04 | gpcc:lossygeom_raht_r04 | gpcc:lossygeom_raht_r04 | gpcc:lossygeom_raht_r04 |
| 8iVFBv2 | soldier | D1 68.9-70.4 dB | vpcc:ai_r3 | gpcc:lossygeom_raht_r06 | gpcc:lossygeom_raht_r06 | gpcc:lossygeom_raht_r06 | vpcc:ai_r3 | gpcc:lossygeom_raht_r06 | gpcc:lossygeom_raht_r06 |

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

![stage_energy_breakdown.png](figures/stage_energy_breakdown.png)

![codec_internal_stages.png](figures/codec_internal_stages.png)

## 7. Limitations

- RAPL energy covers the CPU package only (on AMD: an on-die model estimate, no DRAM); storage, display, PSU losses and the rest of the laptop are excluded.
- Stage energies inside the codecs require a probe-patched build; without it only process-level energies (direct) and estimates are available.
- Absolute numbers depend on this machine, compiler, codec versions and configuration files; relative comparisons on the same machine are the defensible output.
