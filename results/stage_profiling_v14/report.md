# EcoPCC-Bench report: `stage_profiling_v1`

Stage-level energy inside TMC13/TMC2 (probe builds): CTC frame of Longdress and Soldier, 3 operating points per codec, 10 repetitions.

## 1. Set-up

- Machine: AMD Ryzen 5 5625U with Radeon Graphics (amd), kernel 7.0.0-43-generic
- gpcc: TMC13+probes release-v23.0-rc2 (commit ?)
- vpcc: TMC2+probes release-v25.0 (commit ?)
- Machine state at start: governor ['performance'], boost enabled, AC online False, load 0.55
- **Energy domain used for all figures: `powercap:package-0` - CPU package (SoC) energy from RAPL counters. NOT whole-laptop energy.**
- Repetitions per configuration: 10; order randomised: True; warm-up chains per codec: 1

## 2. Measurement validity

- Chains completed: 4, failed: 0 (failures are listed in `raw/failures.jsonl`; none were discarded silently)
- Idle power per window (W): 3.58, 2.48; drift start->end -30.5 %
- Pooled idle baseline used for 'above idle': 3.03 W (sd 1.21 W); windows deviating > 25 % from the median and excluded as contaminated by background activity: 0 (kept in raw/idle.jsonl)
- Energy windows flagged below counter resolution: 80 of 140 (indicative only)
- Sum of stage energies vs measured pipeline total: median gap 2.5 % (orchestrator, file-system and pauses between stages)
- Longest gap between energy samples: 0.023 s; chains where a gap could hide a counter wrap-around: 0 (must be 0)
- Operating points whose bitstream differed between repetitions: 0
- Share of codec process time covered by probe stages (median): {'gpcc/enc': 96.4, 'vpcc/enc': 99.7, 'gpcc/dec': 99.1, 'vpcc/dec': 99.1} (the rest is program start-up, option parsing and code without probes)

## 3. Rate, quality, time and energy (per sequence)

Values are the MEAN ACROSS FRAMES of the per-frame MEDIAN over repetitions; `__between_frames_std` columns in `tables/sequence_summary.csv` give the spread across frames.

| sequence | codec | operating_point | n_frames | bpp_total | d1_psnr | d2_psnr | y_psnr | encode_elapsed_s | decode_elapsed_s | encode_energy_above_idle_j | decode_energy_above_idle_j | pipeline_energy_above_idle_j | encode_peak_rss_kb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| longdress | gpcc | lossygeom_raht_r06 | 1 | 2.82 | 70.38 | 75.14 | 35.52 | 2.31 | 2.77 | 28.29 | 39.87 | 161.90 | 342368.00 |
| longdress | vpcc | ai_r3 | 1 | 0.59 | 69.37 | 71.64 | 31.25 | 35.39 | 2.90 | 361.73 | 36.32 | 496.83 | 452792.00 |

## 4. Pipeline-stage energy

Methods: **process_window / probe_window = direct measurements** of the selected energy domain; **estimated_differential** and **estimated_time_share = estimates** (see docs/energy_measurement.md).

### 4.1 Direct, per process (median energy above idle, J)

| codec | operating_point | prep.process | enc.process | dec.process | eval.process | pipeline.total |
|---|---|---|---|---|---|---|
| gpcc | lossygeom_raht_r06 | 7.71 | 28.29 | 39.87 | 77.14 | 161.90 |
| vpcc | ai_r3 | 6.74 | 361.73 | 36.32 | 83.08 | 496.83 |

Python interpreter start-up per stage (overhead): median 0.038 s, 0.450 J above idle. It is included in prep/eval process energies.

### 4.2 Direct, inside processes (probe windows)

