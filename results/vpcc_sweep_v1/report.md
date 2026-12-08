# EcoPCC-Bench report: `vpcc_sweep_v1`

V-PCC one-factor-at-a-time sweep (6-8 values per parameter where the valid range allows), fine stage probes.

## 1. Set-up

- Machine: AMD Ryzen 5 5625U with Radeon Graphics (amd), kernel 7.0.0-44-generic
- vpcc: TMC2+fine-probes release-v25.0 (commit ?)
- Machine state at start: governor ['performance'], boost enabled, AC online True, load 1.17
- **Energy domain used for all figures: `powercap:package-0` - CPU package (SoC) energy from RAPL counters. NOT whole-laptop energy.**
- Repetitions per configuration: 3; order randomised: True; warm-up chains per codec: 1

## 2. Measurement validity

- Chains completed: 474, failed: 0 (failures are listed in `raw/failures.jsonl`; none were discarded silently)
- Idle power per window (W): 4.14, 3.27, 3.26, 3.28, 3.29, 3.26, 3.28, 3.31, 3.30, 3.28, 3.29, 3.28, 3.32, 3.30, 3.28, 3.28, 3.31, 3.24, 3.30, 3.32, 3.31, 3.26, 3.38, 6.87, 3.45; drift start->end -16.7 %
- Pooled idle baseline used for 'above idle': 3.30 W (sd 0.07 W); windows deviating > 25 % from the median and excluded as contaminated by background activity: 2 (kept in raw/idle.jsonl)
- Energy windows flagged below counter resolution: 15754 of 32166 (indicative only)
- Sum of stage energies vs measured pipeline total: median gap 0.4 % (orchestrator, file-system and pauses between stages)
- Longest gap between energy samples: 0.226 s; chains where a gap could hide a counter wrap-around: 0 (must be 0)
- Operating points whose bitstream differed between repetitions: 0
- Share of codec process time covered by probe stages (median): {'vpcc/enc': 99.8, 'vpcc/dec': 99.1} (the rest is program start-up, option parsing and code without probes)

## 3. Rate, quality, time and energy (per sequence)

Values are the MEAN ACROSS FRAMES of the per-frame MEDIAN over repetitions; `__between_frames_std` columns in `tables/sequence_summary.csv` give the spread across frames.

