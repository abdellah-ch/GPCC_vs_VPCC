# EcoPCC-Bench report: `gpcc_sweep_v1`

G-PCC one-factor-at-a-time sweep around CTC r04 (octree + RAHT): recolouring, octree geometry and RAHT parameters, stage probes, boost OFF.

## 1. Set-up

- Machine: AMD Ryzen 5 5625U with Radeon Graphics (amd), kernel 7.0.0-44-generic
- gpcc: TMC13+probes release-v23.0-rc2 (commit ?)
- Machine state at start: governor ['performance'], boost disabled, AC online True, load 0.83
- **Energy domain used for all figures: `powercap:package-0` - CPU package (SoC) energy from RAPL counters. NOT whole-laptop energy.**
- Repetitions per configuration: 3; order randomised: True; warm-up chains per codec: 1

## 2. Measurement validity

- Chains completed: 222, failed: 6 (failures are listed in `raw/failures.jsonl`; none were discarded silently)
- Idle power per window (W): 5.30, 2.83, 2.82, 2.88, 2.79, 2.86, 2.80, 2.88, 2.81, 2.81, 2.82, 2.82, 2.82; drift start->end -46.8 %
- Pooled idle baseline used for 'above idle': 2.83 W (sd 0.06 W); windows deviating > 25 % from the median and excluded as contaminated by background activity: 1 (kept in raw/idle.jsonl)
- Energy windows flagged below counter resolution: 3606 of 7395 (indicative only)
- Sum of stage energies vs measured pipeline total: median gap 1.0 % (orchestrator, file-system and pauses between stages)
- Longest gap between energy samples: 0.026 s; chains where a gap could hide a counter wrap-around: 0 (must be 0)
- Operating points whose bitstream differed between repetitions: 0
- Share of codec process time covered by probe stages (median): {'gpcc/enc': 96.5, 'gpcc/dec': 98.9} (the rest is program start-up, option parsing and code without probes)

## 3. Rate, quality, time and energy (per sequence)

Values are the MEAN ACROSS FRAMES of the per-frame MEDIAN over repetitions; `__between_frames_std` columns in `tables/sequence_summary.csv` give the spread across frames.

