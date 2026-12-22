#!/usr/bin/env python3
"""Quick sanity: placement counts for Sicherman pieces F,G,I,S,T (+ mirrors G',S').

Cross-checks two independent generators:
  (1) repo canonical: common.registry + common.polycube_utils.generate_placements
  (2) from-scratch in this file (own 24 signed-permutation det=+1 matrices)
and computes per-piece chirality (mirror placement set vs proper set).
"""
import hashlib
import itertools
import json
import sys

REPO = "/home/psecker2/pentacube-worker/fitpolycubes"
sys.path.insert(0, REPO)

from common.registry import PENTACUBES
from common.polycube_utils import generate_placements

BOX = (5, 5, 5)

PIECES = {
    "F": [(1,0,0),(0,1,0),(1,1,0),(1,2,0),(2,2,0)],
    "G": [(0,0,0),(1,0,0),(1,1,0),(1,1,1),(2,1,1)],
    "I": [(0,0,0),(1,0,0),(2,0,0),(3,0,0),(4,0,0)],
    "S": [(0,0,0),(1,0,0),(2,0,0),(0,0,1),(2,1,0)],
    "T": [(0,0,0),(1,0,0),(2,0,0),(1,1,0),(1,2,0)],
}

def cell_id(p):
    x, y, z = p
    return int(x) + 5 * int(y) + 25 * int(z)

def normalize_cells(cells):
    mn = [min(c[i] for c in cells) for i in range(3)]
    return tuple(sorted(tuple(int(c[i]) - mn[i] for i in range(3)) for c in cells))

def my_rotations():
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

MY_ROTS = my_rotations()

def apply_m(m, p):
    return tuple(sum(m[i][j]*int(p[j]) for j in range(3)) for i in range(3))

def my_generate_placements(coords):
    orients = {}
    for m in MY_ROTS:
        oc = normalize_cells([apply_m(m, p) for p in coords])
        orients[oc] = True
    placements = set()
    for oc in orients:
        ext = [max(c[i] for c in oc) + 1 for i in range(3)]
        for dx in range(BOX[0] - ext[0] + 1):
            for dy in range(BOX[1] - ext[1] + 1):
                for dz in range(BOX[2] - ext[2] + 1):
                    ids = tuple(sorted(cell_id((c[0]+dx, c[1]+dy, c[2]+dz)) for c in oc))
                    placements.add(ids)
    return placements, set(orients.keys())

def repo_placements(coords):
    import numpy as np
    pl, _ = generate_placements(np.array(coords), BOX, break_symmetry=False)
    return set(tuple(sorted(cell_id(p) for p in cells)) for cells in pl.values())

def hash_placement_set(placements):
    txt = "".join(" ".join(str(i) for i in row) + "\n" for row in sorted(placements))
    return hashlib.sha256(txt.encode()).hexdigest()

def mirror_coords(coords):
    return [(-c[0], c[1], c[2]) for c in coords]

def main():
    out = {}
    for letter in ["F", "G", "I", "S", "T"]:
        coords = PIECES[letter]
        repo_coords = [tuple(int(v) for v in row) for row in PENTACUBES[letter]]
        assert sorted(coords) == sorted(repo_coords), "coords mismatch %s" % letter
        rp = repo_placements(coords)
        mp, orients = my_generate_placements(coords)
        assert rp == mp, "placement mismatch %s" % letter
        mcoords = mirror_coords(coords)
        mm, morients = my_generate_placements(mcoords)
        achiral = mm == mp
        info = {
            "coords": coords,
            "n_orientations": len(orients),
            "n_placements": len(mp),
            "sha256": hash_placement_set(mp),
            "achiral": achiral,
            "n_mirror_placements": len(mm),
            "proper_mirror_overlap": len(mp & mm),
        }
        out[letter] = info
        print(letter, info)
        # also store mirror placement set as piece letter + "'"
        if not achiral:
            out[letter + "\u2032"] = {
                "base": letter,
                "n_placements": len(mm),
                "sha256": hash_placement_set(mm),
                "is_mirror": True,
            }
            print(letter + "\u2032", out[letter + "\u2032"])
    print(json.dumps(out, indent=2))

if __name__ == "__main__":
    main()
