# V-PCC parameter sweep and sub-step energy (experiments 09 and 10)

Goal: find which V-PCC parameters reduce the encoding energy the most without noticeably hurting
quality, and which sub-steps of the encoder use that energy.

## 1. Build the fine-probe encoder (once, ~10 min)

```bash
cd ~/EcoPCC-Bench
scripts/build_probe_codecs.sh --only tmc2 --fine
```

This adds nested probes inside the three largest stages of your existing probe copy
(`~/ecopcc/mpeg-pcc-tmc2-probes`; the original TMC2 is not touched):

| stage | sub-steps |
|---|---|
| `enc.patch_generation` | `voxelize` · `normals` (k-d tree + normal estimation) · `initial_segmentation` · `refine_segmentation` · `apply_voxels` · `patch_segmentation` → (`adjacency`, `patch_extraction`) |
| `enc.video_geometry`, `enc.video_attribute`, `enc.video_occupancy` | `convert_in` (colour / format conversion) · `hevc` → (`hm.mode_decision`, `hm.loop_filter`, `hm.sao`, `hm.entropy_coding`) · `convert_out` |

Small stages (packing, occupancy map, ...) are not split. The analysis checks that the sub-steps add
up to their stage and reports the remainder as "(other)" (table `substep_closure.csv`). The `hm.*`
probes are placed inside the HM library that TMC2 builds; if a call is not found there, the build
says so and only the `hevc` total is reported.

## 2. Run the sweep (~10-12 h, can be stopped and resumed)

```bash
PYTHONPATH=src python3 -m ecopcc validate-env configs/experiments/09_vpcc_sweep.yaml
scripts/run_benchmark.sh configs/experiments/09_vpcc_sweep.yaml
```

18 parameters, one at a time around CTC r3, 2-8 values each (as many as the valid range allows),
2 sequences, 3 repetitions: 474 runs. The parameters, values and valid ranges are listed at the top
of the config file. Limits used to call a setting acceptable are in `sweep_analysis`
(default: quality drop <= 1 dB on D1, D2 and Y; size <= +5 %); change them and re-run only
`python -m ecopcc analyze results/vpcc_sweep_v1`.

To reduce the energy spread of the long V-PCC runs (about ±20 % before), keep the charger plugged,
close other programs and, if you can, fix the CPU frequency for the night:
`echo 0 | sudo tee /sys/devices/system/cpu/cpufreq/boost` (set back to 1 afterwards).

## 3. Outputs (results/vpcc_sweep_v1)

| file | content |
|---|---|
| `tables/sweep_all_runs.csv` | **every run**: setting, value, repetition, energy (encode, decode, codec, pipeline), times, memory, bytes, bpp, D1/D2/Y, and the energy (`E:`) and time (`T:`) of every stage and sub-step |
| `tables/sweep_points.csv` | per sequence and setting: median, quartiles, min, max, n |
| `tables/sweep_deltas.csv` | change against the base, noise check, within limits or not |
| `tables/sweep_ranking.csv` | best acceptable value per parameter, energy saved, quality cost, J per dB |
| `tables/substep_closure.csv` | do the sub-steps add up to their stage? |
| `figures/sweep_vpcc_<parameter>.png` | energy · quality · size against the value, error bars = min-max of repeats |
| `figures/sweep_vpcc_energy_vs_quality.png` | every setting as a point, base marked |
| `figures/sweep_vpcc_ranking.png` | parameters ranked by energy saved within the limits, and J saved per dB lost |
| `figures/sweep_vpcc_stages_best.png` | stacked stage energy: base vs best value of the top parameters |
| `figures/substeps_vpcc_base.png` | each large stage split into its sub-steps |

"Significant" means the min-max range of the repetitions does not overlap with the base's on every
sequence; savings smaller than the spread are reported but not recommended.

## 4. Combined test (~1.5 h)

```bash
PYTHONPATH=src python3 -m ecopcc sweep-combine results/vpcc_sweep_v1
scripts/run_benchmark.sh configs/experiments/10_vpcc_combined.yaml
```

`sweep-combine` takes the best acceptable value of every parameter whose saving is beyond the spread
(on at least one sequence and >= 3 %; `--strict`: on every sequence) and writes a config that
measures, in the same run: the base, each value alone, and all of them together (5 repetitions).
Its report ends with **Conclusion: recommended settings** (also `tables/recommendations.csv`):
energy saved, encode time, worst quality change, size change, significance, within limits, and the
comparison of the combined saving with the sum of the single savings.

## 5. G-PCC later

The same analysis works for G-PCC: give each G-PCC operating point a `sweeps:` entry (base point
lists every parameter) and use `cfg_edits` to change encoder.cfg values.
