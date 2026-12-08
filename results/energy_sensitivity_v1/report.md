# EcoPCC-Bench report: `energy_sensitivity_v1`

One-factor-at-a-time sensitivity of energy per stage to codec parameters (G-PCC around r04, V-PCC around r3).

## 1. Set-up

- Machine: AMD Ryzen 5 5625U with Radeon Graphics (amd), kernel 7.0.0-43-generic
- gpcc: TMC13+probes release-v23.0-rc2 (commit ?)
- vpcc: TMC2+probes release-v25.0 (commit ?)
- Machine state at start: governor ['performance'], boost enabled, AC online True, load 0.29
- **Energy domain used for all figures: `powercap:package-0` - CPU package (SoC) energy from RAPL counters. NOT whole-laptop energy.**
- Repetitions per configuration: 5; order randomised: True; warm-up chains per codec: 1

## 2. Measurement validity

- Chains completed: 310, failed: 0 (failures are listed in `raw/failures.jsonl`; none were discarded silently)
- Idle power per window (W): 5.39, 2.73, 2.77, 2.54, 2.79, 2.74, 2.76, 2.75, 2.74, 2.73, 2.74, 2.74, 2.76, 2.74, 2.76, 2.54, 2.72; drift start->end -49.5 %
- Pooled idle baseline used for 'above idle': 2.72 W (sd 0.09 W); windows deviating > 25 % from the median and excluded as contaminated by background activity: 1 (kept in raw/idle.jsonl)
- Energy windows flagged below counter resolution: 4804 of 10023 (indicative only)
- Sum of stage energies vs measured pipeline total: median gap 0.3 % (orchestrator, file-system and pauses between stages)
- Longest gap between energy samples: 0.032 s; chains where a gap could hide a counter wrap-around: 0 (must be 0)
- Operating points whose bitstream differed between repetitions: 0
- Share of codec process time covered by probe stages (median): {'gpcc/enc': 96.2, 'vpcc/enc': 99.8, 'gpcc/dec': 98.9, 'vpcc/dec': 99.2} (the rest is program start-up, option parsing and code without probes)

## 3. Rate, quality, time and energy (per sequence)

Values are the MEAN ACROSS FRAMES of the per-frame MEDIAN over repetitions; `__between_frames_std` columns in `tables/sequence_summary.csv` give the spread across frames.

