#!/usr/bin/env bash
# sweep_cachesim.sh
# Sweep algorithms + cache configurations and save raw drcachesim output.
set -euo pipefail

DR_HOME="/opt/dynamorio-src/build"
DRRUN="${DR_HOME}/bin64/drrun"

N="${1:-10000}"

# ---------------------------------------------------------------
# Algorithms to test (must match sort_bench.c)
# ---------------------------------------------------------------
ALGS=(mergesort quicksort heapsort)

# ---------------------------------------------------------------
# STUDENT TODO: Choose cache parameters to explore.
#
# IMPORTANT: These MUST be Bash arrays, like:
#   L1D_SIZES=(16K 32K 64K)
# NOT like:
#   L1D_SIZES="16K 32K 64K"
# and NO commas.
#
# Requirements (minimum):
#   - 1 or more LINE_SIZES
#   - ≥ 2 L1I_SIZES
#   - ≥ 2 L1I_ASSOCS
#   - ≥ 3 L1D_SIZES
#   - ≥ 2 L1D_ASSOCS
#   - ≥ 2 LL_SIZES
#   - ≥ 2 LL_ASSOCS
# ---------------------------------------------------------------

LINE_SIZES=(64)

L1I_SIZES=(16K 32K)
L1I_ASSOCS=(2 4)

L1D_SIZES=(16K 32K 64K)
L1D_ASSOCS=(2 4)

LL_SIZES=(1M 4M)
LL_ASSOCS=(8 16)


# LINE_SIZES=()   # e.g., (64)
# L1I_SIZES=()    # e.g., (16K 32K 64K)
# L1I_ASSOCS=()   # e.g., (2 4)
# L1D_SIZES=()    # e.g., (16K 32K 64K)
# L1D_ASSOCS=()   # e.g., (2 4)
# LL_SIZES=()     # e.g., (1M 4M 8M)
# LL_ASSOCS=()    # e.g., (8 16)

# Sanity checks so students can't forget to edit this
if [ ${#LINE_SIZES[@]} -eq 0 ] ||
   [ ${#L1I_SIZES[@]}  -lt 2 ] ||
   [ ${#L1I_ASSOCS[@]} -lt 2 ] ||
   [ ${#L1D_SIZES[@]}  -lt 3 ] ||
   [ ${#L1D_ASSOCS[@]} -lt 2 ] ||
   [ ${#LL_SIZES[@]}   -lt 2 ] ||
   [ ${#LL_ASSOCS[@]}  -lt 2 ]; then
  echo "ERROR: You must edit sweep_cachesim.sh and choose non-empty arrays:"
  echo "  LINE_SIZES, L1I_SIZES, L1I_ASSOCS, L1D_SIZES, L1D_ASSOCS, LL_SIZES, LL_ASSOCS."
  echo "Make sure you use Bash array syntax: L1D_SIZES=(16K 32K 64K)"
  exit 1
fi

mkdir -p results

# Build benchmark once
if [[ ! -x ./sort_bench ]]; then
  echo "[build] gcc -O2 -fno-tree-vectorize -o sort_bench sort_bench.c"
  gcc -O2 -fno-tree-vectorize -o sort_bench sort_bench.c
fi

config_id=0

for ALG in "${ALGS[@]}"; do
  for LINE in "${LINE_SIZES[@]}"; do
    for L1I_SZ in "${L1I_SIZES[@]}"; do
      for L1I_AS in "${L1I_ASSOCS[@]}"; do
        for L1D_SZ in "${L1D_SIZES[@]}"; do
          for L1D_AS in "${L1D_ASSOCS[@]}"; do
            for LL_SZ in "${LL_SIZES[@]}"; do
              for LL_AS in "${LL_ASSOCS[@]}"; do
                config_id=$((config_id + 1))
                OUTFILE="results/${ALG}_N${N}_LINE-${LINE}_L1I-${L1I_SZ}-${L1I_AS}_L1D-${L1D_SZ}-${L1D_AS}_LL-${LL_SZ}-${LL_AS}.log"
                echo "[$config_id] ALG=${ALG} N=${N} LINE=${LINE} L1I=${L1I_SZ}/${L1I_AS} L1D=${L1D_SZ}/${L1D_AS} LL=${LL_SZ}/${LL_AS}"
                {
                  echo "CONFIG ALG=${ALG} N=${N} LINE_SIZE=${LINE} L1I_SIZE=${L1I_SZ} L1I_ASSOC=${L1I_AS} L1D_SIZE=${L1D_SZ} L1D_ASSOC=${L1D_AS} LL_SIZE=${LL_SZ} LL_ASSOC=${LL_AS}"
                  "${DRRUN}" -t drcachesim \
                    -line_size "$LINE" \
                    -L1I_size "$L1I_SZ" -L1I_assoc "$L1I_AS" \
                    -L1D_size "$L1D_SZ" -L1D_assoc "$L1D_AS" \
                    -LL_size  "$LL_SZ"  -LL_assoc  "$LL_AS" \
                    -- ./sort_bench "$ALG" "$N"
                } &> "$OUTFILE"
              done
            done
          done
        done
      done
    done
  done
done

echo "Total configs run: $config_id"
