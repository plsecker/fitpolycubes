#!/usr/bin/env python3
"""Generate placements + roots for the six yellow Sicherman entries (5x5x5).

Entries (row x col in the catalogue table):
    F+G, F+G', G+S', I+S, I+S', S+T
G' = mirror of G, S' = mirror of S.

Design (independent implementation; mirrors the certified campaign convention):
  - cell id = x + 5y + 25z, (x,y,z) in [0,5)^3
  - placements = proper rotations (24 det=+1 signed permutation matrices) of
    each piece, translated into the box; mirrors handled by generating from
    mirror-reflected base coordinates.
  - per pair: union placement file minus a root-covering placement; roots are
    orbits of origin-covering placements under the cyclic (corner) subgroup;
    one root per orbit, with the orbit representative included and all other
    origin-covering placements excluded.
Outputs under placements/:
  piece_<X>.txt            each piece's placement list (count header)
  pair_<KEY>_root<k>.txt   root placement files
  rowmap_<KEY>_root<k>.json
  summary.json
"""
import hashlib
import itertools
import json
import os
import sys

# ---------------------------------------------------------------- geometry
PIECES = {
    "F": [(1,0,0),(0,1,0),(1,1,0),(1,2,0),(2,2,0)],
    "G": [(0,0,0),(1,0,0),(1,1,0),(1,1,1),(2,1,1)],
    "I": [(0,0,0),(1,0,0),(2,0,0),(3,0,0),(4,0,0)],
    "S": [(0,0,0),(1,0,0),(2,0,0),(0,0,1),(2,1,0)],
    "T": [(0,0,0),(1,0,0),(2,0,0),(1,1,0),(1,2,0)],
}

BOX = (5, 5, 5)

ENTRIES = [   # key, piece A, piece B (mirror pieces use "'" suffix)
    ("FG",  "F", "G"),
    ("FGp", "F", "G'"),
    ("GSp", "G", "S'"),
    ("IS",  "I", "S"),
    ("ISp", "I", "S'"),
    ("ST",  "S", "T"),
]

def cell_id(p):
    x, y, z = p
    return int(x) + 5 * int(y) + 25 * int(z)

def id_to_cell(i):
    return (i % 5, (i // 5) % 5, i // 25)

def normalize_cells(cells):
    mn = [min(c[i] for c in cells) for i in range(3)]
    return tuple(sorted(tuple(int(c[i]) - mn[i] for i in range(3)) for c in cells))

def mirror_coords(coords):
    return [(-c[0], c[1], c[2]) for c in coords]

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

def apply_m(m, p):
    return tuple(sum(m[i][j]*int(p[j]) for j in range(3)) for i in range(3))

def generate_placements(coords):
    orients = set()
    for m in ROTS:
        orients.add(normalize_cells([apply_m(m, p) for p in coords]))
    placements = set()
    for oc in orients:
        ext = [max(c[i] for c in oc) + 1 for i in range(3)]
        for dx in range(BOX[0] - ext[0] + 1):
            for dy in range(BOX[1] - ext[1] + 1):
                for dz in range(BOX[2] - ext[2] + 1):
                    ids = tuple(sorted(cell_id((c[0]+dx, c[1]+dy, c[2]+dz)) for c in oc))
                    placements.add(ids)
    return placements, orients

def hash_placement_set(placements):
    txt = "".join(" ".join(str(i) for i in row) + "\n" for row in sorted(placements))
    return hashlib.sha256(txt.encode()).hexdigest()

def face_connected(coords):
    cs = set(coords)
    seen = {coords[0]}
    stack = [coords[0]]
    while stack:
        x, y, z = stack.pop()
        for d in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)):
            q = (x+d[0], y+d[1], z+d[2])
            if q in cs and q not in seen:
                seen.add(q)
                stack.append(q)
    return len(seen) == 5

