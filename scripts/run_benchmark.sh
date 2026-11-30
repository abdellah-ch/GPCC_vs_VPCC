#!/usr/bin/env bash
# Validate, then run (resumable) and analyse an experiment.  Usage: scripts/run_benchmark.sh CONFIG [extra args]
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
CFG="${1:?usage: run_benchmark.sh CONFIG [--dry-run|--max-chains N|--new-id]}"; shift || true
PY="$HERE/.venv/bin/python"; [ -x "$PY" ] || PY=python3
export PYTHONPATH="$HERE/src${PYTHONPATH:+:$PYTHONPATH}"
"$PY" -m ecopcc run "$CFG" --resume "$@" 2>&1 | tee -a "$HERE/results/run_$(date +%Y%m%d).log"
