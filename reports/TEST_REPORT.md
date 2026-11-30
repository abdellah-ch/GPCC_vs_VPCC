# Test report

Build/test environment: Linux x86-64, Python 3.13, g++ 13.3 (the Ubuntu 24.04 toolchain), real TMC13 and
TMC2 sources cloned from GitHub at the pinned versions. Not available there: HM (its server is unreachable
from that environment), the 8i dataset, and a readable RAPL counter.

## Result: 59 passed, 0 failed, 1 skipped

`python -m pytest -v -rs tests`, run with the real codec sources and binaries present via environment
variables: `ECOPCC_TMC13_SRC`, `ECOPCC_TMC2_SRC`, `ECOPCC_TMC3`, `ECOPCC_TMC2_ENC`. On your machine the
same tests look in `~/ecopcc/...` automatically.

| Skipped | Why |
|---|---|
| `test_energy.py::test_unreadable_counter_is_reported` | ran as root (root can read any file); runs as a normal user |

## Real-codec verification done in the build environment

| Check | Result |
|---|---|
| TMC13 release-v23.0-rc2 (a3d15c5e) built, original + probe build | OK |
| Full benchmark chains with the real `tmc3` (synthetic data, simulated counter) | 96 + 12 chains, 0 failures |
| Log parsing against real tmc3 output (geometry/attribute bytes and times) | OK |
| TMC13 probe coverage of process time | encoder 91–98 %, decoder 87–97 % |
| Probe overhead (`compare-runs`, original vs probe build, 6 repetitions) | energy and time within noise; +0.6 MB peak RSS |
| `--outputBinaryPly=0` after `-c` gives ASCII output | OK (before `-c` it is overridden by decoder.cfg) |
| TMC13 patch applies to the real source; refuses a wrong source without changing it | OK |
| TMC2 release-v25.0 (d47e6ce8) compiled with `-include cstdint -Wno-changes-meaning` (without the HM library) | OK, all 9 applications |
| TMC2 probe build compiled (same flags) | OK |
| Real `PccAppEncoder` / `PccAppDecoder` accept every option the benchmark uses | OK |
| TMC2 patch applies to the real source, preserves CRLF line endings | OK |

## Verified on your laptop (smoke test, 8 Nov)

- 6/6 chains completed, with every validity check passed.
- G-PCC lossless gave 4.39:1, matching your earlier result.

## Not verified yet (first run on your machine)

- **A full V-PCC run with the probe build.** Use `03_stage_profiling.yaml --max-chains 4` (STEP_BY_STEP Part 3).
- **`scripts/build_probe_codecs.sh` for TMC2.** Its TMC13 part was run in the build environment; the TMC2
  part needs your HM folder.
- **Agreement with the official `pc_error`** (`validate-metrics`).

## Full list

```
test_aggregate_legacy.py::test_describe_and_bootstrap PASSED
test_aggregate_legacy.py::test_aggregation_math PASSED
test_aggregate_legacy.py::test_legacy_import_preserves_and_maps PASSED
test_config.py::test_shipped_configs_are_valid PASSED
test_config.py::test_include_and_override PASSED
test_config.py::test_include_cycle PASSED
test_config.py::test_validation_reports_problems PASSED
test_config.py::test_config_hash_ignores_private_keys PASSED
test_energy.py::test_scope_amd_vs_intel PASSED
test_energy.py::test_unreadable_counter_is_reported SKIPPED (r...)
test_energy.py::test_no_counter_gives_no_domains PASSED
test_energy.py::test_battery_scope PASSED
test_energy.py::test_sampler_handles_wraparound PASSED
test_energy.py::test_window_interpolation_exact_for_constant_power PASSED
test_energy.py::test_short_window_flagged PASSED
test_energy.py::test_idle_and_above_idle PASSED
test_energy.py::test_external_meter_integration PASSED
test_energy.py::test_trace_save_load PASSED
test_energy.py::test_idle_pooling_excludes_contaminated_windows PASSED
test_energy.py::test_busy_cores_measurement PASSED
test_energy.py::test_wrap_risk_flag_when_gap_exceeds_wrap_period PASSED
test_metrics.py::test_identical_is_infinite PASSED
test_metrics.py::test_d1_known_value_and_factor_three PASSED
test_metrics.py::test_d2_ignores_tangential_shift PASSED
test_metrics.py::test_estimated_normals_of_plane PASSED
test_metrics.py::test_colour_offset_known_psnr PASSED
test_metrics.py::test_bt709_white_and_black PASSED
test_metrics.py::test_duplicates_are_averaged PASSED
test_metrics.py::test_exact_match_legacy_method PASSED
test_metrics.py::test_pcerror_parse_and_cmd PASSED
test_pipeline_mock.py::test_validate_env_and_option_check PASSED
test_pipeline_mock.py::test_full_run_store_and_analysis PASSED
test_pipeline_mock.py::test_failure_is_recorded_and_others_continue PASSED
test_pipeline_mock.py::test_store_refuses_to_mix_configs PASSED
test_pipeline_mock.py::test_store_ignores_truncated_line PASSED
test_pipeline_mock.py::test_probe_header_compiles PASSED
test_pipeline_mock.py::test_real_tmc3_accepts_configured_options PASSED
test_pipeline_mock.py::test_real_tmc2_accepts_configured_options PASSED
test_ply.py::test_roundtrip
test_ply.py::test_roundtrip
test_ply.py::test_colour_read_by_name_not_position PASSED
test_ply.py::test_big_endian_and_extra_props PASSED
test_ply.py::test_not_a_ply PASSED
test_ply.py::test_digest_is_order_independent PASSED
test_selection_probe_bd.py::test_explicit_and_ctc PASSED
test_selection_probe_bd.py::test_uniform_includes_ends PASSED
test_selection_probe_bd.py::test_random_is_seeded PASSED
test_selection_probe_bd.py::test_stratified_by_points PASSED
test_selection_probe_bd.py::test_include_ctc_and_errors PASSED
test_selection_probe_bd.py::test_probe_parsing PASSED
test_selection_probe_bd.py::test_bd_rate_known_values PASSED
test_selection_probe_bd.py::test_bd_refuses_to_extrapolate PASSED
test_selection_probe_bd.py::test_bd_energy_non_monotone_cost PASSED
test_updates.py::test_store_reuses_folder_without_measurements PASSED
test_updates.py::test_cli_prints_clean_error_instead_of_traceback PASSED
test_updates.py::test_gpcc_option_order PASSED
test_updates.py::test_probe_scripts_refuse_unknown_sources
test_updates.py::test_probe_scripts_refuse_unknown_sources
test_updates.py::test_tmc13_patch_applies_to_your_source PASSED
test_updates.py::test_tmc2_patch_applies_to_your_source PASSED
SKIPPED [1] tests/test_energy.py:41: root can read anything
```
