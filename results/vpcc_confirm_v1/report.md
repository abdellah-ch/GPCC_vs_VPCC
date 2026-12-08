# EcoPCC-Bench report: `vpcc_confirm_v1`

Confirmation run (boost OFF, 5 repeats): parameters whose effect on encode TIME was clear in vpcc_sweep_v1, the sweep's energy top-3 (suspected noise), and the combined setting.

## 1. Set-up

- Machine: AMD Ryzen 5 5625U with Radeon Graphics (amd), kernel 7.0.0-44-generic
- vpcc: TMC2+fine-probes release-v25.0 (commit ?)
- Machine state at start: governor ['performance'], boost disabled, AC online False, load 0.28
- **Energy domain used for all figures: `powercap:package-0` - CPU package (SoC) energy from RAPL counters. NOT whole-laptop energy.**
- Repetitions per configuration: 5; order randomised: True; warm-up chains per codec: 1

## 2. Measurement validity

- Chains completed: 150, failed: 0 (failures are listed in `raw/failures.jsonl`; none were discarded silently)
- Idle power per window (W): 3.66, 3.45, 3.41, 3.42, 3.44, 3.40, 3.43, 3.44, 3.40; drift start->end -7.1 %
- Pooled idle baseline used for 'above idle': 3.45 W (sd 0.09 W); windows deviating > 25 % from the median and excluded as contaminated by background activity: 0 (kept in raw/idle.jsonl)
- Energy windows flagged below counter resolution: 4968 of 10123 (indicative only)
- Sum of stage energies vs measured pipeline total: median gap 0.5 % (orchestrator, file-system and pauses between stages)
- Longest gap between energy samples: 0.187 s; chains where a gap could hide a counter wrap-around: 0 (must be 0)
- Operating points whose bitstream differed between repetitions: 0
- Share of codec process time covered by probe stages (median): {'vpcc/enc': 99.8, 'vpcc/dec': 99.2} (the rest is program start-up, option parsing and code without probes)

## 3. Rate, quality, time and energy (per sequence)

Values are the MEAN ACROSS FRAMES of the per-frame MEDIAN over repetitions; `__between_frames_std` columns in `tables/sequence_summary.csv` give the spread across frames.

