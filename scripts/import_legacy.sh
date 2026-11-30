#!/usr/bin/env bash
# Copy (never move) the original ~/ecopcc scripts/results into results/legacy and convert known CSVs.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
PY="$HERE/.venv/bin/python"; [ -x "$PY" ] || PY=python3
export PYTHONPATH="$HERE/src${PYTHONPATH:+:$PYTHONPATH}"
"$PY" -m ecopcc import-legacy --ecopcc-dir "${1:-$HOME/ecopcc}" --out "$HERE/results/legacy"
