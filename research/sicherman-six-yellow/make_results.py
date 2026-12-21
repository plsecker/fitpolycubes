#!/usr/bin/env python3
"""Build final SICHERMAN results JSON + certificates."""
import hashlib
import json
import os

BASE = "/home/psecker2/Work/sicherman-six-yellow"

def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

ENTRIES = {
    "FG": {
        "row": "F", "col": "G", "pair": "F+G",
        "png": "png/5-16-21.png",
        "family": ["FG", "FGp"],
        "published": "5-16-21.png",
    },
    "FGp": {
        "row": "F", "col": "G\u2032", "pair": "F+G\u2032",
        "png": "png/5-16-21.png",
        "family": ["FG", "FGp"],
        "published": "5-16-21.png",
    },
    "GSp": {
        "row": "G", "col": "S\u2032", "pair": "G+S\u2032",
        "png": "png/5-21-10r.png",
        "family": ["GSp", "GpS"],
        "published": "5-21-10r.png",
    },
    "IS": {
        "row": "I", "col": "S", "pair": "I+S",
        "png": "png/5-1-10.png",
        "family": ["IS", "ISp"],
        "published": "5-1-10.png",
    },
    "ISp": {
        "row": "I", "col": "S\u2032", "pair": "I+S\u2032",
        "png": "png/5-1-10.png",
        "family": ["IS", "ISp"],
        "published": "5-1-10.png",
    },
    "ST": {
        "row": "S", "col": "T", "pair": "S+T",
        "png": "png/5-10-12.png",
        "family": ["ST", "SpT"],
        "published": "5-10-12.png",
    },
}

def load_analysis(key):
    p = os.path.join(BASE, "bench", "analysis", "%s.json" % key)
    with open(p) as f:
        return json.load(f)

def load_family():
    p = os.path.join(BASE, "bench", "analysis", "family_classes.json")
    with open(p) as f:
        return json.load(f)

def main():
    family = load_family()
    results = {
        "title": "Sicherman 5x5x5 cube catalogue — six yellow (unique-tiling) entries — independent verification",
        "machine": "nz-vdi-psecker (10.16.0.163), user psecker2, Ubuntu 24.04.5 LTS",
        "date": "2026-12-22",
        "reference": "https://sicherman.net/c5cube2/index.html",
        "notation": {
            "cell_id": "x + 5y + 25z, (x,y,z) in [0,5)^3",
            "chirality_resolution": (
                "repo registry S coordinates are the mirror of Sicherman's S; "
                "S = mirror(repo S), S' = repo S; G,F,I,T as repo"),
            "engines": [
                "A: certified C++ solver_ckpt SHA-256 372950b15054fbf1efa66e6ff45b54e960be47e7a81a71368446271421e85fd4 (identical to published A+H census binary)",
                "B: independent pure-Python exact-cover solver (this audit); full enumeration cross-checked on one entry (raw count equality); structural verification on all solutions",
            ],
        },
        "entries": {},
        "red_validations": {},
        "artifacts": {},
    }

    for key, meta in ENTRIES.items():
        a = load_analysis(key)
        fam = family[meta["family"][0]]
        entry = {
            "catalogue_cell": {"row": meta["row"], "col": meta["col"]},
            "pair": meta["pair"],
            "published_tiling_image": meta["published"],
            "published_png_sha256": sha(os.path.join(BASE, meta["png"])),
            "raw_distinct_solutions": a["valid_pair_solutions"],
            "single_type_solutions": a["single_type_solutions"],
            "malformed_dump_lines": a["malformed"],
            "mixture_counts": a["mixture_counts"],
            "proper_rotation_classes": a["proper_rotation_classes"],
            "proper_class_size_hist": a["proper_class_size_hist"],
            "reflection_inclusive_classes_intersecting_entry": a["oh_classes_intersecting_entry"],
            "oh_class_size_hist": a["oh_class_size_hist"],
            "family": {
                "members": meta["family"],
                "union_raw_solutions": fam["n_union"],
                "reflection_inclusive_classes_family_total": fam["affine_classes_total_family"],
                "reflection_inclusive_class_size_hist": fam["affine_class_size_hist"],
            },
            "uniqueness": {
                "unique_up_to_all_cube_symmetries": a["oh_classes_intersecting_entry"] == 1,
                "unique_up_to_proper_rotations_only": a["proper_rotation_classes"] == 1,
            },
        }
        results["entries"][key] = entry

    for rk in ["GGp_red", "GT_red", "TW_red", "FX_red"]:
        p = os.path.join(BASE, "bench", "dumps", "%s_cpp.log" % rk)
        txt = open(p).read()
        import re
        m = re.search(r"^Solutions: (\d+)", txt, re.M)
        results["red_validations"][rk] = int(m.group(1)) if m else None

    results["artifacts"] = {
        "html_index_sha256": sha(os.path.join(BASE, "sicherman_c5cube2_index.html")),
        "nomenclature_html_sha256": sha(os.path.join(BASE, "sicherman_c5nomen.html")),
        "solver_sha256": "372950b15054fbf1efa66e6ff45b54e960be47e7a81a71368446271421e85fd4",
    }

    out = os.path.join(BASE, "SICHERMAN_SIX_YELLOW_SQUARES_RESULTS.json")
    with open(out, "w") as f:
        json.dump(results, f, indent=2)
    print("wrote", out)
    print(json.dumps(results, indent=2))

if __name__ == "__main__":
    main()
