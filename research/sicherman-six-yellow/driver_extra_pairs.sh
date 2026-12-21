#!/bin/bash
# Extra mirror-pair censuses (G+S, G'+S, G'+S') with engine A.
set -u
cd /home/psecker2/Work/sicherman-six-yellow || exit 1
SOLVER=/home/psecker2/pentacube-worker/fitpolycubes/releases/QR_CPP_20261212_001/source/solver_ckpt
mkdir -p bench/results_extra

python3 write_pair_full.py G S placements/pair_GS_extra.txt
python3 write_pair_full.py "G'" S placements/pair_GpS_extra.txt
python3 write_pair_full.py "G'" "S'" placements/pair_GpSp_extra.txt

for f in pair_GS_extra pair_GpS_extra pair_GpSp_extra; do
  echo "=== $f ==="
  nice -n 10 timeout 180 "$SOLVER" X 5 5 5 placements/$f.txt 0 --parallel=1 \
      > bench/results_extra/$f.log 2>&1
  grep -E "Placements loaded|Nodes|Solutions|Time" bench/results_extra/$f.log
done
