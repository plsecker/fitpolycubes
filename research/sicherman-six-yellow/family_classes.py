#!/usr/bin/env python3
"""Family-level symmetry analysis for the mirror families using AFFINE cube
symmetries (48 maps sending the 5x5x5 box onto itself).

Proper rotations: pure linear maps.  Improper symmetries (reflections /
inversion): linear map + translation, so the image stays in the box.

A solution is stored as a tuple of placements; each placement is a tuple of
5 cell-coordinate triples.  Cells are compared in coordinates throughout.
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

def apply_linear(M, cell):
    x, y, z = cell
    return (M[0][0]*x + M[0][1]*y + M[0][2]*z,
            M[1][0]*x + M[1][1]*y + M[1][2]*z,
            M[2][0]*x + M[2][1]*y + M[2][2]*z)

def cube_affine_maps():
    out = []
    corners = [(0, 0, 0), (4, 4, 4)]
    for M in OH:
        a = apply_linear(M, corners[0])
        b = apply_linear(M, corners[1])
        t = (-min(a[0], b[0]), -min(a[1], b[1]), -min(a[2], b[2]))
        im = [apply_linear(M, c) for c in corners]
        for v in im:
            assert all(0 <= v[k] + t[k] <= 4 for k in range(3))
        out.append((M, t))
    assert len(out) == 48
    return out

AFF = cube_affine_maps()

def apply_affine(M, t, cell):
    x, y, z = cell
    return (M[0][0]*x + M[0][1]*y + M[0][2]*z + t[0],
            M[1][0]*x + M[1][1]*y + M[1][2]*z + t[1],
            M[2][0]*x + M[2][1]*y + M[2][2]*z + t[2])

def transform_solution(M, t, sol):
    return tuple(sorted(
        tuple(sorted(apply_affine(M, t, c) for c in p)) for p in sol))

def canonical(sol):
    best = None
    for M, t in AFF:
        im = transform_solution(M, t, sol)
        if best is None or im < best:
            best = im
    return best

def canonical_proper(sol):
    best = None
    for M in ROTS:
        im = transform_solution(M, (0, 0, 0), sol)
        if best is None or im < best:
            best = im
    return best

def load_tups(key):
    from analyze_entry import load_rows, load_dump, verify_and_filter
    rows, piece_of = load_rows(key)
    dump = load_dump(key)
    valid, single, bad = verify_and_filter(rows, piece_of, dump)
    return [t for t, _, _ in valid]

def orbit_closure_check(key):
    tups = load_tups(key)
    solset = set(tups)
    orbits = []
    seen = set()
    failures = 0
    for s in tups:
        if s in seen:
            continue
        orb = set()
        for M, t in AFF:
            img = transform_solution(M, t, s)
            orb.add(img)
            if img not in solset:
                failures += 1
        orbits.append(orb)
        seen |= orb
    return {"entry": key,
            "n_solutions": len(tups),
            "n_affine_orbits": len(orbits),
            "images_outside_entry": failures,
            "orbit_sizes": sorted(set(len(o) for o in orbits))}

def family(key_a, key_b):
    a = load_tups(key_a)
    b = load_tups(key_b)
    union = set(a) | set(b)
    reps = {}
    for s in union:
        c = canonical(s)
        reps.setdefault(c, []).append(s)
    a_canons = {canonical(s) for s in a}
    b_canons = {canonical(s) for s in b}
    return {
        "family": "%s+%s" % (key_a, key_b),
        "n_a": len(a), "n_b": len(b),
        "n_union": len(union),
        "affine_classes_intersecting_a": len(a_canons),
        "affine_classes_intersecting_b": len(b_canons),
        "affine_classes_total_family": len(reps),
        "affine_class_size_hist": dict(sorted(
            {k: sum(1 for v in reps.values() if len(v) == k)
             for k in set(len(v) for v in reps.values())}.items())),
    }

def main():
    out = {}
    for pair in [("FG", "FGp"), ("IS", "ISp"), ("GSp", "GpS"), ("ST", "SpT")]:
        out[pair[0]] = family(*pair)
        print(json.dumps(out[pair[0]], indent=2))
    for key in ["FG", "IS", "ST", "GSp"]:
        c = orbit_closure_check(key)
        print("closure", c)
        out[key + "_closure"] = c
    with open(os.path.join(BASE, "bench", "analysis", "family_classes.json"), "w") as f:
        json.dump(out, f, indent=2)

if __name__ == "__main__":
    main()