| sequence | codec | operating_point | n_frames | bpp_total | d1_psnr | d2_psnr | y_psnr | encode_elapsed_s | decode_elapsed_s | encode_energy_above_idle_j | decode_energy_above_idle_j | pipeline_energy_above_idle_j | encode_peak_rss_kb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| longdress | gpcc | gsens_base | 1 | 0.88 | 67.98 | 73.30 | 28.44 | 1.68 | 1.82 | 36.56 | 42.49 | 201.21 | 241360.00 |
| longdress | gpcc | gsens_lifting | 1 | 1.04 | 67.98 | 73.30 | 29.03 | 1.53 | 1.67 | 33.97 | 39.75 | 194.55 | 185672.00 |
| longdress | gpcc | gsens_pqs_0p25 | 1 | 0.16 | 58.44 | 62.24 | 24.22 | 0.64 | 0.23 | 14.41 | 5.10 | 113.87 | 86896.00 |
| longdress | gpcc | gsens_pqs_0p5 | 1 | 0.46 | 63.21 | 68.39 | 25.98 | 1.06 | 0.85 | 22.68 | 20.02 | 151.77 | 134408.00 |
| longdress | gpcc | gsens_pqs_0p875 | 1 | 1.09 | 69.68 | 74.60 | 29.74 | 2.03 | 2.41 | 43.41 | 56.03 | 228.85 | 300156.00 |
| longdress | gpcc | gsens_pqs_0p9375 | 1 | 1.19 | 70.38 | 75.14 | 30.51 | 2.23 | 2.71 | 49.46 | 65.24 | 247.15 | 342380.00 |
| longdress | gpcc | gsens_qp_22 | 1 | 2.17 | 67.98 | 73.30 | 30.69 | 1.69 | 1.83 | 36.25 | 42.80 | 200.30 | 241132.00 |
| longdress | gpcc | gsens_qp_28 | 1 | 1.37 | 67.98 | 73.30 | 29.96 | 1.68 | 1.82 | 37.67 | 42.74 | 202.36 | 241240.00 |
| longdress | gpcc | gsens_qp_40 | 1 | 0.63 | 67.98 | 73.30 | 26.38 | 1.67 | 1.81 | 35.81 | 42.39 | 200.89 | 241216.00 |
| longdress | gpcc | gsens_qp_46 | 1 | 0.53 | 67.98 | 73.30 | 24.19 | 1.67 | 1.81 | 30.48 | 35.07 | 168.42 | 241372.00 |
| longdress | vpcc | vsens_aqp_22 | 1 | 1.80 | 69.37 | 71.64 | 33.81 | 40.73 | 2.90 | 548.42 | 36.37 | 681.34 | 452988.00 |
| longdress | vpcc | vsens_aqp_27 | 1 | 1.03 | 69.37 | 71.64 | 32.82 | 37.59 | 2.88 | 701.80 | 37.16 | 837.39 | 453056.00 |
| longdress | vpcc | vsens_aqp_37 | 1 | 0.36 | 69.37 | 71.64 | 29.31 | 34.50 | 2.86 | 540.64 | 36.08 | 674.36 | 452956.00 |
| longdress | vpcc | vsens_aqp_42 | 1 | 0.23 | 69.37 | 71.64 | 27.13 | 34.12 | 2.87 | 733.22 | 52.23 | 886.21 | 452952.00 |
| longdress | vpcc | vsens_base | 1 | 0.59 | 69.37 | 71.64 | 31.25 | 35.45 | 2.88 | 619.06 | 36.79 | 748.62 | 453008.00 |
| longdress | vpcc | vsens_gqp_16 | 1 | 0.70 | 71.35 | 73.92 | 31.77 | 37.73 | 2.97 | 637.65 | 38.69 | 776.59 | 452880.00 |
| longdress | vpcc | vsens_gqp_20 | 1 | 0.63 | 70.54 | 72.94 | 31.54 | 36.62 | 2.94 | 566.45 | 37.39 | 702.17 | 452964.00 |
| longdress | vpcc | vsens_gqp_28 | 1 | 0.56 | 68.09 | 69.94 | 30.90 | 35.17 | 2.86 | 451.01 | 36.46 | 582.87 | 452956.00 |
| longdress | vpcc | vsens_gqp_32 | 1 | 0.54 | 66.22 | 68.11 | 30.59 | 33.88 | 2.66 | 527.69 | 34.41 | 654.63 | 452976.00 |
| longdress | vpcc | vsens_img_1024 | 1 | 0.59 | 69.38 | 71.60 | 31.27 | 33.34 | 2.90 | 720.68 | 55.87 | 880.41 | 452888.00 |
| longdress | vpcc | vsens_img_1536 | 1 | 0.59 | 69.37 | 71.64 | 31.24 | 43.96 | 2.99 | 697.74 | 37.86 | 830.61 | 571512.00 |
| longdress | vpcc | vsens_map_0 | 1 | 0.56 | 67.44 | 70.65 | 30.93 | 21.20 | 2.08 | 420.08 | 38.52 | 549.50 | 452984.00 |
| longdress | vpcc | vsens_nn_32 | 1 | 0.58 | 69.35 | 71.56 | 31.25 | 41.02 | 2.88 | 625.25 | 37.33 | 759.25 | 511232.00 |
| longdress | vpcc | vsens_nn_8 | 1 | 0.59 | 69.32 | 71.68 | 31.25 | 33.42 | 2.88 | 711.84 | 38.65 | 850.75 | 444428.00 |
| longdress | vpcc | vsens_occ_2 | 1 | 0.60 | 69.11 | 72.05 | 31.13 | 35.91 | 2.74 | 648.73 | 35.94 | 782.36 | 452888.00 |
| longdress | vpcc | vsens_occ_8 | 1 | 0.59 | 65.87 | 67.02 | 31.30 | 36.12 | 3.13 | 727.07 | 40.16 | 872.04 | 452868.00 |
| longdress | vpcc | vsens_seg_1 | 1 | 0.63 | 69.48 | 71.69 | 31.41 | 34.64 | 3.03 | 750.30 | 68.13 | 936.01 | 454716.00 |
| longdress | vpcc | vsens_seg_20 | 1 | 0.59 | 69.38 | 71.56 | 31.24 | 35.20 | 2.88 | 675.50 | 37.37 | 812.47 | 452960.00 |
| longdress | vpcc | vsens_seg_5 | 1 | 0.60 | 69.42 | 71.66 | 31.28 | 34.67 | 2.93 | 612.06 | 37.69 | 747.06 | 453748.00 |
| longdress | vpcc | vsens_thr_2 | 1 | 0.59 | 69.37 | 71.64 | 31.25 | 34.06 | 2.92 | 751.67 | 65.58 | 945.95 | 503044.00 |
| longdress | vpcc | vsens_thr_4 | 1 | 0.59 | 69.37 | 71.64 | 31.25 | 33.06 | 2.89 | 705.32 | 65.00 | 904.32 | 533652.00 |
| soldier | gpcc | gsens_base | 1 | 0.62 | 67.97 | 73.30 | 31.64 | 2.14 | 2.31 | 44.89 | 54.03 | 251.52 | 297208.00 |
| soldier | gpcc | gsens_lifting | 1 | 0.71 | 67.97 | 73.30 | 32.99 | 1.96 | 2.12 | 43.77 | 51.60 | 246.02 | 234100.00 |
| soldier | gpcc | gsens_pqs_0p25 | 1 | 0.10 | 58.43 | 62.16 | 27.30 | 0.83 | 0.29 | 17.75 | 6.63 | 143.48 | 108672.00 |
| soldier | gpcc | gsens_pqs_0p5 | 1 | 0.30 | 63.21 | 68.44 | 29.47 | 1.36 | 1.07 | 29.89 | 24.36 | 160.26 | 164260.00 |
| soldier | gpcc | gsens_pqs_0p875 | 1 | 0.77 | 69.70 | 74.69 | 32.57 | 2.60 | 3.05 | 54.06 | 71.95 | 287.95 | 376300.00 |
| soldier | gpcc | gsens_pqs_0p9375 | 1 | 0.85 | 70.42 | 75.28 | 33.05 | 2.85 | 3.46 | 62.01 | 71.15 | 258.44 | 425556.00 |
| soldier | gpcc | gsens_qp_22 | 1 | 1.12 | 67.97 | 73.30 | 35.32 | 2.15 | 2.32 | 46.00 | 54.99 | 257.85 | 297352.00 |
| soldier | gpcc | gsens_qp_28 | 1 | 0.79 | 67.97 | 73.30 | 33.89 | 2.15 | 2.31 | 44.77 | 53.44 | 249.67 | 297220.00 |
| soldier | gpcc | gsens_qp_40 | 1 | 0.53 | 67.97 | 73.30 | 29.15 | 2.14 | 2.31 | 45.30 | 53.73 | 249.86 | 297276.00 |
| soldier | gpcc | gsens_qp_46 | 1 | 0.50 | 67.97 | 73.30 | 26.80 | 2.14 | 2.31 | 45.32 | 53.77 | 247.12 | 297200.00 |
| soldier | vpcc | vsens_aqp_22 | 1 | 0.91 | 69.17 | 71.46 | 37.56 | 50.09 | 3.72 | 782.11 | 46.66 | 952.41 | 1028272.00 |
| soldier | vpcc | vsens_aqp_27 | 1 | 0.55 | 69.17 | 71.46 | 36.16 | 47.65 | 3.72 | 821.07 | 47.33 | 991.66 | 1028336.00 |
| soldier | vpcc | vsens_aqp_37 | 1 | 0.24 | 69.17 | 71.46 | 32.02 | 45.25 | 3.69 | 603.59 | 46.61 | 772.57 | 1028256.00 |
| soldier | vpcc | vsens_aqp_42 | 1 | 0.18 | 69.17 | 71.46 | 29.70 | 44.98 | 3.68 | 694.69 | 46.15 | 861.08 | 1028108.00 |
| soldier | vpcc | vsens_base | 1 | 0.35 | 69.17 | 71.46 | 34.23 | 46.06 | 3.70 | 549.55 | 46.08 | 720.73 | 1028084.00 |
| soldier | vpcc | vsens_gqp_16 | 1 | 0.47 | 71.18 | 73.79 | 34.53 | 49.29 | 3.88 | 655.70 | 48.63 | 823.46 | 1028188.00 |
| soldier | vpcc | vsens_gqp_20 | 1 | 0.40 | 70.33 | 72.74 | 34.41 | 47.87 | 3.84 | 662.77 | 48.34 | 834.12 | 1028280.00 |
| soldier | vpcc | vsens_gqp_28 | 1 | 0.32 | 67.75 | 69.73 | 33.97 | 45.18 | 3.60 | 580.80 | 46.17 | 746.89 | 1028112.00 |
| soldier | vpcc | vsens_gqp_32 | 1 | 0.30 | 65.96 | 67.67 | 33.73 | 43.98 | 3.39 | 716.60 | 42.71 | 879.79 | 1028104.00 |
| soldier | vpcc | vsens_img_1024 | 1 | 0.35 | 69.20 | 71.44 | 34.21 | 45.52 | 3.71 | 860.80 | 46.89 | 1031.33 | 1028340.00 |
| soldier | vpcc | vsens_img_1536 | 1 | 0.35 | 69.16 | 71.40 | 34.24 | 54.80 | 3.78 | 720.13 | 46.97 | 889.43 | 1028028.00 |
| soldier | vpcc | vsens_map_0 | 1 | 0.34 | 67.30 | 70.47 | 34.10 | 31.00 | 2.63 | 531.54 | 44.71 | 685.03 | 1028224.00 |
| soldier | vpcc | vsens_nn_32 | 1 | 0.35 | 69.10 | 71.43 | 34.18 | 53.62 | 3.65 | 853.37 | 45.27 | 1023.99 | 1100460.00 |
| soldier | vpcc | vsens_nn_8 | 1 | 0.35 | 69.16 | 71.46 | 34.17 | 43.17 | 3.71 | 708.34 | 46.99 | 879.63 | 988284.00 |
| soldier | vpcc | vsens_occ_2 | 1 | 0.37 | 68.92 | 71.98 | 34.10 | 46.23 | 3.43 | 680.73 | 42.81 | 843.89 | 1028204.00 |
| soldier | vpcc | vsens_occ_8 | 1 | 0.35 | 65.04 | 66.09 | 34.27 | 46.92 | 4.11 | 651.31 | 51.09 | 831.50 | 1028336.00 |
| soldier | vpcc | vsens_seg_1 | 1 | 0.38 | 69.30 | 71.51 | 34.48 | 45.72 | 3.85 | 744.87 | 48.30 | 914.19 | 1028240.00 |
| soldier | vpcc | vsens_seg_20 | 1 | 0.35 | 69.14 | 71.38 | 34.18 | 47.56 | 3.70 | 590.22 | 46.49 | 756.64 | 1028192.00 |
| soldier | vpcc | vsens_seg_5 | 1 | 0.35 | 69.18 | 71.52 | 34.27 | 45.95 | 3.73 | 662.88 | 46.95 | 833.18 | 1028164.00 |

