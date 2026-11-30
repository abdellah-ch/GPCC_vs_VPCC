"""Run an external process and measure it (wall time, CPU time, peak RSS).

Wall time uses CLOCK_MONOTONIC (nanosecond resolution), not /usr/bin/time
(0.01 s resolution). CPU time and peak RSS come from wait4() of the child,
which also covers threads of that child process.
"""
from __future__ import annotations

import os
import signal
import subprocess
import threading
import time
from dataclasses import dataclass, field


@dataclass
class ProcResult:
    cmd: list[str]
    returncode: int
    wall_s: float
    user_s: float
    sys_s: float
    maxrss_kb: int
    t_start_ns: int          # time.monotonic_ns() just before the fork
    t_end_ns: int            # just after wait4() returned
    timed_out: bool = False
    log_path: str | None = None
    extra: dict = field(default_factory=dict)

    @property
    def ok(self) -> bool:
        return self.returncode == 0 and not self.timed_out


def run_process(cmd: list[str], log_path: str | None = None, env: dict | None = None,
                cwd: str | None = None, timeout_s: float | None = None) -> ProcResult:
    if log_path:
        os.makedirs(os.path.dirname(os.path.abspath(log_path)), exist_ok=True)
        log = open(log_path, "w")
        log.write("# CMD: " + " ".join(map(str, cmd)) + "\n")
        log.flush()
    else:
        log = subprocess.DEVNULL
    full_env = dict(os.environ)
    if env:
        full_env.update({k: str(v) for k, v in env.items()})
    timed_out = {"v": False}
    try:
        t0 = time.monotonic_ns()
        p = subprocess.Popen([str(c) for c in cmd], stdout=log, stderr=subprocess.STDOUT,
                             cwd=cwd, env=full_env, start_new_session=True)
        timer = None
        if timeout_s:
            def _kill():
                timed_out["v"] = True
                try:
                    os.killpg(p.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
            timer = threading.Timer(timeout_s, _kill)
            timer.start()
        _, status, ru = os.wait4(p.pid, 0)
        t1 = time.monotonic_ns()
        if timer:
            timer.cancel()
        p.returncode = os.waitstatus_to_exitcode(status)
    finally:
        if log_path:
            log.close()
    return ProcResult([str(c) for c in cmd], p.returncode, (t1 - t0) / 1e9, ru.ru_utime, ru.ru_stime,
                      ru.ru_maxrss, t0, t1, timed_out["v"], log_path)


def run_capture(cmd: list[str], timeout_s: float = 60) -> tuple[int, str]:
    """Run a short command and return (returncode, combined output). Never raises."""
    try:
        r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, timeout=timeout_s)
        return r.returncode, (r.stdout or "") + (r.stderr or "")
    except (OSError, subprocess.TimeoutExpired) as e:
        return -1, str(e)
