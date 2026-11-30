"""Clocks used across the project.

All stage markers (Python probes, the C probe header, the energy sampler) use
CLOCK_MONOTONIC, so timestamps from different processes on the same machine are
directly comparable. In Python, time.monotonic_ns() is CLOCK_MONOTONIC on Linux.
"""
import time


def now_ns() -> int:
    return time.monotonic_ns()


def resolution_ns() -> int:
    """Resolution of CLOCK_MONOTONIC reported by the OS (usually 1 ns)."""
    try:
        return int(time.clock_getres(time.CLOCK_MONOTONIC) * 1e9) or 1
    except (AttributeError, OSError):
        return 1000