_2 more rows in the CSV._

## 4. Pipeline-stage energy

Methods: **process_window / probe_window = direct measurements** of the selected energy domain; **estimated_differential** and **estimated_time_share = estimates** (see docs/energy_measurement.md).

### 4.1 Direct, per process (median energy above idle, J)

| codec | operating_point | prep.process | enc.process | dec.process | eval.process | pipeline.total |
|---|---|---|---|---|---|---|
| gpcc | gsens_base | 10.45 | 40.73 | 48.26 | 124.39 | 226.36 |
| gpcc | gsens_lifting | 10.59 | 38.87 | 45.67 | 122.98 | 220.28 |
| gpcc | gsens_pqs_0p25 | 10.61 | 16.08 | 5.86 | 94.76 | 128.68 |
| gpcc | gsens_pqs_0p5 | 10.21 | 26.28 | 22.19 | 97.02 | 156.01 |
| gpcc | gsens_pqs_0p875 | 10.35 | 48.74 | 63.99 | 132.18 | 258.40 |
| gpcc | gsens_pqs_0p9375 | 10.45 | 55.74 | 68.19 | 119.54 | 252.79 |
| gpcc | gsens_qp_22 | 10.62 | 41.12 | 48.90 | 124.81 | 229.07 |
| gpcc | gsens_qp_28 | 10.93 | 41.22 | 48.09 | 122.95 | 226.02 |
| gpcc | gsens_qp_40 | 10.76 | 40.56 | 48.06 | 124.09 | 225.38 |
| gpcc | gsens_qp_46 | 10.37 | 37.90 | 44.42 | 112.34 | 207.77 |
| vpcc | vsens_aqp_22 | 10.87 | 665.26 | 41.51 | 98.49 | 816.88 |
| vpcc | vsens_aqp_27 | 10.57 | 761.44 | 42.25 | 100.36 | 914.53 |
| vpcc | vsens_aqp_37 | 10.66 | 572.12 | 41.34 | 98.09 | 723.46 |
| vpcc | vsens_aqp_42 | 10.40 | 713.95 | 49.19 | 99.59 | 873.65 |
| vpcc | vsens_base | 10.69 | 584.31 | 41.44 | 98.07 | 734.67 |
| vpcc | vsens_gqp_16 | 10.62 | 646.67 | 43.66 | 101.82 | 800.02 |
| vpcc | vsens_gqp_20 | 10.56 | 614.61 | 42.87 | 99.90 | 768.15 |
| vpcc | vsens_gqp_28 | 10.80 | 515.90 | 41.32 | 98.41 | 664.88 |
| vpcc | vsens_gqp_32 | 10.53 | 622.14 | 38.56 | 96.02 | 767.21 |
| vpcc | vsens_img_1024 | 10.52 | 790.74 | 51.38 | 100.48 | 955.87 |
| vpcc | vsens_img_1536 | 10.59 | 708.93 | 42.41 | 96.39 | 860.02 |
| vpcc | vsens_map_0 | 10.29 | 475.81 | 41.61 | 87.16 | 617.26 |
| vpcc | vsens_nn_32 | 10.66 | 739.31 | 41.30 | 97.84 | 891.62 |
| vpcc | vsens_nn_8 | 10.56 | 710.09 | 42.82 | 99.58 | 865.19 |
| vpcc | vsens_occ_2 | 10.77 | 664.73 | 39.37 | 95.34 | 813.12 |
| vpcc | vsens_occ_8 | 10.59 | 689.19 | 45.63 | 104.38 | 851.77 |
| vpcc | vsens_seg_1 | 10.58 | 747.59 | 58.22 | 103.33 | 925.10 |
| vpcc | vsens_seg_20 | 10.71 | 632.86 | 41.93 | 97.38 | 784.56 |
| vpcc | vsens_seg_5 | 10.39 | 637.47 | 42.32 | 99.56 | 790.12 |
| vpcc | vsens_thr_2 | 10.52 | 708.95 | 56.28 | 116.26 | 890.86 |
| vpcc | vsens_thr_4 | 10.73 | 631.39 | 55.93 | 115.16 | 815.90 |

