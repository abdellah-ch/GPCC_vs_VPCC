# EcoPCC-Bench report: `smoke_longdress1300_v1`

Smoke test: G-PCC lossygeom r03 + lossless, V-PCC AI r3, Longdress 1300, 2 repetitions.

## 1. Set-up

- Machine: AMD Ryzen 5 5625U with Radeon Graphics (amd), kernel 7.0.0-43-generic
- gpcc: TMC13 release-v23.0-rc2 (commit a3d15c5e73ba)
- vpcc: TMC2 release-v25.0 (commit d47e6ce87920)
- Machine state at start: governor ['performance'], boost enabled, AC online True, load 1.07
- **Energy domain used for all figures: `powercap:package-0` - CPU package (SoC) energy from RAPL counters. NOT whole-laptop energy.**
- Repetitions per configuration: 2; order randomised: True; warm-up chains per codec: 1

## 2. Measurement validity

- Chains completed: 6, failed: 0 (failures are listed in `raw/failures.jsonl`; none were discarded silently)
- Idle power per window (W): 5.10, 4.90; drift start->end -3.8 %
- Pooled idle baseline used for 'above idle': 5.00 W (sd 0.51 W); windows deviating > 25 % from the median and excluded as contaminated by background activity: 0 (kept in raw/idle.jsonl)
- Energy windows flagged below counter resolution: 19 of 77 (indicative only)
- Sum of stage energies vs measured pipeline total: median gap 0.3 % (orchestrator, file-system and pauses between stages)
- Longest gap between energy samples: 0.025 s; chains where a gap could hide a counter wrap-around: 0 (must be 0)
- Operating points whose bitstream differed between repetitions: 0
- Lossless operating points bit-exact after decoding: {'gpcc/longdress_1300': True}

## 3. Rate, quality, time and energy (per sequence)

Values are the MEAN ACROSS FRAMES of the per-frame MEDIAN over repetitions; `__between_frames_std` columns in `tables/sequence_summary.csv` give the spread across frames.

| sequence | codec | operating_point | n_frames | bpp_total | d1_psnr | d2_psnr | y_psnr | encode_elapsed_s | decode_elapsed_s | encode_energy_above_idle_j | decode_energy_above_idle_j | pipeline_energy_above_idle_j | encode_peak_rss_kb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| longdress | gpcc | lossless | 1 | 12.30 | inf (lossless) | inf (lossless) | inf (lossless) | 11.87 | 10.03 | 130.54 | 109.99 | 330.81 | 212870.00 |
| longdress | gpcc | lossygeom_raht_r03 | 1 | 0.30 | 63.21 | 68.39 | 24.65 | 7.76 | 0.92 | 88.62 | 10.19 | 155.43 | 134476.00 |
| longdress | vpcc | ai_r3 | 1 | 0.59 | 69.37 | 71.64 | 31.25 | 36.63 | 2.67 | 364.42 | 25.71 | 463.12 | 453120.00 |

## 4. Pipeline-stage energy

Methods: **process_window / probe_window = direct measurements** of the selected energy domain; **estimated_differential** and **estimated_time_share = estimates** (see docs/energy_measurement.md).

### 4.1 Direct, per process (median energy above idle, J)

| codec | operating_point | prep.process | enc.process | dec.process | eval.process | pipeline.total |
|---|---|---|---|---|---|---|
| gpcc | lossless | 6.67 | 130.54 | 109.99 | 83.01 | 330.81 |
| gpcc | lossygeom_raht_r03 | 6.75 | 88.62 | 10.19 | 49.35 | 155.43 |
| vpcc | ai_r3 | 6.63 | 364.42 | 25.71 | 65.76 | 463.12 |

Python interpreter start-up per stage (overhead): median 0.038 s, 0.373 J above idle. It is included in prep/eval process energies.

### 4.2 Direct, inside processes (probe windows)

