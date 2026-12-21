#!/usr/bin/env python3
"""Verify solver dumps: every solution = 25 placements covering 125 cells exactly
once; every placement must be a valid placement of one of the two pieces; count
mixtures; filter to pair solutions (>=1 copy of each piece)."""
import json
import sys

def load_full(placements_file):
    rows = []
    with open(placements_file) as f:
        n = int(f.readline())
        for _ in range(n):
            rows.append(tuple(int(v) for v in f.readline().split()))
    return rows

def main():
    placements_file = sys.argv[1]
    dump_file = sys.argv[2]
    piece_of_row_file = sys.argv[3]  # json: {"row_i": "F"|"G", ...} or list
    out_json = sys.argv[4] if len(sys.argv) > 4 else None

    rows = load_full(placements_file)
    n = len(rows)
    row_set = set(rows)
    with open(piece_of_row_file) as f:
        poc = json.load(f)
    if isinstance(poc, list):
        assert len(poc) == n
        piece_of = dict(enumerate(poc))
    else:
        piece_of = {int(k): v for k, v in poc.items()}

    valid = []
    bad = []
    single_type = []
    with open(dump_file) as f:
        for ln, line in enumerate(f):
            line = line.strip()
            if not line:
                continue
            ids = [int(v) for v in line.split()]
            if len(ids) != 25:
                bad.append((ln, "len %d" % len(ids)))
                continue
            if len(set(ids)) != 25:
                bad.append((ln, "dup ids"))
                continue
            ok = True
            covered = 0
            pieces = set()
            for i in ids:
                if i < 0 or i >= n:
                    bad.append((ln, "id range"))
                    ok = False
                    break
                r = rows[i]
                pieces.add(piece_of.get(i, "?"))
                for c in r:
                    bit = 1 << c
                    if covered & bit:
                        bad.append((ln, "overlap"))
                        ok = False
                        break
                    covered |= bit
                if not ok:
                    break
            if not ok:
                continue
            if covered != (1 << 125) - 1:
                bad.append((ln, "cells %d" % bin(covered).count("1")))
                continue
            if len(pieces) < 2:
                single_type.append((ln, ids, tuple(sorted(pieces))))
                continue
            valid.append((ln, tuple(ids), tuple(sorted(pieces))))

    counts = {}
    for ln, ids, pieces in valid:
        key = tuple(sorted(pieces))
        counts[key] = counts.get(key, 0) + 1

    result = {
        "lines": sum(1 for _ in open(dump_file) if _.strip()),
        "valid_pair_solutions": len(valid),
        "single_type_solutions": len(single_type),
        "malformed": len(bad),
        "mixture_counts": {str(k): v for k, v in counts.items()},
    }
    if out_json:
        with open(out_json, "w") as f:
            json.dump({
                "result": result,
                "solutions": [{"line": ln, "ids": list(ids), "pieces": list(pieces)}
                              for ln, ids, pieces in valid],
                "single_type": [{"line": ln, "ids": list(ids), "pieces": list(pieces)}
                                for ln, ids, pieces in single_type[:20]],
            }, f, indent=2)
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
