"""The benchmark orchestrator.

One CHAIN = the complete pipeline for (codec, frame, operating point, variant, repetition):

  prep (Python subprocess)  -> encode (codec process) -> decode (codec process)
  -> quality (Python subprocess) [-> pc_error (process)] [-> output-write proxy]

The energy counter is sampled continuously in a background thread. Every
process window, every probe window inside a process (Python stages, or a codec
patched with ecopcc_probe.h) and the whole chain are integrated from the same
trace, so stage energies and the pipeline total are measured consistently and
their sum can be checked against the total.
"""
from __future__ import annotations

import glob
import os
import random
import shutil
import sys
import time
import traceback

from ..codecs.options import unknown_options
from ..codecs.registry import make_codec
from ..core.config import PROJECT_ROOT, expand_path
from ..core.proc import ProcResult, run_process
from ..datasets.ply import count_points, sha256_file
from ..datasets.registry import FrameRef, check_frames, frame_path, select_all, seq_spec, write_manifest
from ..energy.backends import select_domains
from ..energy.integrate import idle_from_trace, window_energy
from ..energy.sampler import Sampler
from ..experiments import environment, preflight
from ..experiments.store import ResultStore
from ..quality import pcerror
from .probe import parse_probe_file

STAGE_PY = [sys.executable, "-m", "ecopcc.pipeline.stages"]


def _env_pythonpath() -> dict:
    src = str(PROJECT_ROOT / "src")
    pp = os.environ.get("PYTHONPATH", "")
    return {"PYTHONPATH": src + (os.pathsep + pp if pp else "")}


# ============================================================================ validation
def validate_environment(cfg: dict, verify_options: bool = True) -> dict:
    """Everything that can be checked without running a measurement."""
    rep = {"errors": [], "warnings": [], "frames": [], "codecs": {}}
    try:
        frames = select_all(cfg)
    except Exception as e:  # noqa: BLE001
        rep["errors"].append(f"frame selection failed: {e}")
        return rep
    rep["frames"] = [f.frame_id for f in frames]
    rep["errors"] += check_frames(frames)
    for ck in cfg["experiment"]["codecs"]:
        codec = make_codec(ck, cfg)
        info = {"binaries": {}, "unknown_options": {}, "missing_files": []}
        for b in codec.binaries():
            ok = os.path.isfile(b) and os.access(b, os.X_OK)
            info["binaries"][b] = ok
            if not ok:
                rep["errors"].append(f"{ck}: executable not found: {b} (scripts/build_codecs.sh)")
        info["version"] = codec.version()
        for f in frames:
            app, why = codec.applicable(f)
            if not app:
                rep["warnings"].append(f"{ck}/{f.frame_id}: skipped - {why}")
                continue
            seq = seq_spec(cfg, f.dataset, f.sequence)
            for op_name, op in codec.operating_points().items():
                try:
                    for p in codec.required_files(f, seq, op_name, op):
                        if not os.path.exists(p) and p not in info["missing_files"]:
                            info["missing_files"].append(p)
                    if verify_options and all(info["binaries"].values()):
                        for var in codec.variants():
                            wd = "/tmp/ecopcc_validate"
                            os.makedirs(wd, exist_ok=True)
                            e = codec.encode_plan(f, seq, op_name, op, "/tmp/x.ply", wd, var)
                            d = codec.decode_plan(f, seq, op_name, op, e.bitstream, wd, var)
                            for cmd in (e.cmd, d.cmd):
                                bad = unknown_options(cmd[0], cmd)
                                if bad:
                                    info["unknown_options"][f"{op_name}/{var}/{os.path.basename(cmd[0])}"] = bad
                except Exception as ex:  # noqa: BLE001
                    rep["errors"].append(f"{ck}/{op_name}: {ex}")
        for p in info["missing_files"]:
            rep["errors"].append(f"{ck}: missing configuration file {p}")
        for k, bad in info["unknown_options"].items():
            rep["errors"].append(f"{ck} {k}: option(s) not accepted by this binary: {bad}")
        rep["codecs"][ck] = info
    q = cfg.get("quality") or {}
    if q.get("pc_error", {}).get("enabled"):
        exe = expand_path(q["pc_error"]["executable"])
        if not os.path.isfile(exe):
            rep["errors"].append(f"pc_error enabled but not found: {exe}")
        elif verify_options:
            bad = unknown_options(exe, pcerror.build_cmd(exe, "a", "b", 1023, True, "n", 1, 1))
            if bad:
                rep["warnings"].append(f"pc_error options not in --help: {bad} (adjust configs/quality.yaml)")
    if not select_domains(cfg.get("energy") or {}):
        msg = ("no readable energy counter: energy would be recorded as UNAVAILABLE. After every reboot run "
               "scripts/setup_energy_permissions.sh (or once with --persist), then `ecopcc detect-energy`")
        if (cfg.get("energy") or {}).get("require_energy", True) and (cfg.get("energy") or {}).get("backend") != "none":
            rep["errors"].append(msg + " (set energy.require_energy: false to run time-only on purpose)")
        else:
            rep["warnings"].append(msg)
    return rep