| sequence | codec | operating_point | n_frames | bpp_total | d1_psnr | d2_psnr | y_psnr | encode_elapsed_s | decode_elapsed_s | encode_energy_above_idle_j | decode_energy_above_idle_j | pipeline_energy_above_idle_j | encode_peak_rss_kb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| longdress | vpcc | conf_base | 1 | 0.59 | 69.37 | 71.64 | 31.25 | 66.21 | 4.19 | 136.35 | 8.15 | 180.68 | 453000.00 |
| longdress | vpcc | conf_combined | 1 | 0.59 | 69.32 | 71.54 | 31.14 | 32.06 | 4.14 | 65.24 | 8.00 | 108.89 | 419744.00 |
| longdress | vpcc | conf_hm_MaxPartitionDepth_1 | 1 | 0.61 | 69.23 | 71.30 | 31.02 | 31.85 | 4.30 | 63.85 | 8.28 | 108.36 | 452928.00 |
| longdress | vpcc | conf_hm_MaxPartitionDepth_2 | 1 | 0.59 | 69.36 | 71.52 | 31.14 | 40.18 | 4.19 | 81.14 | 8.07 | 124.94 | 452860.00 |
| longdress | vpcc | conf_hm_MaxPartitionDepth_3 | 1 | 0.59 | 69.32 | 71.52 | 31.19 | 51.43 | 4.19 | 105.57 | 8.14 | 149.53 | 452932.00 |
| longdress | vpcc | conf_hm_RDOQ_0 | 1 | 0.63 | 69.29 | 71.77 | 31.33 | 59.74 | 4.09 | 122.13 | 7.99 | 165.55 | 453024.00 |
| longdress | vpcc | conf_iterationCountRefineSegmentation_5 | 1 | 0.60 | 69.42 | 71.66 | 31.28 | 65.06 | 4.23 | 133.08 | 8.19 | 177.18 | 453804.00 |
| longdress | vpcc | conf_mapCountMinus1_0 | 1 | 0.56 | 67.44 | 70.65 | 30.93 | 38.90 | 3.02 | 78.14 | 5.77 | 115.90 | 452884.00 |
| longdress | vpcc | conf_minimumImageSize_1024 | 1 | 0.59 | 69.38 | 71.60 | 31.27 | 61.72 | 4.23 | 126.09 | 8.17 | 170.17 | 452908.00 |
| longdress | vpcc | conf_minimumImageSize_512 | 1 | 0.59 | 69.34 | 71.61 | 31.29 | 56.65 | 4.15 | 115.72 | 8.01 | 159.58 | 453048.00 |
| longdress | vpcc | conf_minimumImageSize_768 | 1 | 0.58 | 69.36 | 71.57 | 31.24 | 56.86 | 4.14 | 115.60 | 8.01 | 159.37 | 453080.00 |
| longdress | vpcc | conf_nbThread_8 | 1 | 0.59 | 69.37 | 71.64 | 31.25 | 60.79 | 4.20 | 131.11 | 8.12 | 175.28 | 547852.00 |
| longdress | vpcc | conf_nnNormalEstimation_4 | 1 | 0.61 | 69.36 | 71.59 | 31.21 | 60.47 | 4.28 | 124.82 | 8.27 | 169.10 | 448472.00 |
| longdress | vpcc | conf_nnNormalEstimation_8 | 1 | 0.59 | 69.32 | 71.68 | 31.25 | 62.52 | 4.20 | 128.52 | 8.11 | 172.46 | 444456.00 |
| longdress | vpcc | conf_surfaceThickness_1 | 1 | 0.59 | 69.16 | 71.55 | 31.21 | 67.20 | 4.11 | 137.25 | 7.96 | 180.89 | 453020.00 |
| soldier | vpcc | conf_base | 1 | 0.35 | 69.17 | 71.46 | 34.23 | 85.81 | 5.42 | 175.67 | 10.47 | 231.14 | 1028240.00 |
| soldier | vpcc | conf_combined | 1 | 0.35 | 69.16 | 71.42 | 34.10 | 52.69 | 5.40 | 107.73 | 10.36 | 163.26 | 988144.00 |
| soldier | vpcc | conf_hm_MaxPartitionDepth_1 | 1 | 0.37 | 69.05 | 71.14 | 33.98 | 50.66 | 5.56 | 102.64 | 10.68 | 158.81 | 1028324.00 |
| soldier | vpcc | conf_hm_MaxPartitionDepth_2 | 1 | 0.35 | 69.12 | 71.34 | 34.12 | 59.19 | 5.40 | 120.47 | 10.52 | 176.07 | 1028288.00 |
| soldier | vpcc | conf_hm_MaxPartitionDepth_3 | 1 | 0.35 | 69.13 | 71.39 | 34.20 | 71.00 | 5.42 | 144.35 | 10.40 | 199.65 | 1028348.00 |
| soldier | vpcc | conf_hm_RDOQ_0 | 1 | 0.37 | 69.08 | 71.60 | 34.35 | 79.25 | 5.21 | 161.94 | 10.02 | 216.56 | 1028240.00 |
| soldier | vpcc | conf_iterationCountRefineSegmentation_5 | 1 | 0.35 | 69.18 | 71.52 | 34.27 | 85.62 | 5.45 | 174.42 | 10.53 | 230.27 | 1028420.00 |
| soldier | vpcc | conf_mapCountMinus1_0 | 1 | 0.34 | 67.30 | 70.47 | 34.10 | 57.23 | 3.81 | 115.81 | 7.32 | 163.50 | 1028340.00 |
| soldier | vpcc | conf_minimumImageSize_1024 | 1 | 0.35 | 69.20 | 71.44 | 34.21 | 84.59 | 5.41 | 171.96 | 10.47 | 227.36 | 1028304.00 |
| soldier | vpcc | conf_minimumImageSize_512 | 1 | 0.35 | 69.12 | 71.42 | 34.20 | 82.84 | 5.38 | 169.53 | 10.32 | 224.94 | 1028284.00 |
| soldier | vpcc | conf_minimumImageSize_768 | 1 | 0.35 | 69.16 | 71.41 | 34.21 | 82.51 | 5.40 | 168.72 | 10.45 | 224.33 | 1028360.00 |
| soldier | vpcc | conf_nbThread_8 | 1 | 0.35 | 69.17 | 71.46 | 34.23 | 69.31 | 5.43 | 162.06 | 10.56 | 217.77 | 1028860.00 |
| soldier | vpcc | conf_nnNormalEstimation_4 | 1 | 0.39 | 68.88 | 70.92 | 33.92 | 80.03 | 5.58 | 165.01 | 10.77 | 221.57 | 963376.00 |
| soldier | vpcc | conf_nnNormalEstimation_8 | 1 | 0.35 | 69.16 | 71.46 | 34.17 | 81.08 | 5.43 | 166.76 | 10.52 | 222.49 | 988264.00 |
| soldier | vpcc | conf_surfaceThickness_1 | 1 | 0.35 | 68.87 | 71.36 | 34.22 | 85.93 | 5.22 | 176.21 | 10.03 | 231.13 | 1028232.00 |