Python interpreter start-up per stage (overhead): median 0.036 s, 0.623 J above idle. It is included in prep/eval process energies.

### 4.2 Direct, inside processes (probe windows)

| codec | operating_point | stage | nesting_depth | elapsed_s_median | energy_above_idle_j_median | any_below_resolution |
|---|---|---|---|---|---|---|
| gpcc | gsens_base | dec.attribute | 0.000 | 0.331 | 6.490 | False |
| gpcc | gsens_base | dec.geometry | 0.000 | 0.108 | 2.325 | True |
| gpcc | gsens_base | dec.read_bitstream | 0.000 | 0.000 | 0.002 | True |
| gpcc | gsens_base | dec.write_output | 0.000 | 1.364 | 33.282 | False |
| gpcc | gsens_base | enc.attribute | 0.000 | 0.334 | 6.594 | False |
| gpcc | gsens_base | enc.colour_convert | 0.000 | 0.009 | 0.226 | True |
| gpcc | gsens_base | enc.geometry | 0.000 | 0.171 | 3.650 | True |
| gpcc | gsens_base | enc.quantization | 0.000 | 0.143 | 3.500 | True |
| gpcc | gsens_base | enc.read_input | 0.000 | 0.072 | 1.791 | True |
| gpcc | gsens_base | enc.recolour | 0.000 | 0.880 | 19.340 | False |
| gpcc | gsens_base | enc.write_bitstream | 0.000 | 0.000 | 0.003 | True |
| gpcc | gsens_base | eval.attribute | 0.000 | 1.512 | 36.697 | False |
| gpcc | gsens_base | eval.geometry_d1_d2 | 0.000 | 0.583 | 14.187 | False |
| gpcc | gsens_base | eval.load | 0.000 | 0.224 | 5.845 | False |
| gpcc | gsens_base | eval.normals | 0.000 | 1.940 | 45.386 | False |
| gpcc | gsens_base | prep.convert | 0.000 | 0.000 | 0.000 | True |
| gpcc | gsens_base | prep.read_parse | 0.000 | 0.298 | 6.970 | False |
| gpcc | gsens_base | prep.write | 0.000 | 0.011 | 0.205 | True |
| gpcc | gsens_lifting | dec.attribute | 0.000 | 0.188 | 3.942 | True |
| gpcc | gsens_lifting | dec.geometry | 0.000 | 0.108 | 2.344 | True |
| gpcc | gsens_lifting | dec.read_bitstream | 0.000 | 0.000 | 0.002 | True |
| gpcc | gsens_lifting | dec.write_output | 0.000 | 1.359 | 32.972 | False |
| gpcc | gsens_lifting | enc.attribute | 0.000 | 0.189 | 3.902 | True |
| gpcc | gsens_lifting | enc.colour_convert | 0.000 | 0.009 | 0.226 | True |
| gpcc | gsens_lifting | enc.geometry | 0.000 | 0.171 | 3.674 | True |
| gpcc | gsens_lifting | enc.quantization | 0.000 | 0.143 | 3.516 | True |
| gpcc | gsens_lifting | enc.read_input | 0.000 | 0.072 | 1.784 | True |
| gpcc | gsens_lifting | enc.recolour | 0.000 | 0.880 | 19.010 | False |
| gpcc | gsens_lifting | enc.write_bitstream | 0.000 | 0.000 | 0.003 | True |
| gpcc | gsens_lifting | eval.attribute | 0.000 | 1.511 | 36.932 | False |
| gpcc | gsens_lifting | eval.geometry_d1_d2 | 0.000 | 0.582 | 14.229 | False |
| gpcc | gsens_lifting | eval.load | 0.000 | 0.224 | 5.274 | False |
| gpcc | gsens_lifting | eval.normals | 0.000 | 1.936 | 45.263 | False |
| gpcc | gsens_lifting | prep.convert | 0.000 | 0.000 | 0.000 | True |
| gpcc | gsens_lifting | prep.read_parse | 0.000 | 0.297 | 7.100 | False |
| gpcc | gsens_lifting | prep.write | 0.000 | 0.011 | 0.210 | True |
| gpcc | gsens_pqs_0p25 | dec.attribute | 0.000 | 0.036 | 0.727 | True |
| gpcc | gsens_pqs_0p25 | dec.geometry | 0.000 | 0.024 | 0.507 | True |
| gpcc | gsens_pqs_0p25 | dec.read_bitstream | 0.000 | 0.000 | 0.001 | True |
| gpcc | gsens_pqs_0p25 | dec.write_output | 0.000 | 0.163 | 3.800 | True |
| gpcc | gsens_pqs_0p25 | enc.attribute | 0.000 | 0.034 | 0.630 | True |
| gpcc | gsens_pqs_0p25 | enc.colour_convert | 0.000 | 0.009 | 0.231 | True |
| gpcc | gsens_pqs_0p25 | enc.geometry | 0.000 | 0.030 | 0.768 | True |
| gpcc | gsens_pqs_0p25 | enc.quantization | 0.000 | 0.068 | 1.537 | True |
| gpcc | gsens_pqs_0p25 | enc.read_input | 0.000 | 0.072 | 1.888 | True |
| gpcc | gsens_pqs_0p25 | enc.recolour | 0.000 | 0.391 | 8.493 | False |
| gpcc | gsens_pqs_0p25 | enc.write_bitstream | 0.000 | 0.000 | 0.001 | True |
| gpcc | gsens_pqs_0p25 | eval.attribute | 0.000 | 1.016 | 23.248 | False |
| gpcc | gsens_pqs_0p25 | eval.geometry_d1_d2 | 0.000 | 0.348 | 8.303 | False |
| gpcc | gsens_pqs_0p25 | eval.load | 0.000 | 0.058 | 1.135 | True |
| gpcc | gsens_pqs_0p25 | eval.normals | 0.000 | 1.945 | 45.268 | False |
| gpcc | gsens_pqs_0p25 | prep.convert | 0.000 | 0.000 | 0.000 | True |
| gpcc | gsens_pqs_0p25 | prep.read_parse | 0.000 | 0.297 | 6.659 | False |
| gpcc | gsens_pqs_0p25 | prep.write | 0.000 | 0.011 | 0.201 | True |
| gpcc | gsens_pqs_0p5 | dec.attribute | 0.000 | 0.149 | 2.973 | True |
| gpcc | gsens_pqs_0p5 | dec.geometry | 0.000 | 0.057 | 1.175 | True |
| gpcc | gsens_pqs_0p5 | dec.read_bitstream | 0.000 | 0.000 | 0.001 | True |
| gpcc | gsens_pqs_0p5 | dec.write_output | 0.000 | 0.629 | 15.347 | False |
| gpcc | gsens_pqs_0p5 | enc.attribute | 0.000 | 0.143 | 2.766 | True |
| gpcc | gsens_pqs_0p5 | enc.colour_convert | 0.000 | 0.009 | 0.227 | True |

