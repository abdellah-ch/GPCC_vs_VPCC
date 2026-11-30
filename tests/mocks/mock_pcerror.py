#!/usr/bin/env python3
"""MOCK pc_error: prints results in the pc_error output format, computed with
the ecopcc metrics. It only tests the wrapper/parser. Agreement between the
mock and ecopcc is circular by construction and validates NOTHING about the metrics."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.realpath(__file__)), "..", "..", "src"))
from ecopcc.datasets.ply import read_ply  # noqa: E402
from ecopcc.quality import metrics as M  # noqa: E402


def main():
    o = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
    if "--help" in sys.argv:
        print("MOCK pc_error\n  --fileA\n  --fileB\n  --inputNorm\n  --color\n  --resolution\n  --mseSpace\n  --nbThreads")
        return 0
    A, B = read_ply(o["fileA"]), read_ply(o["fileB"])
    g = M.geometry_metrics(A, B, float(o.get("resolution", 1023)))
    print("PCC quality measurement software, MOCK")
    print(f"   mse1,PSNR (p2point): {g['d1_psnr_ab']}")
    print(f"   mseF,PSNR (p2point): {g['d1_psnr']}")
    print(f"   mseF,PSNR (p2plane): {g['d2_psnr']}")
    if o.get("color") == "1":
        c = M.attribute_metrics(A, B)
        for i, k in enumerate(("y", "u", "v")):
            print(f"   c[{i}],PSNRF         : {c[k + '_psnr']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