| sequence | codec | operating_point | n_frames | bpp_total | d1_psnr | d2_psnr | y_psnr | encode_elapsed_s | decode_elapsed_s | encode_energy_above_idle_j | decode_energy_above_idle_j | pipeline_energy_above_idle_j | encode_peak_rss_kb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| longdress | gpcc | gswp_base | 1 | 0.88 | 67.98 | 73.30 | 28.44 | 3.10 | 2.76 | 15.60 | 13.15 | 65.13 | 241340.00 |
| longdress | gpcc | gswp_bitwiseOccupancyCoding_0 | 1 | 0.88 | 67.98 | 73.30 | 28.44 | 3.12 | 2.76 | 15.61 | 13.19 | 71.99 | 241308.00 |
| longdress | gpcc | gswp_inferredDirectCodingMode_0 | 1 | 0.88 | 67.98 | 73.30 | 28.44 | 3.12 | 2.76 | 15.75 | 13.20 | 77.65 | 241324.00 |
| longdress | gpcc | gswp_inferredDirectCodingMode_2 | 1 | 0.88 | 67.98 | 73.30 | 28.44 | 3.11 | 2.76 | 15.82 | 13.29 | 85.78 | 241276.00 |
| longdress | gpcc | gswp_inferredDirectCodingMode_3 | 1 | 1.18 | 67.98 | 73.30 | 28.44 | 3.14 | 2.78 | 15.75 | 13.05 | 62.85 | 254996.00 |
| longdress | gpcc | gswp_intra_pred_max_node_size_log2_0 | 1 | 0.88 | 67.98 | 73.30 | 28.44 | 3.12 | 2.77 | 15.55 | 13.08 | 84.48 | 241292.00 |
| longdress | gpcc | gswp_intra_pred_max_node_size_log2_2 | 1 | 0.88 | 67.98 | 73.30 | 28.44 | 3.12 | 2.79 | 15.67 | 13.11 | 85.01 | 241200.00 |
| longdress | gpcc | gswp_intra_pred_max_node_size_log2_4 | 1 | 0.88 | 67.98 | 73.30 | 28.44 | 3.11 | 2.76 | 15.63 | 13.11 | 79.37 | 241316.00 |
| longdress | gpcc | gswp_maxNumQtBtBeforeOt_0 | 1 | 0.96 | 67.98 | 73.30 | 28.45 | 3.17 | 2.81 | 15.92 | 13.44 | 75.93 | 240960.00 |
| longdress | gpcc | gswp_maxNumQtBtBeforeOt_2 | 1 | 0.88 | 67.98 | 73.30 | 28.44 | 3.12 | 2.76 | 15.65 | 9.98 | 59.76 | 241288.00 |
| longdress | gpcc | gswp_maxNumQtBtBeforeOt_6 | 1 | 0.88 | 67.98 | 73.30 | 28.44 | 3.12 | 2.76 | 15.69 | 13.22 | 85.16 | 241328.00 |
| longdress | gpcc | gswp_neighbourAvailBoundaryLog2_2 | 1 | 1.10 | 67.98 | 73.30 | 28.44 | 3.11 | 2.77 | 15.62 | 13.18 | 73.27 | 235328.00 |
| longdress | gpcc | gswp_neighbourAvailBoundaryLog2_4 | 1 | 0.94 | 67.98 | 73.30 | 28.44 | 3.10 | 2.76 | 15.57 | 10.49 | 59.66 | 235352.00 |
| longdress | gpcc | gswp_neighbourAvailBoundaryLog2_6 | 1 | 0.89 | 67.98 | 73.30 | 28.44 | 3.10 | 2.75 | 15.70 | 13.20 | 85.36 | 241188.00 |
| longdress | gpcc | gswp_rahtPredictionEnabled_0 | 1 | 1.03 | 67.98 | 73.30 | 28.07 | 2.84 | 2.48 | 14.31 | 11.88 | 81.77 | 241112.00 |
| longdress | gpcc | gswp_rahtPredictionSearchRange_10000 | 1 | 0.88 | 67.98 | 73.30 | 28.43 | 3.12 | 2.80 | 15.60 | 13.00 | 84.59 | 241244.00 |
| longdress | gpcc | gswp_rahtPredictionSearchRange_2000 | 1 | 0.88 | 67.98 | 73.30 | 28.43 | 3.12 | 2.76 | 12.26 | 6.59 | 52.81 | 241292.00 |
| longdress | gpcc | gswp_rahtPredictionSearchRange_200000 | 1 | 0.88 | 67.98 | 73.30 | 28.44 | 3.11 | 2.75 | 15.57 | 13.09 | 84.36 | 241304.00 |
| longdress | gpcc | gswp_rahtPredictionSearchRange_500 | 1 | 0.88 | 67.98 | 73.30 | 28.41 | 3.10 | 2.75 | 15.66 | 13.21 | 85.13 | 241288.00 |
| longdress | gpcc | gswp_rahtPredictionThreshold0_0 | 1 | 0.88 | 67.98 | 73.30 | 28.44 | 3.11 | 2.77 | 15.68 | 13.23 | 85.25 | 241060.00 |
| longdress | gpcc | gswp_rahtPredictionThreshold0_4 | 1 | 1.02 | 67.98 | 73.30 | 28.09 | 2.87 | 2.49 | 14.45 | 11.93 | 81.47 | 241084.00 |
| longdress | gpcc | gswp_rahtPredictionThreshold1_10 | 1 | 0.90 | 67.98 | 73.30 | 28.37 | 3.09 | 2.74 | 15.44 | 13.04 | 84.46 | 241020.00 |
| longdress | gpcc | gswp_rahtPredictionThreshold1_2 | 1 | 0.88 | 67.98 | 73.30 | 28.43 | 3.11 | 2.76 | 15.71 | 13.18 | 84.84 | 241324.00 |
| longdress | gpcc | gswp_rahtSubnodePredictionEnabled_0 | 1 | 0.90 | 67.98 | 73.30 | 24.15 | 3.05 | 2.48 | 15.33 | 7.53 | 57.70 | 241336.00 |
| longdress | gpcc | gswp_recolourNumNeighboursBwd_2 | 1 | 0.85 | 67.98 | 73.30 | 28.41 | 3.41 | 2.77 | 17.18 | 13.27 | 86.29 | 260416.00 |
| longdress | gpcc | gswp_recolourNumNeighboursBwd_4 | 1 | 0.81 | 67.98 | 73.30 | 28.00 | 3.95 | 2.76 | 19.80 | 13.24 | 89.36 | 284640.00 |
| longdress | gpcc | gswp_recolourNumNeighboursBwd_8 | 1 | 0.76 | 67.98 | 73.30 | 27.35 | 5.06 | 2.77 | 24.87 | 9.70 | 68.68 | 318856.00 |
| longdress | gpcc | gswp_recolourNumNeighboursFwd_1 | 1 | 0.90 | 67.98 | 73.30 | 28.46 | 2.49 | 2.76 | 12.65 | 13.22 | 74.25 | 241324.00 |
| longdress | gpcc | gswp_recolourNumNeighboursFwd_12 | 1 | 0.87 | 67.98 | 73.30 | 28.41 | 3.45 | 2.77 | 17.34 | 13.21 | 86.63 | 241248.00 |
| longdress | gpcc | gswp_recolourNumNeighboursFwd_16 | 1 | 0.87 | 67.98 | 73.30 | 28.39 | 3.85 | 2.76 | 19.26 | 13.15 | 88.23 | 241092.00 |
| longdress | gpcc | gswp_recolourNumNeighboursFwd_2 | 1 | 0.89 | 67.98 | 73.30 | 28.49 | 2.63 | 2.77 | 13.53 | 13.36 | 83.20 | 241192.00 |
| longdress | gpcc | gswp_recolourNumNeighboursFwd_24 | 1 | 0.87 | 67.98 | 73.30 | 28.36 | 4.76 | 2.76 | 23.81 | 13.13 | 77.57 | 241236.00 |
| longdress | gpcc | gswp_recolourNumNeighboursFwd_4 | 1 | 0.88 | 67.98 | 73.30 | 28.47 | 2.78 | 2.77 | 14.22 | 13.27 | 84.11 | 241196.00 |
| longdress | gpcc | gswp_recolourSearchRange_2 | 1 | 0.87 | 67.98 | 73.30 | 28.42 | 3.57 | 2.76 | 17.71 | 13.09 | 86.23 | 241320.00 |
| longdress | gpcc | gswp_recolourSearchRange_4 | 1 | 0.86 | 67.98 | 73.30 | 28.40 | 6.32 | 2.77 | 30.56 | 10.16 | 74.49 | 241288.00 |
| longdress | gpcc | gswp_recolourSkipAvgIfIdenticalSourcePointPresentFwd_0 | 1 | 0.88 | 67.98 | 73.30 | 28.43 | 3.12 | 2.77 | 15.78 | 13.29 | 69.89 | 241328.00 |
| longdress | gpcc | gswp_recolourUseDistWeightedAvgFwd_0 | 1 | 0.88 | 67.98 | 73.30 | 28.43 | 3.12 | 2.77 | 15.54 | 7.49 | 57.21 | 241352.00 |
| soldier | gpcc | gswp_base | 1 | 0.62 | 67.97 | 73.30 | 31.64 | 3.98 | 3.51 | 20.16 | 16.86 | 107.60 | 297324.00 |
| soldier | gpcc | gswp_bitwiseOccupancyCoding_0 | 1 | 0.62 | 67.97 | 73.30 | 31.64 | 3.97 | 3.52 | 17.63 | 8.47 | 68.62 | 297184.00 |
| soldier | gpcc | gswp_inferredDirectCodingMode_0 | 1 | 0.62 | 67.97 | 73.30 | 31.64 | 3.98 | 3.52 | 13.25 | 8.49 | 64.00 | 297124.00 |
| soldier | gpcc | gswp_inferredDirectCodingMode_2 | 1 | 0.62 | 67.97 | 73.30 | 31.64 | 3.97 | 3.51 | 20.27 | 16.81 | 79.44 | 297308.00 |
| soldier | gpcc | gswp_inferredDirectCodingMode_3 | 1 | 0.93 | 67.97 | 73.30 | 31.63 | 4.04 | 3.57 | 20.36 | 16.83 | 107.42 | 322352.00 |
| soldier | gpcc | gswp_intra_pred_max_node_size_log2_0 | 1 | 0.62 | 67.97 | 73.30 | 31.64 | 3.97 | 3.53 | 20.07 | 16.80 | 108.53 | 297276.00 |
| soldier | gpcc | gswp_intra_pred_max_node_size_log2_2 | 1 | 0.62 | 67.97 | 73.30 | 31.64 | 3.97 | 3.50 | 19.86 | 16.77 | 92.66 | 297196.00 |
| soldier | gpcc | gswp_intra_pred_max_node_size_log2_4 | 1 | 0.62 | 67.97 | 73.30 | 31.64 | 3.97 | 3.52 | 19.90 | 16.81 | 106.81 | 297400.00 |
| soldier | gpcc | gswp_maxNumQtBtBeforeOt_0 | 1 | 0.68 | 67.97 | 73.30 | 31.63 | 4.10 | 3.63 | 20.74 | 17.33 | 107.99 | 304960.00 |
| soldier | gpcc | gswp_maxNumQtBtBeforeOt_2 | 1 | 0.62 | 67.97 | 73.30 | 31.64 | 3.98 | 3.52 | 19.85 | 16.69 | 106.75 | 297284.00 |
| soldier | gpcc | gswp_maxNumQtBtBeforeOt_6 | 1 | 0.62 | 67.97 | 73.30 | 31.64 | 3.98 | 3.51 | 15.23 | 9.16 | 69.24 | 297300.00 |
| soldier | gpcc | gswp_neighbourAvailBoundaryLog2_2 | 1 | 0.84 | 67.97 | 73.30 | 31.64 | 3.98 | 3.53 | 19.99 | 16.53 | 79.19 | 297168.00 |
| soldier | gpcc | gswp_neighbourAvailBoundaryLog2_4 | 1 | 0.68 | 67.97 | 73.30 | 31.64 | 3.96 | 3.52 | 19.99 | 16.70 | 107.22 | 297336.00 |
| soldier | gpcc | gswp_neighbourAvailBoundaryLog2_6 | 1 | 0.63 | 67.97 | 73.30 | 31.64 | 3.97 | 3.50 | 19.87 | 10.73 | 73.50 | 304920.00 |
| soldier | gpcc | gswp_rahtPredictionEnabled_0 | 1 | 0.67 | 67.97 | 73.30 | 30.93 | 3.63 | 3.13 | 18.30 | 14.90 | 103.90 | 297280.00 |
| soldier | gpcc | gswp_rahtPredictionSearchRange_10000 | 1 | 0.62 | 67.97 | 73.30 | 31.63 | 3.96 | 3.53 | 19.84 | 16.81 | 104.16 | 297196.00 |
| soldier | gpcc | gswp_rahtPredictionSearchRange_2000 | 1 | 0.62 | 67.97 | 73.30 | 31.62 | 3.97 | 3.52 | 20.09 | 16.83 | 106.58 | 297300.00 |
| soldier | gpcc | gswp_rahtPredictionSearchRange_200000 | 1 | 0.62 | 67.97 | 73.30 | 31.64 | 3.97 | 3.52 | 20.06 | 16.87 | 107.61 | 297340.00 |
| soldier | gpcc | gswp_rahtPredictionSearchRange_500 | 1 | 0.62 | 67.97 | 73.30 | 31.61 | 3.95 | 3.49 | 19.96 | 16.62 | 106.97 | 297268.00 |
| soldier | gpcc | gswp_rahtPredictionThreshold0_0 | 1 | 0.62 | 67.97 | 73.30 | 31.64 | 3.97 | 3.51 | 19.86 | 16.71 | 106.34 | 297324.00 |
| soldier | gpcc | gswp_rahtPredictionThreshold0_4 | 1 | 0.67 | 67.97 | 73.30 | 30.96 | 3.66 | 3.17 | 18.64 | 15.16 | 87.26 | 297328.00 |
| soldier | gpcc | gswp_rahtPredictionThreshold1_10 | 1 | 0.62 | 67.97 | 73.30 | 31.53 | 3.95 | 3.48 | 16.88 | 8.41 | 67.32 | 297152.00 |
| soldier | gpcc | gswp_rahtPredictionThreshold1_2 | 1 | 0.61 | 67.97 | 73.30 | 31.64 | 3.97 | 3.52 | 19.65 | 14.67 | 76.23 | 297312.00 |

