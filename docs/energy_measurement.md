# Energy measurement

## 1. What the counters measure (scope)

| Domain (in the CSVs) | Scope | On the Ryzen 5 5625U |
|---|---|---|
| `powercap:package-0` | CPU package / SoC (cores, caches, iGPU, memory controller, I/O on the die) | **available**, AMD RAPL **model estimate** |
| `powercap:package-0/core` | cores | present but **excluded**: on AMD this zone is known to under-report |
| DRAM domain | DRAM | **does not exist on AMD** |
| `hwmon:Esocket0` (amd_energy) | same MSR as the package | only on older kernels (driver removed in 5.13) |
| `battery:BAT0` | **whole laptop**, only while discharging | coarse (the gauge updates every few seconds) |
| `external:meter` | **whole system** at the plug, including PSU losses | needs a power meter |

**Rule used everywhere: CPU-package energy is never called laptop energy.** Every measurement row carries
`energy_domain` and `energy_scope`, and the report states the scope of the domain used in its figures.

### The `intel-rapl` path on an AMD CPU

- The Linux powercap framework was written by Intel. When Google engineers added AMD Zen support to it, they
  reused the existing code paths and file names. So on AMD the counter appears as
  `/sys/class/powercap/intel-rapl/intel-rapl:0/energy_uj`.
- The patches cover Zen 1/2 and Family 19h (Zen 3; the Family 19h MSRs are identical to Family 17h). They were
  queued for Linux 5.11, and Kubuntu 24.04 ships a much newer kernel.
- So the file is legitimate on the 5625U, and it reads `MSR_AMD_PKG_ENERGY_STATUS`.
- **Accuracy.** The TU Dresden study of Zen 2 (Schöne et al., *Energy Efficiency Aspects of the AMD Zen 2
  Architecture*, IEEE CLUSTER 2021, arXiv:2108.00808) found that:
  - the counter updates every 1 ms;
  - it reports significantly lower power than an external measurement;
  - memory-access energy is not fully captured, and there is no DRAM domain.
- Its conclusion was that AMD RAPL readings should be treated as inaccurate for optimising *total* energy.
  Zen 3 mobile parts were not part of that study, so treat its numbers as indicative for your CPU.

**Consequence for this project:**
- AMD RAPL is suitable for *relative* comparisons on the same machine (codec A vs codec B, stage X vs stage
  Y), because both sides are estimated by the same model.
- It is not a ground-truth absolute energy. If the report needs absolute or whole-laptop numbers, add an
  external meter (§5).

`python -m ecopcc detect-energy` checks all of this **on your machine**:
- the counters that exist;
- their readability;
- the measured update period and energy quantum;
- an idle-vs-busy sanity test (package power must rise under a one-core busy loop);
- a written verdict.

## 2. How energy is measured: one mechanism for every stage

```
energy_uj ──(read every 20 ms by a background thread, wrap-around corrected)──► trace: (t, cumulative J)
                                                                                       │
 process start/end (wait4)  ─────────────────────────────────────────────────────────►│ integrate between
 probe markers B/E <stage> <CLOCK_MONOTONIC ns> written by Python stages or codecs ─►│ any two timestamps
 chain start/end (whole pipeline) ───────────────────────────────────────────────────►│
```

- **Interpolation.** The cumulative curve is interpolated linearly at the window boundaries.
- **Boundary uncertainty.** This is half the energy of the sampling interval that straddles each boundary.
- **Flag.** A window is marked `below_resolution` when it is shorter than `min_reliable_window_s`
  (≥ 10 sampling intervals) or contains fewer than 2 samples.
- **Above idle.**
  - `energy_above_idle_j = energy_j − P_idle × t`.
  - `P_idle` is pooled from the idle windows at the start, at the end, and interleaved during the campaign.
  - Its spread becomes part of `energy_uncertainty_j`.
  - Both gross and above-idle energy are kept.

## 3. Which stage is measured how (direct vs estimate)

| Stage | Method | Kind |
|---|---|---|
| Input preparation (read+parse, convert, write) | Python subprocess + probes | **direct** |
| Encoder process, decoder process | process window | **direct** |
| Geometry / attribute / I/O stages *inside* the codec | probe windows in the probe builds (`scripts/build_probe_codecs.sh`; TMC13: 12 stages, TMC2: 17 stages, see `codec_instrumentation.md`) | **direct** |
| Same, without a patched build | `estimated_time_share`: codec-reported stage CPU time × process energy | **estimate** |
| Attribute coding | `estimated_differential`: full − geometry-only runs, bootstrap CI | **estimate** |
| Output-file writing | probe window in a patched decoder; otherwise `dec.output_write_proxy` (rewrites the same decoded cloud) | direct / **proxy** |
| D1, D2, colour PSNR, normals, loading | Python subprocess + probes | **direct** |
| `pc_error` | process window | **direct** |
| Python start-up overhead | `overhead.python_startup` (no-op stage) | **direct** |
| Complete pipeline | `pipeline.total` chain window | **direct** |
| Orchestration gap | `pipeline.total − Σ stages` | derived |

