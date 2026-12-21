#!/usr/bin/env python3
"""Read-only verification of all six result counts and certificate hashes.

Recomputes from the raw dumps (identical verified to analyze_entry.py) and
compares against the * analysis JSONs and certificate files.  Writes nothing.
"""
import hashlib
import json
import os
import sys

BASE = "/home/psecker2/Work/sicherman-six-yellow"

def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

def main():
    sys.path.insert(0, BASE)
    import family_classes as FC
    from analyze_entry import load_rows, load_dump, verify_and_filter

    keys = ["FG", "FGp", "GSp", "IS", "ISp", "ST"]
    report = {"entries": {}, "certificates": {}, "analysis_files": {}}

    for key in keys:
        rows, piece_of = load_rows(key)
        dump = load_dump(key)
        valid, single, bad = verify_and_filter(rows, piece_of, dump)
        tups = [t for t, _, _ in valid]
        proper = {FC.canonical_proper(s) for s in tups}
        oh = {FC.canonical(s) for s in tups}
        counts = {
            "raw_pair_solutions": len(tups),
            "single_type": len(single),
            "malformed": len(bad),
            "proper_rotation_classes": len(proper),
            "oh_classes_intersecting_entry": len(oh),
        }
        # compare with recorded analysis json
        ap = os.path.join(BASE, "bench", "analysis", "%s.json" % key)
        with open(ap) as f:
            recorded = json.load(f)
        ok_raw = recorded["valid_pair_solutions"] == counts["raw_pair_solutions"]
        ok_prop = recorded["proper_rotation_classes"] == counts["proper_rotation_classes"]
        ok_oh = recorded["oh_classes_intersecting_entry"] == counts["oh_classes_intersecting_entry"]
        report["entries"][key] = {
            "recomputed": counts,
            "recorded_raw": recorded["valid_pair_solutions"],
            "recorded_proper": recorded["proper_rotation_classes"],
            "recorded_oh": recorded["oh_classes_intersecting_entry"],
            "match": ok_raw and ok_prop and ok_oh,
        }
        # certificate hash
        cp = os.path.join(BASE, "certificates", "%s_certificate.json" % key)
        report["certificates"][key + "_certificate.json"] = sha(cp)
        report["analysis_files"][key + ".json"] = sha(ap)

    fam_path = os.path.join(BASE, "bench", "analysis", "family_classes.json")
    report["analysis_files"]["family_classes.json"] = sha(fam_path)
    report["certificates"]["manifest_note"] = "certificate hashes (sha256) above"

    print(json.dumps(report, indent=2))
    allmatch = all(v["match"] for v in report["entries"].values())
    print("ALL MATCH:", allmatch)
    sys.exit(0 if allmatch else 1)

if __name__ == "__main__":
    main()