_14 more rows in the CSV._

## 4. Pipeline-stage energy

Methods: **process_window / probe_window = direct measurements** of the selected energy domain; **estimated_differential** and **estimated_time_share = estimates** (see docs/energy_measurement.md).

### 4.1 Direct, per process (median energy above idle, J)

| codec | operating_point | prep.process | enc.process | dec.process | eval.process | pipeline.total |
|---|---|---|---|---|---|---|
| gpcc | gswp_adjacentChildContextualization_0 | 4.60 | 8.97 | - | - | - |
| gpcc | gswp_base | 4.61 | 17.88 | 15.00 | 48.01 | 86.36 |
| gpcc | gswp_bitwiseOccupancyCoding_0 | 4.66 | 16.62 | 10.83 | 37.58 | 70.30 |
| gpcc | gswp_inferredDirectCodingMode_0 | 4.65 | 14.50 | 10.84 | 40.16 | 70.83 |
| gpcc | gswp_inferredDirectCodingMode_2 | 4.61 | 18.04 | 15.05 | 44.24 | 82.61 |
| gpcc | gswp_inferredDirectCodingMode_3 | 4.63 | 18.06 | 14.94 | 46.85 | 85.13 |
| gpcc | gswp_intra_pred_max_node_size_log2_0 | 4.57 | 17.81 | 14.94 | 58.18 | 96.50 |
| gpcc | gswp_intra_pred_max_node_size_log2_2 | 4.57 | 17.76 | 14.94 | 50.51 | 88.83 |
| gpcc | gswp_intra_pred_max_node_size_log2_4 | 4.58 | 17.76 | 14.96 | 55.08 | 93.09 |
| gpcc | gswp_maxNumQtBtBeforeOt_0 | 4.60 | 18.33 | 15.39 | 52.87 | 91.96 |
| gpcc | gswp_maxNumQtBtBeforeOt_2 | 4.58 | 17.75 | 13.34 | 46.72 | 83.25 |
| gpcc | gswp_maxNumQtBtBeforeOt_6 | 4.56 | 15.46 | 11.19 | 45.66 | 77.20 |
| gpcc | gswp_neighbourAvailBoundaryLog2_2 | 4.63 | 17.81 | 14.86 | 38.17 | 76.23 |
| gpcc | gswp_neighbourAvailBoundaryLog2_4 | 4.61 | 17.78 | 13.60 | 46.86 | 83.44 |
| gpcc | gswp_neighbourAvailBoundaryLog2_6 | 4.58 | 17.78 | 11.96 | 44.15 | 79.43 |
| gpcc | gswp_rahtPredictionEnabled_0 | 4.61 | 16.30 | 13.39 | 57.73 | 92.84 |
| gpcc | gswp_rahtPredictionSearchRange_10000 | 4.57 | 17.72 | 14.90 | 56.17 | 94.38 |
| gpcc | gswp_rahtPredictionSearchRange_2000 | 4.59 | 16.17 | 11.71 | 46.83 | 79.70 |
| gpcc | gswp_rahtPredictionSearchRange_200000 | 4.57 | 17.82 | 14.98 | 57.77 | 95.99 |
| gpcc | gswp_rahtPredictionSearchRange_500 | 4.61 | 17.81 | 14.92 | 57.94 | 96.05 |
| gpcc | gswp_rahtPredictionThreshold0_0 | 4.59 | 17.77 | 14.97 | 57.52 | 95.79 |
| gpcc | gswp_rahtPredictionThreshold0_4 | 4.60 | 16.54 | 13.55 | 48.86 | 84.36 |
| gpcc | gswp_rahtPredictionThreshold1_10 | 4.63 | 16.16 | 10.72 | 43.76 | 75.89 |
| gpcc | gswp_rahtPredictionThreshold1_2 | 4.60 | 17.68 | 13.93 | 43.84 | 80.54 |
| gpcc | gswp_rahtSubnodePredictionEnabled_0 | 4.64 | 17.45 | 11.30 | 35.44 | 69.83 |
| gpcc | gswp_recolourNumNeighboursBwd_2 | 4.65 | 19.66 | 15.04 | 47.65 | 87.71 |
| gpcc | gswp_recolourNumNeighboursBwd_4 | 4.68 | 22.57 | 14.99 | 50.57 | 93.66 |
| gpcc | gswp_recolourNumNeighboursBwd_8 | 4.63 | 28.42 | 13.30 | 33.94 | 81.01 |
| gpcc | gswp_recolourNumNeighboursFwd_1 | 4.62 | 14.40 | 15.06 | 51.27 | 86.18 |
| gpcc | gswp_recolourNumNeighboursFwd_12 | 4.63 | 19.71 | 14.96 | 46.08 | 86.14 |
| gpcc | gswp_recolourNumNeighboursFwd_16 | 4.63 | 15.65 | 10.86 | 43.68 | 75.27 |
| gpcc | gswp_recolourNumNeighboursFwd_2 | 4.58 | 15.32 | 15.04 | 44.44 | 80.04 |
| gpcc | gswp_recolourNumNeighboursFwd_24 | 4.61 | 27.03 | 14.94 | 47.97 | 95.28 |
| gpcc | gswp_recolourNumNeighboursFwd_4 | 4.62 | 16.08 | 15.11 | 57.89 | 94.41 |
| gpcc | gswp_recolourSearchRange_2 | 4.63 | 20.21 | 14.99 | 57.77 | 98.31 |
| gpcc | gswp_recolourSearchRange_4 | 4.60 | 34.87 | 13.47 | 46.12 | 99.82 |
| gpcc | gswp_recolourSkipAvgIfIdenticalSourcePointPresentFwd_0 | 4.61 | 17.90 | 15.03 | 50.03 | 88.43 |
| gpcc | gswp_recolourUseDistWeightedAvgFwd_0 | 4.57 | 17.83 | 8.28 | 32.90 | 64.31 |

