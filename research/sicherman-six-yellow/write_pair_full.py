#!/usr/bin/env python3
"""Write full-union placement file for an arbitrary pair.

Usage: write_pair_full.py <pieceA> <pieceB> <outfile>
Piece names: F G I S T (mirror = letter + "'", e.g. S').
"""
import sys
import os

D = "/home/psecker2/Work/sicherman-six-yellow/placements"

def load_piece(letter):
    lines = open(os.path.join(D, "piece_%s.txt" % letter)).read().strip().splitlines()
    return set(tuple(int(v) for v in line.split()) for line in lines[1:])

def reflect(rows):
    out = set()
    for r in rows:
        nr = []
        for cell in r:
            x, y, z = cell % 5, (cell // 5) % 5, cell // 25
            nr.append((4 - x) + 5 * y + 25 * z)
        out.add(tuple(sorted(nr)))
    return out

def get(letter):
    if letter.endswith("'"):
        return reflect(load_piece(letter[0]))
    return load_piece(letter)

def main():
    a, b, out = sys.argv[1], sys.argv[2], sys.argv[3]
    ua, ub = get(a), get(b)
    assert not (ua & ub), "overlap"
    union = sorted(ua | ub)
    with open(out, "w") as f:
        f.write("%d\n" % len(union))
        for r in union:
            f.write(" ".join(str(i) for i in r) + "\n")
    # also write piece map
    mp = out.replace(".txt", ".json")
    rows = {tuple(r): (a if r in ua else b) for r in union}
    with open(mp, "w") as f:
        json.dump({i: rows[r] for i, r in enumerate(union)}, f)
    print(len(union))

if __name__ == "__main__":
    import json
    main()
