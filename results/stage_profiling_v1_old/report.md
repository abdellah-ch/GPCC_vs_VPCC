# EcoPCC-Bench report: `stage_profiling_v1`

Stage-level energy inside TMC13/TMC2 (probe builds): CTC frame of Longdress and Soldier, 3 operating points per codec, 10 repetitions.

## 1. Set-up

- Machine: AMD Ryzen 5 5625U with Radeon Graphics (amd), kernel 7.0.0-43-generic
- gpcc: TMC13+probes release-v23.0-rc2 (commit ?)
- vpcc: TMC2+probes release-v25.0 (commit ?)
- Machine state at start: governor ['performance'], boost enabled, AC online True, load 0.32
- **Energy domain used for all figures: `None` - no energy counter**
- Repetitions per configuration: 10; order randomised: True; warm-up chains per codec: 1

## 2. Measurement validity

- Chains completed: 240, failed: 0 (failures are listed in `raw/failures.jsonl`; none were discarded silently)
- Energy windows flagged below counter resolution: 0 of 9423 (indicative only)
- Operating points whose bitstream differed between repetitions: 0
- Share of codec process time covered by probe stages (median): {'gpcc/enc': 92.4, 'vpcc/enc': 99.8, 'gpcc/dec': 98.7, 'vpcc/dec': 98.8} (the rest is program start-up, option parsing and code without probes)

## 3. Rate, quality, time and energy (per sequence)

Values are the MEAN ACROSS FRAMES of the per-frame MEDIAN over repetitions; `__between_frames_std` columns in `tables/sequence_summary.csv` give the spread across frames.

| sequence | codec | operating_point | n_frames | bpp_total | d1_psnr | d2_psnr | y_psnr | encode_elapsed_s | decode_elapsed_s | encode_peak_rss_kb |
|---|---|---|---|---|---|---|---|---|---|---|
| longdress | gpcc | lossygeom_raht_r02 | 1 | 0.08 | 58.44 | 62.24 | 21.56 | 0.64 | 0.18 | 87024.00 |
| longdress | gpcc | lossygeom_raht_r04 | 1 | 0.88 | 67.98 | 73.30 | 28.44 | 1.67 | 1.46 | 241330.00 |
| longdress | gpcc | lossygeom_raht_r06 | 1 | 2.82 | 70.38 | 75.14 | 35.52 | 2.24 | 2.17 | 342454.00 |
| longdress | vpcc | ai_r1 | 1 | 0.19 | 66.22 | 68.11 | 26.97 | 32.78 | 2.10 | 453052.00 |
| longdress | vpcc | ai_r3 | 1 | 0.59 | 69.37 | 71.64 | 31.25 | 35.48 | 2.29 | 453016.00 |
| longdress | vpcc | ai_r5 | 1 | 1.93 | 71.30 | 74.60 | 35.01 | 43.98 | 2.31 | 453022.00 |
| soldier | gpcc | lossygeom_raht_r02 | 1 | 0.07 | 58.43 | 62.16 | 24.06 | 0.82 | 0.23 | 108736.00 |
| soldier | gpcc | lossygeom_raht_r04 | 1 | 0.62 | 67.97 | 73.30 | 31.64 | 2.13 | 1.85 | 297336.00 |
| soldier | gpcc | lossygeom_raht_r06 | 1 | 1.46 | 70.42 | 75.28 | 38.81 | 2.84 | 2.78 | 425596.00 |
| soldier | vpcc | ai_r1 | 1 | 0.13 | 65.96 | 67.67 | 29.55 | 42.87 | 2.69 | 1028320.00 |
| soldier | vpcc | ai_r3 | 1 | 0.35 | 69.17 | 71.46 | 34.23 | 46.14 | 2.96 | 1028314.00 |
| soldier | vpcc | ai_r5 | 1 | 1.04 | 71.17 | 74.61 | 38.32 | 53.44 | 2.93 | 1028348.00 |

## 4. Pipeline-stage energy

Methods: **process_window / probe_window = direct measurements** of the selected energy domain; **estimated_differential** and **estimated_time_share = estimates** (see docs/energy_measurement.md).

### 4.1 Direct, per process (median energy above idle, J)

### 4.2 Direct, inside processes (probe windows)