| codec | operating_point | stage | nesting_depth | elapsed_s_median | energy_above_idle_j_median | any_below_resolution |
|---|---|---|---|---|---|---|
| gpcc | lossygeom_raht_r06 | dec.attribute | 0.000 | 0.501 | 5.303 | False |
| gpcc | lossygeom_raht_r06 | dec.geometry | 0.000 | 0.155 | 1.808 | True |
| gpcc | lossygeom_raht_r06 | dec.read_bitstream | 0.000 | 0.000 | 0.001 | True |
| gpcc | lossygeom_raht_r06 | dec.write_output | 0.000 | 2.084 | 32.465 | False |
| gpcc | lossygeom_raht_r06 | enc.attribute | 0.000 | 0.569 | 6.405 | False |
| gpcc | lossygeom_raht_r06 | enc.colour_convert | 0.000 | 0.009 | 0.161 | True |
| gpcc | lossygeom_raht_r06 | enc.geometry | 0.000 | 0.255 | 2.983 | False |
| gpcc | lossygeom_raht_r06 | enc.quantization | 0.000 | 0.177 | 2.291 | True |
| gpcc | lossygeom_raht_r06 | enc.read_input | 0.000 | 0.076 | 1.374 | True |
| gpcc | lossygeom_raht_r06 | enc.recolour | 0.000 | 1.139 | 14.199 | False |
| gpcc | lossygeom_raht_r06 | enc.write_bitstream | 0.000 | 0.000 | 0.002 | True |
| gpcc | lossygeom_raht_r06 | eval.attribute | 0.000 | 1.816 | 27.095 | False |
| gpcc | lossygeom_raht_r06 | eval.geometry_d1_d2 | 0.000 | 0.700 | 11.548 | False |
| gpcc | lossygeom_raht_r06 | eval.load | 0.000 | 0.320 | 5.458 | False |
| gpcc | lossygeom_raht_r06 | eval.normals | 0.000 | 1.988 | 27.332 | False |
| gpcc | lossygeom_raht_r06 | prep.convert | 0.000 | 0.000 | 0.000 | True |
| gpcc | lossygeom_raht_r06 | prep.read_parse | 0.000 | 0.292 | 4.662 | False |
| gpcc | lossygeom_raht_r06 | prep.write | 0.000 | 0.011 | 0.126 | True |
| gpcc | lossygeom_raht_r06 | write.output_proxy | 0.000 | 0.066 | 0.576 | True |
| vpcc | ai_r3 | dec.parse_bitstream | 0.000 | 0.000 | 0.001 | True |
| vpcc | ai_r3 | dec.read_bitstream | 0.000 | 0.000 | 0.001 | True |
| vpcc | ai_r3 | dec.reconstruction | 0.000 | 0.924 | 9.124 | False |
| vpcc | ai_r3 | dec.video_attribute | 0.000 | 0.199 | 1.969 | True |
| vpcc | ai_r3 | dec.video_geometry | 0.000 | 0.139 | 1.217 | True |
| vpcc | ai_r3 | dec.video_occupancy | 0.000 | 0.006 | 0.039 | True |
| vpcc | ai_r3 | dec.write_output | 0.000 | 1.603 | 23.694 | False |
| vpcc | ai_r3 | enc.attribute_image | 0.000 | 1.537 | 16.386 | False |
| vpcc | ai_r3 | enc.bitstream_assembly | 0.000 | 0.000 | 0.001 | True |
| vpcc | ai_r3 | enc.geometry_image | 0.000 | 0.306 | 3.330 | False |
| vpcc | ai_r3 | enc.geometry_reconstruction | 0.000 | 0.070 | 0.822 | True |
| vpcc | ai_r3 | enc.occupancy_map | 0.000 | 0.004 | 0.041 | True |
| vpcc | ai_r3 | enc.packing | 0.000 | 0.008 | 0.075 | True |
| vpcc | ai_r3 | enc.patch_generation | 0.000 | 9.354 | 82.604 | False |
| vpcc | ai_r3 | enc.postprocess | 0.000 | 0.809 | 7.856 | False |
| vpcc | ai_r3 | enc.read_input | 0.000 | 0.084 | 1.429 | True |
| vpcc | ai_r3 | enc.video_attribute | 0.000 | 11.361 | 122.294 | False |
| vpcc | ai_r3 | enc.video_geometry | 0.000 | 11.619 | 124.347 | False |
| vpcc | ai_r3 | enc.video_occupancy | 0.000 | 0.160 | 1.864 | True |
| vpcc | ai_r3 | enc.write_bitstream | 0.000 | 0.000 | 0.001 | True |
| vpcc | ai_r3 | eval.attribute | 0.000 | 1.943 | 28.621 | False |
| vpcc | ai_r3 | eval.geometry_d1_d2 | 0.000 | 0.767 | 12.669 | False |
| vpcc | ai_r3 | eval.load | 0.000 | 0.305 | 5.663 | False |
| vpcc | ai_r3 | eval.normals | 0.000 | 2.034 | 30.054 | False |
| vpcc | ai_r3 | prep.convert | 0.000 | 0.000 | 0.000 | True |
| vpcc | ai_r3 | prep.read_parse | 0.000 | 0.297 | 4.698 | False |
| vpcc | ai_r3 | prep.write | 0.000 | 0.011 | 0.115 | True |
| vpcc | ai_r3 | write.output_proxy | 0.000 | 0.067 | 0.666 | True |
| vpcc | ai_r5 | dec.parse_bitstream | 0.000 | 0.000 | 0.001 | True |
| vpcc | ai_r5 | dec.read_bitstream | 0.000 | 0.000 | 0.000 | True |
| vpcc | ai_r5 | dec.reconstruction | 0.000 | 0.553 | 6.089 | False |
| vpcc | ai_r5 | dec.video_geometry | 0.000 | 0.149 | 1.460 | True |
| vpcc | ai_r5 | dec.video_occupancy | 0.000 | 0.017 | 0.143 | True |
| vpcc | ai_r5 | dec.write_output | 0.000 | 1.477 | 21.778 | False |
| vpcc | ai_r5 | enc.bitstream_assembly | 0.000 | 0.000 | 0.001 | True |
| vpcc | ai_r5 | enc.geometry_image | 0.000 | 0.307 | 3.197 | False |
| vpcc | ai_r5 | enc.geometry_reconstruction | 0.000 | 0.070 | 0.997 | True |
| vpcc | ai_r5 | enc.occupancy_map | 0.000 | 0.005 | 0.045 | True |
| vpcc | ai_r5 | enc.packing | 0.000 | 0.008 | 0.080 | True |
| vpcc | ai_r5 | enc.patch_generation | 0.000 | 9.391 | 92.071 | False |
| vpcc | ai_r5 | enc.postprocess | 0.000 | 0.419 | 4.879 | False |

