#!/usr/bin/env python3
"""Write row->piece maps for full-union files."""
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

piece_files = {L: load_piece(L) for L in ["F", "G", "I", "S", "T"]}
piece_files["G'"] = reflect(piece_files["G"])
piece_files["S'"] = reflect(piece_files["S"])

summary = json.load(open(os.path.join(D, "summary.json")))
for key, e in summary["entries"].items():
    p1, p2 = e["pieces"]
    union = sorted(piece_files[p1] | piece_files[p2])
    row_to_piece = {}
    for i, r in enumerate(union):
        if r in piece_files[p1]:
            row_to_piece[i] = p1
        else:
            row_to_piece[i] = p2
    with open(os.path.join(D, "rowmap_%s_full.json" % key), "w") as f:
        json.dump(row_to_piece, f)
    print(key, len(union), "rows mapped")