Python interpreter start-up per stage (overhead): median 0.079 s, 0.828 J above idle. It is included in prep/eval process energies.

### 4.2 Direct, inside processes (probe windows)

| codec | operating_point | stage | nesting_depth | elapsed_s_median | energy_above_idle_j_median | any_below_resolution |
|---|---|---|---|---|---|---|
| gpcc | gswp_adjacentChildContextualization_0 | enc.colour_convert | 0.000 | 0.016 | 0.085 | True |
| gpcc | gswp_adjacentChildContextualization_0 | enc.quantization | 0.000 | 0.257 | 1.215 | False |
| gpcc | gswp_adjacentChildContextualization_0 | enc.read_input | 0.000 | 0.135 | 0.727 | True |
| gpcc | gswp_adjacentChildContextualization_0 | enc.write_bitstream | 0.000 | 0.000 | 0.000 | True |
| gpcc | gswp_adjacentChildContextualization_0 | prep.convert | 0.000 | 0.000 | 0.000 | True |
| gpcc | gswp_adjacentChildContextualization_0 | prep.read_parse | 0.000 | 0.499 | 2.920 | False |
| gpcc | gswp_adjacentChildContextualization_0 | prep.write | 0.000 | 0.014 | 0.079 | True |
| gpcc | gswp_base | dec.attribute | 0.000 | 0.599 | 2.907 | False |
| gpcc | gswp_base | dec.geometry | 0.000 | 0.203 | 1.021 | False |
| gpcc | gswp_base | dec.read_bitstream | 0.000 | 0.000 | 0.001 | True |
| gpcc | gswp_base | dec.write_output | 0.000 | 1.925 | 8.996 | False |
| gpcc | gswp_base | enc.attribute | 0.000 | 0.608 | 2.993 | False |
| gpcc | gswp_base | enc.colour_convert | 0.000 | 0.016 | 0.087 | True |
| gpcc | gswp_base | enc.geometry | 0.000 | 0.321 | 1.604 | False |
| gpcc | gswp_base | enc.quantization | 0.000 | 0.255 | 1.225 | False |
| gpcc | gswp_base | enc.read_input | 0.000 | 0.136 | 0.735 | True |
| gpcc | gswp_base | enc.recolour | 0.000 | 1.658 | 8.431 | False |
| gpcc | gswp_base | enc.write_bitstream | 0.000 | 0.000 | 0.001 | True |
| gpcc | gswp_base | eval.attribute | 0.000 | 2.747 | 9.075 | False |
| gpcc | gswp_base | eval.geometry_d1_d2 | 0.000 | 0.963 | 5.365 | False |
| gpcc | gswp_base | eval.load | 0.000 | 0.391 | 2.093 | False |
| gpcc | gswp_base | eval.normals | 0.000 | 3.561 | 12.243 | False |
| gpcc | gswp_base | prep.convert | 0.000 | 0.000 | 0.000 | True |
| gpcc | gswp_base | prep.read_parse | 0.000 | 0.498 | 2.945 | False |
| gpcc | gswp_base | prep.write | 0.000 | 0.015 | 0.083 | True |
| gpcc | gswp_bitwiseOccupancyCoding_0 | dec.attribute | 0.000 | 0.599 | 2.932 | False |
| gpcc | gswp_bitwiseOccupancyCoding_0 | dec.geometry | 0.000 | 0.202 | 1.016 | False |
| gpcc | gswp_bitwiseOccupancyCoding_0 | dec.read_bitstream | 0.000 | 0.000 | 0.001 | True |
| gpcc | gswp_bitwiseOccupancyCoding_0 | dec.write_output | 0.000 | 1.930 | 9.085 | False |
| gpcc | gswp_bitwiseOccupancyCoding_0 | enc.attribute | 0.000 | 0.614 | 2.994 | False |
| gpcc | gswp_bitwiseOccupancyCoding_0 | enc.colour_convert | 0.000 | 0.017 | 0.085 | True |
| gpcc | gswp_bitwiseOccupancyCoding_0 | enc.geometry | 0.000 | 0.320 | 1.583 | False |
| gpcc | gswp_bitwiseOccupancyCoding_0 | enc.quantization | 0.000 | 0.257 | 1.225 | False |
| gpcc | gswp_bitwiseOccupancyCoding_0 | enc.read_input | 0.000 | 0.137 | 0.737 | True |
| gpcc | gswp_bitwiseOccupancyCoding_0 | enc.recolour | 0.000 | 1.658 | 8.469 | False |
| gpcc | gswp_bitwiseOccupancyCoding_0 | enc.write_bitstream | 0.000 | 0.000 | 0.001 | True |
| gpcc | gswp_bitwiseOccupancyCoding_0 | eval.attribute | 0.000 | 2.745 | 8.974 | False |
| gpcc | gswp_bitwiseOccupancyCoding_0 | eval.geometry_d1_d2 | 0.000 | 0.966 | 5.394 | False |
| gpcc | gswp_bitwiseOccupancyCoding_0 | eval.load | 0.000 | 0.391 | 2.079 | False |
| gpcc | gswp_bitwiseOccupancyCoding_0 | eval.normals | 0.000 | 3.541 | 19.129 | False |
| gpcc | gswp_bitwiseOccupancyCoding_0 | prep.convert | 0.000 | 0.000 | 0.000 | True |
| gpcc | gswp_bitwiseOccupancyCoding_0 | prep.read_parse | 0.000 | 0.503 | 2.965 | False |
| gpcc | gswp_bitwiseOccupancyCoding_0 | prep.write | 0.000 | 0.014 | 0.079 | True |
| gpcc | gswp_inferredDirectCodingMode_0 | dec.attribute | 0.000 | 0.599 | 2.977 | False |
| gpcc | gswp_inferredDirectCodingMode_0 | dec.geometry | 0.000 | 0.202 | 1.027 | False |
| gpcc | gswp_inferredDirectCodingMode_0 | dec.read_bitstream | 0.000 | 0.000 | 0.001 | True |
| gpcc | gswp_inferredDirectCodingMode_0 | dec.write_output | 0.000 | 1.928 | 9.064 | False |
| gpcc | gswp_inferredDirectCodingMode_0 | enc.attribute | 0.000 | 0.614 | 3.020 | False |
| gpcc | gswp_inferredDirectCodingMode_0 | enc.colour_convert | 0.000 | 0.016 | 0.086 | True |
| gpcc | gswp_inferredDirectCodingMode_0 | enc.geometry | 0.000 | 0.321 | 1.606 | False |
| gpcc | gswp_inferredDirectCodingMode_0 | enc.quantization | 0.000 | 0.256 | 1.222 | False |
| gpcc | gswp_inferredDirectCodingMode_0 | enc.read_input | 0.000 | 0.135 | 0.735 | True |
| gpcc | gswp_inferredDirectCodingMode_0 | enc.recolour | 0.000 | 1.663 | 8.533 | False |
| gpcc | gswp_inferredDirectCodingMode_0 | enc.write_bitstream | 0.000 | 0.000 | 0.001 | True |
| gpcc | gswp_inferredDirectCodingMode_0 | eval.attribute | 0.000 | 2.762 | 9.854 | False |
| gpcc | gswp_inferredDirectCodingMode_0 | eval.geometry_d1_d2 | 0.000 | 0.962 | 7.850 | False |
| gpcc | gswp_inferredDirectCodingMode_0 | eval.load | 0.000 | 0.390 | 2.075 | False |
| gpcc | gswp_inferredDirectCodingMode_0 | eval.normals | 0.000 | 3.527 | 21.528 | False |
| gpcc | gswp_inferredDirectCodingMode_0 | prep.convert | 0.000 | 0.000 | 0.000 | True |
| gpcc | gswp_inferredDirectCodingMode_0 | prep.read_parse | 0.000 | 0.496 | 2.939 | False |

