# Reproduction guide (exact commands)

## 0. Reference machine record

Each campaign stores `environment.json`, which records:
- CPU, kernel, governor, boost, EPP;
- AC/battery state and the codec git commits;
- compiler, Python, numpy and scipy versions.

It also stores `energy_detect.json` (from `detect-energy`), `config_used.yaml` + `config_hash.txt`, and
`frames_manifest.json` (input SHA-256s). These four files define the experiment.

## 1. From a clean Kubuntu 24.04

```bash
unzip EcoPCC-Bench.zip && cd EcoPCC-Bench
scripts/install_dependencies.sh && source .venv/bin/activate
python -m pytest -q
scripts/selftest.sh                                   # synthetic end-to-end run, ~5 min
scripts/setup_energy_permissions.sh
python -m ecopcc detect-energy
scripts/build_codecs.sh --with-pcerror                # TMC13 release-v23.0-rc2, TMC2 release-v25.0, dmetric
python -m ecopcc validate-env configs/benchmark.yaml
```

## 2. Metric validation (once)

```bash
# decode one stream with your existing pipeline, then:
python -m ecopcc validate-metrics --ref ~/ecopcc/data/longdress_vox10_1300.ply \
       --dec <decoded.ply> --pc-error external/bin/pc_error --show-output
python ~/ecopcc/scripts/d1.py <same pair>             # compare with your own script
```

## 3. Campaign

```bash
scripts/prepare_machine.sh
python -m ecopcc run configs/experiments/01_smoke_one_frame.yaml
scripts/run_benchmark.sh configs/benchmark.yaml
scripts/run_benchmark.sh configs/experiments/02_gpcc_attribute_coders.yaml
scripts/run_benchmark.sh configs/experiments/03_stage_profiling.yaml
```

## 4. Analysis only (regenerates every table and figure from the raw JSONL)

```bash
python -m ecopcc analyze results/mve_8i_intra_v1
```

## 5. Rules that keep results reproducible

- Never edit a config after its experiment has produced results. The store refuses to mix configs; use a new
  `experiment.id` (or `--new-id`).
- Never delete raw files. Failures and below-resolution windows stay in the data.
- Report the codec commits, the energy domain and scope, and the machine state from `environment.json`.
- Results from different machines or codec versions are separate experiments.