## 4. Pipeline-stage energy

Methods: **process_window / probe_window = direct measurements** of the selected energy domain; **estimated_differential** and **estimated_time_share = estimates** (see docs/energy_measurement.md).

### 4.1 Direct, per process (median energy above idle, J)

| codec | operating_point | prep.process | enc.process | dec.process | eval.process | pipeline.total |
|---|---|---|---|---|---|---|
| vpcc | conf_base | 3.57 | 156.01 | 9.31 | 36.21 | 205.91 |
| vpcc | conf_combined | 3.55 | 86.49 | 9.18 | 36.15 | 136.07 |
| vpcc | conf_hm_MaxPartitionDepth_1 | 3.57 | 83.24 | 9.48 | 36.48 | 133.59 |
| vpcc | conf_hm_MaxPartitionDepth_2 | 3.56 | 100.80 | 9.29 | 36.16 | 150.51 |
| vpcc | conf_hm_MaxPartitionDepth_3 | 3.58 | 124.96 | 9.27 | 35.94 | 174.59 |
| vpcc | conf_hm_RDOQ_0 | 3.53 | 142.03 | 9.00 | 35.65 | 191.05 |
| vpcc | conf_iterationCountRefineSegmentation_5 | 3.57 | 153.75 | 9.36 | 36.19 | 203.72 |
| vpcc | conf_mapCountMinus1_0 | 3.59 | 96.97 | 6.55 | 32.18 | 139.70 |
| vpcc | conf_minimumImageSize_1024 | 3.54 | 149.03 | 9.32 | 35.98 | 198.76 |
| vpcc | conf_minimumImageSize_512 | 3.59 | 142.63 | 9.16 | 36.05 | 192.26 |
| vpcc | conf_minimumImageSize_768 | 3.54 | 142.16 | 9.23 | 36.15 | 191.85 |
| vpcc | conf_nbThread_8 | 3.60 | 146.59 | 9.34 | 36.21 | 196.53 |
| vpcc | conf_nnNormalEstimation_4 | 3.56 | 144.91 | 9.52 | 36.34 | 195.34 |
| vpcc | conf_nnNormalEstimation_8 | 3.57 | 147.64 | 9.31 | 36.18 | 197.47 |
| vpcc | conf_surfaceThickness_1 | 3.63 | 156.73 | 8.99 | 35.86 | 206.01 |

Python interpreter start-up per stage (overhead): median 0.067 s, 0.148 J above idle. It is included in prep/eval process energies.

### 4.2 Direct, inside processes (probe windows)

