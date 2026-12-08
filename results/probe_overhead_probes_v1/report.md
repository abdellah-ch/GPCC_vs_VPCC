# EcoPCC-Bench report: `probe_overhead_probes_v1`

Probe overhead check B: probe builds of TMC13/TMC2, same settings as 07a.

## 1. Set-up

- Machine: AMD Ryzen 5 5625U with Radeon Graphics (amd), kernel 7.0.0-43-generic
- gpcc: TMC13+probes release-v23.0-rc2 (commit ?)
- vpcc: TMC2+probes release-v25.0 (commit ?)
- Machine state at start: governor ['performance'], boost enabled, AC online True, load 0.11
- **Energy domain used for all figures: `powercap:package-0` - CPU package (SoC) energy from RAPL counters. NOT whole-laptop energy.**
- Repetitions per configuration: 10; order randomised: True; warm-up chains per codec: 1

## 2. Measurement validity

- Chains completed: 20, failed: 0 (failures are listed in `raw/failures.jsonl`; none were discarded silently)
- Idle power per window (W): 2.43, 2.45; drift start->end 1.0 %
- Pooled idle baseline used for 'above idle': 2.44 W (sd 0.20 W); windows deviating > 25 % from the median and excluded as contaminated by background activity: 0 (kept in raw/idle.jsonl)
- Energy windows flagged below counter resolution: 325 of 553 (indicative only)
- Sum of stage energies vs measured pipeline total: median gap 1.1 % (orchestrator, file-system and pauses between stages)
- Longest gap between energy samples: 0.026 s; chains where a gap could hide a counter wrap-around: 0 (must be 0)
- Operating points whose bitstream differed between repetitions: 0
- Share of codec process time covered by probe stages (median): {'gpcc/enc': 96.1, 'vpcc/enc': 99.8, 'gpcc/dec': 98.9, 'vpcc/dec': 99.1} (the rest is program start-up, option parsing and code without probes)

## 3. Rate, quality, time and energy (per sequence)

Values are the MEAN ACROSS FRAMES of the per-frame MEDIAN over repetitions; `__between_frames_std` columns in `tables/sequence_summary.csv` give the spread across frames.

| sequence | codec | operating_point | n_frames | bpp_total | encode_elapsed_s | decode_elapsed_s | encode_energy_above_idle_j | decode_energy_above_idle_j | pipeline_energy_above_idle_j | encode_peak_rss_kb |
|---|---|---|---|---|---|---|---|---|---|---|
| longdress | gpcc | lossygeom_raht_r04 | 1 | 0.88 | 1.69 | 1.85 | 22.58 | 27.79 | 59.05 | 241330.00 |
| longdress | vpcc | ai_r3 | 1 | 0.59 | 35.71 | 2.91 | 413.51 | 39.95 | 463.19 | 452952.00 |

## 4. Pipeline-stage energy

Methods: **process_window / probe_window = direct measurements** of the selected energy domain; **estimated_differential** and **estimated_time_share = estimates** (see docs/energy_measurement.md).

### 4.1 Direct, per process (median energy above idle, J)

| codec | operating_point | prep.process | enc.process | dec.process | pipeline.total |
|---|---|---|---|---|---|
| gpcc | lossygeom_raht_r04 | 8.10 | 22.58 | 27.79 | 59.05 |
| vpcc | ai_r3 | 7.63 | 413.51 | 39.95 | 463.19 |

Python interpreter start-up per stage (overhead): median 0.037 s, 0.436 J above idle. It is included in prep/eval process energies.

### 4.2 Direct, inside processes (probe windows)

