#!/usr/bin/env python3
"""Build final (true-label) union placement files + rowmaps for the six yellow
entries and for red-cell validation runs.

CHIRALITY LABEL RESOLUTION (see audit): the repo registry's S coordinates are
the mirror image of Sicherman's S, i.e. they are S'.  Hence:
    true S  = reflect(repo S)
    true S' = repo S
G, F, I, T are as in the registry (G achiral-safe by the G+G' red test and
by the G/S consistency analysis).
"""
import json
import os
import sys

D = "/home/psecker2/Work/sicherman-six-yellow/placements"

def load_piece(letter):
    if letter == "X":
        return generate_piece("X", [(1,0,0),(0,1,0),(1,1,0),(1,2,0),(2,1,0)])
    if letter == "W":
        return generate_piece("W", [(0,0,0),(1,0,0),(1,1,0),(2,1,0),(2,2,0)])
    lines = open(os.path.join(D, "piece_%s.txt" % letter)).read().strip().splitlines()
    return set(tuple(int(v) for v in line.split()) for line in lines[1:])

def generate_piece(name, coords):
    import itertools
    rows = []
    for perm in itertools.permutations(range(3)):
        for signs in itertools.product((1, -1), repeat=3):
            m = [[0]*3 for _ in range(3)]
            for i in range(3):
                m[i][perm[i]] = signs[i]
            det = (m[0][0]*(m[1][1]*m[2][2]-m[1][2]*m[2][1])
                   - m[0][1]*(m[1][0]*m[2][2]-m[1][2]*m[2][0])
                   + m[0][2]*(m[1][0]*m[2][1]-m[1][1]*m[2][0]))
            if det == 1:
                rows.append(m)
    orients = set()
    for m in rows:
        oc = []
        for c in coords:
            nx = m[0][0]*c[0]+m[0][1]*c[1]+m[0][2]*c[2]
            ny = m[1][0]*c[0]+m[1][1]*c[1]+m[1][2]*c[2]
            nz = m[2][0]*c[0]+m[2][1]*c[1]+m[2][2]*c[2]
            oc.append((nx, ny, nz))
        mn = [min(v[i] for v in oc) for i in range(3)]
        orients.add(tuple(sorted(tuple(v[i]-mn[i] for i in range(3)) for v in oc)))
    placements = set()
    for oc in orients:
        ext = [max(v[i] for v in oc)+1 for i in range(3)]
        for dx in range(5-ext[0]+1):
            for dy in range(5-ext[1]+1):
                for dz in range(5-ext[2]+1):
                    ids = tuple(sorted((v[0]+dx)+5*(v[1]+dy)+25*(v[2]+dz) for v in oc))
                    placements.add(ids)
    return placements

def reflect(rows):
    out = set()
    for r in rows:
        nr = []
        for cell in r:
            x, y, z = cell % 5, (cell // 5) % 5, cell // 25
            nr.append((4 - x) + 5 * y + 25 * z)
        out.add(tuple(sorted(nr)))
    return out

# true labels -> placement sets
PIECE_SETS = {
    "F": load_piece("F"),
    "G": load_piece("G"),
    "I": load_piece("I"),
    "T": load_piece("T"),
    "S": reflect(load_piece("S")),   # true S = mirror of repo S
    "S'": load_piece("S"),           # true S' = repo S
    "G'": reflect(load_piece("G")),
}

# entries: key -> (pieceA, pieceB, in_audit)
ENTRIES = [
    ("FG",  "F", "G",  True),
    ("FGp", "F", "G'", True),
    ("GSp", "G", "S'", True),
    ("IS",  "I", "S",  True),
    ("ISp", "I", "S'", True),
    ("ST",  "S", "T",  True),
    ("GpS", "G'", "S", False),   # mirror twin of GSp
    ("SpT", "S'", "T", False),   # mirror twin of ST
    # red-cell validations (extra)
    ("GGp_red", "G", "G'", False),
    ("GT_red",  "G", "T",  False),
    ("TW_red",  "T", "W",  False),
    ("FX_red",  "F", "X",  False),
]

def build(key, a, b, outdir):
    ua, ub = PIECE_SETS[a], PIECE_SETS[b]
    assert not (ua & ub), "overlap %s" % key
    union = sorted(ua | ub)
    fpath = os.path.join(outdir, "pair_%s_full.txt" % key)
    with open(fpath, "w") as f:
        f.write("%d\n" % len(union))
        for r in union:
            f.write(" ".join(str(i) for i in r) + "\n")
    rowmap = {i: (a if r in ua else b) for i, r in enumerate(union)}
    with open(fpath.replace(".txt", ".json"), "w") as f:
        json.dump(rowmap, f)
    return len(union)

def main():
    outdir = D
    manifest = {}
    for key, a, b, audit in ENTRIES:
        for L in (a, b):
            if L not in PIECE_SETS:
                PIECE_SETS[L] = load_piece(L)
        n = build(key, a, b, outdir)
        manifest[key] = {"pieces": [a, b], "n_placements": n, "audit": audit}
        print(key, a, b, n)
    with open(os.path.join(outdir, "manifest_final.json"), "w") as f:
        json.dump(manifest, f, indent=2)

if __name__ == "__main__":
    main()