_1434 more rows in the CSV._

### 4.3 Estimates

Differential (full minus geometry-only):

_no data_

Time share (codec-reported stage CPU time x process energy):

| codec | operating_point | stage | share | energy_above_idle_j_est |
|---|---|---|---|---|
| gpcc | gsens_base | dec.est.attribute_time | 0.257 | 11.677 |
| gpcc | gsens_base | dec.est.geometry_time | 0.091 | 4.140 |
| gpcc | gsens_base | enc.est.attribute_time | 0.193 | 7.327 |
| gpcc | gsens_base | enc.est.geometry_time | 0.099 | 3.708 |
| gpcc | gsens_lifting | dec.est.attribute_time | 0.179 | 7.419 |
| gpcc | gsens_lifting | dec.est.geometry_time | 0.104 | 4.245 |
| gpcc | gsens_lifting | enc.est.attribute_time | 0.123 | 4.343 |
| gpcc | gsens_lifting | enc.est.geometry_time | 0.108 | 3.839 |
| gpcc | gsens_pqs_0p25 | dec.est.attribute_time | 0.240 | 1.410 |
| gpcc | gsens_pqs_0p25 | dec.est.geometry_time | 0.102 | 0.596 |
| gpcc | gsens_pqs_0p25 | enc.est.attribute_time | 0.057 | 0.916 |
| gpcc | gsens_pqs_0p25 | enc.est.geometry_time | 0.034 | 0.525 |
| gpcc | gsens_pqs_0p5 | dec.est.attribute_time | 0.254 | 5.351 |
| gpcc | gsens_pqs_0p5 | dec.est.geometry_time | 0.095 | 2.045 |
| gpcc | gsens_pqs_0p5 | enc.est.attribute_time | 0.135 | 3.225 |
| gpcc | gsens_pqs_0p5 | enc.est.geometry_time | 0.071 | 1.714 |
| gpcc | gsens_pqs_0p875 | dec.est.attribute_time | 0.264 | 15.570 |
| gpcc | gsens_pqs_0p875 | dec.est.geometry_time | 0.091 | 5.362 |
| gpcc | gsens_pqs_0p875 | enc.est.attribute_time | 0.212 | 9.491 |
| gpcc | gsens_pqs_0p875 | enc.est.geometry_time | 0.108 | 4.927 |
| gpcc | gsens_pqs_0p9375 | dec.est.attribute_time | 0.261 | 17.220 |
| gpcc | gsens_pqs_0p9375 | dec.est.geometry_time | 0.090 | 5.885 |
| gpcc | gsens_pqs_0p9375 | enc.est.attribute_time | 0.220 | 11.033 |
| gpcc | gsens_pqs_0p9375 | enc.est.geometry_time | 0.113 | 5.614 |
| gpcc | gsens_qp_22 | dec.est.attribute_time | 0.269 | 11.996 |
| gpcc | gsens_qp_22 | dec.est.geometry_time | 0.091 | 4.124 |
| gpcc | gsens_qp_22 | enc.est.attribute_time | 0.198 | 7.482 |
| gpcc | gsens_qp_22 | enc.est.geometry_time | 0.099 | 3.698 |
| gpcc | gsens_qp_28 | dec.est.attribute_time | 0.265 | 11.499 |
| gpcc | gsens_qp_28 | dec.est.geometry_time | 0.091 | 4.071 |
| gpcc | gsens_qp_28 | enc.est.attribute_time | 0.195 | 7.386 |
| gpcc | gsens_qp_28 | enc.est.geometry_time | 0.099 | 3.820 |
| gpcc | gsens_qp_40 | dec.est.attribute_time | 0.263 | 11.801 |
| gpcc | gsens_qp_40 | dec.est.geometry_time | 0.092 | 4.074 |
| gpcc | gsens_qp_40 | enc.est.attribute_time | 0.193 | 7.307 |
| gpcc | gsens_qp_40 | enc.est.geometry_time | 0.099 | 3.782 |
| gpcc | gsens_qp_46 | dec.est.attribute_time | 0.255 | 11.359 |
| gpcc | gsens_qp_46 | dec.est.geometry_time | 0.090 | 4.093 |
| gpcc | gsens_qp_46 | enc.est.attribute_time | 0.190 | 7.027 |
| gpcc | gsens_qp_46 | enc.est.geometry_time | 0.099 | 3.658 |