_1286 more rows in the CSV._

### 4.3 Estimates

Differential (full minus geometry-only):

_no data_

Time share (codec-reported stage CPU time x process energy):

| codec | operating_point | stage | share | energy_above_idle_j_est |
|---|---|---|---|---|
| gpcc | gswp_base | dec.est.attribute_time | 0.262 | 3.749 |
| gpcc | gswp_base | dec.est.geometry_time | 0.095 | 1.349 |
| gpcc | gswp_base | enc.est.attribute_time | 0.187 | 3.356 |
| gpcc | gswp_base | enc.est.geometry_time | 0.101 | 1.810 |
| gpcc | gswp_bitwiseOccupancyCoding_0 | dec.est.attribute_time | 0.260 | 2.842 |
| gpcc | gswp_bitwiseOccupancyCoding_0 | dec.est.geometry_time | 0.095 | 1.034 |
| gpcc | gswp_bitwiseOccupancyCoding_0 | enc.est.attribute_time | 0.188 | 2.991 |
| gpcc | gswp_bitwiseOccupancyCoding_0 | enc.est.geometry_time | 0.101 | 1.594 |
| gpcc | gswp_inferredDirectCodingMode_0 | dec.est.attribute_time | 0.265 | 2.949 |
| gpcc | gswp_inferredDirectCodingMode_0 | dec.est.geometry_time | 0.097 | 1.068 |
| gpcc | gswp_inferredDirectCodingMode_0 | enc.est.attribute_time | 0.186 | 2.962 |
| gpcc | gswp_inferredDirectCodingMode_0 | enc.est.geometry_time | 0.101 | 1.585 |
| gpcc | gswp_inferredDirectCodingMode_2 | dec.est.attribute_time | 0.262 | 3.495 |
| gpcc | gswp_inferredDirectCodingMode_2 | dec.est.geometry_time | 0.094 | 1.254 |
| gpcc | gswp_inferredDirectCodingMode_2 | enc.est.attribute_time | 0.187 | 3.381 |
| gpcc | gswp_inferredDirectCodingMode_2 | enc.est.geometry_time | 0.101 | 1.836 |
| gpcc | gswp_inferredDirectCodingMode_3 | dec.est.attribute_time | 0.285 | 4.418 |
| gpcc | gswp_inferredDirectCodingMode_3 | dec.est.geometry_time | 0.083 | 1.287 |
| gpcc | gswp_inferredDirectCodingMode_3 | enc.est.attribute_time | 0.201 | 3.635 |
| gpcc | gswp_inferredDirectCodingMode_3 | enc.est.geometry_time | 0.093 | 1.677 |
| gpcc | gswp_intra_pred_max_node_size_log2_0 | dec.est.attribute_time | 0.258 | 3.722 |
| gpcc | gswp_intra_pred_max_node_size_log2_0 | dec.est.geometry_time | 0.095 | 1.394 |
| gpcc | gswp_intra_pred_max_node_size_log2_0 | enc.est.attribute_time | 0.188 | 3.339 |
| gpcc | gswp_intra_pred_max_node_size_log2_0 | enc.est.geometry_time | 0.101 | 1.795 |
| gpcc | gswp_intra_pred_max_node_size_log2_2 | dec.est.attribute_time | 0.261 | 3.671 |
| gpcc | gswp_intra_pred_max_node_size_log2_2 | dec.est.geometry_time | 0.095 | 1.308 |
| gpcc | gswp_intra_pred_max_node_size_log2_2 | enc.est.attribute_time | 0.188 | 2.988 |
| gpcc | gswp_intra_pred_max_node_size_log2_2 | enc.est.geometry_time | 0.101 | 1.602 |
| gpcc | gswp_intra_pred_max_node_size_log2_4 | dec.est.attribute_time | 0.259 | 4.174 |
| gpcc | gswp_intra_pred_max_node_size_log2_4 | dec.est.geometry_time | 0.095 | 1.487 |
| gpcc | gswp_intra_pred_max_node_size_log2_4 | enc.est.attribute_time | 0.189 | 3.376 |
| gpcc | gswp_intra_pred_max_node_size_log2_4 | enc.est.geometry_time | 0.101 | 1.798 |
| gpcc | gswp_maxNumQtBtBeforeOt_0 | dec.est.attribute_time | 0.264 | 3.992 |
| gpcc | gswp_maxNumQtBtBeforeOt_0 | dec.est.geometry_time | 0.112 | 1.740 |
| gpcc | gswp_maxNumQtBtBeforeOt_0 | enc.est.attribute_time | 0.189 | 3.450 |
| gpcc | gswp_maxNumQtBtBeforeOt_0 | enc.est.geometry_time | 0.116 | 2.131 |
| gpcc | gswp_maxNumQtBtBeforeOt_2 | dec.est.attribute_time | 0.259 | 2.959 |
| gpcc | gswp_maxNumQtBtBeforeOt_2 | dec.est.geometry_time | 0.094 | 1.073 |
| gpcc | gswp_maxNumQtBtBeforeOt_2 | enc.est.attribute_time | 0.188 | 2.997 |
| gpcc | gswp_maxNumQtBtBeforeOt_2 | enc.est.geometry_time | 0.101 | 1.597 |
| gpcc | gswp_maxNumQtBtBeforeOt_6 | dec.est.attribute_time | 0.265 | 3.491 |
| gpcc | gswp_maxNumQtBtBeforeOt_6 | dec.est.geometry_time | 0.094 | 1.231 |
| gpcc | gswp_maxNumQtBtBeforeOt_6 | enc.est.attribute_time | 0.189 | 2.992 |
| gpcc | gswp_maxNumQtBtBeforeOt_6 | enc.est.geometry_time | 0.101 | 1.574 |
| gpcc | gswp_neighbourAvailBoundaryLog2_2 | dec.est.attribute_time | 0.259 | 3.437 |
| gpcc | gswp_neighbourAvailBoundaryLog2_2 | dec.est.geometry_time | 0.104 | 1.394 |
| gpcc | gswp_neighbourAvailBoundaryLog2_2 | enc.est.attribute_time | 0.185 | 3.308 |
| gpcc | gswp_neighbourAvailBoundaryLog2_2 | enc.est.geometry_time | 0.107 | 1.889 |
| gpcc | gswp_neighbourAvailBoundaryLog2_4 | dec.est.attribute_time | 0.263 | 3.857 |
| gpcc | gswp_neighbourAvailBoundaryLog2_4 | dec.est.geometry_time | 0.099 | 1.466 |
| gpcc | gswp_neighbourAvailBoundaryLog2_4 | enc.est.attribute_time | 0.187 | 3.308 |
| gpcc | gswp_neighbourAvailBoundaryLog2_4 | enc.est.geometry_time | 0.102 | 1.827 |
| gpcc | gswp_neighbourAvailBoundaryLog2_6 | dec.est.attribute_time | 0.260 | 3.106 |
| gpcc | gswp_neighbourAvailBoundaryLog2_6 | dec.est.geometry_time | 0.096 | 1.124 |
| gpcc | gswp_neighbourAvailBoundaryLog2_6 | enc.est.attribute_time | 0.188 | 2.978 |
| gpcc | gswp_neighbourAvailBoundaryLog2_6 | enc.est.geometry_time | 0.101 | 1.597 |
| gpcc | gswp_rahtPredictionEnabled_0 | dec.est.attribute_time | 0.114 | 1.403 |
| gpcc | gswp_rahtPredictionEnabled_0 | dec.est.geometry_time | 0.111 | 1.328 |
| gpcc | gswp_rahtPredictionEnabled_0 | enc.est.attribute_time | 0.103 | 1.553 |
| gpcc | gswp_rahtPredictionEnabled_0 | enc.est.geometry_time | 0.111 | 1.595 |

