"""Command-line interface:  python -m ecopcc <command> ...   (or `ecopcc` once installed)

  validate-config  CONFIG                 check the YAML (no filesystem access)
  validate-env     CONFIG                 binaries, cfg files, datasets, options vs --help, energy
  detect-energy    [--config C] [--quick] which energy counters exist on this machine, scope, resolution
  select-frames    CONFIG                 show (and save) the frames an experiment will use
  run              CONFIG [--dry-run] [--resume] [--new-id] [--max-chains N]
  analyze          RESULT_DIR             tables + figures + report.md
  compare-runs     DIR_A DIR_B            e.g. original vs probe builds: differences and whether within noise
  validate-metrics --ref A --dec B        own metrics vs official pc_error on one pair of clouds
  inspect-log      LOG                    lines with sizes/times, to write log_patterns
  attach-external  RESULT_DIR --meter-csv M [--offset-s S]
  import-legacy    [--ecopcc-dir ~/ecopcc] [--out results/legacy]
  make-synthetic   [--out data/synthetic]  small synthetic dataset for tests/demos
"""
from __future__ import annotations

import argparse
import json
import os
import sys

from .core.config import ConfigError, PROJECT_ROOT, expand_path, load_config, validate_benchmark


def _load(path):
    cfg = load_config(path)
    probs = validate_benchmark(cfg)
    if probs:
        raise ConfigError(probs)
    return cfg


def cmd_validate_config(a):
    cfg = load_config(a.config)
    probs = validate_benchmark(cfg)
    print("configuration OK" if not probs else "\n".join("ERROR: " + p for p in probs))
    return 1 if probs else 0


def cmd_validate_env(a):
    from .pipeline.runner import validate_environment
    cfg = _load(a.config)
    rep = validate_environment(cfg, verify_options=not a.no_options)
    print(f"frames: {len(rep['frames'])} -> {', '.join(rep['frames'][:12])}{' ...' if len(rep['frames']) > 12 else ''}")
    for k, v in rep["codecs"].items():
        print(f"{k}: version {v.get('version')}")
    for w in rep["warnings"]:
        print("WARNING:", w)
    for e in rep["errors"]:
        print("ERROR:  ", e)
    print("environment OK" if not rep["errors"] else f"{len(rep['errors'])} error(s)")
    return 1 if rep["errors"] else 0


def cmd_detect_energy(a):
    from .energy.detect import detect, save_report
    ecfg = load_config(a.config).get("energy", {}) if a.config else {}
    rep = detect(ecfg, quick=a.quick)
    print(f"CPU: {rep['cpu_model']} ({rep['cpu_vendor']}), kernel {rep['kernel']}, AC online: {rep['ac_online']}, "
          f"battery: {rep['battery_status']}")
    for d in rep["domains"]:
        line = f"  {d['key']:<32} scope={d['scope']:<22} reliability={d['reliability']:<10} readable={d['readable']}"
        if d.get("update_period_s"):
            line += f" update~{d['update_period_s'] * 1e3:.2f} ms quantum={d['quantum_j'] * 1e6:.1f} uJ"
        if d.get("sanity"):
            s = d["sanity"]
            line += f" idle={s['idle_w']:.2f} W busy1core={s['busy_1core_w']:.2f} W"
        print(line)
        if d["problem"]:
            print("      problem:", d["problem"])
    if rep.get("perf"):
        print("perf:", rep["perf"])
    print("\nVERDICT:")
    for v in rep["verdict"]:
        print(" -", v)
    out = a.out or os.path.join(PROJECT_ROOT, "results", "energy_detect.json")
    save_report(rep, out)
    print(f"\nsaved {out}")
    return 0


def cmd_select_frames(a):
    from .datasets.registry import check_frames, select_all, write_manifest
    cfg = _load(a.config)
    fr = select_all(cfg)
    for f in fr:
        print(f"{f.dataset:<10} {f.frame_id:<22} {f.path}  {'OK' if os.path.exists(f.path) else 'MISSING'}")
    if a.out:
        write_manifest(fr, a.out, with_hash=not a.no_hash)
        print("manifest:", a.out)
    return 1 if check_frames(fr) else 0


def cmd_run(a):
    from .experiments.store import ResultStore
    from .pipeline.runner import Benchmark, validate_environment
    cfg = _load(a.config)
    if not a.dry_run and not a.skip_validation:
        rep = validate_environment(cfg)
        for w in rep["warnings"]:
            print("WARNING:", w)
        if rep["errors"]:
            for e in rep["errors"]:
                print("ERROR:", e)
            print("fix the errors above (or use --skip-validation at your own risk)")
            return 1
    results = expand_path(a.results or cfg.get("results_dir", os.path.join(PROJECT_ROOT, "results")))
    if a.dry_run:
        class _Dry:  # no store needed
            def path(self, *p):
                return "/tmp/ecopcc_dry"
        Benchmark(cfg, _Dry()).run(dry_run=True)
        return 0
    store = ResultStore(results, cfg, resume=a.resume, new_id=a.new_id)
    print("results ->", store.dir)
    Benchmark(cfg, store).run(max_chains=a.max_chains)
    if not a.no_analyze:
        return cmd_analyze(argparse.Namespace(result_dir=store.dir))
    return 0


