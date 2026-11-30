"""Verify command-line options against the codec's own --help output.

We never trust our own knowledge of a codec's options: before a campaign,
`ecopcc validate-env` runs `<binary> --help`, collects every `--option` it
prints, and refuses to run a command that uses an option the binary does not
know. Config files are checked for existence. This catches version drift (an
option renamed between TMC2 releases) before hours of measurements are wasted.
"""
from __future__ import annotations

import re

from ..core.proc import run_capture

_OPT = re.compile(r"(?<![A-Za-z0-9_])--([A-Za-z][A-Za-z0-9_]*)")
_CACHE: dict[str, set[str]] = {}


def known_options(binary: str, help_args=("--help",)) -> set[str]:
    key = binary + "|" + " ".join(help_args)
    if key not in _CACHE:
        _, out = run_capture([binary, *help_args], timeout_s=60)
        _CACHE[key] = set(_OPT.findall(out))
    return _CACHE[key]


def options_in_cmd(cmd: list[str]) -> list[str]:
    out = []
    for c in cmd[1:]:
        m = re.match(r"--([A-Za-z][A-Za-z0-9_]*)", str(c))
        if m:
            out.append(m.group(1))
    return out


def unknown_options(binary: str, cmd: list[str], always_ok=("help",)) -> list[str]:
    known = known_options(binary)
    if not known:
        return ["<could not read --help output; options not verified>"]
    return sorted({o for o in options_in_cmd(cmd) if o not in known and o not in always_ok})
