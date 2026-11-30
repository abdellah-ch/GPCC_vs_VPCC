#!/usr/bin/env bash
# Install system packages and a Python virtual environment for EcoPCC-Bench (Kubuntu/Ubuntu 24.04).
# Usage: scripts/install_dependencies.sh
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
echo "== system packages (sudo) =="
sudo apt-get update
# build tools for TMC13/TMC2/pc_error; perl modules for TMC13 gen-cfg.sh; perf (optional cross-check)
sudo apt-get install -y build-essential cmake git python3-venv python3-pip \
     liblist-moreutils-perl libyaml-perl time
sudo apt-get install -y linux-tools-common "linux-tools-$(uname -r)" || \
     echo "(perf not installed: optional, only for cross-checking RAPL)"
echo "== Python virtual environment: $HERE/.venv =="
# Ubuntu 24.04 forbids pip into the system Python (PEP 668): use a venv.
python3 -m venv --system-site-packages "$HERE/.venv"
"$HERE/.venv/bin/pip" install --upgrade pip
"$HERE/.venv/bin/pip" install -r "$HERE/requirements.txt"
"$HERE/.venv/bin/pip" install -e "$HERE"
echo
echo "Done. Activate with:  source $HERE/.venv/bin/activate"
echo "Then:                 python -m ecopcc detect-energy"
