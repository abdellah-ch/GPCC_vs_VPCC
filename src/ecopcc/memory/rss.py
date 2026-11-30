"""Peak-memory helpers.

* External processes (codecs, pc_error): peak RSS from wait4() rusage (kB on Linux).
* Python stages run as separate subprocesses for the same reason: RUSAGE_SELF
  in a long-lived orchestrator would only ever grow.
Peak RSS is resident memory, not allocated virtual memory, and includes shared
libraries; report it as "peak resident set size".
"""
from __future__ import annotations

import resource


def self_peak_rss_kb() -> int:
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss


def vm_hwm_kb() -> int | None:
    try:
        for line in open("/proc/self/status"):
            if line.startswith("VmHWM:"):
                return int(line.split()[1])
    except OSError:
        pass
    return None
