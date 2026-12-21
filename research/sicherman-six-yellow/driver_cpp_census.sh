#!/bin/bash
# Engine A census driver: certified C++ solver_ckpt, single-threaded, low priority.
set -u
cd /home/psecker2/Work/sicherman-six-yellow || exit 1
SOLVER=/home/psecker2/pentacube-worker/fitpolycubes/releases/QR_CPP_20261212_001/source/solver_ckpt
mkdir -p bench/results
declare -A ENTRIES=(
  [FG]="F G"
  [FGp]="F Gp"
  [GSp]="G Sp"
  [IS]="I S"
  [ISp]="I Sp"
  [ST]="S T"
)
for key in FG FGp GSp IS ISp ST; do
  echo "=== $key start $(date +%FT%T) ==="
  nice -n 10 "$SOLVER" "${ENTRIES[$key]%% *}" 5 5 5 placements/pair_${key}_full.txt 0 --parallel=1 \
      > bench/results/${key}_cpp.log 2>&1
  rc=$?
  echo "=== $key exit=$rc end $(date +%FT%T) ==="
done
echo "ALL DONE"