_88 more rows in the CSV._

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

## 8. Failures

| chain_id | error | time |
|---|---|---|
| gpcc|8iVFBv2|soldier_0690|gswp_adjacentChildContextualization_0|full|r0 | encoder failed rc=-11 (see /home/abdellahchotta/EcoPCC-Bench/results/gpcc_sweep_v1/logs/gpcc__8iVFBv2__soldier_0690__gswp_adjacentChildContextualization_0__full__r0/encode.log) | 2026-12-09 21:46:55 |
| gpcc|8iVFBv2|soldier_0690|gswp_adjacentChildContextualization_0|full|r2 | encoder failed rc=-11 (see /home/abdellahchotta/EcoPCC-Bench/results/gpcc_sweep_v1/logs/gpcc__8iVFBv2__soldier_0690__gswp_adjacentChildContextualization_0__full__r2/encode.log) | 2026-12-09 22:00:26 |
| gpcc|8iVFBv2|longdress_1300|gswp_adjacentChildContextualization_0|full|r0 | encoder failed rc=-11 (see /home/abdellahchotta/EcoPCC-Bench/results/gpcc_sweep_v1/logs/gpcc__8iVFBv2__longdress_1300__gswp_adjacentChildContextualization_0__full__r0/encode.log) | 2026-12-09 22:01:49 |
| gpcc|8iVFBv2|longdress_1300|gswp_adjacentChildContextualization_0|full|r2 | encoder failed rc=-11 (see /home/abdellahchotta/EcoPCC-Bench/results/gpcc_sweep_v1/logs/gpcc__8iVFBv2__longdress_1300__gswp_adjacentChildContextualization_0__full__r2/encode.log) | 2026-12-09 22:24:55 |
| gpcc|8iVFBv2|soldier_0690|gswp_adjacentChildContextualization_0|full|r1 | encoder failed rc=-11 (see /home/abdellahchotta/EcoPCC-Bench/results/gpcc_sweep_v1/logs/gpcc__8iVFBv2__soldier_0690__gswp_adjacentChildContextualization_0__full__r1/encode.log) | 2026-12-09 22:32:45 |
| gpcc|8iVFBv2|longdress_1300|gswp_adjacentChildContextualization_0|full|r1 | encoder failed rc=-11 (see /home/abdellahchotta/EcoPCC-Bench/results/gpcc_sweep_v1/logs/gpcc__8iVFBv2__longdress_1300__gswp_adjacentChildContextualization_0__full__r1/encode.log) | 2026-12-09 22:35:02 |


