#!/usr/bin/env python3
"""Write full-union placement files per entry (mirrors via reflection)."""
import json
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

summary = json.load(open(os.path.join(D, "summary.json")))
piece_files = {L: load_piece(L) for L in ["F", "G", "I", "S", "T"]}
piece_files["G'"] = reflect(piece_files["G"])
piece_files["S'"] = reflect(piece_files["S"])

for key, e in summary["entries"].items():
    p1, p2 = e["pieces"]
    union = sorted(piece_files[p1] | piece_files[p2])
    with open(os.path.join(D, "pair_%s_full.txt" % key), "w") as f:
        f.write("%d\n" % len(union))
        for r in union:
            f.write(" ".join(str(i) for i in r) + "\n")
    print(key, len(union), "pieces", p1, p2)