| codec | operating_point | stage | nesting_depth | elapsed_s_median | energy_above_idle_j_median | any_below_resolution |
|---|---|---|---|---|---|---|
| gpcc | lossygeom_raht_r04 | dec.attribute | 0.000 | 0.335 | 4.020 | False |
| gpcc | lossygeom_raht_r04 | dec.geometry | 0.000 | 0.109 | 1.557 | True |
| gpcc | lossygeom_raht_r04 | dec.read_bitstream | 0.000 | 0.000 | 0.001 | True |
| gpcc | lossygeom_raht_r04 | dec.write_output | 0.000 | 1.377 | 22.219 | False |
| gpcc | lossygeom_raht_r04 | enc.attribute | 0.000 | 0.340 | 3.974 | False |
| gpcc | lossygeom_raht_r04 | enc.colour_convert | 0.000 | 0.009 | 0.163 | True |
| gpcc | lossygeom_raht_r04 | enc.geometry | 0.000 | 0.171 | 2.274 | True |
| gpcc | lossygeom_raht_r04 | enc.quantization | 0.000 | 0.144 | 2.255 | True |
| gpcc | lossygeom_raht_r04 | enc.read_input | 0.000 | 0.076 | 1.371 | True |
| gpcc | lossygeom_raht_r04 | enc.recolour | 0.000 | 0.885 | 12.018 | False |
| gpcc | lossygeom_raht_r04 | enc.write_bitstream | 0.000 | 0.000 | 0.002 | True |
| gpcc | lossygeom_raht_r04 | prep.convert | 0.000 | 0.000 | 0.000 | True |
| gpcc | lossygeom_raht_r04 | prep.read_parse | 0.000 | 0.304 | 5.271 | False |
| gpcc | lossygeom_raht_r04 | prep.write | 0.000 | 0.011 | 0.133 | True |
| vpcc | ai_r3 | dec.parse_bitstream | 0.000 | 0.000 | 0.001 | True |
| vpcc | ai_r3 | dec.read_bitstream | 0.000 | 0.000 | 0.001 | True |
| vpcc | ai_r3 | dec.reconstruction | 0.000 | 0.934 | 11.070 | False |
| vpcc | ai_r3 | dec.video_attribute | 0.000 | 0.202 | 2.355 | True |
| vpcc | ai_r3 | dec.video_geometry | 0.000 | 0.141 | 1.464 | True |
| vpcc | ai_r3 | dec.video_occupancy | 0.000 | 0.006 | 0.050 | True |
| vpcc | ai_r3 | dec.write_output | 0.000 | 1.598 | 24.725 | False |
| vpcc | ai_r3 | enc.attribute_image | 0.000 | 1.554 | 19.274 | False |
| vpcc | ai_r3 | enc.bitstream_assembly | 0.000 | 0.000 | 0.001 | True |
| vpcc | ai_r3 | enc.geometry_image | 0.000 | 0.307 | 3.763 | False |
| vpcc | ai_r3 | enc.geometry_reconstruction | 0.000 | 0.070 | 0.972 | True |
| vpcc | ai_r3 | enc.occupancy_map | 0.000 | 0.004 | 0.040 | True |
| vpcc | ai_r3 | enc.packing | 0.000 | 0.008 | 0.087 | True |
| vpcc | ai_r3 | enc.patch_generation | 0.000 | 9.383 | 96.569 | False |
| vpcc | ai_r3 | enc.postprocess | 0.000 | 0.821 | 9.308 | False |
| vpcc | ai_r3 | enc.read_input | 0.000 | 0.083 | 1.433 | True |
| vpcc | ai_r3 | enc.video_attribute | 0.000 | 11.488 | 140.930 | False |
| vpcc | ai_r3 | enc.video_geometry | 0.000 | 11.776 | 142.695 | False |
| vpcc | ai_r3 | enc.video_occupancy | 0.000 | 0.160 | 2.029 | True |
| vpcc | ai_r3 | enc.write_bitstream | 0.000 | 0.000 | 0.001 | True |
| vpcc | ai_r3 | prep.convert | 0.000 | 0.000 | 0.000 | True |
| vpcc | ai_r3 | prep.read_parse | 0.000 | 0.300 | 5.151 | False |
| vpcc | ai_r3 | prep.write | 0.000 | 0.011 | 0.136 | True |

### 4.3 Estimates

Differential (full minus geometry-only):

_no data_

Time share (codec-reported stage CPU time x process energy):

| codec | operating_point | stage | share | energy_above_idle_j_est |
|---|---|---|---|---|
| gpcc | lossygeom_raht_r04 | dec.est.attribute_time | 0.260 | 7.342 |
| gpcc | lossygeom_raht_r04 | dec.est.geometry_time | 0.090 | 2.622 |
| gpcc | lossygeom_raht_r04 | enc.est.attribute_time | 0.194 | 4.391 |
| gpcc | lossygeom_raht_r04 | enc.est.geometry_time | 0.099 | 2.303 |

## 5. Codec comparison at equal quality

_no data_

BD values are computed only over the shared quality range (never extrapolated). 'BD-energy'/'BD-time' apply the Bjøntegaard procedure to energy/time instead of rate: a project-specific measure, not an MPEG metric.

### Preferred configuration per criterion and quality band

_no data_

## 6. Figures

![stage_energy_breakdown.png](figures/stage_energy_breakdown.png)

![codec_internal_stages.png](figures/codec_internal_stages.png)

## 7. Limitations

- RAPL energy covers the CPU package only (on AMD: an on-die model estimate, no DRAM); storage, display, PSU losses and the rest of the laptop are excluded.
- Stage energies inside the codecs require a probe-patched build; without it only process-level energies (direct) and estimates are available.
- Absolute numbers depend on this machine, compiler, codec versions and configuration files; relative comparisons on the same machine are the defensible output.