## Which parameters save energy within the limits

Limits: every quality metric (D1, D2, Y) drops by at most 1.0 dB and the compressed size grows by at most 5.0 %, on every sequence. Energy = encode_energy_above_idle_j (median of the repeats, mean of the sequences). *significant* = the min-max ranges of the repeats do not overlap with those of the base on every sequence.

Next step: `python -m ecopcc sweep-combine <this result folder>` writes the combined test (best value of each promising parameter, alone and together).

| rank | parameter | best value | energy saved | J saved | encode time | worst quality change | size change | J per dB lost | significant | largest saving at any value |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | recolourNumNeighboursFwd | 1 | 19.4 % | 3.5 | -20.0 % | +0.00 dB | +2.4 % | no loss | partly | 19.4 % at 1 (+0.00 dB, +2.4 %) |
| 2 | inferredDirectCodingMode | 0 | 16.6 % | 3.4 | +0.2 % | +0.00 dB | +0.0 % | no loss | no | 16.6 % at 0 (+0.00 dB, +0.0 %) |
| 3 | maxNumQtBtBeforeOt | 6 | 11.9 % | 2.4 | +0.2 % | +0.00 dB | +0.0 % | no loss | no | 11.9 % at 6 (+0.00 dB, +0.0 %) |
| 4 | rahtPredictionSearchRange | 2000 | 10.9 % | 1.7 | +0.2 % | -0.02 dB | +0.4 % | 83 | no | 10.9 % at 2000 (-0.02 dB, +0.4 %) |
| 5 | rahtPredictionThreshold1 | 10 | 8.6 % | 1.7 | -0.6 % | -0.11 dB | +2.5 % | 15 | partly | 8.6 % at 10 (-0.11 dB, +2.5 %) |
| 6 | bitwiseOccupancyCoding | 0 | 6.2 % | 1.3 | +0.1 % | +0.00 dB | +0.0 % | no loss | partly | 6.2 % at 0 (+0.00 dB, +0.0 %) |
| 7 | intra_pred_max_node_size_log2 | 4 | 0.5 % | 0.1 | -0.1 % | +0.00 dB | +0.0 % | no loss | partly | 0.5 % at 4 (+0.00 dB, +0.0 %) |
| 8 | rahtPredictionThreshold0 | 0 | 0.5 % | 0.1 | -0.0 % | +0.00 dB | +0.0 % | no loss | partly | 7.4 % at 4 (-0.68 dB, +16.4 %) |
| 9 | neighbourAvailBoundaryLog2 | 6 | 0.4 % | 0.1 | -0.2 % | +0.00 dB | +2.2 % | no loss | no | 0.5 % at 4 (+0.00 dB, +10.0 %) |
| 10 | recolourUseDistWeightedAvgFwd | 0 | 0.3 % | 0.1 | +0.3 % | -0.01 dB | -0.0 % | no loss | no | 0.3 % at 0 (-0.01 dB, -0.0 %) |
| 11 | rahtPredictionEnabled | - | 0.0 % | 0.0 | - % | - dB | - % | - | no | 8.8 % at 0 (-0.71 dB, +17.5 %) |
| 12 | rahtSubnodePredictionEnabled | - | 0.0 % | 0.0 | - % | - dB | - % | - | no | 2.3 % at 0 (-5.80 dB, +3.0 %) |
| 13 | recolourNumNeighboursBwd | - | 0.0 % | 0.0 | - % | - dB | - % | - | no | none: every tested value uses as much or more |
| 14 | recolourSearchRange | - | 0.0 % | 0.0 | - % | - dB | - % | - | no | none: every tested value uses as much or more |
| 15 | recolourSkipAvgIfIdenticalSourcePointPresentFwd | - | 0.0 % | 0.0 | - % | - dB | - % | - | no | none: every tested value uses as much or more |

