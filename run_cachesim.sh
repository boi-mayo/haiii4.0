#!/usr/bin/env bash
# run_cachesim.sh
# Single run of one algorithm + N under one cache config.
set -euo pipefail

ALG="${1:-mergesort}"
N="${2:-1000000}"

# Where DynamoRIO was built in the Docker image
DR_HOME="/opt/dynamorio-src/build"
DRRUN="${DR_HOME}/bin64/drrun"

# --------------------------------------------------------------------
# Cache configuration
# --------------------------------------------------------------------
# You MAY change these for quick experiments, but this
# script mainly serves as a sanity-check tool. The "real" exploration
# is in sweep_cachesim.sh.
#
# These values are reasonable defaults; you can tweak them if you like.
LINE_SIZE=64

L1I_SIZE=32K
L1I_ASSOC=4

L1D_SIZE=32K
L1D_ASSOC=4

LL_SIZE=8M
LL_ASSOC=16
# --------------------------------------------------------------------

# Build benchmark if needed
if [[ ! -x ./sort_bench ]]; then
  echo "[build] gcc -O2 -fno-tree-vectorize -o sort_bench sort_bench.c"
  gcc -O2 -fno-tree-vectorize -o sort_bench sort_bench.c
fi

set -x
"${DRRUN}" -t drcachesim \
  -line_size "$LINE_SIZE" \
  -L1I_size "$L1I_SIZE" -L1I_assoc "$L1I_ASSOC" \
  -L1D_size "$L1D_SIZE" -L1D_assoc "$L1D_ASSOC" \
  -LL_size  "$LL_SIZE"  -LL_assoc  "$LL_ASSOC" \
  -- ./sort_bench "$ALG" "$N"