| sequence | codec | operating_point | n_frames | bpp_total | d1_psnr | d2_psnr | y_psnr | encode_elapsed_s | decode_elapsed_s | encode_energy_above_idle_j | decode_energy_above_idle_j | pipeline_energy_above_idle_j | encode_peak_rss_kb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| longdress | vpcc | vswp_attributeQP_12 | 1 | 4.24 | 69.37 | 71.64 | 34.44 | 87.66 | 4.30 | 315.75 | 8.10 | 357.95 | 453132.00 |
| longdress | vpcc | vswp_attributeQP_17 | 1 | 2.88 | 69.37 | 71.64 | 34.26 | 82.91 | 4.29 | 241.97 | 7.73 | 283.76 | 453008.00 |
| longdress | vpcc | vswp_attributeQP_22 | 1 | 1.80 | 69.37 | 71.64 | 33.81 | 76.69 | 4.26 | 294.37 | 8.00 | 336.62 | 452992.00 |
| longdress | vpcc | vswp_attributeQP_27 | 1 | 1.03 | 69.37 | 71.64 | 32.82 | 70.99 | 4.21 | 217.81 | 7.77 | 260.01 | 453124.00 |
| longdress | vpcc | vswp_attributeQP_37 | 1 | 0.36 | 69.37 | 71.64 | 29.31 | 64.69 | 4.18 | 196.84 | 7.81 | 238.53 | 453056.00 |
| longdress | vpcc | vswp_attributeQP_42 | 1 | 0.23 | 69.37 | 71.64 | 27.13 | 63.63 | 4.15 | 153.33 | 7.77 | 194.72 | 452856.00 |
| longdress | vpcc | vswp_attributeQP_47 | 1 | 0.16 | 69.37 | 71.64 | 25.00 | 62.90 | 4.15 | 139.22 | 7.62 | 181.11 | 453008.00 |
| longdress | vpcc | vswp_base | 1 | 0.59 | 69.37 | 71.64 | 31.25 | 66.74 | 4.21 | 171.53 | 7.60 | 213.03 | 453192.00 |
| longdress | vpcc | vswp_geometryQP_12 | 1 | 0.80 | 72.08 | 74.79 | 31.95 | 73.32 | 4.34 | 187.74 | 7.87 | 229.70 | 453252.00 |
| longdress | vpcc | vswp_geometryQP_16 | 1 | 0.70 | 71.35 | 73.92 | 31.77 | 71.23 | 4.35 | 180.60 | 7.85 | 222.78 | 452980.00 |
| longdress | vpcc | vswp_geometryQP_20 | 1 | 0.63 | 70.54 | 72.94 | 31.54 | 68.78 | 4.29 | 201.46 | 8.14 | 243.82 | 452980.00 |
| longdress | vpcc | vswp_geometryQP_28 | 1 | 0.56 | 68.09 | 69.94 | 30.90 | 65.63 | 4.19 | 266.90 | 8.12 | 309.66 | 453084.00 |
| longdress | vpcc | vswp_geometryQP_32 | 1 | 0.54 | 66.22 | 68.11 | 30.59 | 63.56 | 3.88 | 212.54 | 7.12 | 253.51 | 453048.00 |
| longdress | vpcc | vswp_geometryQP_40 | 1 | 0.51 | 61.74 | 63.08 | 29.78 | 59.64 | 3.16 | 200.68 | 5.97 | 238.94 | 452892.00 |
| longdress | vpcc | vswp_geometryQP_8 | 1 | 1.03 | 73.10 | 75.92 | 32.10 | 78.05 | 4.37 | 207.04 | 7.99 | 249.07 | 453032.00 |
| longdress | vpcc | vswp_gridBasedSegmentation_16 | 1 | 0.71 | 67.72 | 69.29 | 30.07 | 61.86 | 4.24 | 190.96 | 7.69 | 232.61 | 458292.00 |
| longdress | vpcc | vswp_gridBasedSegmentation_2 | 1 | 0.60 | 69.01 | 71.00 | 30.92 | 59.26 | 4.19 | 191.02 | 7.66 | 232.82 | 449892.00 |
| longdress | vpcc | vswp_gridBasedSegmentation_4 | 1 | 0.63 | 68.56 | 70.34 | 30.62 | 60.44 | 4.26 | 254.82 | 7.71 | 297.46 | 445056.00 |
| longdress | vpcc | vswp_gridBasedSegmentation_8 | 1 | 0.68 | 67.95 | 69.58 | 30.20 | 60.58 | 4.20 | 120.48 | 7.80 | 162.13 | 454008.00 |
| longdress | vpcc | vswp_hm_MaxPartitionDepth_1 | 1 | 0.61 | 69.23 | 71.30 | 31.02 | 32.07 | 4.31 | 71.99 | 7.80 | 113.83 | 453128.00 |
| longdress | vpcc | vswp_hm_MaxPartitionDepth_2 | 1 | 0.59 | 69.36 | 71.52 | 31.14 | 40.49 | 4.22 | 170.69 | 7.81 | 212.82 | 453032.00 |
| longdress | vpcc | vswp_hm_MaxPartitionDepth_3 | 1 | 0.59 | 69.32 | 71.52 | 31.19 | 51.83 | 4.17 | 199.00 | 7.70 | 240.79 | 453228.00 |
| longdress | vpcc | vswp_hm_QuadtreeTUMaxDepthIntra_1 | 1 | 0.59 | 69.34 | 71.59 | 31.24 | 65.18 | 4.21 | 232.85 | 7.61 | 274.86 | 453108.00 |
| longdress | vpcc | vswp_hm_QuadtreeTUMaxDepthIntra_2 | 1 | 0.59 | 69.39 | 71.59 | 31.24 | 66.39 | 4.21 | 177.83 | 7.77 | 219.98 | 453128.00 |
| longdress | vpcc | vswp_hm_RDOQ_0 | 1 | 0.63 | 69.29 | 71.77 | 31.33 | 60.13 | 4.11 | 217.24 | 7.61 | 258.38 | 453224.00 |
| longdress | vpcc | vswp_hm_SAO_0 | 1 | 0.59 | 69.34 | 71.64 | 31.19 | 66.41 | 4.18 | 165.66 | 7.51 | 207.27 | 453088.00 |
| longdress | vpcc | vswp_iterationCountRefineSegmentation_0 | 1 | 0.63 | 69.48 | 71.69 | 31.41 | 64.84 | 4.37 | 193.35 | 7.91 | 235.81 | 454852.00 |
| longdress | vpcc | vswp_iterationCountRefineSegmentation_1 | 1 | 0.63 | 69.48 | 71.69 | 31.41 | 65.08 | 4.38 | 200.32 | 8.04 | 242.34 | 454896.00 |
| longdress | vpcc | vswp_iterationCountRefineSegmentation_2 | 1 | 0.61 | 69.48 | 71.69 | 31.32 | 64.38 | 4.28 | 156.80 | 7.99 | 198.58 | 454280.00 |
| longdress | vpcc | vswp_iterationCountRefineSegmentation_20 | 1 | 0.59 | 69.38 | 71.56 | 31.24 | 66.18 | 4.22 | 156.15 | 7.81 | 197.75 | 453436.00 |
| longdress | vpcc | vswp_iterationCountRefineSegmentation_40 | 1 | 0.59 | 69.38 | 71.62 | 31.23 | 66.75 | 4.18 | 231.16 | 7.59 | 272.72 | 453196.00 |
| longdress | vpcc | vswp_iterationCountRefineSegmentation_5 | 1 | 0.60 | 69.42 | 71.66 | 31.28 | 65.47 | 4.24 | 140.52 | 7.82 | 181.98 | 453668.00 |
| longdress | vpcc | vswp_mapCountMinus1_0 | 1 | 0.56 | 67.44 | 70.65 | 30.93 | 39.22 | 3.01 | 136.56 | 5.70 | 173.44 | 453092.00 |
| longdress | vpcc | vswp_maxNNCountRefineSegmentation_128 | 1 | 0.63 | 69.41 | 71.63 | 31.38 | 65.17 | 4.32 | 138.52 | 7.86 | 180.31 | 455228.00 |
| longdress | vpcc | vswp_maxNNCountRefineSegmentation_2048 | 1 | 0.59 | 69.21 | 71.39 | 31.15 | 67.34 | 4.15 | 268.51 | 7.56 | 310.46 | 443496.00 |
| longdress | vpcc | vswp_maxNNCountRefineSegmentation_256 | 1 | 0.60 | 69.38 | 71.70 | 31.33 | 65.64 | 4.21 | 166.93 | 7.77 | 208.73 | 454456.00 |
| longdress | vpcc | vswp_maxNNCountRefineSegmentation_512 | 1 | 0.59 | 69.43 | 71.66 | 31.30 | 66.17 | 4.22 | 191.05 | 7.66 | 232.74 | 453860.00 |
| longdress | vpcc | vswp_maxNNCountRefineSegmentation_64 | 1 | 0.67 | 69.38 | 71.55 | 31.39 | 65.32 | 4.39 | 154.77 | 7.89 | 196.94 | 455848.00 |
| longdress | vpcc | vswp_minimumImageSize_1024 | 1 | 0.59 | 69.38 | 71.60 | 31.27 | 62.44 | 4.25 | 138.81 | 7.68 | 180.60 | 452948.00 |
| longdress | vpcc | vswp_minimumImageSize_1536 | 1 | 0.59 | 69.37 | 71.64 | 31.24 | 83.37 | 4.40 | 246.23 | 8.02 | 288.88 | 571440.00 |
| longdress | vpcc | vswp_minimumImageSize_1792 | 1 | 0.60 | 69.38 | 71.62 | 31.29 | 102.59 | 4.68 | 327.77 | 8.72 | 370.40 | 720464.00 |
| longdress | vpcc | vswp_minimumImageSize_2048 | 1 | 0.61 | 69.37 | 71.60 | 31.26 | 129.07 | 5.02 | 326.75 | 9.41 | 370.01 | 890812.00 |
| longdress | vpcc | vswp_minimumImageSize_512 | 1 | 0.59 | 69.34 | 71.61 | 31.29 | 57.03 | 4.11 | 173.57 | 7.64 | 215.24 | 453116.00 |
| longdress | vpcc | vswp_minimumImageSize_768 | 1 | 0.58 | 69.36 | 71.57 | 31.24 | 57.51 | 4.15 | 254.85 | 7.60 | 297.12 | 453128.00 |
| longdress | vpcc | vswp_nbThread_2 | 1 | 0.59 | 69.37 | 71.64 | 31.25 | 63.42 | 4.21 | 224.90 | 7.66 | 266.62 | 503424.00 |
| longdress | vpcc | vswp_nbThread_3 | 1 | 0.59 | 69.37 | 71.64 | 31.25 | 62.36 | 4.21 | 137.39 | 7.58 | 178.63 | 522728.00 |
| longdress | vpcc | vswp_nbThread_4 | 1 | 0.59 | 69.37 | 71.64 | 31.25 | 61.69 | 4.19 | 197.36 | 7.79 | 239.27 | 533420.00 |
| longdress | vpcc | vswp_nbThread_6 | 1 | 0.59 | 69.37 | 71.64 | 31.25 | 61.35 | 4.19 | 172.95 | 7.60 | 214.70 | 543540.00 |
| longdress | vpcc | vswp_nbThread_8 | 1 | 0.59 | 69.37 | 71.64 | 31.25 | 61.16 | 4.18 | 214.39 | 7.65 | 256.52 | 550428.00 |
| longdress | vpcc | vswp_nnNormalEstimation_12 | 1 | 0.61 | 69.15 | 71.15 | 31.15 | 65.34 | 4.26 | 246.54 | 7.79 | 288.78 | 446716.00 |
| longdress | vpcc | vswp_nnNormalEstimation_24 | 1 | 0.59 | 69.34 | 71.63 | 31.26 | 71.04 | 4.20 | 166.58 | 7.52 | 208.30 | 483320.00 |
| longdress | vpcc | vswp_nnNormalEstimation_32 | 1 | 0.58 | 69.35 | 71.56 | 31.25 | 75.42 | 4.16 | 251.72 | 7.68 | 293.56 | 511352.00 |
| longdress | vpcc | vswp_nnNormalEstimation_4 | 1 | 0.61 | 69.36 | 71.59 | 31.21 | 60.96 | 4.26 | 216.86 | 7.79 | 259.25 | 448552.00 |
| longdress | vpcc | vswp_nnNormalEstimation_48 | 1 | 0.59 | 69.31 | 71.59 | 31.23 | 86.63 | 4.19 | 223.99 | 7.71 | 265.49 | 583508.00 |
| longdress | vpcc | vswp_nnNormalEstimation_64 | 1 | 0.59 | 69.30 | 71.53 | 31.26 | 98.30 | 4.21 | 233.75 | 7.86 | 275.78 | 659224.00 |
| longdress | vpcc | vswp_nnNormalEstimation_8 | 1 | 0.59 | 69.32 | 71.68 | 31.25 | 63.09 | 4.21 | 193.94 | 7.68 | 235.68 | 444112.00 |
| longdress | vpcc | vswp_occupancyPrecision_1 | 1 | 0.65 | 68.93 | 72.10 | 31.11 | 70.44 | 4.01 | 166.70 | 7.25 | 207.74 | 453144.00 |
| longdress | vpcc | vswp_occupancyPrecision_16 | 1 | 0.61 | 56.92 | 57.31 | 30.79 | 68.63 | 5.06 | 227.63 | 9.36 | 275.89 | 452944.00 |
| longdress | vpcc | vswp_occupancyPrecision_2 | 1 | 0.60 | 69.11 | 72.05 | 31.13 | 67.51 | 4.02 | 212.54 | 7.29 | 253.71 | 453276.00 |
| longdress | vpcc | vswp_occupancyPrecision_8 | 1 | 0.59 | 65.87 | 67.02 | 31.30 | 67.82 | 4.57 | 234.81 | 8.29 | 278.27 | 453200.00 |

