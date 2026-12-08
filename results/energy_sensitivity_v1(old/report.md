# EcoPCC-Bench report: `energy_sensitivity_v1`

One-factor-at-a-time sensitivity of energy per stage to codec parameters (G-PCC around r04, V-PCC around r3).

## 1. Set-up

- Machine: AMD Ryzen 5 5625U with Radeon Graphics (amd), kernel 7.0.0-43-generic
- gpcc: TMC13+probes release-v23.0-rc2 (commit ?)
- vpcc: TMC2+probes release-v25.0 (commit ?)
- Machine state at start: governor ['performance'], boost enabled, AC online True, load 0.33
- **Energy domain used for all figures: `powercap:package-0` - CPU package (SoC) energy from RAPL counters. NOT whole-laptop energy.**
- Repetitions per configuration: 5; order randomised: True; warm-up chains per codec: 1

## 2. Measurement validity

- Chains completed: 6, failed: 0 (failures are listed in `raw/failures.jsonl`; none were discarded silently)
- Idle power per window (W): 7.05, 2.82; drift start->end -59.9 %
- Pooled idle baseline used for 'above idle': - W (sd 0.00 W); windows deviating > 25 % from the median and excluded as contaminated by background activity: 2 (kept in raw/idle.jsonl)
- Energy windows flagged below counter resolution: 101 of 197 (indicative only)
- Sum of stage energies vs measured pipeline total: median gap 0.3 % (orchestrator, file-system and pauses between stages)
- Longest gap between energy samples: 0.032 s; chains where a gap could hide a counter wrap-around: 0 (must be 0)
- Operating points whose bitstream differed between repetitions: 0
- Share of codec process time covered by probe stages (median): {'gpcc/enc': 95.2, 'vpcc/enc': 99.7, 'gpcc/dec': 98.4, 'vpcc/dec': 99.1} (the rest is program start-up, option parsing and code without probes)

## 3. Rate, quality, time and energy (per sequence)

Values are the MEAN ACROSS FRAMES of the per-frame MEDIAN over repetitions; `__between_frames_std` columns in `tables/sequence_summary.csv` give the spread across frames.

| sequence | codec | operating_point | n_frames | bpp_total | d1_psnr | d2_psnr | y_psnr | encode_elapsed_s | decode_elapsed_s | encode_peak_rss_kb |
|---|---|---|---|---|---|---|---|---|---|---|
| longdress | gpcc | gsens_pqs_0p25 | 1 | 0.16 | 58.44 | 62.24 | 24.22 | 0.64 | 0.23 | 86972.00 |
| longdress | vpcc | vsens_aqp_42 | 1 | 0.23 | 69.37 | 71.64 | 27.13 | 34.10 | 2.86 | 452676.00 |
| longdress | vpcc | vsens_map_0 | 1 | 0.56 | 67.44 | 70.65 | 30.93 | 21.15 | 2.07 | 452964.00 |
| longdress | vpcc | vsens_nn_32 | 1 | 0.58 | 69.35 | 71.56 | 31.25 | 43.17 | 2.88 | 511144.00 |
| soldier | gpcc | gsens_qp_22 | 1 | 1.12 | 67.97 | 73.30 | 35.32 | 2.16 | 2.33 | 297368.00 |
| soldier | vpcc | vsens_thr_4 | 1 | 0.35 | 69.17 | 71.46 | 34.23 | 39.94 | 3.71 | 1028252.00 |

## 4. Pipeline-stage energy

Methods: **process_window / probe_window = direct measurements** of the selected energy domain; **estimated_differential** and **estimated_time_share = estimates** (see docs/energy_measurement.md).

### 4.1 Direct, per process (median energy above idle, J)

| codec | operating_point | prep.process | enc.process | dec.process | eval.process | pipeline.total |
|---|---|---|---|---|---|---|
| gpcc | gsens_pqs_0p25 | - | - | - | - | - |
| gpcc | gsens_qp_22 | - | - | - | - | - |
| vpcc | vsens_aqp_42 | - | - | - | - | - |
| vpcc | vsens_map_0 | - | - | - | - | - |
| vpcc | vsens_nn_32 | - | - | - | - | - |
| vpcc | vsens_thr_4 | - | - | - | - | - |

Python interpreter start-up per stage (overhead): median 0.036 s, - J above idle. It is included in prep/eval process energies.

### 4.2 Direct, inside processes (probe windows)

| codec | operating_point | stage | nesting_depth | elapsed_s_median | energy_above_idle_j_median | any_below_resolution |
|---|---|---|---|---|---|---|
| gpcc | gsens_pqs_0p25 | dec.attribute | 0.000 | 0.037 | 0.000 | True |
| gpcc | gsens_pqs_0p25 | dec.geometry | 0.000 | 0.024 | 0.000 | True |
| gpcc | gsens_pqs_0p25 | dec.read_bitstream | 0.000 | 0.000 | 0.000 | True |
| gpcc | gsens_pqs_0p25 | dec.write_output | 0.000 | 0.164 | 0.000 | True |
| gpcc | gsens_pqs_0p25 | enc.attribute | 0.000 | 0.034 | 0.000 | True |
| gpcc | gsens_pqs_0p25 | enc.colour_convert | 0.000 | 0.009 | 0.000 | True |
| gpcc | gsens_pqs_0p25 | enc.geometry | 0.000 | 0.031 | 0.000 | True |
| gpcc | gsens_pqs_0p25 | enc.quantization | 0.000 | 0.070 | 0.000 | True |
| gpcc | gsens_pqs_0p25 | enc.read_input | 0.000 | 0.073 | 0.000 | True |
| gpcc | gsens_pqs_0p25 | enc.recolour | 0.000 | 0.391 | 0.000 | False |
| gpcc | gsens_pqs_0p25 | enc.write_bitstream | 0.000 | 0.000 | 0.000 | True |
| gpcc | gsens_pqs_0p25 | eval.attribute | 0.000 | 1.010 | 0.000 | False |
| gpcc | gsens_pqs_0p25 | eval.geometry_d1_d2 | 0.000 | 0.351 | 0.000 | False |
| gpcc | gsens_pqs_0p25 | eval.load | 0.000 | 0.058 | 0.000 | True |
| gpcc | gsens_pqs_0p25 | eval.normals | 0.000 | 1.935 | 0.000 | False |
| gpcc | gsens_pqs_0p25 | prep.convert | 0.000 | 0.000 | 0.000 | True |
| gpcc | gsens_pqs_0p25 | prep.read_parse | 0.000 | 0.299 | 0.000 | False |
| gpcc | gsens_pqs_0p25 | prep.write | 0.000 | 0.011 | 0.000 | True |
| gpcc | gsens_qp_22 | dec.attribute | 0.000 | 0.431 | 0.000 | False |
| gpcc | gsens_qp_22 | dec.geometry | 0.000 | 0.137 | 0.000 | True |
| gpcc | gsens_qp_22 | dec.read_bitstream | 0.000 | 0.000 | 0.000 | True |
| gpcc | gsens_qp_22 | dec.write_output | 0.000 | 1.734 | 0.000 | False |
| gpcc | gsens_qp_22 | enc.attribute | 0.000 | 0.441 | 0.000 | False |
| gpcc | gsens_qp_22 | enc.colour_convert | 0.000 | 0.012 | 0.000 | True |
| gpcc | gsens_qp_22 | enc.geometry | 0.000 | 0.218 | 0.000 | False |
| gpcc | gsens_qp_22 | enc.quantization | 0.000 | 0.179 | 0.000 | True |
| gpcc | gsens_qp_22 | enc.read_input | 0.000 | 0.092 | 0.000 | True |
| gpcc | gsens_qp_22 | enc.recolour | 0.000 | 1.139 | 0.000 | False |
| gpcc | gsens_qp_22 | enc.write_bitstream | 0.000 | 0.000 | 0.000 | True |
| gpcc | gsens_qp_22 | eval.attribute | 0.000 | 1.996 | 0.000 | False |
| gpcc | gsens_qp_22 | eval.geometry_d1_d2 | 0.000 | 0.745 | 0.000 | False |
| gpcc | gsens_qp_22 | eval.load | 0.000 | 0.283 | 0.000 | False |
| gpcc | gsens_qp_22 | eval.normals | 0.000 | 2.461 | 0.000 | False |
| gpcc | gsens_qp_22 | prep.convert | 0.000 | 0.000 | 0.000 | True |
| gpcc | gsens_qp_22 | prep.read_parse | 0.000 | 0.359 | 0.000 | False |
| gpcc | gsens_qp_22 | prep.write | 0.000 | 0.015 | 0.000 | True |
| vpcc | vsens_aqp_42 | dec.parse_bitstream | 0.000 | 0.000 | 0.000 | True |
| vpcc | vsens_aqp_42 | dec.read_bitstream | 0.000 | 0.000 | 0.000 | True |
| vpcc | vsens_aqp_42 | dec.reconstruction | 0.000 | 0.928 | 0.000 | False |
| vpcc | vsens_aqp_42 | dec.video_attribute | 0.000 | 0.178 | 0.000 | True |
| vpcc | vsens_aqp_42 | dec.video_geometry | 0.000 | 0.141 | 0.000 | True |
| vpcc | vsens_aqp_42 | dec.video_occupancy | 0.000 | 0.005 | 0.000 | True |
| vpcc | vsens_aqp_42 | dec.write_output | 0.000 | 1.580 | 0.000 | False |
| vpcc | vsens_aqp_42 | enc.attribute_image | 0.000 | 1.549 | 0.000 | False |
| vpcc | vsens_aqp_42 | enc.bitstream_assembly | 0.000 | 0.000 | 0.000 | True |
| vpcc | vsens_aqp_42 | enc.geometry_image | 0.000 | 0.306 | 0.000 | False |
| vpcc | vsens_aqp_42 | enc.geometry_reconstruction | 0.000 | 0.070 | 0.000 | True |
| vpcc | vsens_aqp_42 | enc.occupancy_map | 0.000 | 0.004 | 0.000 | True |
| vpcc | vsens_aqp_42 | enc.packing | 0.000 | 0.009 | 0.000 | True |
| vpcc | vsens_aqp_42 | enc.patch_generation | 0.000 | 9.308 | 0.000 | False |
| vpcc | vsens_aqp_42 | enc.postprocess | 0.000 | 0.817 | 0.000 | False |
| vpcc | vsens_aqp_42 | enc.read_input | 0.000 | 0.081 | 0.000 | True |
| vpcc | vsens_aqp_42 | enc.video_attribute | 0.000 | 10.065 | 0.000 | False |
| vpcc | vsens_aqp_42 | enc.video_geometry | 0.000 | 11.645 | 0.000 | False |
| vpcc | vsens_aqp_42 | enc.video_occupancy | 0.000 | 0.161 | 0.000 | True |
| vpcc | vsens_aqp_42 | enc.write_bitstream | 0.000 | 0.000 | 0.000 | True |
| vpcc | vsens_aqp_42 | eval.attribute | 0.000 | 1.954 | 0.000 | False |
| vpcc | vsens_aqp_42 | eval.geometry_d1_d2 | 0.000 | 0.754 | 0.000 | False |
| vpcc | vsens_aqp_42 | eval.load | 0.000 | 0.290 | 0.000 | False |
| vpcc | vsens_aqp_42 | eval.normals | 0.000 | 2.008 | 0.000 | False |

_84 more rows in the CSV._

### 4.3 Estimates

Differential (full minus geometry-only):

_no data_

Time share (codec-reported stage CPU time x process energy):

| codec | operating_point | stage | share | energy_above_idle_j_est |
|---|---|---|---|---|
| gpcc | gsens_pqs_0p25 | dec.est.attribute_time | 0.273 | - |
| gpcc | gsens_pqs_0p25 | dec.est.geometry_time | 0.099 | - |
| gpcc | gsens_pqs_0p25 | enc.est.attribute_time | 0.058 | - |
| gpcc | gsens_pqs_0p25 | enc.est.geometry_time | 0.032 | - |
| gpcc | gsens_qp_22 | dec.est.attribute_time | 0.265 | - |
| gpcc | gsens_qp_22 | dec.est.geometry_time | 0.092 | - |
| gpcc | gsens_qp_22 | enc.est.attribute_time | 0.197 | - |
| gpcc | gsens_qp_22 | enc.est.geometry_time | 0.099 | - |

## 5. Codec comparison at equal quality

| sequence | reference | test | quality | metric | value_pct | shared_q_lo | shared_q_hi | status |
|---|---|---|---|---|---|---|---|---|
| longdress | gpcc:gsens | vpcc:vsens | d1_psnr | BD-rate | - | - | - | need >= 4 points per curve (have 1, 3) |
| longdress | gpcc:gsens | vpcc:vsens | d1_psnr | BD-time (encode) | - | - | - | need >= 4 points per curve (have 1, 3) |
| longdress | gpcc:gsens | vpcc:vsens | d1_psnr | BD-time (decode) | - | - | - | need >= 4 points per curve (have 1, 3) |
| longdress | gpcc:gsens | vpcc:vsens | d2_psnr | BD-rate | - | - | - | need >= 4 points per curve (have 1, 3) |
| longdress | gpcc:gsens | vpcc:vsens | d2_psnr | BD-time (encode) | - | - | - | need >= 4 points per curve (have 1, 3) |
| longdress | gpcc:gsens | vpcc:vsens | d2_psnr | BD-time (decode) | - | - | - | need >= 4 points per curve (have 1, 3) |
| longdress | gpcc:gsens | vpcc:vsens | y_psnr | BD-rate | - | - | - | need >= 4 points per curve (have 1, 3) |
| longdress | gpcc:gsens | vpcc:vsens | y_psnr | BD-time (encode) | - | - | - | need >= 4 points per curve (have 1, 3) |
| longdress | gpcc:gsens | vpcc:vsens | y_psnr | BD-time (decode) | - | - | - | need >= 4 points per curve (have 1, 3) |
| soldier | gpcc:gsens | vpcc:vsens | d1_psnr | BD-rate | - | - | - | need >= 4 points per curve (have 1, 1) |
| soldier | gpcc:gsens | vpcc:vsens | d1_psnr | BD-time (encode) | - | - | - | need >= 4 points per curve (have 1, 1) |
| soldier | gpcc:gsens | vpcc:vsens | d1_psnr | BD-time (decode) | - | - | - | need >= 4 points per curve (have 1, 1) |
| soldier | gpcc:gsens | vpcc:vsens | d2_psnr | BD-rate | - | - | - | need >= 4 points per curve (have 1, 1) |
| soldier | gpcc:gsens | vpcc:vsens | d2_psnr | BD-time (encode) | - | - | - | need >= 4 points per curve (have 1, 1) |
| soldier | gpcc:gsens | vpcc:vsens | d2_psnr | BD-time (decode) | - | - | - | need >= 4 points per curve (have 1, 1) |
| soldier | gpcc:gsens | vpcc:vsens | y_psnr | BD-rate | - | - | - | need >= 4 points per curve (have 1, 1) |
| soldier | gpcc:gsens | vpcc:vsens | y_psnr | BD-time (encode) | - | - | - | need >= 4 points per curve (have 1, 1) |
| soldier | gpcc:gsens | vpcc:vsens | y_psnr | BD-time (decode) | - | - | - | need >= 4 points per curve (have 1, 1) |

BD values are computed only over the shared quality range (never extrapolated). 'BD-energy'/'BD-time' apply the Bjøntegaard procedure to energy/time instead of rate: a project-specific measure, not an MPEG metric.

### Preferred configuration per criterion and quality band

| dataset | sequence | band | note |
|---|---|---|---|
| 8iVFBv2 | longdress | none | codecs do not share a D1 quality range; no preference at equal quality |
| 8iVFBv2 | soldier | none | codecs do not share a D1 quality range; no preference at equal quality |

## 6. Figures

![rd_geometry_d1.png](figures/rd_geometry_d1.png)

![rd_geometry_d2.png](figures/rd_geometry_d2.png)

![rd_colour_y.png](figures/rd_colour_y.png)

![time_encode_vs_bpp.png](figures/time_encode_vs_bpp.png)

![d1_vs_time_encode.png](figures/d1_vs_time_encode.png)

![time_decode_vs_bpp.png](figures/time_decode_vs_bpp.png)

![d1_vs_time_decode.png](figures/d1_vs_time_decode.png)

![memory_encode_vs_bpp.png](figures/memory_encode_vs_bpp.png)

![memory_decode_vs_bpp.png](figures/memory_decode_vs_bpp.png)

![variability_bpp.png](figures/variability_bpp.png)

![stage_energy_breakdown.png](figures/stage_energy_breakdown.png)

![codec_internal_stages.png](figures/codec_internal_stages.png)

## 7. Limitations

- RAPL energy covers the CPU package only (on AMD: an on-die model estimate, no DRAM); storage, display, PSU losses and the rest of the laptop are excluded.
- Stage energies inside the codecs require a probe-patched build; without it only process-level energies (direct) and estimates are available.
- Absolute numbers depend on this machine, compiler, codec versions and configuration files; relative comparisons on the same machine are the defensible output.