def cmd_analyze(a):
    from .analysis.aggregate import analyze
    from .analysis.plots import all_figures
    from .reporting.report import write_report
    res = analyze(a.result_dir)
    figs = all_figures(res, os.path.join(a.result_dir, "figures"))
    rp = write_report(a.result_dir, res, figs)
    from .analysis.sweep import analyze_sweep, markdown
    sres = analyze_sweep(a.result_dir)
    if sres:
        with open(rp, "a") as f:
            f.write("\n" + markdown(sres) + "\n")
        figs = list(figs) + sres["figures"]
    print(f"tables -> {os.path.join(a.result_dir, 'tables')}\nfigures -> {len(figs)} files\nreport -> {rp}")
    return 0


def cmd_sweep_combine(a):
    from .analysis.sweep import write_combined_config
    out = a.out or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "configs", "experiments",
                                "10_vpcc_combined.yaml")
    out = os.path.abspath(out)
    path, picked = write_combined_config(a.result_dir, out, a.repetitions, include_partly=not a.strict)
    print("combined test written to", path)
    for p in picked:
        print(f"  {p['parameter']} = {p['value']}  (alone: {p['energy_saved_pct']} % energy saved)")
    rel = os.path.relpath(path)
    print("run it with: scripts/run_benchmark.sh", path if rel.startswith("..") else rel)
    return 0


def cmd_compare_runs(a):
    from .analysis.compare_runs import write
    df = write(a.dir_a, a.dir_b, a.out)
    if df.empty:
        print("nothing to compare (no common codec/operating point with data)")
        return 1
    pd_opts = df[["codec", "operating_point", "quantity", "median_A", "median_B", "diff_pct", "ci95_lo", "ci95_hi",
                  "within_noise"]]
    print(pd_opts.to_string(index=False, float_format=lambda v: f"{v:.3f}"))
    return 0


def cmd_validate_metrics(a):
    from .core.proc import run_capture
    from .datasets.ply import read_ply
    from .quality import metrics as M, pcerror
    A, B = read_ply(a.ref), read_ply(a.dec)
    nA = read_ply(a.normals).normals if a.normals else None
    own = M.geometry_metrics(A, B, a.peak, normals_A=nA, want_d2=True)
    own.update(M.attribute_metrics(A, B, "rgb"))
    if A.rgb is not None and B.rgb is not None:
        own.update(M.y_psnr_exact_match(A, B))
    rows = {k: [own.get(k), None] for k in ("d1_psnr", "d2_psnr", "y_psnr", "u_psnr", "v_psnr")}
    if a.pc_error:
        cmd = pcerror.build_cmd(expand_path(a.pc_error), a.ref, a.dec, a.peak, A.rgb is not None, a.normals, 1)
        rc, out = run_capture(cmd, timeout_s=3600)
        pe = pcerror.parse_output(out)
        for k in rows:
            rows[k][1] = pe.get(k)
        if a.show_output:
            print(out)
    print(f"{'metric':<10} {'ecopcc':>12} {'pc_error':>12} {'diff':>8}")
    for k, (o, p) in rows.items():
        d = (o - p) if (o is not None and p is not None) else None
        fmt = lambda v: "-" if v is None else f"{v:12.4f}"
        print(f"{k:<10} {fmt(o)} {fmt(p)} {('' if d is None else f'{d:8.3f}')}")
    print(f"\nexact-position Y-PSNR (legacy y_psnr.py method): {own.get('y_psnr_exact')} "
          f"(matched fraction {own.get('exact_match_fraction')})")
    print("Tip: a D1 difference of exactly 4.77 dB means one tool omits the factor 3 in 10*log10(3*peak^2/MSE).")
    return 0


def cmd_inspect_log(a):
    import re
    for ln, line in enumerate(open(a.log, errors="replace"), 1):
        if re.search(r"(?i)(size|bytes|time|bits|memory)", line) and re.search(r"\d", line):
            print(f"{ln:6d}: {line.rstrip()}")
    return 0