_98 more rows in the CSV._

## 4. Pipeline-stage energy

Methods: **process_window / probe_window = direct measurements** of the selected energy domain; **estimated_differential** and **estimated_time_share = estimates** (see docs/energy_measurement.md).

### 4.1 Direct, per process (median energy above idle, J)

| codec | operating_point | prep.process | enc.process | dec.process | eval.process | pipeline.total |
|---|---|---|---|---|---|---|
| vpcc | vswp_attributeQP_12 | 4.17 | 285.69 | 9.05 | 33.39 | 333.23 |
| vpcc | vswp_attributeQP_17 | 4.13 | 280.11 | 8.86 | 33.34 | 326.95 |
| vpcc | vswp_attributeQP_22 | 4.17 | 241.05 | 9.00 | 33.28 | 288.27 |
| vpcc | vswp_attributeQP_27 | 4.16 | 250.15 | 8.89 | 33.37 | 297.65 |
| vpcc | vswp_attributeQP_37 | 4.14 | 226.42 | 8.76 | 33.29 | 273.23 |
| vpcc | vswp_attributeQP_42 | 4.12 | 212.92 | 8.89 | 33.16 | 259.76 |
| vpcc | vswp_attributeQP_47 | 4.16 | 218.04 | 8.64 | 33.26 | 264.98 |
| vpcc | vswp_base | 4.16 | 203.38 | 8.75 | 33.35 | 250.51 |
| vpcc | vswp_geometryQP_12 | 4.17 | 247.15 | 9.08 | 33.53 | 294.90 |
| vpcc | vswp_geometryQP_16 | 4.11 | 189.90 | 9.15 | 33.58 | 237.47 |
| vpcc | vswp_geometryQP_20 | 4.18 | 223.88 | 9.22 | 33.51 | 271.55 |
| vpcc | vswp_geometryQP_28 | 4.20 | 246.44 | 8.96 | 33.63 | 293.95 |
| vpcc | vswp_geometryQP_32 | 4.14 | 188.44 | 8.06 | 32.97 | 234.45 |
| vpcc | vswp_geometryQP_40 | 4.20 | 246.03 | 6.65 | 31.92 | 289.39 |
| vpcc | vswp_geometryQP_8 | 4.22 | 275.13 | 9.35 | 33.59 | 323.07 |
| vpcc | vswp_gridBasedSegmentation_16 | 4.17 | 208.99 | 8.73 | 32.88 | 255.56 |
| vpcc | vswp_gridBasedSegmentation_2 | 4.20 | 216.94 | 8.64 | 33.35 | 263.83 |
| vpcc | vswp_gridBasedSegmentation_4 | 4.14 | 252.16 | 8.61 | 33.48 | 299.82 |
| vpcc | vswp_gridBasedSegmentation_8 | 4.13 | 160.00 | 8.70 | 33.18 | 206.89 |
| vpcc | vswp_hm_MaxPartitionDepth_1 | 4.14 | 105.93 | 9.42 | 33.77 | 153.26 |
| vpcc | vswp_hm_MaxPartitionDepth_2 | 4.12 | 196.17 | 8.84 | 33.61 | 243.55 |
| vpcc | vswp_hm_MaxPartitionDepth_3 | 4.11 | 216.30 | 8.93 | 33.41 | 263.71 |
| vpcc | vswp_hm_QuadtreeTUMaxDepthIntra_1 | 4.21 | 246.14 | 8.71 | 33.61 | 293.64 |
| vpcc | vswp_hm_QuadtreeTUMaxDepthIntra_2 | 4.12 | 197.08 | 8.82 | 33.41 | 244.24 |
| vpcc | vswp_hm_RDOQ_0 | 4.15 | 211.69 | 8.47 | 33.04 | 258.13 |
| vpcc | vswp_hm_SAO_0 | 4.14 | 203.12 | 8.60 | 33.29 | 250.03 |
| vpcc | vswp_iterationCountRefineSegmentation_0 | 4.12 | 210.01 | 9.05 | 33.64 | 257.66 |
| vpcc | vswp_iterationCountRefineSegmentation_1 | 4.20 | 200.04 | 9.19 | 33.57 | 247.89 |
| vpcc | vswp_iterationCountRefineSegmentation_2 | 4.19 | 170.22 | 8.97 | 33.30 | 217.31 |
| vpcc | vswp_iterationCountRefineSegmentation_20 | 4.15 | 180.56 | 8.84 | 33.26 | 227.64 |
| vpcc | vswp_iterationCountRefineSegmentation_40 | 4.11 | 233.34 | 8.77 | 33.31 | 280.42 |
| vpcc | vswp_iterationCountRefineSegmentation_5 | 4.17 | 166.17 | 8.80 | 33.08 | 213.07 |
| vpcc | vswp_mapCountMinus1_0 | 4.15 | 192.60 | 6.29 | 30.50 | 234.12 |
| vpcc | vswp_maxNNCountRefineSegmentation_128 | 4.15 | 189.00 | 9.13 | 33.40 | 236.65 |
| vpcc | vswp_maxNNCountRefineSegmentation_2048 | 4.15 | 289.56 | 8.59 | 33.64 | 336.87 |
| vpcc | vswp_maxNNCountRefineSegmentation_256 | 4.12 | 182.04 | 8.97 | 33.61 | 229.36 |
| vpcc | vswp_maxNNCountRefineSegmentation_512 | 4.12 | 204.50 | 8.89 | 33.46 | 251.67 |
| vpcc | vswp_maxNNCountRefineSegmentation_64 | 4.21 | 183.76 | 9.07 | 33.53 | 231.32 |
| vpcc | vswp_minimumImageSize_1024 | 4.16 | 162.29 | 8.83 | 33.32 | 209.53 |
| vpcc | vswp_minimumImageSize_1536 | 4.16 | 261.33 | 9.12 | 33.40 | 309.11 |
| vpcc | vswp_minimumImageSize_1792 | 4.19 | 330.42 | 9.63 | 33.52 | 378.48 |
| vpcc | vswp_minimumImageSize_2048 | 4.13 | 305.74 | 10.26 | 33.28 | 354.37 |
| vpcc | vswp_minimumImageSize_512 | 4.11 | 186.02 | 8.72 | 33.28 | 232.97 |
| vpcc | vswp_minimumImageSize_768 | 4.14 | 254.98 | 8.77 | 33.72 | 302.48 |
| vpcc | vswp_nbThread_2 | 4.10 | 236.07 | 8.73 | 33.40 | 283.04 |
| vpcc | vswp_nbThread_3 | 4.12 | 197.30 | 8.63 | 33.35 | 244.17 |
| vpcc | vswp_nbThread_4 | 4.19 | 239.35 | 8.81 | 33.46 | 286.87 |
| vpcc | vswp_nbThread_6 | 4.10 | 226.97 | 8.72 | 33.56 | 274.24 |
| vpcc | vswp_nbThread_8 | 4.14 | 215.29 | 8.75 | 33.56 | 262.73 |
| vpcc | vswp_nnNormalEstimation_12 | 4.16 | 227.01 | 8.93 | 33.68 | 274.58 |
| vpcc | vswp_nnNormalEstimation_24 | 4.14 | 224.86 | 8.69 | 33.20 | 271.86 |
| vpcc | vswp_nnNormalEstimation_32 | 4.17 | 253.14 | 8.78 | 33.59 | 300.44 |
| vpcc | vswp_nnNormalEstimation_4 | 4.18 | 247.56 | 9.22 | 33.77 | 295.34 |
| vpcc | vswp_nnNormalEstimation_48 | 4.14 | 263.37 | 8.80 | 33.18 | 310.47 |
| vpcc | vswp_nnNormalEstimation_64 | 4.15 | 258.39 | 8.86 | 33.22 | 305.65 |
| vpcc | vswp_nnNormalEstimation_8 | 4.12 | 199.14 | 8.78 | 33.40 | 246.29 |
| vpcc | vswp_occupancyPrecision_1 | 4.13 | 198.54 | 7.99 | 32.43 | 243.97 |
| vpcc | vswp_occupancyPrecision_16 | 4.17 | 232.85 | 10.81 | 39.19 | 287.80 |
| vpcc | vswp_occupancyPrecision_2 | 4.17 | 245.39 | 8.18 | 32.69 | 291.47 |
| vpcc | vswp_occupancyPrecision_8 | 4.12 | 258.56 | 9.59 | 34.92 | 308.04 |