| codec | operating_point | stage | nesting_depth | elapsed_s_median | energy_above_idle_j_median | any_below_resolution |
|---|---|---|---|---|---|---|
| gpcc | lossygeom_raht_r02 | dec.attribute | 0.000 | 0.035 | 0.000 | False |
| gpcc | lossygeom_raht_r02 | dec.geometry | 0.000 | 0.024 | 0.000 | False |
| gpcc | lossygeom_raht_r02 | dec.read_bitstream | 0.000 | 0.000 | 0.000 | False |
| gpcc | lossygeom_raht_r02 | dec.write_output | 0.000 | 0.120 | 0.000 | False |
| gpcc | lossygeom_raht_r02 | enc.attribute | 0.000 | 0.033 | 0.000 | False |
| gpcc | lossygeom_raht_r02 | enc.colour_convert | 0.000 | 0.009 | 0.000 | False |
| gpcc | lossygeom_raht_r02 | enc.geometry | 0.000 | 0.030 | 0.000 | False |
| gpcc | lossygeom_raht_r02 | enc.quantization | 0.000 | 0.067 | 0.000 | False |
| gpcc | lossygeom_raht_r02 | enc.read_input | 0.000 | 0.072 | 0.000 | False |
| gpcc | lossygeom_raht_r02 | enc.recolour | 0.000 | 0.389 | 0.000 | False |
| gpcc | lossygeom_raht_r02 | enc.write_bitstream | 0.000 | 0.000 | 0.000 | False |
| gpcc | lossygeom_raht_r02 | eval.attribute | 0.000 | 1.012 | 0.000 | False |
| gpcc | lossygeom_raht_r02 | eval.geometry_d1_d2 | 0.000 | 0.349 | 0.000 | False |
| gpcc | lossygeom_raht_r02 | eval.load | 0.000 | 0.058 | 0.000 | False |
| gpcc | lossygeom_raht_r02 | eval.normals | 0.000 | 1.946 | 0.000 | False |
| gpcc | lossygeom_raht_r02 | prep.convert | 0.000 | 0.000 | 0.000 | False |
| gpcc | lossygeom_raht_r02 | prep.read_parse | 0.000 | 0.301 | 0.000 | False |
| gpcc | lossygeom_raht_r02 | prep.write | 0.000 | 0.011 | 0.000 | False |
| gpcc | lossygeom_raht_r02 | write.output_proxy | 0.000 | 0.006 | 0.000 | False |
| gpcc | lossygeom_raht_r02 | dec.geometry | 0.000 | 0.023 | 0.000 | False |
| gpcc | lossygeom_raht_r02 | dec.read_bitstream | 0.000 | 0.000 | 0.000 | False |
| gpcc | lossygeom_raht_r02 | dec.write_output | 0.000 | 0.109 | 0.000 | False |
| gpcc | lossygeom_raht_r02 | enc.colour_convert | 0.000 | 0.000 | 0.000 | False |
| gpcc | lossygeom_raht_r02 | enc.geometry | 0.000 | 0.029 | 0.000 | False |
| gpcc | lossygeom_raht_r02 | enc.quantization | 0.000 | 0.067 | 0.000 | False |
| gpcc | lossygeom_raht_r02 | enc.read_input | 0.000 | 0.073 | 0.000 | False |
| gpcc | lossygeom_raht_r02 | enc.recolour | 0.000 | 0.000 | 0.000 | False |
| gpcc | lossygeom_raht_r02 | enc.write_bitstream | 0.000 | 0.000 | 0.000 | False |
| gpcc | lossygeom_raht_r02 | prep.convert | 0.000 | 0.000 | 0.000 | False |
| gpcc | lossygeom_raht_r02 | prep.read_parse | 0.000 | 0.299 | 0.000 | False |
| gpcc | lossygeom_raht_r02 | prep.write | 0.000 | 0.011 | 0.000 | False |
| gpcc | lossygeom_raht_r02 | write.output_proxy | 0.000 | 0.004 | 0.000 | False |
| gpcc | lossygeom_raht_r04 | dec.attribute | 0.000 | 0.329 | 0.000 | False |
| gpcc | lossygeom_raht_r04 | dec.geometry | 0.000 | 0.106 | 0.000 | False |
| gpcc | lossygeom_raht_r04 | dec.read_bitstream | 0.000 | 0.000 | 0.000 | False |
| gpcc | lossygeom_raht_r04 | dec.write_output | 0.000 | 1.007 | 0.000 | False |
| gpcc | lossygeom_raht_r04 | enc.attribute | 0.000 | 0.337 | 0.000 | False |
| gpcc | lossygeom_raht_r04 | enc.colour_convert | 0.000 | 0.009 | 0.000 | False |
| gpcc | lossygeom_raht_r04 | enc.geometry | 0.000 | 0.169 | 0.000 | False |
| gpcc | lossygeom_raht_r04 | enc.quantization | 0.000 | 0.137 | 0.000 | False |
| gpcc | lossygeom_raht_r04 | enc.read_input | 0.000 | 0.072 | 0.000 | False |
| gpcc | lossygeom_raht_r04 | enc.recolour | 0.000 | 0.878 | 0.000 | False |
| gpcc | lossygeom_raht_r04 | enc.write_bitstream | 0.000 | 0.000 | 0.000 | False |
| gpcc | lossygeom_raht_r04 | eval.attribute | 0.000 | 1.515 | 0.000 | False |
| gpcc | lossygeom_raht_r04 | eval.geometry_d1_d2 | 0.000 | 0.586 | 0.000 | False |
| gpcc | lossygeom_raht_r04 | eval.load | 0.000 | 0.221 | 0.000 | False |
| gpcc | lossygeom_raht_r04 | eval.normals | 0.000 | 1.941 | 0.000 | False |
| gpcc | lossygeom_raht_r04 | prep.convert | 0.000 | 0.000 | 0.000 | False |
| gpcc | lossygeom_raht_r04 | prep.read_parse | 0.000 | 0.298 | 0.000 | False |
| gpcc | lossygeom_raht_r04 | prep.write | 0.000 | 0.012 | 0.000 | False |
| gpcc | lossygeom_raht_r04 | write.output_proxy | 0.000 | 0.035 | 0.000 | False |
| gpcc | lossygeom_raht_r04 | dec.geometry | 0.000 | 0.103 | 0.000 | False |
| gpcc | lossygeom_raht_r04 | dec.read_bitstream | 0.000 | 0.000 | 0.000 | False |
| gpcc | lossygeom_raht_r04 | dec.write_output | 0.000 | 0.908 | 0.000 | False |
| gpcc | lossygeom_raht_r04 | enc.colour_convert | 0.000 | 0.000 | 0.000 | False |
| gpcc | lossygeom_raht_r04 | enc.geometry | 0.000 | 0.164 | 0.000 | False |
| gpcc | lossygeom_raht_r04 | enc.quantization | 0.000 | 0.136 | 0.000 | False |
| gpcc | lossygeom_raht_r04 | enc.read_input | 0.000 | 0.073 | 0.000 | False |
| gpcc | lossygeom_raht_r04 | enc.recolour | 0.000 | 0.000 | 0.000 | False |
| gpcc | lossygeom_raht_r04 | enc.write_bitstream | 0.000 | 0.000 | 0.000 | False |

