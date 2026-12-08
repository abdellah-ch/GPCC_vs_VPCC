# EcoPCC-Bench report: `probe_overhead_reference_v1`

Probe overhead check A: original TMC13/TMC2, longdress 1300, one operating point each, 10 repetitions.

## 1. Set-up

- Machine: AMD Ryzen 5 5625U with Radeon Graphics (amd), kernel 7.0.0-43-generic
- gpcc: TMC13 release-v23.0-rc2 (commit a3d15c5e73ba)
- vpcc: TMC2 release-v25.0 (commit d47e6ce87920)
- Machine state at start: governor ['performance'], boost enabled, AC online True, load 0.10
- **Energy domain used for all figures: `powercap:package-0` - CPU package (SoC) energy from RAPL counters. NOT whole-laptop energy.**
- Repetitions per configuration: 10; order randomised: True; warm-up chains per codec: 1

## 2. Measurement validity

- Chains completed: 20, failed: 0 (failures are listed in `raw/failures.jsonl`; none were discarded silently)
- Idle power per window (W): 3.68, 2.44; drift start->end -33.8 %
- Pooled idle baseline used for 'above idle': 3.06 W (sd 1.11 W); windows deviating > 25 % from the median and excluded as contaminated by background activity: 0 (kept in raw/idle.jsonl)
- Energy windows flagged below counter resolution: 43 of 143 (indicative only)
- Sum of stage energies vs measured pipeline total: median gap 0.3 % (orchestrator, file-system and pauses between stages)
- Longest gap between energy samples: 0.025 s; chains where a gap could hide a counter wrap-around: 0 (must be 0)
- Operating points whose bitstream differed between repetitions: 0

## 3. Rate, quality, time and energy (per sequence)

Values are the MEAN ACROSS FRAMES of the per-frame MEDIAN over repetitions; `__between_frames_std` columns in `tables/sequence_summary.csv` give the spread across frames.

| sequence | codec | operating_point | n_frames | bpp_total | encode_elapsed_s | decode_elapsed_s | encode_energy_above_idle_j | decode_energy_above_idle_j | pipeline_energy_above_idle_j | encode_peak_rss_kb |
|---|---|---|---|---|---|---|---|---|---|---|
| longdress | gpcc | lossygeom_raht_r04 | 1 | 0.88 | 12.25 | 3.31 | 146.29 | 45.63 | 198.92 | 241502.00 |
| longdress | vpcc | ai_r3 | 1 | 0.59 | 35.52 | 2.90 | 357.23 | 38.22 | 404.21 | 453014.00 |

## 4. Pipeline-stage energy

Methods: **process_window / probe_window = direct measurements** of the selected energy domain; **estimated_differential** and **estimated_time_share = estimates** (see docs/energy_measurement.md).

### 4.1 Direct, per process (median energy above idle, J)

| codec | operating_point | prep.process | enc.process | dec.process | pipeline.total |
|---|---|---|---|---|---|
| gpcc | lossygeom_raht_r04 | 7.48 | 146.29 | 45.63 | 198.92 |
| vpcc | ai_r3 | 7.31 | 357.23 | 38.22 | 404.21 |

Python interpreter start-up per stage (overhead): median 0.038 s, 0.424 J above idle. It is included in prep/eval process energies.

### 4.2 Direct, inside processes (probe windows)

| codec | operating_point | stage | nesting_depth | elapsed_s_median | energy_above_idle_j_median | any_below_resolution |
|---|---|---|---|---|---|---|
| gpcc | lossygeom_raht_r04 | prep.convert | 0.000 | 0.000 | 0.000 | True |
| gpcc | lossygeom_raht_r04 | prep.read_parse | 0.000 | 0.297 | 4.710 | False |
| gpcc | lossygeom_raht_r04 | prep.write | 0.000 | 0.012 | 0.130 | True |
| vpcc | ai_r3 | prep.convert | 0.000 | 0.000 | 0.000 | True |
| vpcc | ai_r3 | prep.read_parse | 0.000 | 0.303 | 4.807 | False |
| vpcc | ai_r3 | prep.write | 0.000 | 0.011 | 0.129 | True |

### 4.3 Estimates

Differential (full minus geometry-only):

_no data_

Time share (codec-reported stage CPU time x process energy):

| codec | operating_point | stage | share | energy_above_idle_j_est |
|---|---|---|---|---|
| gpcc | lossygeom_raht_r04 | dec.est.attribute_time | 0.507 | 23.228 |
| gpcc | lossygeom_raht_r04 | dec.est.geometry_time | 0.178 | 8.114 |
| gpcc | lossygeom_raht_r04 | enc.est.attribute_time | 0.121 | 17.705 |
| gpcc | lossygeom_raht_r04 | enc.est.geometry_time | 0.099 | 14.467 |

## 5. Codec comparison at equal quality

_no data_

BD values are computed only over the shared quality range (never extrapolated). 'BD-energy'/'BD-time' apply the Bjøntegaard procedure to energy/time instead of rate: a project-specific measure, not an MPEG metric.

### Preferred configuration per criterion and quality band

_no data_

## 6. Figures

![stage_energy_breakdown.png](figures/stage_energy_breakdown.png)

## 7. Limitations

- RAPL energy covers the CPU package only (on AMD: an on-die model estimate, no DRAM); storage, display, PSU losses and the rest of the laptop are excluded.
- Stage energies inside the codecs require a probe-patched build; without it only process-level energies (direct) and estimates are available.
- Absolute numbers depend on this machine, compiler, codec versions and configuration files; relative comparisons on the same machine are the defensible output.
