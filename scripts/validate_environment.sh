#!/usr/bin/env bash
# Check config, datasets, codec binaries/options, energy counters.  Usage: scripts/validate_environment.sh [CONFIG]
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
CFG="${1:-$HERE/configs/benchmark.yaml}"
PY="$HERE/.venv/bin/python"; [ -x "$PY" ] || PY=python3
export PYTHONPATH="$HERE/src${PYTHONPATH:+:$PYTHONPATH}"
"$PY" -m ecopcc validate-config "$CFG"
"$PY" -m ecopcc detect-energy --config "$CFG"
"$PY" -m ecopcc validate-env "$CFG"
