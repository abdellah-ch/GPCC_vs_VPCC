"""Stage markers ("probes") shared by Python stages and instrumented codecs.

Protocol (one line per event, appended to the file named by $ECOPCC_PROBE_FILE):

    B <stage_name> <CLOCK_MONOTONIC ns>
    E <stage_name> <CLOCK_MONOTONIC ns>

The C/C++ header codecs/instrumentation/ecopcc_probe.h writes the same format,
so TMC13/TMC2 patched with probes and our Python stages are measured identically:
the orchestrator integrates the energy trace between B and E of each stage.
If the variable is unset the probes do nothing (zero overhead apart from a check).
"""
from __future__ import annotations

import os
import time
from collections import defaultdict
from contextlib import contextmanager
from dataclasses import dataclass

ENV = "ECOPCC_PROBE_FILE"
_fh = None


def _file():
    global _fh
    if _fh is None:
        p = os.environ.get(ENV)
        if not p:
            return None
        _fh = open(p, "a", buffering=1)
    return _fh


def mark(kind: str, name: str):
    f = _file()
    if f is not None:
        f.write(f"{kind} {name} {time.monotonic_ns()}\n")


@contextmanager
def probe(name: str):
    mark("B", name)
    try:
        yield
    finally:
        mark("E", name)


@dataclass
class StageWindow:
    name: str
    t0_ns: int
    t1_ns: int
    depth: int
    path: str = ""          # names of the enclosing windows and this one, joined by "/"

    @property
    def duration_s(self):
        return (self.t1_ns - self.t0_ns) / 1e9


def parse_probe_file(path: str) -> tuple[list[StageWindow], list[str]]:
    """Return matched windows (nesting allowed) and a list of problems."""
    wins, problems, stack = [], [], []
    if not path or not os.path.exists(path):
        return wins, problems
    with open(path) as f:
        for ln, line in enumerate(f, 1):
            tok = line.split()
            if len(tok) != 3 or tok[0] not in ("B", "E"):
                problems.append(f"line {ln}: malformed '{line.strip()}'")
                continue
            kind, name, t = tok[0], tok[1], int(tok[2])
            if kind == "B":
                stack.append((name, t))
            else:
                if not stack or stack[-1][0] != name:
                    problems.append(f"line {ln}: 'E {name}' without matching 'B'")
                    continue
                n, t0 = stack.pop()
                wpath = "/".join([x[0] for x in stack] + [n])
                wins.append(StageWindow(n, t0, t, len(stack), wpath))
    for n, _ in stack:
        problems.append(f"stage '{n}' never ended (process crashed?)")
    return sorted(wins, key=lambda w: w.t0_ns), problems


def group_windows(wins: list[StageWindow]) -> dict[str, list[StageWindow]]:
    g = defaultdict(list)
    for w in wins:
        g[w.name].append(w)
    return dict(g)
