#!/usr/bin/env python3
"""Analyze one entry: verify dump, filter pair solutions, count classes.

Usage: analyze_entry.py <key> ... (reads placements/pair_<key>_full.json rowmap
and bench/dumps/<key>_cpp.dump; writes bench/analysis/<key>.json)
"""
import itertools
import json
import os
import sys

BASE = "/home/psecker2/Work/sicherman-six-yellow"

def proper_rotations():
    out = []
    for perm in itertools.permutations(range(3)):
        for signs in itertools.product((1, -1), repeat=3):
            m = [[0] * 3 for _ in range(3)]
            for i in range(3):
                m[i][perm[i]] = signs[i]
            det = (m[0][0]*(m[1][1]*m[2][2]-m[1][2]*m[2][1])
                   - m[0][1]*(m[1][0]*m[2][2]-m[1][2]*m[2][0])
                   + m[0][2]*(m[1][0]*m[2][1]-m[1][1]*m[2][0]))
            if det == 1:
                out.append(m)
    assert len(out) == 24
    return out

ROTS = proper_rotations()
OH = ROTS + [[[-v for v in row] for row in m] for m in ROTS]
assert len(OH) == 48

def coord_of_id(i):
    return (i % 5, (i // 5) % 5, i // 25)

def to_coords(placement):
    return tuple(sorted(coord_of_id(c) for c in placement))

def apply_matrix_to_cell(m, cell):
    x, y, z = cell
    return (m[0][0]*x + m[0][1]*y + m[0][2]*z,
            m[1][0]*x + m[1][1]*y + m[1][2]*z,
            m[2][0]*x + m[2][1]*y + m[2][2]*z)

def transform_placement(m, placement):
    return tuple(sorted(apply_matrix_to_cell(m, c) for c in placement))

def transform_solution(m, sol):
    return tuple(sorted(transform_placement(m, p) for p in sol))

def canonical(sol, group):
    best = None
    for m in group:
        im = transform_solution(m, sol)
        if best is None or im < best:
            best = im
    return best

def load_rows(key):
    with open(os.path.join(BASE, "placements", "pair_%s_full.json" % key)) as f:
        rowmap = json.load(f)
    rows_path = os.path.join(BASE, "placements", "pair_%s_full.txt" % key)
    rows = []
    with open(rows_path) as f:
        n = int(f.readline())
        for _ in range(n):
            rows.append(tuple(int(v) for v in f.readline().split()))
    piece_of = {int(k): v for k, v in rowmap.items()}
    return rows, piece_of

def load_dump(key):
    path = os.path.join(BASE, "bench", "dumps", "%s_cpp.dump" % key)
    sols = []
    if os.path.exists(path):
        with open(path) as f:
            for line in f:
                line = line.strip()
                if line:
                    sols.append(tuple(sorted(int(v) for v in line.split())))
    return sols

def verify_and_filter(rows, piece_of, dump_sols, need_both=True):
    n = len(rows)
    row_set = set(rows)
    valid = []
    single = []
    bad = []
    for sol in dump_sols:
        if len(sol) != 25:
            bad.append(("len", sol)); continue
        if len(set(sol)) != 25:
            bad.append(("dup", sol)); continue
        covered = 0
        pieces = set()
        ok = True
        for i in sol:
            if i < 0 or i >= n:
                bad.append(("range", sol)); ok = False; break
            pieces.add(piece_of.get(i, "?"))
            for c in rows[i]:
                bit = 1 << c
                if covered & bit:
                    bad.append(("overlap", sol)); ok = False; break
                covered |= bit
            if not ok:
                break
        if not ok:
            continue
        if covered != (1 << 125) - 1:
            bad.append(("cells", sol)); continue
        tups = tuple(sorted(rows[i] for i in sol))
        coords = tuple(sorted(to_coords(rows[i]) for i in sol))
        labels = tuple(sorted(piece_of.get(i, "?") for i in sol))
        ids = tuple(sorted(sol))
        if len(pieces) < 2:
            single.append((coords, labels))
            continue
        valid.append((coords, labels, ids))
    return valid, single, bad

def mixture(valid):
    from collections import Counter
    out = Counter()
    for s in valid:
        # piece labels per tuple: reconstruct from rows of this entry is not
        # available here; skip (labels are attributed by caller)
        out[len(s)] += 0
    return out

def classes(valid, group):
    reps = {}
    for s in valid:
        c = canonical(s, group)
        reps.setdefault(c, []).append(s)
    return reps

def main():
    key = sys.argv[1]
    rows, piece_of = load_rows(key)
    dump = load_dump(key)
    valid, single, bad = verify_and_filter(rows, piece_of, dump)
    tups_list = [t for t, _, _ in valid]
    import family_classes as FC
    prop = {}
    for s in tups_list:
        prop.setdefault(FC.canonical_proper(s), []).append(s)
    oh = {}
    for s in tups_list:
        oh.setdefault(FC.canonical(s), []).append(s)
    from collections import Counter
    mix = Counter()
    for _, labels, _ in valid:
        mix[labels] += 1
    result = {
        "entry": key,
        "dump_lines": len(dump),
        "valid_pair_solutions": len(valid),
        "single_type_solutions": len(single),
        "malformed": len(bad),
        "mixture_counts": {str(k): v for k, v in sorted(mix.items())},
        "proper_rotation_classes": len(prop),
        "oh_classes_intersecting_entry": len(oh),
        "proper_class_size_hist": dict(Counter(len(v) for v in prop.values())),
        "oh_class_size_hist": dict(Counter(len(v) for v in oh.values())),
        "example_solution_cells": [list(tups_list[0])] if tups_list else [],
    }
    os.makedirs(os.path.join(BASE, "bench", "analysis"), exist_ok=True)
    out = os.path.join(BASE, "bench", "analysis", "%s.json" % key)
    with open(out, "w") as f:
        json.dump(result, f, indent=2)
    print(json.dumps({k: v for k, v in result.items()
                      if k != "example_solution_cells"}, indent=2))

if __name__ == "__main__":
    main()