| codec | operating_point | stage | nesting_depth | elapsed_s_median | energy_above_idle_j_median | any_below_resolution |
|---|---|---|---|---|---|---|
| gpcc | lossless | eval.attribute | 0.000 | 2.002 | 23.509 | False |
| gpcc | lossless | eval.geometry_d1_d2 | 0.000 | 0.805 | 10.088 | False |
| gpcc | lossless | eval.load | 0.000 | 0.067 | 0.591 | True |
| gpcc | lossless | eval.lossless_check | 0.000 | 2.316 | 22.321 | False |
| gpcc | lossless | eval.normals | 0.000 | 2.023 | 23.046 | False |
| gpcc | lossless | prep.convert | 0.000 | 0.000 | 0.000 | True |
| gpcc | lossless | prep.read_parse | 0.000 | 0.295 | 4.383 | False |
| gpcc | lossless | prep.write | 0.000 | 0.011 | 0.091 | True |
| gpcc | lossygeom_raht_r03 | eval.attribute | 0.000 | 1.245 | 15.538 | False |
| gpcc | lossygeom_raht_r03 | eval.geometry_d1_d2 | 0.000 | 0.463 | 6.317 | False |
| gpcc | lossygeom_raht_r03 | eval.load | 0.000 | 0.045 | 0.399 | True |
| gpcc | lossygeom_raht_r03 | eval.normals | 0.000 | 2.023 | 23.162 | False |
| gpcc | lossygeom_raht_r03 | prep.convert | 0.000 | 0.000 | 0.000 | True |
| gpcc | lossygeom_raht_r03 | prep.read_parse | 0.000 | 0.296 | 4.313 | False |
| gpcc | lossygeom_raht_r03 | prep.write | 0.000 | 0.012 | 0.115 | True |
| vpcc | ai_r3 | eval.attribute | 0.000 | 2.016 | 23.791 | False |
| vpcc | ai_r3 | eval.geometry_d1_d2 | 0.000 | 0.832 | 10.585 | False |
| vpcc | ai_r3 | eval.load | 0.000 | 0.309 | 3.266 | False |
| vpcc | ai_r3 | eval.normals | 0.000 | 2.151 | 24.448 | False |
| vpcc | ai_r3 | prep.convert | 0.000 | 0.000 | 0.000 | True |
| vpcc | ai_r3 | prep.read_parse | 0.000 | 0.314 | 4.452 | False |
| vpcc | ai_r3 | prep.write | 0.000 | 0.012 | 0.106 | True |

### 4.3 Estimates

Differential (full minus geometry-only):

_no data_

Time share (codec-reported stage CPU time x process energy):

| codec | operating_point | stage | share | energy_above_idle_j_est |
|---|---|---|---|---|
| gpcc | lossless | dec.est.attribute_time | 0.901 | 99.124 |
| gpcc | lossless | dec.est.geometry_time | 0.077 | 8.471 |
| gpcc | lossless | enc.est.attribute_time | 0.780 | 101.788 |
| gpcc | lossless | enc.est.geometry_time | 0.175 | 22.903 |
| gpcc | lossygeom_raht_r03 | dec.est.attribute_time | 0.689 | 7.023 |
| gpcc | lossygeom_raht_r03 | dec.est.geometry_time | 0.239 | 2.439 |
| gpcc | lossygeom_raht_r03 | enc.est.attribute_time | 0.089 | 7.871 |
| gpcc | lossygeom_raht_r03 | enc.est.geometry_time | 0.069 | 6.075 |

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

![lossless_comparison.png](figures/lossless_comparison.png)

![stage_energy_breakdown.png](figures/stage_energy_breakdown.png)

## 7. Limitations

- RAPL energy covers the CPU package only (on AMD: an on-die model estimate, no DRAM); storage, display, PSU losses and the rest of the laptop are excluded.
- Stage energies inside the codecs require a probe-patched build; without it only process-level energies (direct) and estimates are available.
- Absolute numbers depend on this machine, compiler, codec versions and configuration files; relative comparisons on the same machine are the defensible output.
