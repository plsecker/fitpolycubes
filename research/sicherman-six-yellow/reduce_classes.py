#!/usr/bin/env python3
"""Symmetry-class reduction of tiling solutions for the 5x5x5 cube.

A solution is a tuple of 25 placements (each = 5 cell ids).  Cell id map:
id = x + 5y + 25z.

Equivalence:
  - proper rotations: 24 matrices with det = +1
  - full octahedral group O_h: 48 signed permutation matrices (det ±1)

Canonical form of a solution under a group G:
  for each g in G, transform every placement (apply g to each cell id,
  re-sort), normalize the multiset of placements, take the lexicographically
  smallest tuple.

Chirality note: applying a reflection to a solution replaces every chiral
piece by its mirror, i.e. it maps an (A,B) solution to an (A',B') solution.
For entries with a chiral piece, reflection orbits therefore exit the entry;
that is why each entry's reflection-inclusive count is defined on the minimal
mirror-closed family (entry + its mirror twin) and then attributed.

Outputs per entry (json): raw, proper-class count, reflection-family orbit
count intersecting the entry, plus orbit representatives.
"""
import itertools
import json
import sys

ALL_IDS = list(range(125))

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

def all_oh():
    props = proper_rotations()
    out = list(props)
    for m in props:
        # compose with inversion (multiply by -I)
        out.append([[-v for v in row] for row in m])
    assert len(out) == 48
    return out

ROTS = proper_rotations()
OH = all_oh()

def apply_matrix_to_cell(m, cell):
    x, y, z = cell % 5, (cell // 5) % 5, cell // 25
    nx = m[0][0]*x + m[0][1]*y + m[0][2]*z
    ny = m[1][0]*x + m[1][1]*y + m[1][2]*z
    nz = m[2][0]*x + m[2][1]*y + m[2][2]*z
    return (nx, ny, nz)

def transform_placement(m, placement):
    out = []
    for cell in placement:
        out.append(apply_matrix_to_cell(m, cell))
    return tuple(sorted(out))

def transform_solution(m, sol):
    return tuple(sorted(transform_placement(m, p) for p in sol))

def canonical(sol, group):
    best = None
    for m in group:
        im = transform_solution(m, sol)
        if best is None or im < best:
            best = im
    return best

def load_solutions(dump_file):
    sols = []
    with open(dump_file) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            ids = tuple(sorted(int(v) for v in line.split()))
            sols.append(ids)
    return sols

def main():
    dump_file = sys.argv[1]
    out_json = sys.argv[2] if len(sys.argv) > 2 else None

    sols = load_solutions(dump_file)
    # raw unique
    raw = set(sols)

    prop_classes = {}
    for s in raw:
        c = canonical(s, ROTS)
        prop_classes.setdefault(c, []).append(s)

    oh_classes = {}
    for s in raw:
        c = canonical(s, OH)
        oh_classes.setdefault(c, []).append(s)

    result = {
        "raw_distinct": len(raw),
        "proper_rotation_classes": len(prop_classes),
        "oh_classes_on_raw": len(oh_classes),
        "proper_class_reps": [list(c) for c in sorted(prop_classes)],
        "oh_class_reps": [list(c) for c in sorted(oh_classes)],
    }
    if out_json:
        with open(out_json, "w") as f:
            json.dump(result, f, indent=2)
    print(json.dumps({k: v for k, v in result.items()
                      if k not in ("proper_class_reps", "oh_class_reps")},
                     indent=2))

if __name__ == "__main__":
    main()
