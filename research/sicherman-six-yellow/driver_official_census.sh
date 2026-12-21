#!/bin/bash
# Official census driver (engine A) with solution dumps for the six yellow
# entries, plus red-cell validation counts.
set -u
cd /home/psecker2/Work/sicherman-six-yellow || exit 1
SOLVER=/home/psecker2/pentacube-worker/fitpolycubes/releases/QR_CPP_20261212_001/source/solver_ckpt
mkdir -p bench/dumps

echo "=== AUDIT ENTRIES ==="
for key in FG FGp GSp IS ISp ST; do
  echo "--- $key"
  nice -n 10 "$SOLVER" X 5 5 5 placements/pair_${key}_full.txt 0 --parallel=1 \
      --dump=bench/dumps/${key}_cpp.dump > bench/dumps/${key}_cpp.log 2>&1
  echo "exit=$?"
  grep -E "^Placements loaded|^Nodes|^Solutions|^Time" bench/dumps/${key}_cpp.log
  wc -l < bench/dumps/${key}_cpp.dump
done

echo "=== RED VALIDATIONS ==="
for key in GGp_red GT_red TW_red FX_red; do
  echo "--- $key"
  nice -n 10 "$SOLVER" X 5 5 5 placements/pair_${key}_full.txt 0 --parallel=1 \
      > bench/dumps/${key}_cpp.log 2>&1
  echo "exit=$?"
  grep -E "^Placements loaded|^Nodes|^Solutions|^Time" bench/dumps/${key}_cpp.log
done
echo "ALL DONE"
