#!/usr/bin/env bash
# End-to-end self-test with SYNTHETIC data, MOCK codecs and a SIMULATED energy counter.
# Needs no codec, no dataset and no RAPL access. Output: <dir>/results/sample_synthetic/report.md
#   scripts/selftest.sh [dir] [frames] [points] [reps]
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
D="${1:-/tmp/ecopcc_selftest}"; FR="${2:-2}"; PTS="${3:-8000}"; REPS="${4:-2}"
PY="$HERE/.venv/bin/python"; [ -x "$PY" ] || PY=python3
export PYTHONPATH="$HERE/src${PYTHONPATH:+:$PYTHONPATH}"
rm -rf "$D"
"$PY" "$HERE/tests/mocks/setup_selftest.py" "$D" --frames "$FR" --points "$PTS" --reps "$REPS"
"$PY" "$HERE/tests/mocks/fake_rapl.py" "$D/powercap" 4 12 & RAPL=$!
trap 'kill $RAPL 2>/dev/null || true' EXIT
sleep 1
"$PY" -m ecopcc run "$D/selftest.yaml"
echo "report: $D/results/sample_synthetic/report.md"