_29 more rows in the CSV._

### 4.3 Estimates

Differential (full minus geometry-only):

_no data_

Time share (codec-reported stage CPU time x process energy):

| codec | operating_point | stage | share | energy_above_idle_j_est |
|---|---|---|---|---|
| gpcc | lossygeom_raht_r06 | dec.est.attribute_time | 0.265 | 10.552 |
| gpcc | lossygeom_raht_r06 | dec.est.geometry_time | 0.090 | 3.588 |
| gpcc | lossygeom_raht_r06 | enc.est.attribute_time | 0.234 | 6.618 |
| gpcc | lossygeom_raht_r06 | enc.est.geometry_time | 0.111 | 3.133 |

## 5. Codec comparison at equal quality

| sequence | reference | test | quality | metric | value_pct | shared_q_lo | shared_q_hi | status |
|---|---|---|---|---|---|---|---|---|
| longdress | gpcc:lossygeom_raht | vpcc:ai | d1_psnr | BD-rate | - | - | - | need >= 4 points per curve (have 1, 1) |
| longdress | gpcc:lossygeom_raht | vpcc:ai | d1_psnr | BD-energy (encode) | - | - | - | need >= 4 points per curve (have 1, 1) |
| longdress | gpcc:lossygeom_raht | vpcc:ai | d1_psnr | BD-energy (decode) | - | - | - | need >= 4 points per curve (have 1, 1) |
| longdress | gpcc:lossygeom_raht | vpcc:ai | d1_psnr | BD-energy (encode+decode) | - | - | - | need >= 4 points per curve (have 1, 1) |
| longdress | gpcc:lossygeom_raht | vpcc:ai | d1_psnr | BD-time (encode) | - | - | - | need >= 4 points per curve (have 1, 1) |
| longdress | gpcc:lossygeom_raht | vpcc:ai | d1_psnr | BD-time (decode) | - | - | - | need >= 4 points per curve (have 1, 1) |
| longdress | gpcc:lossygeom_raht | vpcc:ai | d2_psnr | BD-rate | - | - | - | need >= 4 points per curve (have 1, 1) |
| longdress | gpcc:lossygeom_raht | vpcc:ai | d2_psnr | BD-energy (encode) | - | - | - | need >= 4 points per curve (have 1, 1) |
| longdress | gpcc:lossygeom_raht | vpcc:ai | d2_psnr | BD-energy (decode) | - | - | - | need >= 4 points per curve (have 1, 1) |
| longdress | gpcc:lossygeom_raht | vpcc:ai | d2_psnr | BD-energy (encode+decode) | - | - | - | need >= 4 points per curve (have 1, 1) |
| longdress | gpcc:lossygeom_raht | vpcc:ai | d2_psnr | BD-time (encode) | - | - | - | need >= 4 points per curve (have 1, 1) |
| longdress | gpcc:lossygeom_raht | vpcc:ai | d2_psnr | BD-time (decode) | - | - | - | need >= 4 points per curve (have 1, 1) |
| longdress | gpcc:lossygeom_raht | vpcc:ai | y_psnr | BD-rate | - | - | - | need >= 4 points per curve (have 1, 1) |
| longdress | gpcc:lossygeom_raht | vpcc:ai | y_psnr | BD-energy (encode) | - | - | - | need >= 4 points per curve (have 1, 1) |
| longdress | gpcc:lossygeom_raht | vpcc:ai | y_psnr | BD-energy (decode) | - | - | - | need >= 4 points per curve (have 1, 1) |
| longdress | gpcc:lossygeom_raht | vpcc:ai | y_psnr | BD-energy (encode+decode) | - | - | - | need >= 4 points per curve (have 1, 1) |
| longdress | gpcc:lossygeom_raht | vpcc:ai | y_psnr | BD-time (encode) | - | - | - | need >= 4 points per curve (have 1, 1) |
| longdress | gpcc:lossygeom_raht | vpcc:ai | y_psnr | BD-time (decode) | - | - | - | need >= 4 points per curve (have 1, 1) |

BD values are computed only over the shared quality range (never extrapolated). 'BD-energy'/'BD-time' apply the Bjøntegaard procedure to energy/time instead of rate: a project-specific measure, not an MPEG metric.

### Preferred configuration per criterion and quality band

| dataset | sequence | band | note |
|---|---|---|---|
| 8iVFBv2 | longdress | none | codecs do not share a D1 quality range; no preference at equal quality |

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
