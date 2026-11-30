#!/usr/bin/env bash
# Build (or reuse) the reference codecs and the MPEG metric tool.
#
#   scripts/build_codecs.sh [--dir ~/ecopcc] [--tmc13 REF] [--tmc2 REF] [--with-pcerror] [--skip-tmc13] [--skip-tmc2]
#
# Defaults: TMC13 release-v23.0-rc2 (already built in ~/ecopcc -> reused, NOT rebuilt),
#           TMC2  release-v25.0, pc_error from MPEGGroup/mpeg-pcc-dmetric (only with --with-pcerror).
# TMC2's CMake downloads and patches HM (HEVC) itself: the TMC2 build needs network access.
# The exact commits are printed at the end and stored by every experiment (environment.json).
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
DIR="$HOME/ecopcc"; TMC13_REF="release-v23.0-rc2"; TMC2_REF="release-v25.0"
PCERROR=0; DO13=1; DO2=1
while [ $# -gt 0 ]; do
  case "$1" in
    --dir) DIR="$2"; shift 2;;
    --tmc13) TMC13_REF="$2"; shift 2;;
    --tmc2) TMC2_REF="$2"; shift 2;;
    --with-pcerror) PCERROR=1; shift;;
    --skip-tmc13) DO13=0; shift;;
    --skip-tmc2) DO2=0; shift;;
    *) echo "unknown option $1"; exit 2;;
  esac
done
mkdir -p "$DIR" "$HERE/external/bin"
POLICY="-DCMAKE_POLICY_VERSION_MINIMUM=3.5"   # needed with CMake 4.x for these older projects
# GCC 13 (Kubuntu/Ubuntu 24.04) rejects two things in TMC2 release-v25.0 (verified):
#  - PCCConformance.h uses uint8_t without <cstdint>     -> force-include <cstdint>
#  - bundled TBB task.h triggers -Wchanges-meaning (error) -> disable that diagnostic
TMC2_CXX_FLAGS="-include cstdint -Wno-changes-meaning"

if [ $DO13 = 1 ]; then
  T13="$DIR/mpeg-pcc-tmc13"
  if [ -x "$T13/build/tmc3/tmc3" ]; then
    echo "== TMC13 already built: $T13/build/tmc3/tmc3 (reused, not rebuilt)"
  else
    [ -d "$T13/.git" ] || git clone https://github.com/MPEGGroup/mpeg-pcc-tmc13.git "$T13"
    git -C "$T13" fetch --tags && git -C "$T13" checkout "$TMC13_REF"
    cmake -S "$T13" -B "$T13/build" -DCMAKE_BUILD_TYPE=Release $POLICY
    cmake --build "$T13/build" -j"$(nproc)"
  fi
  ln -sf "$T13/build/tmc3/tmc3" "$HERE/external/bin/tmc3"
  echo "TMC13: $(git -C "$T13" describe --tags --always) $(git -C "$T13" rev-parse HEAD)"
fi

if [ $DO2 = 1 ]; then
  T2="$DIR/mpeg-pcc-tmc2"
  [ -d "$T2/.git" ] || git clone https://github.com/MPEGGroup/mpeg-pcc-tmc2.git "$T2"
  git -C "$T2" fetch --tags
  if ! git -C "$T2" rev-parse -q --verify "refs/tags/$TMC2_REF" >/dev/null; then
    echo "Tag $TMC2_REF not found. Available release tags:"; git -C "$T2" tag -l 'release*' | tail -n 10
    echo "Re-run with --tmc2 <tag>"; exit 1
  fi
  git -C "$T2" checkout "$TMC2_REF"
  # TMC2 README: mkdir build; cd build; cmake ..; cmake --build . --config Release --parallel 8
  cmake -S "$T2" -B "$T2/build" -DCMAKE_BUILD_TYPE=Release $POLICY -DCMAKE_CXX_FLAGS="$TMC2_CXX_FLAGS"
  cmake --build "$T2/build" --config Release --parallel "$(nproc)"
  for b in PccAppEncoder PccAppDecoder; do
    if [ ! -x "$T2/bin/$b" ]; then
      f=$(find "$T2" -type f -name "$b" -perm -u+x | head -n1 || true)
      [ -n "$f" ] && mkdir -p "$T2/bin" && ln -sf "$f" "$T2/bin/$b"
    fi
    [ -x "$T2/bin/$b" ] && ln -sf "$T2/bin/$b" "$HERE/external/bin/$b" || echo "WARNING: $b not found after build"
  done
  echo "TMC2: $(git -C "$T2" describe --tags --always) $(git -C "$T2" rev-parse HEAD)"
  echo "Condition files available (pick the lossless one for vpcc.yaml):"; ls "$T2/cfg/condition" || true
fi

if [ $PCERROR = 1 ]; then
  M="$DIR/mpeg-pcc-dmetric"
  [ -d "$M/.git" ] || git clone https://github.com/MPEGGroup/mpeg-pcc-dmetric.git "$M"
  # dmetric README: cmake ./source -B build/Release ; cmake --build build/Release --config Release
  cmake -S "$M/source" -B "$M/build/Release" -DCMAKE_BUILD_TYPE=Release $POLICY
  cmake --build "$M/build/Release" --config Release -j"$(nproc)"
  f=$(find "$M/build" -type f -name pc_error -perm -u+x | head -n1 || true)
  if [ -n "$f" ]; then ln -sf "$f" "$HERE/external/bin/pc_error"; echo "pc_error: $f"; "$f" --help | head -n 3 || true
  else echo "WARNING: pc_error binary not found under $M/build"; fi
  echo "dmetric: $(git -C "$M" rev-parse HEAD)"
fi
echo "== binaries linked in $HERE/external/bin"; ls -l "$HERE/external/bin"