## 5. Codec comparison at equal quality

| sequence | reference | test | quality | metric | value_pct | shared_q_lo | shared_q_hi | status |
|---|---|---|---|---|---|---|---|---|
| longdress | gpcc:gsens | vpcc:vsens | d1_psnr | BD-rate | - | - | - | quality is not strictly increasing with rate on one curve |
| longdress | gpcc:gsens | vpcc:vsens | d1_psnr | BD-energy (encode) | - | - | - | two operating points have identical quality |
| longdress | gpcc:gsens | vpcc:vsens | d1_psnr | BD-energy (decode) | - | - | - | two operating points have identical quality |
| longdress | gpcc:gsens | vpcc:vsens | d1_psnr | BD-energy (encode+decode) | - | - | - | two operating points have identical quality |
| longdress | gpcc:gsens | vpcc:vsens | d1_psnr | BD-time (encode) | - | - | - | two operating points have identical quality |
| longdress | gpcc:gsens | vpcc:vsens | d1_psnr | BD-time (decode) | - | - | - | two operating points have identical quality |
| longdress | gpcc:gsens | vpcc:vsens | d2_psnr | BD-rate | - | - | - | quality is not strictly increasing with rate on one curve |
| longdress | gpcc:gsens | vpcc:vsens | d2_psnr | BD-energy (encode) | - | - | - | two operating points have identical quality |
| longdress | gpcc:gsens | vpcc:vsens | d2_psnr | BD-energy (decode) | - | - | - | two operating points have identical quality |
| longdress | gpcc:gsens | vpcc:vsens | d2_psnr | BD-energy (encode+decode) | - | - | - | two operating points have identical quality |
| longdress | gpcc:gsens | vpcc:vsens | d2_psnr | BD-time (encode) | - | - | - | two operating points have identical quality |
| longdress | gpcc:gsens | vpcc:vsens | d2_psnr | BD-time (decode) | - | - | - | two operating points have identical quality |
| longdress | gpcc:gsens | vpcc:vsens | y_psnr | BD-rate | - | - | - | quality is not strictly increasing with rate on one curve |
| longdress | gpcc:gsens | vpcc:vsens | y_psnr | BD-energy (encode) | - | - | - | two operating points have identical quality |
| longdress | gpcc:gsens | vpcc:vsens | y_psnr | BD-energy (decode) | - | - | - | two operating points have identical quality |
| longdress | gpcc:gsens | vpcc:vsens | y_psnr | BD-energy (encode+decode) | - | - | - | two operating points have identical quality |
| longdress | gpcc:gsens | vpcc:vsens | y_psnr | BD-time (encode) | - | - | - | two operating points have identical quality |
| longdress | gpcc:gsens | vpcc:vsens | y_psnr | BD-time (decode) | - | - | - | two operating points have identical quality |
| soldier | gpcc:gsens | vpcc:vsens | d1_psnr | BD-rate | - | - | - | quality is not strictly increasing with rate on one curve |
| soldier | gpcc:gsens | vpcc:vsens | d1_psnr | BD-energy (encode) | - | - | - | two operating points have identical quality |
| soldier | gpcc:gsens | vpcc:vsens | d1_psnr | BD-energy (decode) | - | - | - | two operating points have identical quality |
| soldier | gpcc:gsens | vpcc:vsens | d1_psnr | BD-energy (encode+decode) | - | - | - | two operating points have identical quality |
| soldier | gpcc:gsens | vpcc:vsens | d1_psnr | BD-time (encode) | - | - | - | two operating points have identical quality |
| soldier | gpcc:gsens | vpcc:vsens | d1_psnr | BD-time (decode) | - | - | - | two operating points have identical quality |
| soldier | gpcc:gsens | vpcc:vsens | d2_psnr | BD-rate | - | - | - | quality is not strictly increasing with rate on one curve |
| soldier | gpcc:gsens | vpcc:vsens | d2_psnr | BD-energy (encode) | - | - | - | two operating points have identical quality |
| soldier | gpcc:gsens | vpcc:vsens | d2_psnr | BD-energy (decode) | - | - | - | two operating points have identical quality |
| soldier | gpcc:gsens | vpcc:vsens | d2_psnr | BD-energy (encode+decode) | - | - | - | two operating points have identical quality |
| soldier | gpcc:gsens | vpcc:vsens | d2_psnr | BD-time (encode) | - | - | - | two operating points have identical quality |
| soldier | gpcc:gsens | vpcc:vsens | d2_psnr | BD-time (decode) | - | - | - | two operating points have identical quality |
| soldier | gpcc:gsens | vpcc:vsens | y_psnr | BD-rate | - | - | - | quality is not strictly increasing with rate on one curve |
| soldier | gpcc:gsens | vpcc:vsens | y_psnr | BD-energy (encode) | - | - | - | two operating points have identical quality |
| soldier | gpcc:gsens | vpcc:vsens | y_psnr | BD-energy (decode) | - | - | - | two operating points have identical quality |
| soldier | gpcc:gsens | vpcc:vsens | y_psnr | BD-energy (encode+decode) | - | - | - | two operating points have identical quality |
| soldier | gpcc:gsens | vpcc:vsens | y_psnr | BD-time (encode) | - | - | - | two operating points have identical quality |
| soldier | gpcc:gsens | vpcc:vsens | y_psnr | BD-time (decode) | - | - | - | two operating points have identical quality |

