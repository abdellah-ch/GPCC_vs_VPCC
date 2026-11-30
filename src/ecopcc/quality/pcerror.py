"""Wrapper for the official MPEG metric software `pc_error` (mpeg-pcc-dmetric).

Options used (verified against the binary's --help by `ecopcc validate-env`):
  --fileA --fileB --inputNorm --color --resolution --mseSpace --nbThreads
Output lines parsed (regexes are configurable in configs/quality.yaml because the
exact wording can differ between dmetric versions):
  mseF,PSNR (p2point): <D1 PSNR, symmetric>
  mseF,PSNR (p2plane): <D2 PSNR, symmetric>
  c[0],PSNRF : <Y PSNR>   c[1],PSNRF : <U>   c[2],PSNRF : <V>
  r,PSNR   F : <reflectance PSNR>
"""
from __future__ import annotations

import re

DEFAULT_PATTERNS = {
    "d1_psnr": r"mseF,PSNR \(p2point\):\s*([-+0-9.eEinf]+)",
    "d2_psnr": r"mseF,PSNR \(p2plane\):\s*([-+0-9.eEinf]+)",
    "y_psnr": r"c\[0\],PSNRF\s*:\s*([-+0-9.eEinf]+)",
    "u_psnr": r"c\[1\],PSNRF\s*:\s*([-+0-9.eEinf]+)",
    "v_psnr": r"c\[2\],PSNRF\s*:\s*([-+0-9.eEinf]+)",
    "reflectance_psnr": r"r,PSNR\s*F\s*:\s*([-+0-9.eEinf]+)",
}


def build_cmd(exe: str, ref: str, dec: str, peak: float, color: bool, normals_file: str | None,
              mse_space: int | None = 1, threads: int | None = None, extra: list[str] | None = None) -> list[str]:
    cmd = [exe, f"--fileA={ref}", f"--fileB={dec}", f"--resolution={peak}"]
    if normals_file:
        cmd.append(f"--inputNorm={normals_file}")
    if color:
        cmd.append("--color=1")
        if mse_space is not None:
            cmd.append(f"--mseSpace={mse_space}")
    if threads:
        cmd.append(f"--nbThreads={threads}")
    return cmd + list(extra or [])


def parse_output(text: str, patterns: dict | None = None) -> dict:
    pats = dict(DEFAULT_PATTERNS)
    pats.update(patterns or {})
    out = {}
    for k, rx in pats.items():
        m = re.findall(rx, text)
        if m:
            v = m[-1]          # pc_error prints per-direction values first, the symmetric 'F' value last
            try:
                out[k] = float(v)
            except ValueError:
                out[k] = float("inf") if "inf" in v else float("nan")
    return out