The final results distinguish **codec energy** (encode + decode), **preparation energy**, **evaluation
energy**, and **complete pipeline energy** (`chains_wide.csv`, report §4).

## 4. Critique of the subtraction method (full − geometry-only)

Your log proposes estimating colour coding as full encode minus geometry-only encode. It is implemented, but
only as an **estimate**, for these reasons:

1. **Different programs.** A geometry-only run can skip more than attribute coding: recolouring of the
   reconstructed geometry, attribute-related memory allocation, and part of the bitstream writing. The
   difference attributes all of that to "colour".
2. **Interactions.** Caches, branch predictors, frequency and temperature depend on what ran before. Two
   runs do not share them.
3. **Noise.** The difference of two large values has the variance of both. With about 3 % run-to-run noise
   on a 70 J encode, a colour cost of a few joules can be unresolvable.
4. **What the framework does about it.**
   - It reports the median difference with a bootstrap 95 % CI.
   - It sets `resolved = false` when the CI contains 0.
   - It shows the estimate next to the direct probe value whenever both exist. Their agreement, or
     disagreement, is a result in itself.

Check the actual behaviour of the TMC13 option first:
- Run `tmc3 --help` and confirm that `--disableAttributeCoding` is listed.
- Compare its bitstream sizes with a normal run.
- Run `python -m ecopcc inspect-log` on both logs.

For TMC2, the geometry-only option name is **not verified** (`vpcc.yaml`). `validate-env` refuses to run it
until `PccAppEncoder --help` lists it.

## 5. Whole-system energy

- **Battery gauge.**
  - Unplug the charger, set `energy.include_battery: true` and `energy.preflight.require_ac: false`.
  - Only windows of minutes are meaningful, because the gauge updates slowly.
  - Battery mode changes the CPU power policy. Run it as a **separate session**, never mixed with AC
    sessions.
- **External meter.**
  - Log `timestamp_unix_s,power_w` with any USB-C or wall meter that can log to CSV.
  - Keep the clocks synchronised (NTP).
  - Then run `python -m ecopcc attach-external results/<exp> --meter-csv meter.csv [--offset-s S]`.
  - This adds `whole_system_external` rows for every window, using the same windows as RAPL.
  - Short windows have few meter readings. Use the meter for process and pipeline totals, not for internal
    stages.

## 6. Protocol (what `ecopcc run` does)

1. **Pre-flight.**
   - Requires: governor `performance`, charger connected, ≤ 0.3 busy cores measured over 1 s before each chain (the load average is recorded but not used: it stays near 1 after every long encode), temperature ≤ 80 °C.
   - Records boost, EPP and platform profile.
   - Abort, warn or wait, per `energy.preflight.on_fail`.
   - Re-checked before every chain.
2. Environment fingerprint (`environment.json`): CPU, kernel, codec commits, compiler.
3. Idle window at the start (60 s).
4. Python start-up overhead (no-op stage, N times).
5. One warm-up chain per codec. It is stored, but excluded from statistics.
6. All chains (codec × frame × operating point × variant × repetition) in **seeded random order**, so drift
   does not line up with any factor. A cooldown follows each chain, and a short idle window every N chains.
7. Idle window at the end. The drift between start and end is reported.
8. **Nothing is discarded.**
   - Failures go to `raw/failures.jsonl`, and the campaign continues.
   - Measurements below resolution are kept and flagged.

**Before a campaign:**
- Close browsers, IDEs, sync clients and indexers (Baloo on KDE: `balooctl suspend`).
- Disable automatic updates and keep the lid open.
- Run `scripts/prepare_machine.sh`.

## 7. Stages shorter than the resolution

- The counter updates every ~1 ms and the sampler reads every 20 ms. A stage of 50 ms therefore has an
  uncertainty of the same order as its value.
- Options:
  1. **Batching.** Repeat the stage k times inside one window and divide by k. This is implemented for the
     write proxy (`proxy_repeat`) and the quality stage (`--repeat`). It gives the cost of a *warm* stage
     (caches filled), which differs from a single cold execution; say so.
  2. A smaller `sampling_interval_s` (e.g. 0.005). Reading sysfs more often slightly raises the background
     power. The idle baseline is measured with the same sampler, so this cost is included in idle.
  3. Report the stage as "below resolution" with its uncertainty, and group it with a neighbouring stage. Do
     not publish a precise-looking number.
