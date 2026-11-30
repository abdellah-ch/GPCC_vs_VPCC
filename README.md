# EcoPCC-Bench: quality, rate, time, memory and energy benchmark of G-PCC and V-PCC

Master's project S2 (*compromis qualité–débit–temps–énergie des codecs PCC*). The benchmark compares MPEG
**G-PCC (TMC13)** and **V-PCC (TMC2)** on identical point-cloud frames from several sequences. For each
run it measures:
- rate and geometry/colour quality;
- encode and decode time;
- peak memory;
- **energy for every stage of the pipeline**: input preparation, encoding, decoding, quality evaluation, and
  the whole pipeline.

> **Research question.** Does the codec with the best rate–quality trade-off remain the most efficient once
> time and energy are counted, and does this depend on the content and the operating point?

> **Updating from the first version, or starting the per-stage energy work? Follow `docs/STEP_BY_STEP.md`.**

## Quick start

```bash
scripts/install_dependencies.sh && source .venv/bin/activate   # Kubuntu/Ubuntu 24.04
python -m pytest -q                                            # test suite
scripts/selftest.sh                                            # end-to-end run on synthetic data + mock codecs
scripts/setup_energy_permissions.sh && python -m ecopcc detect-energy
scripts/build_codecs.sh --with-pcerror                         # TMC13 (reused from ~/ecopcc), TMC2 (GCC 13 flags), pc_error
scripts/build_probe_codecs.sh                                  # probe copies of TMC13/TMC2 for per-stage energy
python -m ecopcc validate-env configs/experiments/01_smoke_one_frame.yaml
python -m ecopcc run configs/experiments/01_smoke_one_frame.yaml
scripts/run_benchmark.sh configs/benchmark.yaml                # the minimum viable experiment (resumable)
```

Results go to `results/<experiment_id>/`: `report.md`, `tables/*.csv`, `figures/*.png|pdf`, plus the raw
JSONL files that everything is regenerated from.

## Commands (`python -m ecopcc ...`)

| Command | Purpose |
|---|---|
| `detect-energy` | energy counters on this machine: scope, readability, update period, sanity check, verdict |
| `validate-config CONFIG` / `validate-env CONFIG` | YAML check / datasets, binaries, cfg files, **every codec option checked against `--help`** |
| `select-frames CONFIG` | the frames an experiment will use (and SHA-256 manifest) |
| `run CONFIG [--dry-run] [--resume] [--new-id] [--max-chains N]` | the benchmark |
| `analyze RESULT_DIR` | tables, figures, report |
| `compare-runs DIR_A DIR_B` | compare two experiments with identical settings (e.g. original vs probe builds): within noise or not |
| `validate-metrics --ref A --dec B --pc-error PATH` | own D1/D2/colour PSNR vs the official MPEG `pc_error` |
| `inspect-log LOG` | find size/time lines in a codec log (to configure log patterns) |
| `attach-external RESULT_DIR --meter-csv M` | add whole-system energy from an external power meter |
| `import-legacy` | copy and convert the original `~/ecopcc` results (originals untouched) |
| `make-synthetic` | small synthetic dataset |

## Where to read next

| Document | Content |
|---|---|
| `docs/current_state_assessment.md` | what was valid in the existing G-PCC work, what needed verification, what changed and why |
| `docs/architecture.md` | pipeline diagram with measurement boundaries; data model |
| `docs/methodology.md` | fair comparison, experiments (minimum viable vs extended), frames, statistics |
| `docs/energy_measurement.md` | **AMD RAPL on the Ryzen 5 5625U**, scopes, direct vs estimated stages, protocol |
| `docs/metrics.md` | which metrics are comparable across codecs; validating against `pc_error` |
| `docs/datasets.md` | dataset/sequence/frame, downloads (no 80 GB needed), adding datasets, LiDAR |
| `docs/STEP_BY_STEP.md` | **the commands to run, in order** |
| `docs/codec_instrumentation.md` | probe patches for direct stage energy inside TMC13/TMC2, and what the codec sources revealed |
| `docs/paper_vs_project.md` | what Graziosi et al. did vs your work vs this framework; version effects |
| `docs/setup_kubuntu.md`, `docs/reproduction.md` | installation and exact commands |
| `reports/technical_report.md` | methodology and limitations, in report form |
| `reports/sample_synthetic/` | example output of the self-test (**synthetic, mock codecs: not results**) |

## Status of verification

| Item | Status |
|---|---|
| Framework (config, I/O, metrics, energy integration, sampler, wrap-around, store/resume, failures, analysis, BD, report, legacy import) | **tested** (pytest; see `reports/TEST_REPORT.md`) |
| Whole pipeline end-to-end | **tested with mock codecs** and a simulated counter |
| C++ probe header | **compiled and run** (g++, with nesting and threads) |
| TMC13 release-v23.0-rc2 (original + probe build) | **built and run end to end here** (synthetic data); probe overhead within noise, 91–98 % coverage |
| TMC2 release-v25.0 (original + probe build) | **compiled here with the GCC 13 flags** (without HM, which cannot be downloaded here); options checked against the real `--help`; first full run is on your machine |
| TMC2 log patterns, `--noAttributes`, `--computeMetrics`, lossless cfg name | **verified in the TMC2 sources** |
| Real experiments on the 8i data | **run on your machine** (smoke test done: 6/6 chains, all validity checks passed) |
| RAPL on the Ryzen 5 5625U | **verified on your machine** (`powercap:package-0`, idle ≈ 5 W) |

## License

The EcoPCC-Bench code is under the MIT license (`LICENSE`). TMC13, TMC2, HM and mpeg-pcc-dmetric are
separate projects under their own licences and are not included.