| codec | operating_point | stage | nesting_depth | elapsed_s_median | energy_above_idle_j_median | any_below_resolution |
|---|---|---|---|---|---|---|
| vpcc | conf_base | dec.parse_bitstream | 0.000 | 0.000 | 0.001 | True |
| vpcc | conf_base | dec.read_bitstream | 0.000 | 0.000 | 0.000 | True |
| vpcc | conf_base | dec.reconstruction | 0.000 | 1.618 | 3.499 | False |
| vpcc | conf_base | dec.video_attribute | 0.000 | 0.349 | 0.735 | False |
| vpcc | conf_base | dec.video_geometry | 0.000 | 0.240 | 0.487 | False |
| vpcc | conf_base | dec.video_occupancy | 0.000 | 0.010 | 0.025 | True |
| vpcc | conf_base | dec.write_output | 0.000 | 1.934 | 3.328 | False |
| vpcc | conf_base | enc.attribute_image | 0.000 | 2.858 | 6.061 | False |
| vpcc | conf_base | enc.bitstream_assembly | 0.000 | 0.000 | 0.000 | True |
| vpcc | conf_base | enc.geometry_image | 0.000 | 0.580 | 1.226 | False |
| vpcc | conf_base | enc.geometry_reconstruction | 0.000 | 0.122 | 0.299 | True |
| vpcc | conf_base | enc.occupancy_map | 0.000 | 0.006 | 0.015 | True |
| vpcc | conf_base | enc.packing | 0.000 | 0.013 | 0.030 | True |
| vpcc | conf_base | enc.patch_generation | 0.000 | 16.475 | 32.334 | False |
| vpcc | conf_base | enc.patch_generation.adjacency | 2.000 | 1.859 | 3.845 | False |
| vpcc | conf_base | enc.patch_generation.apply_voxels | 1.000 | 0.000 | 0.000 | True |
| vpcc | conf_base | enc.patch_generation.initial_segmentation | 1.000 | 0.015 | 0.034 | True |
| vpcc | conf_base | enc.patch_generation.normals | 1.000 | 8.925 | 16.786 | False |
| vpcc | conf_base | enc.patch_generation.patch_extraction | 2.000 | 2.759 | 5.727 | False |
| vpcc | conf_base | enc.patch_generation.patch_segmentation | 1.000 | 4.642 | 9.614 | False |
| vpcc | conf_base | enc.patch_generation.refine_segmentation | 1.000 | 2.796 | 5.669 | False |
| vpcc | conf_base | enc.patch_generation.voxelize | 1.000 | 0.029 | 0.057 | True |
| vpcc | conf_base | enc.postprocess | 0.000 | 1.414 | 3.049 | False |
| vpcc | conf_base | enc.read_input | 0.000 | 0.151 | 0.326 | True |
| vpcc | conf_base | enc.video_attribute | 0.000 | 21.869 | 45.662 | False |
| vpcc | conf_base | enc.video_attribute.convert_in | 1.000 | 0.206 | 0.444 | False |
| vpcc | conf_base | enc.video_attribute.convert_out | 1.000 | 0.124 | 0.279 | True |
| vpcc | conf_base | enc.video_attribute.hevc | 1.000 | 21.517 | 44.893 | False |
| vpcc | conf_base | enc.video_geometry | 0.000 | 22.312 | 46.318 | False |
| vpcc | conf_base | enc.video_geometry.convert_in | 1.000 | 0.003 | 0.007 | True |
| vpcc | conf_base | enc.video_geometry.convert_out | 1.000 | 0.007 | 0.015 | True |
| vpcc | conf_base | enc.video_geometry.hevc | 1.000 | 22.279 | 46.252 | False |
| vpcc | conf_base | enc.video_occupancy | 0.000 | 0.305 | 0.630 | False |
| vpcc | conf_base | enc.video_occupancy.convert_in | 1.000 | 0.000 | 0.000 | True |
| vpcc | conf_base | enc.video_occupancy.convert_out | 1.000 | 0.000 | 0.000 | True |
| vpcc | conf_base | enc.video_occupancy.hevc | 1.000 | 0.305 | 0.629 | False |
| vpcc | conf_base | enc.write_bitstream | 0.000 | 0.000 | 0.000 | True |
| vpcc | conf_base | eval.attribute | 0.000 | 3.507 | 10.213 | False |
| vpcc | conf_base | eval.geometry_d1_d2 | 0.000 | 1.264 | 6.896 | False |
| vpcc | conf_base | eval.load | 0.000 | 1.440 | 2.474 | False |
| vpcc | conf_base | eval.normals | 0.000 | 3.599 | 10.833 | False |
| vpcc | conf_base | hm.entropy_coding | 2.000 | 0.022 | 0.046 | True |
| vpcc | conf_base | hm.loop_filter | 2.000 | 0.032 | 0.068 | True |
| vpcc | conf_base | hm.mode_decision | 2.000 | 43.619 | 90.826 | False |
| vpcc | conf_base | hm.sao | 2.000 | 0.153 | 0.334 | True |
| vpcc | conf_base | prep.convert | 0.000 | 0.000 | 0.000 | True |
| vpcc | conf_base | prep.read_parse | 0.000 | 1.431 | 2.486 | False |
| vpcc | conf_base | prep.write | 0.000 | 0.014 | 0.038 | True |
| vpcc | conf_combined | dec.parse_bitstream | 0.000 | 0.000 | 0.000 | True |
| vpcc | conf_combined | dec.read_bitstream | 0.000 | 0.000 | 0.000 | True |
| vpcc | conf_combined | dec.reconstruction | 0.000 | 1.713 | 3.639 | False |
| vpcc | conf_combined | dec.video_attribute | 0.000 | 0.266 | 0.556 | False |
| vpcc | conf_combined | dec.video_geometry | 0.000 | 0.186 | 0.378 | True |
| vpcc | conf_combined | dec.video_occupancy | 0.000 | 0.009 | 0.021 | True |
| vpcc | conf_combined | dec.write_output | 0.000 | 1.931 | 3.353 | False |
| vpcc | conf_combined | enc.attribute_image | 0.000 | 2.618 | 5.479 | False |
| vpcc | conf_combined | enc.bitstream_assembly | 0.000 | 0.000 | 0.000 | True |
| vpcc | conf_combined | enc.geometry_image | 0.000 | 0.575 | 1.195 | False |
| vpcc | conf_combined | enc.geometry_reconstruction | 0.000 | 0.122 | 0.294 | True |
| vpcc | conf_combined | enc.occupancy_map | 0.000 | 0.005 | 0.013 | True |

