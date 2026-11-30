# Step by step: from this ZIP to per-stage energy for G-PCC and V-PCC

Rule for the whole guide: **never build anything while a measurement is running.** Builds load every CPU
core, and the energy counter measures the whole CPU.

---

## Part 0: Replace the project folder (your codecs in `~/ecopcc` are NOT touched)

```bash
mv ~/EcoPCC-Bench ~/EcoPCC-Bench-v1                 # keep the old one (your results are inside)
cd ~ && unzip ~/Downloads/EcoPCC-Bench.zip           # new ~/EcoPCC-Bench
cp -r ~/EcoPCC-Bench-v1/results/* ~/EcoPCC-Bench/results/   # bring your results over
cd ~/EcoPCC-Bench
scripts/install_dependencies.sh                       # new Python environment (a venv cannot be moved)
source .venv/bin/activate                             # in every new terminal
python -m pytest -q                                   # expect "passed"; a few "skipped" is normal
```
The fixes you made by hand are already in the new configs:
- `computeMetrics=0` and `computeChecksum=0` for TMC2;
- `on_fail: wait`;
- ASCII output for G-PCC.

When you have nothing to keep from it, delete `~/EcoPCC-Bench-v1`.

## Part 1: Original codecs (reference builds)

**G-PCC.** Your existing `~/ecopcc/mpeg-pcc-tmc13` build is used as is. Check that the CTC config folders
exist (they are created by `gen-cfg.sh`):
```bash
ls ~/ecopcc/mpeg-pcc-tmc13/cfg/octree-raht/lossy-geom-lossy-attrs/
ls ~/ecopcc/mpeg-pcc-tmc13/cfg/octree-predlift/lossless-geom-lossless-attrs/
```
If a folder is missing:
```bash
cd ~/ecopcc/mpeg-pcc-tmc13/cfg && ../scripts/gen-cfg.sh --octree --raht && ../scripts/gen-cfg.sh --octree --pred-lift
```

**V-PCC.** If `~/ecopcc/mpeg-pcc-tmc2/bin/PccAppEncoder` does not exist yet, build it with the GCC 13 flags:
```bash
cd ~/ecopcc/mpeg-pcc-tmc2 && rm -rf build
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DCMAKE_POLICY_VERSION_MINIMUM=3.5 \
      -DCMAKE_CXX_FLAGS="-include cstdint -Wno-changes-meaning"
cmake --build build -j$(nproc)
```

**Check both:**
```bash
cd ~/EcoPCC-Bench
python -m ecopcc validate-env configs/benchmark.yaml        # must end with "environment OK"
```

## Part 2: Probe builds (the codec copies that report their internal stages)

```bash
scripts/build_probe_codecs.sh          # ~15–25 min; creates ~/ecopcc/*-probes, originals untouched
python -m pytest -q tests/test_updates.py    # also checks both patches against YOUR codec sources
python -m ecopcc validate-env configs/experiments/03_stage_profiling.yaml
```
- The probe-build script must print `TMC13 instrumented: 18 edits` and `TMC2 instrumented: 31 edits`.
- If it prints `anchor found 0 times`, your source is not the pinned version: send me the message.

## Part 3: First probe run (short), then send me the report

```bash
scripts/prepare_machine.sh
python -m ecopcc run configs/experiments/03_stage_profiling.yaml --max-chains 4
```
Open `results/stage_profiling_v1/report.md`:
- **Section 2.** "Share of codec process time covered by probe stages" should be roughly 85–99 % for
  `gpcc/enc`, `gpcc/dec`, `vpcc/enc` and `vpcc/dec`.
- **Section 4.2** should list the stages, for example:
  - G-PCC: `enc.geometry`, `enc.recolour`, `enc.attribute`;
  - V-PCC: `enc.patch_generation`, `enc.packing`, `enc.video_geometry`, `enc.video_attribute`,
    `enc.postprocess`, `dec.video_geometry`, `dec.reconstruction`.

**This is the first real run of the V-PCC probes, so send me that report before going further.**

## Part 4: Prove that the probes do not change the measurement

```bash
python -m ecopcc run configs/experiments/07a_probe_overhead_reference.yaml    # original builds
python -m ecopcc run configs/experiments/07b_probe_overhead_probes.yaml       # probe builds
python -m ecopcc compare-runs results/probe_overhead_reference_v1 results/probe_overhead_probes_v1
```
Energy and time lines should say `within_noise True`. Put this table in your report.

## Part 5: The experiments

| Command | What it gives | Duration (estimate) |
|---|---|---|
| `scripts/run_benchmark.sh configs/benchmark.yaml` | main comparison G-PCC vs V-PCC: 6 frames, all rate points, 5 repetitions (original builds) | ~4–5 h |
| `scripts/run_benchmark.sh configs/experiments/03_stage_profiling.yaml` | **energy of every pipeline stage inside both codecs**, plus the differential estimate, 10 repetitions | ~3–4 h |
| `scripts/run_benchmark.sh configs/experiments/02_gpcc_attribute_coders.yaml` | RAHT / RAHT without prediction / Lifting on several frames (Fig. 20-style) | ~2 h |

- Check the plan first: `python -m ecopcc run <config> --dry-run`.
- Every run can be stopped (Ctrl-C) and resumed with the same command.

**Before each long run:**
- charger plugged in;
- sleep and screen lock disabled;
- browser and editors closed;
- `scripts/prepare_machine.sh`.

## Part 6: Results

Each experiment writes `results/<id>/report.md`, `tables/*.csv` and `figures/*.png|pdf`. To regenerate the
analysis without measuring again:
```bash
python -m ecopcc analyze results/<id>
```

## If something goes wrong

| Message | Meaning / action |
|---|---|
| `pre-flight failed: ... CPU cores busy` | something else uses the CPU; close it (`top -o %CPU` shows what). With `on_fail: wait` the run waits by itself |
| `already holds results of a DIFFERENT configuration` | you changed a config after measuring: use `--new-id` (never delete results) |
| `option(s) not accepted by this binary` | the codec version differs from the one the config expects; send me the message |
| `ERROR: ... need N frames, only M available` | download more frames, or use `strategy: explicit` / `ctc` |