_19 more rows in the CSV._

Python interpreter start-up per stage (overhead): median 0.037 s, 0.359 J above idle. It is included in prep/eval process energies.

### 4.2 Direct, inside processes (probe windows)

| codec | operating_point | stage | nesting_depth | elapsed_s_median | energy_above_idle_j_median | any_below_resolution |
|---|---|---|---|---|---|---|
| vpcc | vswp_attributeQP_12 | dec.parse_bitstream | 0.000 | 0.001 | 0.003 | True |
| vpcc | vswp_attributeQP_12 | dec.read_bitstream | 0.000 | 0.001 | 0.002 | True |
| vpcc | vswp_attributeQP_12 | dec.reconstruction | 0.000 | 1.612 | 3.295 | False |
| vpcc | vswp_attributeQP_12 | dec.video_attribute | 0.000 | 0.469 | 0.952 | False |
| vpcc | vswp_attributeQP_12 | dec.video_geometry | 0.000 | 0.238 | 0.450 | True |
| vpcc | vswp_attributeQP_12 | dec.video_occupancy | 0.000 | 0.010 | 0.025 | True |
| vpcc | vswp_attributeQP_12 | dec.write_output | 0.000 | 1.929 | 3.311 | False |
| vpcc | vswp_attributeQP_12 | enc.attribute_image | 0.000 | 2.861 | 13.245 | False |
| vpcc | vswp_attributeQP_12 | enc.bitstream_assembly | 0.000 | 0.000 | 0.000 | True |
| vpcc | vswp_attributeQP_12 | enc.geometry_image | 0.000 | 0.579 | 2.596 | False |
| vpcc | vswp_attributeQP_12 | enc.geometry_reconstruction | 0.000 | 0.122 | 0.624 | True |
| vpcc | vswp_attributeQP_12 | enc.occupancy_map | 0.000 | 0.006 | 0.030 | True |
| vpcc | vswp_attributeQP_12 | enc.packing | 0.000 | 0.013 | 0.060 | True |
| vpcc | vswp_attributeQP_12 | enc.patch_generation | 0.000 | 16.542 | 70.331 | False |
| vpcc | vswp_attributeQP_12 | enc.patch_generation.adjacency | 2.000 | 1.856 | 8.358 | False |
| vpcc | vswp_attributeQP_12 | enc.patch_generation.apply_voxels | 1.000 | 0.000 | 0.000 | True |
| vpcc | vswp_attributeQP_12 | enc.patch_generation.initial_segmentation | 1.000 | 0.015 | 0.069 | True |
| vpcc | vswp_attributeQP_12 | enc.patch_generation.normals | 1.000 | 8.984 | 36.542 | False |
| vpcc | vswp_attributeQP_12 | enc.patch_generation.patch_extraction | 2.000 | 2.753 | 12.500 | False |
| vpcc | vswp_attributeQP_12 | enc.patch_generation.patch_segmentation | 1.000 | 4.638 | 20.981 | False |
| vpcc | vswp_attributeQP_12 | enc.patch_generation.refine_segmentation | 1.000 | 2.811 | 12.329 | False |
| vpcc | vswp_attributeQP_12 | enc.patch_generation.voxelize | 1.000 | 0.029 | 0.125 | True |
| vpcc | vswp_attributeQP_12 | enc.postprocess | 0.000 | 1.422 | 2.888 | False |
| vpcc | vswp_attributeQP_12 | enc.read_input | 0.000 | 0.150 | 0.715 | True |
| vpcc | vswp_attributeQP_12 | enc.video_attribute | 0.000 | 43.196 | 119.486 | False |
| vpcc | vswp_attributeQP_12 | enc.video_attribute.convert_in | 1.000 | 0.206 | 0.926 | True |
| vpcc | vswp_attributeQP_12 | enc.video_attribute.convert_out | 1.000 | 0.123 | 0.258 | True |
| vpcc | vswp_attributeQP_12 | enc.video_attribute.hevc | 1.000 | 42.843 | 118.266 | False |
| vpcc | vswp_attributeQP_12 | enc.video_geometry | 0.000 | 22.323 | 103.977 | False |
| vpcc | vswp_attributeQP_12 | enc.video_geometry.convert_in | 1.000 | 0.003 | 0.017 | True |
| vpcc | vswp_attributeQP_12 | enc.video_geometry.convert_out | 1.000 | 0.007 | 0.032 | True |
| vpcc | vswp_attributeQP_12 | enc.video_geometry.hevc | 1.000 | 22.290 | 103.834 | False |
| vpcc | vswp_attributeQP_12 | enc.video_occupancy | 0.000 | 0.306 | 1.436 | True |
| vpcc | vswp_attributeQP_12 | enc.video_occupancy.convert_in | 1.000 | 0.000 | 0.000 | True |
| vpcc | vswp_attributeQP_12 | enc.video_occupancy.convert_out | 1.000 | 0.000 | 0.000 | True |
| vpcc | vswp_attributeQP_12 | enc.video_occupancy.hevc | 1.000 | 0.305 | 1.434 | True |
| vpcc | vswp_attributeQP_12 | enc.write_bitstream | 0.000 | 0.000 | 0.002 | True |
| vpcc | vswp_attributeQP_12 | eval.attribute | 0.000 | 3.481 | 10.306 | False |
| vpcc | vswp_attributeQP_12 | eval.geometry_d1_d2 | 0.000 | 1.274 | 6.522 | False |
| vpcc | vswp_attributeQP_12 | eval.load | 0.000 | 0.508 | 1.106 | False |
| vpcc | vswp_attributeQP_12 | eval.normals | 0.000 | 3.575 | 10.331 | False |
| vpcc | vswp_attributeQP_12 | hm.entropy_coding | 2.000 | 0.095 | 0.201 | True |
| vpcc | vswp_attributeQP_12 | hm.loop_filter | 2.000 | 0.037 | 0.113 | True |
| vpcc | vswp_attributeQP_12 | hm.mode_decision | 2.000 | 64.915 | 221.789 | True |
| vpcc | vswp_attributeQP_12 | hm.sao | 2.000 | 0.158 | 0.514 | True |
| vpcc | vswp_attributeQP_12 | prep.convert | 0.000 | 0.000 | 0.000 | True |
| vpcc | vswp_attributeQP_12 | prep.read_parse | 0.000 | 0.491 | 2.633 | False |
| vpcc | vswp_attributeQP_12 | prep.write | 0.000 | 0.014 | 0.079 | True |
| vpcc | vswp_attributeQP_17 | dec.parse_bitstream | 0.000 | 0.001 | 0.002 | True |
| vpcc | vswp_attributeQP_17 | dec.read_bitstream | 0.000 | 0.000 | 0.001 | True |
| vpcc | vswp_attributeQP_17 | dec.reconstruction | 0.000 | 1.631 | 3.263 | False |
| vpcc | vswp_attributeQP_17 | dec.video_attribute | 0.000 | 0.444 | 0.864 | False |
| vpcc | vswp_attributeQP_17 | dec.video_geometry | 0.000 | 0.240 | 0.448 | False |
| vpcc | vswp_attributeQP_17 | dec.video_occupancy | 0.000 | 0.010 | 0.021 | True |
| vpcc | vswp_attributeQP_17 | dec.write_output | 0.000 | 1.936 | 3.069 | False |
| vpcc | vswp_attributeQP_17 | enc.attribute_image | 0.000 | 2.872 | 5.735 | False |
| vpcc | vswp_attributeQP_17 | enc.bitstream_assembly | 0.000 | 0.000 | 0.000 | True |
| vpcc | vswp_attributeQP_17 | enc.geometry_image | 0.000 | 0.581 | 2.556 | False |
| vpcc | vswp_attributeQP_17 | enc.geometry_reconstruction | 0.000 | 0.123 | 0.288 | True |
| vpcc | vswp_attributeQP_17 | enc.occupancy_map | 0.000 | 0.006 | 0.031 | True |

