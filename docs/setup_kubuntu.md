# Setup on Kubuntu 24.04 (HP ProBook 445 G9, Ryzen 5 5625U)

Everything below runs in a terminal (Konsole). Commands are copy-paste ready. `~/EcoPCC-Bench` is where you
extract the ZIP; your existing work stays in `~/ecopcc` and is never modified.

## 1. Extract and install

```bash
cd ~ && unzip EcoPCC-Bench.zip          # creates ~/EcoPCC-Bench
cd ~/EcoPCC-Bench
scripts/install_dependencies.sh          # apt packages (sudo) + .venv with numpy/scipy/pandas/matplotlib/pyyaml/pytest
source .venv/bin/activate                # do this in every new terminal
python -m pytest -q                      # the test suite: should end with "passed" (real-codec tests are skipped until step 3)
```

## 2. Energy counters

```bash
scripts/setup_energy_permissions.sh      # chmod a+r on energy_uj (until reboot; --persist for every boot)
python -m ecopcc detect-energy
```

Expected on your machine:
- a `powercap:package-0` domain, scope `cpu_package`, reliability `estimate` (AMD model);
- an update period of about 1 ms;
- package power that rises under the busy loop.

If no zone exists, run `sudo modprobe intel_rapl_msr` (the module name is historical; it handles AMD too).
Keep the generated `results/energy_detect.json` with your report.

## 3. Codecs

```bash
scripts/build_codecs.sh --with-pcerror   # reuses ~/ecopcc/mpeg-pcc-tmc13, builds TMC2 release-v25.0 and pc_error
```

- **TMC2 needs network while building**: its CMake downloads HM. The script adds the two GCC 13 flags TMC2 needs (`-include cstdint -Wno-changes-meaning`).
- For per-stage energy inside the codecs, then run `scripts/build_probe_codecs.sh` (see `docs/STEP_BY_STEP.md`).
- If the tag `release-v25.0` does not exist, the script lists the available ones; re-run with
  `--tmc2 <tag>`.
- At the end the script lists `cfg/condition/`. Put the lossless condition file name into `configs/vpcc.yaml`
  if you want V-PCC lossless.

Then check that every option and configuration file is accepted:
```bash
python -m ecopcc validate-env configs/experiments/01_smoke_one_frame.yaml
```

## 4. Data

Your frame `~/ecopcc/data/longdress_vox10_1300.ply` is already mapped. Add the Soldier frames you downloaded
(and more Longdress frames) under `~/ecopcc/data/8iVFBv2/<sequence>/Ply/` (see `docs/datasets.md`):
```bash
python -m ecopcc select-frames configs/benchmark.yaml
```

## 5. Bring your existing results in

```bash
scripts/import_legacy.sh                 # copies ~/ecopcc/{scripts,results,env.txt} -> results/legacy (originals untouched)
```

## 6. Run

```bash
scripts/prepare_machine.sh               # performance governor, indexer off; charger connected
python -m ecopcc run configs/experiments/01_smoke_one_frame.yaml
python -m ecopcc run configs/benchmark.yaml --dry-run      # see the number of chains before committing
scripts/run_benchmark.sh configs/benchmark.yaml            # resumable: Ctrl-C and re-run continues
```

Results are written to `results/<experiment_id>/` (`report.md`, `tables/`, `figures/`).
