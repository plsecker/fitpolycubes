#!/usr/bin/env python3
"""Emit per-entry certificate JSON with a canonical representative solution
(coordinates), class data and engine provenance."""
import json
import os
import sys

BASE = "/home/psecker2/Work/sicherman-six-yellow"

def coord_of_id(i):
    return [i % 5, (i // 5) % 5, i // 25]

def main():
    certdir = os.path.join(BASE, "certificates")
    os.makedirs(certdir, exist_ok=True)
    sys.path.insert(0, BASE)
    import family_classes as FC
    from analyze_entry import load_rows, load_dump, verify_and_filter

    keys = ["FG", "FGp", "GSp", "IS", "ISp", "ST"]
    for key in keys:
        rows, piece_of = load_rows(key)
        dump = load_dump(key)
        valid, single, bad = verify_and_filter(rows, piece_of, dump)
        tups = [t for t, _, _ in valid]
        ids_list = [i for _, _, i in valid]
        rep_idx = min(range(len(tups)), key=lambda k: FC.canonical(tups[k])) if tups else None
        rep_ids = list(ids_list[rep_idx]) if rep_idx is not None else []
        placements_out = []
        for i in rep_ids:
            placements_out.append({
                "piece": piece_of[i],
                "cells_ids": list(rows[i]),
                "cells_coords": [coord_of_id(c) for c in rows[i]],
            })
        cert = {
            "entry": key,
            "canonical_representative": {
                "placement_ids": rep_ids,
                "placements": placements_out,
            },
            "counts": {
                "raw_distinct_solutions": len(tups),
                "proper_rotation_classes": len({FC.canonical_proper(s) for s in tups}),
                "reflection_inclusive_classes_intersecting_entry": len({FC.canonical(s) for s in tups}),
            },
            "verification": {
                "dump_lines": len(dump),
                "valid_pair_solutions": len(valid),
                "single_type": len(single),
                "malformed": len(bad),
            },
        }
        with open(os.path.join(certdir, "%s_certificate.json" % key), "w") as f:
            json.dump(cert, f, indent=2)
        print("wrote", key)

if __name__ == "__main__":
    main()