_7522 more rows in the CSV._

### 4.3 Estimates

Differential (full minus geometry-only):

_no data_

Time share (codec-reported stage CPU time x process energy):

_no data_

## 5. Codec comparison at equal quality

_no data_

BD values are computed only over the shared quality range (never extrapolated). 'BD-energy'/'BD-time' apply the Bjøntegaard procedure to energy/time instead of rate: a project-specific measure, not an MPEG metric.

### Preferred configuration per criterion and quality band

_no data_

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

## Sub-steps of the largest stages

Each stage below was split with nested probes. *closure* = share of the stage covered by its sub-steps (median over runs); the rest appears as '(other)' in the figures.

| codec | stage | sub-steps | stage energy (J) | sub-steps (J) | energy closure | time closure (min-max) |
|---|---|---|---|---|---|---|
| vpcc | patch generation | 6 | 71.1 | 70.9 | 99.7 % | 99.7 % (99.1-100.0) |
| vpcc | geometry video | 3 | 62.5 | 62.5 | 99.9 % | 99.9 % (99.5-99.9) |
| vpcc | geometry video: hevc | 4 | 62.5 | 62.3 | 99.6 % | 99.6 % (97.6-99.8) |
| vpcc | attribute video | 3 | 42.6 | 42.6 | 99.9 % | 99.9 % (99.5-99.9) |
| vpcc | attribute video: hevc | 4 | 41.9 | 41.7 | 99.5 % | 99.5 % (97.5-99.8) |
| vpcc | patch generation: patch segmentation | 2 | 20.1 | 20.0 | 99.4 % | 99.5 % (98.7-99.6) |
| vpcc | occupancy video | 3 | 1.4 | 1.4 | 99.9 % | 99.9 % (99.6-99.9) |
| vpcc | occupancy video: hevc | 3 | 1.4 | 1.4 | 98.7 % | 98.7 % (88.4-99.5) |