_1380 more rows in the CSV._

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
| vpcc | geometry video | 3 | 45.6 | 45.6 | 99.9 % | 99.9 % (99.5-99.9) |
| vpcc | geometry video: hevc | 4 | 45.6 | 45.3 | 99.5 % | 99.5 % (97.6-99.7) |
| vpcc | patch generation | 6 | 44.1 | 43.9 | 99.7 % | 99.6 % (99.4-99.8) |
| vpcc | attribute video | 3 | 39.7 | 39.7 | 99.9 % | 99.9 % (99.5-99.9) |
| vpcc | attribute video: hevc | 4 | 39.0 | 38.9 | 99.5 % | 99.5 % (97.5-99.7) |
| vpcc | patch generation: patch segmentation | 2 | 10.0 | 9.9 | 99.3 % | 99.5 % (99.0-99.6) |
| vpcc | occupancy video | 3 | 0.6 | 0.6 | 99.9 % | 99.9 % (99.8-99.9) |
| vpcc | occupancy video: hevc | 3 | 0.6 | 0.6 | 98.6 % | 98.7 % (94.6-98.8) |

## Combined test

Best value of each promising parameter, alone and all together, measured in the same run as the base.

| setting | sequence | energy change | significant | predicted (additive / multiplicative) | worst quality change | size change | acceptable |
|---|---|---|---|---|---|---|---|
| base | longdress | +0.0 % | no | - | +0.00 dB | +0.0 % | yes |
| base | soldier | +0.0 % | no | - | +0.00 dB | +0.0 % | yes |
| hm.MaxPartitionDepth=2 | longdress | -40.5 % | yes | - | -0.12 dB | +0.3 % | yes |
| hm.MaxPartitionDepth=2 | soldier | -31.4 % | yes | - | -0.12 dB | -0.2 % | yes |
| minimumImageSize=768 | longdress | -15.2 % | yes | - | -0.07 dB | -0.5 % | yes |
| minimumImageSize=768 | soldier | -4.0 % | yes | - | -0.05 dB | -0.4 % | yes |
| nnNormalEstimation=8 | longdress | -5.7 % | yes | - | -0.04 dB | +0.6 % | yes |
| nnNormalEstimation=8 | soldier | -5.1 % | yes | - | -0.05 dB | +1.1 % | yes |
| hm.MaxPartitionDepth=1 | longdress | -53.2 % | yes | - | -0.34 dB | +3.4 % | yes |
| hm.MaxPartitionDepth=1 | soldier | -41.6 % | yes | - | -0.31 dB | +5.0 % | NO |
| hm.MaxPartitionDepth=3 | longdress | -22.6 % | yes | - | -0.12 dB | +0.0 % | yes |
| hm.MaxPartitionDepth=3 | soldier | -17.8 % | yes | - | -0.06 dB | -0.2 % | yes |
| mapCountMinus1=0 | longdress | -42.7 % | yes | - | -1.92 dB | -4.3 % | NO |
| mapCountMinus1=0 | soldier | -34.1 % | yes | - | -1.87 dB | -3.6 % | NO |
| minimumImageSize=512 | longdress | -15.1 % | yes | - | -0.03 dB | -0.0 % | yes |
| minimumImageSize=512 | soldier | -3.5 % | yes | - | -0.05 dB | -0.1 % | yes |
| nnNormalEstimation=4 | longdress | -8.5 % | yes | - | -0.05 dB | +3.8 % | yes |
| nnNormalEstimation=4 | soldier | -6.1 % | yes | - | -0.54 dB | +12.3 % | NO |
| hm.RDOQ=0 | longdress | -10.4 % | yes | - | -0.08 dB | +7.9 % | NO |
| hm.RDOQ=0 | soldier | -7.8 % | no | - | -0.09 dB | +6.5 % | NO |
| nbThread=8 | longdress | -3.8 % | yes | - | +0.00 dB | +0.0 % | yes |
| nbThread=8 | soldier | -7.7 % | yes | - | +0.00 dB | +0.0 % | yes |
| minimumImageSize=1024 (sweep rank 1) | longdress | -7.5 % | yes | - | -0.04 dB | -0.1 % | yes |
| minimumImageSize=1024 (sweep rank 1) | soldier | -2.1 % | yes | - | -0.02 dB | +0.3 % | yes |
| iterationCount=5 (sweep rank 2) | longdress | -2.4 % | yes | - | +0.02 dB | +1.8 % | yes |
| iterationCount=5 (sweep rank 2) | soldier | -0.7 % | no | - | +0.01 dB | +1.1 % | yes |
| surfaceThickness=1 (sweep rank 3) | longdress | +0.7 % | no | - | -0.21 dB | +0.3 % | yes |
| surfaceThickness=1 (sweep rank 3) | soldier | +0.3 % | no | - | -0.29 dB | +0.2 % | yes |
| depth2+img768+nn8 | longdress | -52.2 % | yes | -61.5 % / -52.4 % | -0.11 dB | +0.4 % | yes |
| depth2+img768+nn8 | soldier | -38.7 % | yes | -40.4 % / -37.5 % | -0.13 dB | +0.7 % | yes |