BD values are computed only over the shared quality range (never extrapolated). 'BD-energy'/'BD-time' apply the Bjøntegaard procedure to energy/time instead of rate: a project-specific measure, not an MPEG metric.

### Preferred configuration per criterion and quality band

| dataset | sequence | band | best_bpp_total | best_encode_elapsed_s | best_decode_elapsed_s | best_encode_energy_above_idle_j | best_decode_energy_above_idle_j | best_codec_energy_above_idle_j | best_pipeline_energy_above_idle_j |
|---|---|---|---|---|---|---|---|---|---|
| 8iVFBv2 | longdress | D1 65.9-67.4 dB | vpcc:vsens_gqp_32 | vpcc:vsens_gqp_32 | vpcc:vsens_gqp_32 | vpcc:vsens_gqp_32 | vpcc:vsens_gqp_32 | vpcc:vsens_gqp_32 | vpcc:vsens_gqp_32 |
| 8iVFBv2 | longdress | D1 67.4-68.9 dB | gpcc:gsens_qp_46 | gpcc:gsens_lifting | gpcc:gsens_lifting | gpcc:gsens_qp_46 | gpcc:gsens_qp_46 | gpcc:gsens_qp_46 | gpcc:gsens_qp_46 |
| 8iVFBv2 | longdress | D1 68.9-70.4 dB | vpcc:vsens_aqp_42 | gpcc:gsens_pqs_0p875 | gpcc:gsens_pqs_0p875 | gpcc:gsens_pqs_0p875 | vpcc:vsens_occ_2 | gpcc:gsens_pqs_0p875 | gpcc:gsens_pqs_0p875 |
| 8iVFBv2 | soldier | D1 65.0-66.8 dB | vpcc:vsens_gqp_32 | vpcc:vsens_gqp_32 | vpcc:vsens_gqp_32 | vpcc:vsens_occ_8 | vpcc:vsens_gqp_32 | vpcc:vsens_occ_8 | vpcc:vsens_occ_8 |
| 8iVFBv2 | soldier | D1 66.8-68.6 dB | vpcc:vsens_gqp_28 | gpcc:gsens_lifting | gpcc:gsens_lifting | gpcc:gsens_lifting | vpcc:vsens_map_0 | gpcc:gsens_lifting | gpcc:gsens_lifting |
| 8iVFBv2 | soldier | D1 68.6-70.4 dB | vpcc:vsens_aqp_42 | gpcc:gsens_pqs_0p875 | gpcc:gsens_pqs_0p875 | gpcc:gsens_pqs_0p875 | vpcc:vsens_occ_2 | gpcc:gsens_pqs_0p9375 | gpcc:gsens_pqs_0p9375 |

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