## Which parameters save energy within the limits

Limits: every quality metric (D1, D2, Y) drops by at most 1.0 dB and the compressed size grows by at most 5.0 %, on every sequence. Energy = encode_energy_above_idle_j (median of the repeats, mean of the sequences). *significant* = the min-max ranges of the repeats do not overlap with those of the base on every sequence.

Next step: `python -m ecopcc sweep-combine <this result folder>` writes the combined test (best value of each promising parameter, alone and together).

| rank | parameter | best value | energy saved | J saved | encode time | worst quality change | size change | J per dB lost | significant | largest saving at any value |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | minimumImageSize | 1024 | 20.1 % | 41.1 | -4.0 % | -0.04 dB | +0.3 % | 1091 | no | 20.1 % at 1024 (-0.04 dB, +0.3 %) |
| 2 | iterationCountRefineSegmentation | 5 | 18.3 % | 37.2 | -0.9 % | +0.01 dB | +1.8 % | no loss | no | 18.3 % at 5 (+0.01 dB, +1.8 %) |
| 3 | surfaceThickness | 1 | 15.1 % | 28.9 | +0.8 % | -0.29 dB | +0.3 % | 98 | no | 15.1 % at 1 (-0.29 dB, +0.3 %) |
| 4 | maxNNCountRefineSegmentation | 256 | 9.4 % | 21.3 | -1.3 % | +0.01 dB | +4.8 % | no loss | no | 9.7 % at 64 (-0.09 dB, +15.8 %) |
| 5 | nbThread | 3 | 5.3 % | 6.1 | -10.9 % | +0.00 dB | +0.0 % | no loss | no | 5.3 % at 3 (+0.00 dB, +0.0 %) |
| 6 | hm.MaxPartitionDepth | 2 | 3.1 % | 7.2 | -35.1 % | -0.12 dB | +0.3 % | 60 | no | 49.3 % at 1 (-0.34 dB, +5.0 %) |
| 7 | hm.QuadtreeTUMaxDepthIntra | 2 | 2.2 % | 6.3 | -0.6 % | -0.05 dB | +0.3 % | 123 | no | 2.2 % at 2 (-0.05 dB, +0.3 %) |
| 8 | hm.SAO | 0 | 0.6 % | 0.3 | -0.1 % | -0.06 dB | +0.0 % | 4 | no | 0.6 % at 0 (-0.06 dB, +0.0 %) |
| 9 | searchRadiusRefineSegmentation | 96 | 0.0 % | 2.9 | -4.3 % | +0.01 dB | +0.7 % | no loss | no | 0.0 % at 96 (+0.01 dB, +0.7 %) |
| 10 | nnNormalEstimation | 8 | 0.0 % | 4.2 | -5.5 % | -0.05 dB | +1.1 % | 83 | no | 0.0 % at 8 (-0.05 dB, +1.1 %) |
| 11 | attributeQP | - | 0.0 % | 0.0 | - % | - dB | - % | - | no | none: every tested value uses as much or more |
| 12 | geometryQP | - | 0.0 % | 0.0 | - % | - dB | - % | - | no | 5.0 % at 16 (+0.31 dB, +34.2 %) |
| 13 | gridBasedSegmentation | - | 0.0 % | 0.0 | - % | - dB | - % | - | no | 22.5 % at 8 (-2.06 dB, +24.6 %) |
| 14 | hm.RDOQ | - | 0.0 % | 0.0 | - % | - dB | - % | - | no | none: every tested value uses as much or more |
| 15 | mapCountMinus1 | - | 0.0 % | 0.0 | - % | - dB | - % | - | no | 7.3 % at 0 (-1.92 dB, -3.6 %) |
| 16 | occupancyPrecision | - | 0.0 % | 0.0 | - % | - dB | - % | - | no | 2.4 % at 1 (-0.45 dB, +25.8 %) |
| 17 | occupancyResolution | - | 0.0 % | 0.0 | - % | - dB | - % | - | no | none: every tested value uses as much or more |
| 18 | voxelDimensionRefineSegmentation | - | 0.0 % | 0.0 | - % | - dB | - % | - | no | none: every tested value uses as much or more |

