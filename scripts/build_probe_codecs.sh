#!/usr/bin/env bash
# Build PROBE-INSTRUMENTED copies of TMC13 and TMC2 next to your original builds.
#
#   scripts/build_probe_codecs.sh [--dir ~/ecopcc] [--only tmc13|tmc2]
#
# For each codec:
#   1. git worktree add <codec>-probes <pinned commit>   (a second working copy; original untouched)
#   2. apply the EcoPCC-Bench probe patch (anchors checked first: nothing is changed on mismatch)
#   3. build (TMC2 reuses your already downloaded+patched HM: no second download)
# Pinned versions (the patches are written for exactly these):
#   TMC13 release-v23.0-rc2  a3d15c5e73bae20fbe2ec79be60994038a66dc8d
#   TMC2  release-v25.0      d47e6ce879206b8a7881ecabce9e1ad2e8254a38
# Do NOT run measurements while this builds (it loads every core).
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
INST="$HERE/codecs/instrumentation"
DIR="$HOME/ecopcc"; ONLY=""
while [ $# -gt 0 ]; do
  case "$1" in
    --dir) DIR="$2"; shift 2;;
    --only) ONLY="$2"; shift 2;;
    *) echo "unknown option $1"; exit 2;;
  esac
done
POLICY="-DCMAKE_POLICY_VERSION_MINIMUM=3.5"
TMC13_COMMIT=a3d15c5e73bae20fbe2ec79be60994038a66dc8d
TMC2_COMMIT=d47e6ce879206b8a7881ecabce9e1ad2e8254a38

make_worktree() {   # $1 = original repo, $2 = new folder, $3 = commit
  if [ -d "$2" ]; then
    echo "   $2 already exists (reused)"
  else
    git -C "$1" cat-file -e "$3^{commit}" 2>/dev/null || git -C "$1" fetch --tags
    git -C "$1" worktree add --detach "$2" "$3"
  fi
}

if [ -z "$ONLY" ] || [ "$ONLY" = tmc13 ]; then
  echo "== TMC13 + probes"
  O="$DIR/mpeg-pcc-tmc13"; P="$DIR/mpeg-pcc-tmc13-probes"
  [ -d "$O/.git" ] || [ -f "$O/.git" ] || { echo "original TMC13 not found in $O"; exit 1; }
  make_worktree "$O" "$P" "$TMC13_COMMIT"
  if ! grep -q ecopcc_probe.h "$P/tmc3/encoder.cpp"; then python3 "$INST/apply_tmc13_probes.py" "$P"; else echo "   already instrumented"; fi
  cmake -S "$P" -B "$P/build" -DCMAKE_BUILD_TYPE=Release $POLICY
  cmake --build "$P/build" -j"$(nproc)"
  echo "   built: $P/build/tmc3/tmc3"
fi

if [ -z "$ONLY" ] || [ "$ONLY" = tmc2 ]; then
  echo "== TMC2 + probes"
  O="$DIR/mpeg-pcc-tmc2"; P="$DIR/mpeg-pcc-tmc2-probes"
  [ -d "$O/.git" ] || [ -f "$O/.git" ] || { echo "original TMC2 not found in $O"; exit 1; }
  make_worktree "$O" "$P" "$TMC2_COMMIT"
  if ! grep -q ecopcc_probe.h "$P/source/lib/PccLibEncoder/source/PCCEncoder.cpp"; then python3 "$INST/apply_tmc2_probes.py" "$P"; else echo "   already instrumented"; fi
  HM=dependencies/HM-16.20+SCM-8.8
  if [ -f "$O/$HM/PATCHED" ] && [ ! -e "$P/$HM" ]; then
    echo "   reusing your patched HM from $O/$HM"
    cp -r "$O/$HM" "$P/$HM"
  fi
  cmake -S "$P" -B "$P/build" -DCMAKE_BUILD_TYPE=Release $POLICY -DCMAKE_CXX_FLAGS="-include cstdint -Wno-changes-meaning"
  cmake --build "$P/build" -j"$(nproc)"
  ls -l "$P/bin/PccAppEncoder" "$P/bin/PccAppDecoder"
fi
echo
echo "Done. Originals in $DIR are unchanged. Use the -probes copies via configs/experiments/03_stage_profiling.yaml"