## Sensitivity: which parameter controls the energy?

One parameter changed at a time around the base point; spans are (max - min) / base over the values tested, averaged over frames. A large energy span with a small quality span marks a parameter that controls energy cheaply.

| codec | parameter | encode energy span (% of base) | decode energy span (%) | encode time span (%) | elasticity (log-log) | rate span (%) | D1 span (dB) | Y span (dB) | stage most affected |
|---|---|---|---|---|---|---|---|---|---|
| gpcc | positionQuantizationScale | 97.2 | 131.2 | 94.6 | 0.9 | 119.6 | 12.0 | 6.0 | dec.write_output |
| gpcc | qp | 11.2 | 10.5 | 0.7 | -0.1 | 143.4 | 0.0 | 7.5 | dec.write_output |
| gpcc | attributeTransform | 4.8 | 5.5 | 8.7 | nan | 16.9 | 0.0 | 1.0 | enc.attribute |
| vpcc | attributeQP | 40.3 | 23.3 | 14.9 | -0.1 | 238.4 | 0.0 | 7.3 | enc.patch_generation |
| vpcc | minimumImageSize | 36.5 | 26.9 | 25.1 | -0.3 | 1.1 | 0.0 | 0.0 | enc.video_attribute |
| vpcc | nnNormalEstimation | 35.1 | 4.4 | 22.1 | 0.0 | 1.4 | 0.1 | 0.0 | enc.patch_generation |
| vpcc | geometryQP | 30.3 | 12.2 | 11.2 | -0.2 | 37.4 | 5.2 | 1.0 | enc.patch_generation |
| vpcc | iterationCountRefineSegmentation | 28.9 | 45.0 | 3.1 | -0.1 | 8.4 | 0.1 | 0.2 | enc.patch_generation |
| vpcc | nbThread | 21.3 | 40.1 | 11.2 | 0.1 | 0.0 | 0.0 | 0.0 | enc.patch_generation |
| vpcc | occupancyPrecision | 20.7 | 14.7 | 1.9 | 0.0 | 4.9 | 3.8 | 0.2 | enc.patch_generation |
| vpcc | mapCountMinus1 | 17.7 | 3.8 | 36.4 | nan | 4.0 | 1.9 | 0.2 | enc.patch_generation |

![sensitivity_gpcc_attributeTransform.png](figures/sensitivity_gpcc_attributeTransform.png)

![sensitivity_stages_gpcc_attributeTransform.png](figures/sensitivity_stages_gpcc_attributeTransform.png)

![sensitivity_gpcc_positionQuantizationScale.png](figures/sensitivity_gpcc_positionQuantizationScale.png)

![sensitivity_stages_gpcc_positionQuantizationScale.png](figures/sensitivity_stages_gpcc_positionQuantizationScale.png)

![sensitivity_gpcc_qp.png](figures/sensitivity_gpcc_qp.png)

![sensitivity_stages_gpcc_qp.png](figures/sensitivity_stages_gpcc_qp.png)

![sensitivity_vpcc_attributeQP.png](figures/sensitivity_vpcc_attributeQP.png)

![sensitivity_stages_vpcc_attributeQP.png](figures/sensitivity_stages_vpcc_attributeQP.png)

![sensitivity_vpcc_geometryQP.png](figures/sensitivity_vpcc_geometryQP.png)

![sensitivity_stages_vpcc_geometryQP.png](figures/sensitivity_stages_vpcc_geometryQP.png)

![sensitivity_vpcc_iterationCountRefineSegmentation.png](figures/sensitivity_vpcc_iterationCountRefineSegmentation.png)

![sensitivity_stages_vpcc_iterationCountRefineSegmentation.png](figures/sensitivity_stages_vpcc_iterationCountRefineSegmentation.png)

![sensitivity_vpcc_mapCountMinus1.png](figures/sensitivity_vpcc_mapCountMinus1.png)

![sensitivity_stages_vpcc_mapCountMinus1.png](figures/sensitivity_stages_vpcc_mapCountMinus1.png)

![sensitivity_vpcc_minimumImageSize.png](figures/sensitivity_vpcc_minimumImageSize.png)

![sensitivity_stages_vpcc_minimumImageSize.png](figures/sensitivity_stages_vpcc_minimumImageSize.png)

![sensitivity_vpcc_nbThread.png](figures/sensitivity_vpcc_nbThread.png)

![sensitivity_stages_vpcc_nbThread.png](figures/sensitivity_stages_vpcc_nbThread.png)

![sensitivity_vpcc_nnNormalEstimation.png](figures/sensitivity_vpcc_nnNormalEstimation.png)

![sensitivity_stages_vpcc_nnNormalEstimation.png](figures/sensitivity_stages_vpcc_nnNormalEstimation.png)

![sensitivity_vpcc_occupancyPrecision.png](figures/sensitivity_vpcc_occupancyPrecision.png)

![sensitivity_stages_vpcc_occupancyPrecision.png](figures/sensitivity_stages_vpcc_occupancyPrecision.png)