_426 more rows in the CSV._

### 4.3 Estimates

Differential (full minus geometry-only):

_no data_

Time share (codec-reported stage CPU time x process energy):

_no data_

## 5. Codec comparison at equal quality

| sequence | reference | test | quality | metric | value_pct | shared_q_lo | shared_q_hi | status |
|---|---|---|---|---|---|---|---|---|
| longdress | gpcc:lossygeom_raht | vpcc:ai | d1_psnr | BD-rate | - | - | - | need >= 4 points per curve (have 3, 3) |
| longdress | gpcc:lossygeom_raht | vpcc:ai | d1_psnr | BD-time (encode) | - | - | - | need >= 4 points per curve (have 3, 3) |
| longdress | gpcc:lossygeom_raht | vpcc:ai | d1_psnr | BD-time (decode) | - | - | - | need >= 4 points per curve (have 3, 3) |
| longdress | gpcc:lossygeom_raht | vpcc:ai | d2_psnr | BD-rate | - | - | - | need >= 4 points per curve (have 3, 3) |
| longdress | gpcc:lossygeom_raht | vpcc:ai | d2_psnr | BD-time (encode) | - | - | - | need >= 4 points per curve (have 3, 3) |
| longdress | gpcc:lossygeom_raht | vpcc:ai | d2_psnr | BD-time (decode) | - | - | - | need >= 4 points per curve (have 3, 3) |
| longdress | gpcc:lossygeom_raht | vpcc:ai | y_psnr | BD-rate | - | - | - | need >= 4 points per curve (have 3, 3) |
| longdress | gpcc:lossygeom_raht | vpcc:ai | y_psnr | BD-time (encode) | - | - | - | need >= 4 points per curve (have 3, 3) |
| longdress | gpcc:lossygeom_raht | vpcc:ai | y_psnr | BD-time (decode) | - | - | - | need >= 4 points per curve (have 3, 3) |
| soldier | gpcc:lossygeom_raht | vpcc:ai | d1_psnr | BD-rate | - | - | - | need >= 4 points per curve (have 3, 3) |
| soldier | gpcc:lossygeom_raht | vpcc:ai | d1_psnr | BD-time (encode) | - | - | - | need >= 4 points per curve (have 3, 3) |
| soldier | gpcc:lossygeom_raht | vpcc:ai | d1_psnr | BD-time (decode) | - | - | - | need >= 4 points per curve (have 3, 3) |
| soldier | gpcc:lossygeom_raht | vpcc:ai | d2_psnr | BD-rate | - | - | - | need >= 4 points per curve (have 3, 3) |
| soldier | gpcc:lossygeom_raht | vpcc:ai | d2_psnr | BD-time (encode) | - | - | - | need >= 4 points per curve (have 3, 3) |
| soldier | gpcc:lossygeom_raht | vpcc:ai | d2_psnr | BD-time (decode) | - | - | - | need >= 4 points per curve (have 3, 3) |
| soldier | gpcc:lossygeom_raht | vpcc:ai | y_psnr | BD-rate | - | - | - | need >= 4 points per curve (have 3, 3) |
| soldier | gpcc:lossygeom_raht | vpcc:ai | y_psnr | BD-time (encode) | - | - | - | need >= 4 points per curve (have 3, 3) |
| soldier | gpcc:lossygeom_raht | vpcc:ai | y_psnr | BD-time (decode) | - | - | - | need >= 4 points per curve (have 3, 3) |