![sweep_vpcc_geometryQP.png](figures/sweep_vpcc_geometryQP.png)

![sweep_vpcc_attributeQP.png](figures/sweep_vpcc_attributeQP.png)

![sweep_vpcc_occupancyPrecision.png](figures/sweep_vpcc_occupancyPrecision.png)

![sweep_vpcc_mapCountMinus1.png](figures/sweep_vpcc_mapCountMinus1.png)

![sweep_vpcc_minimumImageSize.png](figures/sweep_vpcc_minimumImageSize.png)

![sweep_vpcc_occupancyResolution.png](figures/sweep_vpcc_occupancyResolution.png)

![sweep_vpcc_surfaceThickness.png](figures/sweep_vpcc_surfaceThickness.png)

![sweep_vpcc_nnNormalEstimation.png](figures/sweep_vpcc_nnNormalEstimation.png)

![sweep_vpcc_iterationCountRefineSegmentation.png](figures/sweep_vpcc_iterationCountRefineSegmentation.png)

![sweep_vpcc_maxNNCountRefineSegmentation.png](figures/sweep_vpcc_maxNNCountRefineSegmentation.png)

![sweep_vpcc_voxelDimensionRefineSegmentation.png](figures/sweep_vpcc_voxelDimensionRefineSegmentation.png)

![sweep_vpcc_searchRadiusRefineSegmentation.png](figures/sweep_vpcc_searchRadiusRefineSegmentation.png)

![sweep_vpcc_gridBasedSegmentation.png](figures/sweep_vpcc_gridBasedSegmentation.png)

![sweep_vpcc_hm_MaxPartitionDepth.png](figures/sweep_vpcc_hm_MaxPartitionDepth.png)

![sweep_vpcc_hm_QuadtreeTUMaxDepthIntra.png](figures/sweep_vpcc_hm_QuadtreeTUMaxDepthIntra.png)

![sweep_vpcc_hm_RDOQ.png](figures/sweep_vpcc_hm_RDOQ.png)

![sweep_vpcc_hm_SAO.png](figures/sweep_vpcc_hm_SAO.png)

![sweep_vpcc_nbThread.png](figures/sweep_vpcc_nbThread.png)

![substeps_vpcc_base.png](figures/substeps_vpcc_base.png)

![sweep_vpcc_energy_vs_quality.png](figures/sweep_vpcc_energy_vs_quality.png)

![sweep_vpcc_ranking.png](figures/sweep_vpcc_ranking.png)

![sweep_vpcc_stages_best.png](figures/sweep_vpcc_stages_best.png)


