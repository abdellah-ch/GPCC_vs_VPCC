"""Fingerprint of the hardware/software used for a campaign (reproducibility)."""
from __future__ import annotations

import os
import platform
import sys

from ..core.proc import run_capture
from ..energy.backends import cpu_model, cpu_vendor
from . import preflight


def _first_line(cmd):
    rc, out = run_capture(cmd)
    return out.strip().splitlines()[0] if rc == 0 and out.strip() else None


def collect(codecs: dict | None = None) -> dict:
    import numpy, scipy
    env = {
        "hostname": platform.node(), "kernel": platform.release(), "machine": platform.machine(),
        "os_release": open("/etc/os-release").read().split("\n")[0] if os.path.exists("/etc/os-release") else None,
        "cpu_vendor": cpu_vendor(), "cpu_model": cpu_model(), "logical_cpus": os.cpu_count(),
        "python": sys.version.split()[0], "numpy": numpy.__version__, "scipy": scipy.__version__,
        "gcc": _first_line(["gcc", "--version"]), "cmake": _first_line(["cmake", "--version"]),
        "machine_state": preflight.state(),
    }
    try:
        from .. import __version__
        env["ecopcc_version"] = __version__
    except ImportError:
        pass
    if codecs:
        env["codecs"] = {k: c.version() for k, c in codecs.items()}
    return env