## Conclusion: recommended settings

Recommended = saves energy beyond the measurement spread on every sequence AND stays within the limits (quality drop <= 1.0 dB on every metric, size <= +5.0 %).

| setting | energy saved | J saved | encode time | worst quality change | size change | significant | within limits | recommended |
|---|---|---|---|---|---|---|---|---|
| hm.MaxPartitionDepth=1 | 47.4 % | 72.8 | -46.4 % | -0.34 dB | +5.0 % | yes | no | no |
| depth2+img768+nn8 | 45.4 % | 69.5 | -45.1 % | -0.13 dB | +0.7 % | yes | yes | **yes** |
| mapCountMinus1=0 | 38.4 % | 59.0 | -37.3 % | -1.92 dB | -3.6 % | yes | no | no |
| hm.MaxPartitionDepth=2 | 36.0 % | 55.2 | -35.2 % | -0.12 dB | +0.3 % | yes | yes | **yes** |
| hm.MaxPartitionDepth=3 | 20.2 % | 31.0 | -19.8 % | -0.12 dB | +0.0 % | yes | yes | **yes** |
| minimumImageSize=768 | 9.6 % | 13.8 | -9.0 % | -0.07 dB | -0.4 % | yes | yes | **yes** |
| minimumImageSize=512 | 9.3 % | 13.4 | -9.0 % | -0.05 dB | -0.0 % | yes | yes | **yes** |
| hm.RDOQ=0 | 9.1 % | 14.0 | -8.7 % | -0.09 dB | +7.9 % | no | no | no |
| nnNormalEstimation=4 | 7.3 % | 11.1 | -7.7 % | -0.54 dB | +12.3 % | yes | no | no |
| nbThread=8 | 5.8 % | 9.4 | -13.7 % | +0.00 dB | +0.0 % | yes | yes | **yes** |
| nnNormalEstimation=8 | 5.4 % | 8.4 | -5.5 % | -0.05 dB | +1.1 % | yes | yes | **yes** |
| minimumImageSize=1024 (sweep rank 1) | 4.8 % | 7.0 | -4.1 % | -0.04 dB | +0.3 % | yes | yes | **yes** |
| iterationCount=5 (sweep rank 2) | 1.6 % | 2.3 | -1.0 % | +0.01 dB | +1.8 % | no | yes | no |
| surfaceThickness=1 (sweep rank 3) | -0.5 % | -0.7 | +0.8 % | -0.29 dB | +0.3 % | no | yes | no |

Combined saving measured: 45.4 %; sum of the single savings: 50.9 % (a smaller measured value means the savings overlap).

![combined_vpcc_test.png](figures/combined_vpcc_test.png)

![combined_vpcc_stages.png](figures/combined_vpcc_stages.png)

![substeps_vpcc_base.png](figures/substeps_vpcc_base.png)