![sweep_gpcc_recolourNumNeighboursFwd.png](figures/sweep_gpcc_recolourNumNeighboursFwd.png)

![sweep_gpcc_recolourNumNeighboursBwd.png](figures/sweep_gpcc_recolourNumNeighboursBwd.png)

![sweep_gpcc_recolourSearchRange.png](figures/sweep_gpcc_recolourSearchRange.png)

![sweep_gpcc_recolourUseDistWeightedAvgFwd.png](figures/sweep_gpcc_recolourUseDistWeightedAvgFwd.png)

![sweep_gpcc_recolourSkipAvgIfIdenticalSourcePointPresentFwd.png](figures/sweep_gpcc_recolourSkipAvgIfIdenticalSourcePointPresentFwd.png)

![sweep_gpcc_neighbourAvailBoundaryLog2.png](figures/sweep_gpcc_neighbourAvailBoundaryLog2.png)

![sweep_gpcc_intra_pred_max_node_size_log2.png](figures/sweep_gpcc_intra_pred_max_node_size_log2.png)

![sweep_gpcc_maxNumQtBtBeforeOt.png](figures/sweep_gpcc_maxNumQtBtBeforeOt.png)

![sweep_gpcc_inferredDirectCodingMode.png](figures/sweep_gpcc_inferredDirectCodingMode.png)

![sweep_gpcc_bitwiseOccupancyCoding.png](figures/sweep_gpcc_bitwiseOccupancyCoding.png)

![sweep_gpcc_rahtPredictionSearchRange.png](figures/sweep_gpcc_rahtPredictionSearchRange.png)

![sweep_gpcc_rahtPredictionEnabled.png](figures/sweep_gpcc_rahtPredictionEnabled.png)

![sweep_gpcc_rahtSubnodePredictionEnabled.png](figures/sweep_gpcc_rahtSubnodePredictionEnabled.png)

![sweep_gpcc_rahtPredictionThreshold0.png](figures/sweep_gpcc_rahtPredictionThreshold0.png)

![sweep_gpcc_rahtPredictionThreshold1.png](figures/sweep_gpcc_rahtPredictionThreshold1.png)

![sweep_gpcc_energy_vs_quality.png](figures/sweep_gpcc_energy_vs_quality.png)

![sweep_gpcc_ranking.png](figures/sweep_gpcc_ranking.png)

![sweep_gpcc_stages_best.png](figures/sweep_gpcc_stages_best.png)