def cyclic_perm_maps():
    def t1(ids):
        out = []
        for i in ids:
            x, y, z = i % 5, (i // 5) % 5, i // 25
            out.append(y + 5*z + 25*x)
        return tuple(sorted(out))
    def t2(ids):
        out = []
        for i in ids:
            x, y, z = i % 5, (i // 5) % 5, i // 25
            out.append(z + 5*x + 25*y)
        return tuple(sorted(out))
    return [lambda t: t, t1, t2]

TRANSFORMS = cyclic_perm_maps()

def orbit_key(ids):
    return min(f(ids) for f in TRANSFORMS)

# ------------------------------------------------------------------ main
def main():
    d = os.path.dirname(os.path.abspath(__file__))
    pdir = os.path.join(d, "placements")
    os.makedirs(pdir, exist_ok=True)

    piece_pl = {}
    piece_info = {}
    for letter in ["F", "G", "I", "S", "T"]:
        coords = PIECES[letter]
        assert len(coords) == 5 and len(set(coords)) == 5
        assert face_connected(coords), letter
        pl, orients = generate_placements(coords)
        mpl, _ = generate_placements(mirror_coords(coords))
        achiral = (mpl == pl)
        info = {
            "coords": coords,
            "n_orientations": len(orients),
            "n_placements": len(pl),
            "sha256": hash_placement_set(pl),
            "achiral": achiral,
            "mirror_disjoint": not achiral and not (pl & mpl),
            "n_mirror_placements": len(mpl),
        }
        piece_pl[letter] = pl
        piece_info[letter] = info
        if not achiral:
            piece_pl[letter + "'"] = mpl
            piece_info[letter + "'"] = {
                "base": letter,
                "coords": mirror_coords(coords),
                "n_orientations": info["n_orientations"],
                "n_placements": len(mpl),
                "sha256": hash_placement_set(mpl),
                "achiral": False,
                "is_mirror": True,
            }
        with open(os.path.join(pdir, "piece_%s.txt" % letter), "w") as f:
            f.write("%d\n" % len(pl))
            for row in sorted(pl):
                f.write(" ".join(str(i) for i in row) + "\n")

    # pairwise disjointness: no placement belongs to two different pieces
    letters = list(piece_pl)
    for a, b in itertools.combinations(letters, 2):
        inter = piece_pl[a] & piece_pl[b]
        assert not inter, "placement overlap %s %s (%d)" % (a, b, len(inter))

    summary = {
        "box": [5, 5, 5],
        "cell_id_map": "id = x + 5y + 25z",
        "rotations": "24 proper rotations (det=+1); reflections excluded from placement sets",
        "pieces": piece_info,
        "entries": {},
    }

    for key, p1, p2 in ENTRIES:
        pl1, pl2 = piece_pl[p1], piece_pl[p2]
        union_map = {}
        for p in pl1:
            union_map[p] = p1
        for p in pl2:
            assert p not in union_map, "overlap in entry %s" % key
            union_map[p] = p2
        union = set(union_map)
        origin = [p for p in union if 0 in p]

        for p in union:
            for f in TRANSFORMS:
                assert f(p) in union_map, "H-transform not closed %s" % key
                assert union_map[f(p)] == union_map[p]

        orbits = {}
        for p in origin:
            k = orbit_key(p)
            orbits.setdefault(k, []).append(p)

        pinfo = {
            "key": key,
            "pieces": [p1, p2],
            "union_placements": len(union),
            "origin_covering_total": len(origin),
            "origin_covering_by_piece": {
                p1: sum(1 for p in origin if union_map[p] == p1),
                p2: sum(1 for p in origin if union_map[p] == p2),
            },
            "n_orbits": len(orbits),
            "roots": [],
        }
        rest = sorted([p for p in union if 0 not in p])
        for k, (orbkey, members) in enumerate(sorted(orbits.items())):
            rep = orbkey
            assert rep in union_map and 0 in rep
            for p in members:
                assert orbit_key(p) == orbkey
            full = sorted(rest + [rep])
            fname = "pair_%s_root%d.txt" % (key, k)
            fpath = os.path.join(pdir, fname)
            with open(fpath, "w") as f:
                f.write("%d\n" % len(full))
                for row in full:
                    f.write(" ".join(str(i) for i in row) + "\n")
            fhash = hashlib.sha256(open(fpath, "rb").read()).hexdigest()
            rowmap = {
                "entry": key,
                "root_index": k,
                "root_row": full.index(rep),
                "root_piece": union_map[rep],
                "root_cells": list(rep),
                "orbit_size": len(members),
                "n_rows": len(full),
                "file_sha256": fhash,
                "rows": [[union_map[r], list(r)] for r in full],
            }
            rname = "rowmap_%s_root%d.json" % (key, k)
            with open(os.path.join(pdir, rname), "w") as f:
                json.dump(rowmap, f)
            pinfo["roots"].append({
                "root_index": k,
                "root_piece": union_map[rep],
                "root_cells": list(rep),
                "orbit_size": len(members),
                "file": fname,
                "rowmap": rname,
                "n_rows": len(full),
                "sha256": fhash,
            })
        summary["entries"][key] = pinfo
        print("ENTRY %s: union=%d origin=%d %s orbits=%d" % (
            key, len(union), len(origin), pinfo["origin_covering_by_piece"], len(orbits)))

    with open(os.path.join(pdir, "summary.json"), "w") as f:
        json.dump(summary, f, indent=2)
    print("summary written to", os.path.join(pdir, "summary.json"))

if __name__ == "__main__":
    main()
