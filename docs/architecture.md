# Architecture

## Pipeline and measurement boundaries

One **chain** = the whole pipeline for (codec, frame, operating point, variant, repetition):

```
 ┌────────────────────────────── pipeline.total (chain window, direct) ───────────────────────────────┐
 │                                                                                                    │
 │  original PLY (ASCII, dataset)                                                                     │
 │      │                                                                                             │
 │  ┌───▼────────── prep.process (Python subprocess) ─────────┐   identical file for G-PCC and V-PCC  │
 │  │ prep.read_parse │ prep.convert │ prep.write  (probes)   │──► input_XXXX.ply (binary, SHA-256)   │
 │  └─────────────────────────────────────────────────────────┘          │                            │
 │                                                                       │                            │
 │  ┌───────────── enc.process (codec process) ───────────────┐          │                            │
 │  │ [probe-patched build] enc.read_input │ enc.geometry │   │◄─────────┘                            │
 │  │ enc.attribute │ enc.write_bitstream   (+ codec-internal │──► stream.bin (size, SHA-256)         │
 │  │ CPU times from the log -> time-share estimate)          │          │                            │
 │  └─────────────────────────────────────────────────────────┘          │                            │
 │  ┌───────────── dec.process (codec process) ───────────────┐          │                            │
 │  │ dec.read_bitstream │ dec.geometry │ dec.attribute │     │◄─────────┘                            │
 │  │ dec.reconstruction │ dec.write_output                   │──► decoded.ply                        │
 │  └─────────────────────────────────────────────────────────┘          │                            │
 │  ┌───────────── eval.process (Python subprocess) ──────────┐          │                            │
 │  │ eval.load │ eval.normals │ eval.geometry_d1_d2 │        │◄─────────┘                            │
 │  │ eval.attribute │ eval.lossless_check                    │──► D1, D2, Y/U/V PSNR, exactness      │
 │  └─────────────────────────────────────────────────────────┘                                       │
 │  [eval.pc_error (official tool, process)]   [dec.output_write_proxy (optional)]                    │
 └────────────────────────────────────────────────────────────────────────────────────────────────────┘
        ▲ every box is integrated from ONE continuously sampled energy trace (CPU package domain)
```

**Codec energy** = encode + decode. **Preparation**, **evaluation** and the **orchestration gap**
(`pipeline.total − Σ stages`) are reported separately and never mixed into codec energy.

## Code layout

```
src/ecopcc/
  core/        config loading (include/merge/validation), process runner (wait4)
  datasets/    PLY I/O, dataset registry + frame selection, KITTI voxeliser, synthetic data
  codecs/      Codec interface, G-PCC (tmc3), V-PCC (TMC2), option verification against --help
  energy/      backends (powercap/hwmon/battery), detection, sampler, window integration, external meter
  pipeline/    probe protocol, Python stage entry points, the Benchmark runner (chains)
  quality/     D1/D2/colour metrics, pc_error wrapper
  experiments/ result store (resume, no-overwrite), pre-flight checks, environment fingerprint
  analysis/    aggregation, stage-energy estimators, BD metrics, comparisons, figures
  reporting/   Markdown report
  legacy/      import of the original ~/ecopcc results
  timing/ memory/  clock and RSS helpers
codecs/instrumentation/ecopcc_probe.h   C++ stage markers for TMC13/TMC2
tests/         pytest suite + mocks (mock codecs, fake RAPL, mock pc_error)
```

## Data model (results/<experiment_id>/)

| File | Grain | Notes |
|---|---|---|
| `raw/stages.jsonl` | one row per measured window × energy domain | **normalized long table**: `stage`, `stage_group`, `measurement_method`, `elapsed_s`, `cpu_user_s`, `peak_rss_kb`, `energy_domain`, `energy_scope`, `energy_j`, `energy_boundary_unc_j`, `below_resolution`, `t0/t1` (monotonic and unix) |
| `raw/chains.jsonl` | one row per chain | sizes, SHA-256s, points, quality (`own_*`, `pcerror_*`), codec log values, machine state, status |
| `raw/idle.jsonl` | one row per idle window | power and spread per domain |
| `raw/failures.jsonl` | one row per failure | error and traceback |
| `tables/stages_long.csv` | = stages + idle correction | `energy_above_idle_j`, `energy_uncertainty_j`, `idle_power_w` |
| `tables/chains_wide.csv` | one row per chain | the flat schema: codec, codec_version, dataset, sequence, frame_id, original_points, operating_point, geometry/attribute/total bytes, bpp, compression_ratio, qualities, `<stage>_elapsed_s / _energy_j / _energy_above_idle_j / _peak_rss_kb`, codec/pipeline totals, orchestration gap |
| `tables/frame_summary.csv` | codec × frame × op | median over repetitions (+ mean/std/CI/min/max/CV), `chain_ids` |
| `tables/sequence_summary.csv` | codec × sequence × op | mean over frames of per-frame medians + between-frame std/min/max |
| `tables/stage_summary.csv` | per stage | statistics per stage/method/domain |
| `tables/estimate_*.csv`, `probe_breakdown.csv` | stage estimates | labelled method |
| `tables/bd_metrics.csv`, `preference_table.csv` | comparisons | shared range only |

Why long + wide: stages differ by codec (TMC2 has packing/video stages, TMC13 has octree/RAHT), and the
number of probes depends on the build, so a fixed set of columns would either lose information or be mostly
empty. The long table keeps everything. The wide table is a convenient view for the questions you will ask
most often.