# ============================================================================ runner
class Benchmark:
    def __init__(self, cfg: dict, store: ResultStore, log=print):
        self.cfg = cfg
        self.store = store
        self.log = log
        self.exp = cfg["experiment"]
        self.en = cfg.get("energy") or {}
        self.q = cfg.get("quality") or {}
        self.codecs = {k: make_codec(k, cfg) for k in self.exp["codecs"]}
        self.domains = select_domains(self.en)
        self.sampler = Sampler(self.domains, float(self.en.get("sampling_interval_s", 0.02)))
        self.min_window_s = max(float(self.en.get("min_reliable_window_s", 0.2)), 10 * self.sampler.interval)
        self.ps_root = self.en.get("power_supply_root", "/sys/class/power_supply")
        self.dom_meta = {d.key: {"scope": d.scope, "reliability": d.reliability} for d in self.domains}

    # ------------------------------------------------------------------ energy helpers
    def _window_rows(self, ctx: dict, stage: str, group: str, method: str, t0: int, t1: int,
                     proc: ProcResult | None = None, notes: str = "", depth: int = 0,
                     path: str | None = None) -> list[dict]:
        if self.sampler.active:
            self.sampler.wait_until_after(t1)
            tr = self.sampler.trace().slice(t0, t1)
            w = window_energy(tr, t0, t1, self.min_window_s)
        else:
            w = None
        base = dict(ctx)
        base.update({"stage": stage, "stage_group": group, "measurement_method": method, "nesting_depth": depth,
                     "stage_path": path or stage,
                     "t0_mono_ns": t0, "t1_mono_ns": t1, "elapsed_s": (t1 - t0) / 1e9,
                     "t0_unix_s": time.time() - (time.monotonic_ns() - t0) / 1e9,
                     "t1_unix_s": time.time() - (time.monotonic_ns() - t1) / 1e9})
        if proc is not None:
            base.update({"cpu_user_s": proc.user_s, "cpu_sys_s": proc.sys_s, "peak_rss_kb": proc.maxrss_kb,
                         "returncode": proc.returncode})
        rows = []
        if not w or not w.joules:
            r = dict(base)
            r.update({"energy_domain": "unavailable", "energy_scope": None, "energy_j": None,
                      "energy_boundary_unc_j": None, "below_resolution": None,
                      "measurement_notes": "; ".join(filter(None, [notes, "no energy counter"]))})
            return [r]
        for k, e in w.joules.items():
            r = dict(base)
            r.update({"energy_domain": k, "energy_scope": self.dom_meta[k]["scope"],
                      "energy_reliability": self.dom_meta[k]["reliability"], "energy_j": e,
                      "energy_boundary_unc_j": w.boundary_unc_j[k], "trace_samples": w.samples_inside,
                      "below_resolution": w.below_resolution,
                      "measurement_notes": "; ".join(filter(None, [notes] + w.notes))})
            rows.append(r)
        return rows

    def _measure(self, ctx: dict, stage: str, group: str, cmd: list[str], log: str,
                 probe_file: str | None = None, env: dict | None = None, timeout: float | None = None):
        env = dict(env or {})
        if probe_file:
            if os.path.exists(probe_file):
                os.remove(probe_file)
            env["ECOPCC_PROBE_FILE"] = probe_file
        res = run_process(cmd, log, env=env, timeout_s=timeout)
        rows = self._window_rows(ctx, stage, group, "process_window", res.t_start_ns, res.t_end_ns, res,
                                 "" if res.ok else f"process failed rc={res.returncode}")
        if probe_file:
            wins, problems = parse_probe_file(probe_file)
            for wdw in wins:
                rows += self._window_rows(ctx, wdw.name, group, "probe_window", wdw.t0_ns, wdw.t1_ns,
                                          notes="; ".join(problems), depth=wdw.depth, path=wdw.path)
        for r in rows:
            self.store.append("stages", r)
        return res, rows

    def idle(self, label: str, seconds: float | None = None):
        seconds = float(seconds if seconds is not None else self.en.get("idle_baseline_s", 60))
        if not self.sampler.active or seconds <= 0:
            return None
        self.log(f"[idle] {label}: measuring idle power for {seconds:.0f}s - do not touch the machine")
        t0 = time.monotonic_ns()
        time.sleep(seconds)
        t1 = time.monotonic_ns()
        self.sampler.wait_until_after(t1)
        b = idle_from_trace(self.sampler.trace().slice(t0, t1), t0, t1, n_sub=6, label=label)
        rec = {"label": label, "t0_mono_ns": t0, "t1_mono_ns": t1, "duration_s": b.duration_s,
               "power_w": b.power_w, "power_std_w": b.power_std_w,
               "machine_state": preflight.state(self.ps_root), "time": time.strftime("%Y-%m-%d %H:%M:%S")}
        self.store.append("idle", rec)
        self.log("[idle] " + ", ".join(f"{k}={v:.2f} W (sd {b.power_std_w[k]:.2f})" for k, v in b.power_w.items()))
        return b

    # ------------------------------------------------------------------ planning
    def chains(self, frames: list[FrameRef]) -> list[dict]:
        reps = int(self.exp.get("repetitions", 3))
        out = []
        for ck, codec in self.codecs.items():
            for f in frames:
                if not codec.applicable(f)[0]:
                    continue
                for op_name, op in codec.operating_points().items():
                    for var in codec.variants():
                        for r in range(reps):
                            out.append({"codec": ck, "frame": f, "op_name": op_name, "op": op,
                                        "variant": var, "rep": r})
        if self.exp.get("randomize_order", True):
            random.Random(int(self.exp.get("seed", 2627))).shuffle(out)
        return out

    @staticmethod
    def chain_id(c: dict) -> str:
        f = c["frame"]
        return f"{c['codec']}|{f.dataset}|{f.frame_id}|{c['op_name']}|{c['variant']}|r{c['rep']}"

    # ------------------------------------------------------------------ one chain
    def run_chain(self, c: dict, warmup: bool = False) -> dict:
        codec = self.codecs[c["codec"]]
        f: FrameRef = c["frame"]
        seq = seq_spec(self.cfg, f.dataset, f.sequence)
        cid = self.chain_id(c) + ("|warmup" if warmup else "")
        slug = cid.replace("|", "__")
        wd = self.store.path("work", slug)
        shutil.rmtree(wd, ignore_errors=True)
        os.makedirs(wd)
        logs = self.store.path("logs", slug)
        probes = self.store.path("probes", slug)
        os.makedirs(logs, exist_ok=True)
        os.makedirs(probes, exist_ok=True)
        ctx = {"experiment_id": self.exp["id"], "chain_id": cid, "phase": "warmup" if warmup else "measured",
               "codec": c["codec"], "codec_name": codec.cfg.get("name", c["codec"]),
               "codec_version": codec.version_label(), "dataset": f.dataset, "sequence": f.sequence,
               "frame": f.frame, "frame_id": f.frame_id, "operating_point": c["op_name"],
               "op_kind": c["op"].get("kind", "lossy"), "op_family": c["op"].get("family"),
               "rate_index": c["op"].get("rate_index"), "variant": c["variant"], "repetition": c["rep"]}
        py_env = _env_pythonpath()
        timeout = self.exp.get("process_timeout_s")
        chain = dict(ctx)
        t_chain0 = time.monotonic_ns()

        # 1) input preparation -------------------------------------------------
        n_frames = int(c["op"].get("frame_count", 1))
        srcs = [f.path] + [frame_path(seq, f.frame + i) for i in range(1, n_frames)]
        prepared_list = [os.path.join(wd, f"input_{f.frame + i:04d}.ply") for i in range(n_frames)]
        prepared = prepared_list[0]
        cmd = STAGE_PY + ["prep", "--result", os.path.join(wd, "prep.json"),
                          "--xyz-type", seq.get("prep_xyz_type", "float")]
        for s_in, s_out in zip(srcs, prepared_list):
            cmd += ["--input", s_in, "--output", s_out]
        if seq.get("voxel_step_m"):
            cmd += ["--voxel-step", str(seq["voxel_step_m"])]
        res, _ = self._measure(ctx, "prep.process", "prep", cmd, os.path.join(logs, "prep.log"),
                               os.path.join(probes, "prep.probe"), py_env, timeout)
        if not res.ok:
            raise RuntimeError(f"input preparation failed (see {res.log_path})")
        chain["prepared_sha256"] = sha256_file(prepared)
        chain["frames_in_run"] = n_frames
        chain["original_points"] = sum(count_points(p) for p in prepared_list)

        # 2) encode --------------------------------------------------------------
        ep = codec.encode_plan(f, seq, c["op_name"], c["op"], prepared_list if n_frames > 1 else prepared,
                               wd, c["variant"])
        res, _ = self._measure(ctx, "enc.process", "encode", ep.cmd, os.path.join(logs, "encode.log"),
                               os.path.join(probes, "encode.probe"), ep.env, timeout)
        if not res.ok or not os.path.exists(ep.bitstream):
            raise RuntimeError(f"encoder failed rc={res.returncode} (see {res.log_path})")
        enc_log = codec.parse_log(res.log_path, "encode")
        chain["total_bytes"] = os.path.getsize(ep.bitstream)
        chain["bitstream_sha256"] = sha256_file(ep.bitstream)
        chain.update({f"enc_log_{k}": v for k, v in enc_log.items()})
        self._internal_rows(ctx, "enc", enc_log)

        # 3) decode --------------------------------------------------------------
        dp = codec.decode_plan(f, seq, c["op_name"], c["op"], ep.bitstream, wd, c["variant"])
        res, _ = self._measure(ctx, "dec.process", "decode", dp.cmd, os.path.join(logs, "decode.log"),
                               os.path.join(probes, "decode.probe"), dp.env, timeout)
        decoded = sorted(glob.glob(dp.decoded_glob))
        if not res.ok or not decoded:
            raise RuntimeError(f"decoder failed rc={res.returncode} or no output (see {res.log_path})")
        dec_log = codec.parse_log(res.log_path, "decode")
        chain.update({f"dec_log_{k}": v for k, v in dec_log.items()})
        self._internal_rows(ctx, "dec", dec_log)
        if len(decoded) != n_frames:
            raise RuntimeError(f"decoder produced {len(decoded)} frames, expected {n_frames}")
        dec_file = decoded[0]
        chain["decoded_points"] = sum(count_points(p) for p in decoded)
        chain["decoded_bytes_on_disk"] = sum(os.path.getsize(p) for p in decoded)

        # 4) quality evaluation (full variant only) ------------------------------------
        if c["variant"] == "full" and self.q.get("enabled", True):
            qout = os.path.join(wd, "quality.json")
            attr = seq.get("attribute", "rgb")
            metrics = list(self.q.get("metrics", ["d1", "d2", "color"]))
            if ctx["op_kind"] == "lossless":
                metrics.append("exact")
            cmd = STAGE_PY + ["quality", "--out", qout]
            for r_, d_ in zip(prepared_list, decoded):
                cmd += ["--ref", r_, "--dec", d_]
            cmd += ["--peak", str(seq.get("geometry_peak", 1023)), "--attr", attr,
                              "--attr-peak", str(seq.get("attribute_peak", 255)), "--metrics", ",".join(metrics),
                              "--k-normals", str(self.q.get("k_normals", 12))]
            res, _ = self._measure(ctx, "eval.process", "evaluation", cmd, os.path.join(logs, "quality.log"),
                                   os.path.join(probes, "quality.probe"), py_env, timeout)
            if res.ok:
                import json
                chain.update({f"own_{k}": v for k, v in json.load(open(qout)).items()})
            else:
                chain["quality_error"] = f"quality stage failed (see {res.log_path})"
            pe = self.q.get("pc_error") or {}
            if pe.get("enabled"):
                cmdp = pcerror.build_cmd(expand_path(pe["executable"]), prepared, dec_file,
                                         seq.get("geometry_peak", 1023), attr == "rgb",
                                         None, pe.get("mse_space", 1), pe.get("threads"), pe.get("extra_args"))
                if "d2" in metrics and pe.get("normals") == "estimated":
                    nf = os.path.join(wd, "ref_normals.ply")
                    self._write_normals(prepared, nf)
                    cmdp.insert(3, f"--inputNorm={nf}")
                res, _ = self._measure(ctx, "eval.pc_error", "evaluation", cmdp, os.path.join(logs, "pc_error.log"),
                                       None, None, timeout)
                if res.ok:
                    chain["pcerror_frames_evaluated"] = 1   # first frame of the run only
                    chain.update({f"pcerror_{k}": v for k, v in
                                  pcerror.parse_output(open(res.log_path).read(), pe.get("patterns")).items()})

        # 5) output-writing proxy (optional) -------------------------------------
        if self.exp.get("measure_output_write_proxy", False):
            cmd = STAGE_PY + ["write", "--input", dec_file, "--output", os.path.join(wd, "proxy.ply"),
                              "--repeat", str(self.exp.get("proxy_repeat", 3))]
            self._measure(ctx, "dec.output_write_proxy.process", "decode_proxy", cmd,
                          os.path.join(logs, "write_proxy.log"), os.path.join(probes, "write.probe"), py_env, timeout)

        t_chain1 = time.monotonic_ns()
        for r in self._window_rows(ctx, "pipeline.total", "pipeline", "chain_window", t_chain0, t_chain1):
            self.store.append("stages", r)
        chain["chain_elapsed_s"] = (t_chain1 - t_chain0) / 1e9
        if self.sampler.active:
            chain["sampler_max_gap_s"] = self.sampler.max_gap_s
            chain["sampler_wrap_risk"] = self.sampler.wrap_risk
            self.sampler.max_gap_s = 0.0
        if not self.exp.get("keep_decoded", False):
            for p in decoded + glob.glob(os.path.join(wd, "*.ply")) + glob.glob(os.path.join(wd, "input", "*")):
                try:
                    os.remove(p)
                except OSError:
                    pass
        if not self.exp.get("keep_bitstreams", True):
            os.remove(ep.bitstream)
        if self.sampler.active and self.en.get("save_traces", True):
            self.sampler.trace().slice(t_chain0, t_chain1).save(self.store.path("traces", slug + ".npz"))
        self.sampler.drop_before(t_chain0)
        return chain

    def _internal_rows(self, ctx, prefix, parsed: dict):
        """Codec-reported internal CPU times -> rows (time only, no energy)."""
        for k, v in parsed.items():
            if k.endswith("_s"):
                r = dict(ctx)
                r.update({"stage": f"{prefix}.internal.{k[:-2]}", "stage_group": "encode" if prefix == "enc" else "decode",
                          "measurement_method": "codec_internal_cpu_time", "elapsed_s": None,
                          "cpu_user_s": v, "energy_domain": "unavailable", "energy_j": None,
                          "measurement_notes": "time printed by the codec itself (CPU/user time); no energy"})
                self.store.append("stages", r)

    @staticmethod
    def _write_normals(ply_in, ply_out):
        from ..datasets.ply import read_ply, write_ply
        from ..quality.metrics import estimate_normals
        pc = read_ply(ply_in)
        pc.normals = estimate_normals(pc.xyz)
        write_ply(ply_out, pc, write_normals=True)

    # ------------------------------------------------------------------ campaign
    def run(self, dry_run: bool = False, max_chains: int | None = None) -> dict:
        frames = select_all(self.cfg)
        missing = check_frames(frames)
        if missing and not dry_run:
            raise FileNotFoundError("\n".join(missing))
        chains = self.chains(frames)
        if dry_run:
            for m in missing:
                self.log("WARNING: " + m)
            seen = set()
            for c in chains:
                key = (c["codec"], c["op_name"], c["variant"])
                if key in seen:
                    continue
                seen.add(key)
                codec = self.codecs[c["codec"]]
                seq = seq_spec(self.cfg, c["frame"].dataset, c["frame"].sequence)
                e = codec.encode_plan(c["frame"], seq, c["op_name"], c["op"], "<prepared.ply>", "/tmp/ecopcc_dry", c["variant"])
                d = codec.decode_plan(c["frame"], seq, c["op_name"], c["op"], e.bitstream, "/tmp/ecopcc_dry", c["variant"])
                self.log(f"# {c['codec']} {c['op_name']} {c['variant']} ({c['frame'].frame_id})")
                self.log("  ENC: " + " ".join(e.cmd))
                self.log("  DEC: " + " ".join(d.cmd))
            self.log(f"{len(chains)} chains planned for {len(frames)} frames")
            return {"planned": len(chains)}

        ecfg = self.cfg.get("energy") or {}
        if ecfg.get("require_energy", True) and ecfg.get("backend") != "none" and not select_domains(ecfg):
            raise RuntimeError("No readable energy counter (RAPL permissions are reset at every reboot). Run "
                               "scripts/setup_energy_permissions.sh --persist, check with `python -m ecopcc "
                               "detect-energy`, then start again. To run time-only on purpose set "
                               "energy.require_energy: false.")
        st = self.store
        st.write_json("environment.json", environment.collect(self.codecs))
        write_manifest(frames, st.path("frames_manifest.json"))
        pol = self.en.get("preflight") or {}
        preflight.enforce(pol, self.log, self.ps_root)
        self.sampler.start()
        try:
            self.idle("start")
            # interpreter start-up cost of a Python stage
            for i in range(int(self.exp.get("noop_repetitions", 3))):
                ctx = {"experiment_id": self.exp["id"], "chain_id": f"noop|r{i}", "phase": "measured",
                       "codec": None, "stage_group": "overhead", "repetition": i}
                self._measure(ctx, "overhead.python_startup", "overhead", STAGE_PY + ["noop"],
                              st.path("logs", f"noop_{i}.log"), None, _env_pythonpath())
            done = st.done_chains()
            # warm-up: one unrecorded-in-statistics chain per codec
            if int(self.exp.get("warmup_chains_per_codec", 1)) > 0:
                for ck in self.codecs:
                    first = next((c for c in chains if c["codec"] == ck), None)
                    if first and not any(d.startswith(ck + "|") for d in done):
                        try:
                            self.log(f"[warmup] {self.chain_id(first)}")
                            self.run_chain(first, warmup=True)
                        except Exception as e:  # noqa: BLE001
                            self.log(f"[warmup] failed: {e}")
            n_ok = n_fail = n_skip = 0
            idle_every = int(self.en.get("idle_every_n_chains", 0) or 0)
            todo = [c for c in chains if self.chain_id(c) not in done]
            n_skip = len(chains) - len(todo)
            if max_chains:
                todo = todo[:max_chains]
            for i, c in enumerate(todo, 1):
                cid = self.chain_id(c)
                state, bad = preflight.check(pol, self.ps_root)
                if bad and pol.get("on_fail", "abort") != "warn":
                    state = preflight.enforce(pol, self.log, self.ps_root)
                self.log(f"[{i}/{len(todo)}] {cid}")
                t0 = time.time()
                try:
                    rec = self.run_chain(c)
                    rec.update({"status": "ok", "machine_state": state, "wall_clock_s": time.time() - t0})
                    st.append("chains", rec)
                    n_ok += 1
                except Exception as e:  # noqa: BLE001 - record and continue with independent chains
                    n_fail += 1
                    st.append("failures", {"chain_id": cid, "error": str(e), "traceback": traceback.format_exc(),
                                           "time": time.strftime("%Y-%m-%d %H:%M:%S")})
                    st.append("chains", {"chain_id": cid, "status": "failed", "error": str(e),
                                         "codec": c["codec"], "frame_id": c["frame"].frame_id,
                                         "operating_point": c["op_name"], "variant": c["variant"],
                                         "repetition": c["rep"]})
                    self.log(f"   FAILED: {e}")
                time.sleep(float(self.exp.get("cooldown_s", 5)))
                if idle_every and i % idle_every == 0 and i < len(todo):
                    self.idle(f"after_chain_{i}", self.en.get("idle_interleaved_s", 20))
            self.idle("end")
        finally:
            self.sampler.stop()
        summary = {"ok": n_ok, "failed": n_fail, "skipped_already_done": n_skip, "dir": st.dir}
        self.log(f"[done] {summary}")
        return summary