def cmd_attach_external(a):
    import pandas as pd
    from .energy.external import integrate_power, load_meter_csv
    from .experiments.store import _clean
    t, p = load_meter_csv(a.meter_csv)
    raw = os.path.join(a.result_dir, "raw", "stages.jsonl")
    rows = [json.loads(x) for x in open(raw) if x.strip()]
    seen, out = set(), []
    for r in rows:
        key = (r.get("chain_id"), r.get("stage"), r.get("t0_mono_ns"))
        if key in seen or r.get("t0_unix_s") is None or r.get("energy_domain") == "external:meter":
            continue
        seen.add(key)
        e, n = integrate_power(t, p, r["t0_unix_s"] + a.offset_s, r["t1_unix_s"] + a.offset_s)
        nr = dict(r)
        nr.update({"energy_domain": "external:meter", "energy_scope": "whole_system_external",
                   "energy_reliability": "ok" if n >= 2 else "coarse", "energy_j": e, "energy_boundary_unc_j": None,
                   "trace_samples": n, "below_resolution": n < 2,
                   "measurement_notes": f"external meter {os.path.basename(a.meter_csv)}, offset {a.offset_s}s"})
        out.append(nr)
    with open(raw, "a") as f:
        for r in out:
            f.write(json.dumps(_clean(r)) + "\n")
    print(f"added {len(out)} whole-system rows; set energy.primary_domain: external:meter to plot them")
    return 0


def cmd_import_legacy(a):
    from .legacy.import_legacy import import_legacy
    rep = import_legacy(a.ecopcc_dir, expand_path(a.out))
    print(json.dumps(rep, indent=2))
    return 0


def cmd_make_synthetic(a):
    from .datasets.synthetic import make_dataset
    paths = make_dataset(expand_path(a.out), n_frames=a.frames, points=a.points)
    print(f"wrote {len(paths)} frames to {a.out}")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(prog="ecopcc", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("validate-config"); p.add_argument("config"); p.set_defaults(fn=cmd_validate_config)
    p = sub.add_parser("validate-env"); p.add_argument("config"); p.add_argument("--no-options", action="store_true")
    p.set_defaults(fn=cmd_validate_env)
    p = sub.add_parser("detect-energy"); p.add_argument("--config"); p.add_argument("--quick", action="store_true")
    p.add_argument("--out"); p.set_defaults(fn=cmd_detect_energy)
    p = sub.add_parser("select-frames"); p.add_argument("config"); p.add_argument("--out")
    p.add_argument("--no-hash", action="store_true"); p.set_defaults(fn=cmd_select_frames)
    p = sub.add_parser("run"); p.add_argument("config"); p.add_argument("--dry-run", action="store_true")
    p.add_argument("--resume", action="store_true"); p.add_argument("--new-id", action="store_true")
    p.add_argument("--max-chains", type=int); p.add_argument("--results")
    p.add_argument("--skip-validation", action="store_true"); p.add_argument("--no-analyze", action="store_true")
    p.set_defaults(fn=cmd_run)
    p = sub.add_parser("analyze"); p.add_argument("result_dir"); p.set_defaults(fn=cmd_analyze)
    p = sub.add_parser("sweep-combine", help="write the combined-test experiment from a finished parameter sweep")
    p.add_argument("result_dir"); p.add_argument("--out"); p.add_argument("--repetitions", type=int, default=5)
    p.add_argument("--strict", action="store_true", help="only parameters significant on every sequence")
    p.set_defaults(fn=cmd_sweep_combine)
    p = sub.add_parser("compare-runs", help="compare two experiments with identical settings (A = reference, B = test)")
    p.add_argument("dir_a"); p.add_argument("dir_b"); p.add_argument("--out"); p.set_defaults(fn=cmd_compare_runs)
    p = sub.add_parser("validate-metrics"); p.add_argument("--ref", required=True); p.add_argument("--dec", required=True)
    p.add_argument("--pc-error"); p.add_argument("--peak", type=float, default=1023.0); p.add_argument("--normals")
    p.add_argument("--show-output", action="store_true"); p.set_defaults(fn=cmd_validate_metrics)
    p = sub.add_parser("inspect-log"); p.add_argument("log"); p.set_defaults(fn=cmd_inspect_log)
    p = sub.add_parser("attach-external"); p.add_argument("result_dir"); p.add_argument("--meter-csv", required=True)
    p.add_argument("--offset-s", type=float, default=0.0); p.set_defaults(fn=cmd_attach_external)
    p = sub.add_parser("import-legacy"); p.add_argument("--ecopcc-dir", default="~/ecopcc")
    p.add_argument("--out", default="${ECOPCC_HOME}/results/legacy"); p.set_defaults(fn=cmd_import_legacy)
    p = sub.add_parser("make-synthetic"); p.add_argument("--out", default="${ECOPCC_HOME}/data/synthetic")
    p.add_argument("--frames", type=int, default=4); p.add_argument("--points", type=int, default=20000)
    p.set_defaults(fn=cmd_make_synthetic)
    a = ap.parse_args(argv)
    from .datasets.registry import DatasetError
    from .experiments.store import StoreError
    try:
        return a.fn(a)
    except ConfigError as e:
        print(e, file=sys.stderr)
        return 2
    except (DatasetError, StoreError, FileNotFoundError, RuntimeError) as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        print("\ninterrupted - finished chains are saved; re-run the same command to resume", file=sys.stderr)
        return 130


if __name__ == "__main__":
    sys.exit(main())