BD values are computed only over the shared quality range (never extrapolated). 'BD-energy'/'BD-time' apply the Bjøntegaard procedure to energy/time instead of rate: a project-specific measure, not an MPEG metric.

### Preferred configuration per criterion and quality band

| dataset | sequence | band | best_bpp_total | best_encode_elapsed_s | best_decode_elapsed_s |
|---|---|---|---|---|---|
| 8iVFBv2 | longdress | D1 66.2-67.6 dB | vpcc:ai_r1 | vpcc:ai_r1 | vpcc:ai_r1 |
| 8iVFBv2 | longdress | D1 67.6-69.0 dB | gpcc:lossygeom_raht_r04 | gpcc:lossygeom_raht_r04 | gpcc:lossygeom_raht_r04 |
| 8iVFBv2 | longdress | D1 69.0-70.4 dB | vpcc:ai_r3 | gpcc:lossygeom_raht_r06 | gpcc:lossygeom_raht_r06 |
| 8iVFBv2 | soldier | D1 66.0-67.4 dB | vpcc:ai_r1 | vpcc:ai_r1 | vpcc:ai_r1 |
| 8iVFBv2 | soldier | D1 67.4-68.9 dB | gpcc:lossygeom_raht_r04 | gpcc:lossygeom_raht_r04 | gpcc:lossygeom_raht_r04 |
| 8iVFBv2 | soldier | D1 68.9-70.4 dB | vpcc:ai_r3 | gpcc:lossygeom_raht_r06 | gpcc:lossygeom_raht_r06 |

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

![codec_internal_stages.png](figures/codec_internal_stages.png)

## 7. Limitations

- RAPL energy covers the CPU package only (on AMD: an on-die model estimate, no DRAM); storage, display, PSU losses and the rest of the laptop are excluded.
- Stage energies inside the codecs require a probe-patched build; without it only process-level energies (direct) and estimates are available.
- Absolute numbers depend on this machine, compiler, codec versions and configuration files; relative comparisons on the same machine are the defensible output.
