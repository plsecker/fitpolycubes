#!/usr/bin/env python3
"""Independent A+H witness certification.

Phase 1: read verify/AH_certificate.json, extract the fully-expanded example
         (25 placements), and verify every geometric property from scratch:
           - exactly 25 placements
           - exactly 8 A + 17 H
           - 125 distinct cells, no overlaps, no gaps
           - every placement is a legal proper-rotation orientation of the
             canonical A or H piece (24 det=+1 signed-permutation rotations;
             reflections excluded)
Phase 2: write a compact self-contained witness JSON (all coordinates needed to
         reconstruct the tiling without the solution dump), a verification
         markdown, and SHA256SUMS.txt.
Phase 3: re-read the saved witness JSON, reconstruct, re-run all checks, and
         verify recorded hashes.
"""
import hashlib
import itertools
import json
import os
import sys

# ---------------------------------------------------------------------------
# Canonical piece definitions (verified against common/registry.py and
# Sicherman/Shirakawa diagrams; independent rotation engine below).
# ---------------------------------------------------------------------------
PIECES = {
    "A": [(0,0,0),(1,0,0),(1,0,1),(0,1,0),(0,1,1)],
    "H": [(0,0,0),(1,0,0),(2,0,0),(2,1,1),(2,0,1)],
}
BOX = (5, 5, 5)
CELL_ID = lambda p: p[0] + 5*p[1] + 25*p[2]
ID_CELL = lambda i: (i % 5, (i // 5) % 5, i // 25)


def proper_rotation_matrices():
    """All 24 signed permutation matrices with determinant +1 (proper rotations)."""
    out = []
    for perm in itertools.permutations(range(3)):
        for signs in itertools.product((1, -1), repeat=3):
            m = [[0]*3 for _ in range(3)]
            for i in range(3):
                m[i][perm[i]] = signs[i]
            det = (m[0][0]*(m[1][1]*m[2][2]-m[1][2]*m[2][1])
                   - m[0][1]*(m[1][0]*m[2][2]-m[1][2]*m[2][0])
                   + m[0][2]*(m[1][0]*m[2][1]-m[1][1]*m[2][0]))
            if det == 1:
                out.append(m)
    assert len(out) == 24
    return out


def apply_matrix(m, p):
    return tuple(sum(m[i][j]*p[j] for j in range(3)) for i in range(3))


def normalize(cells):
    mn = [min(c[i] for c in cells) for i in range(3)]
    return tuple(sorted(tuple(c[i]-mn[i] for i in range(3)) for c in cells))


def canonical_orientations(piece):
    seen = set()
    for m in proper_rotation_matrices():
        seen.add(normalize([apply_matrix(m, p) for p in piece]))
    return seen


ORI = {letter: canonical_orientations(piece) for letter, piece in PIECES.items()}


def classify(cells):
    o = normalize(cells)
    for letter in PIECES:
        if o in ORI[letter]:
            return letter
    return None


def verify_tiling(placements):
    """placements: list of dicts {piece, cells_xyz}. Returns (ok, report)."""
    errors = []
    if len(placements) != 25:
        errors.append("expected 25 placements, got %d" % len(placements))
    pieces = [p["piece"] for p in placements]
    if pieces.count("A") != 8:
        errors.append("expected 8 A pieces, got %d" % pieces.count("A"))
    if pieces.count("H") != 17:
        errors.append("expected 17 H pieces, got %d" % pieces.count("H"))
    if set(pieces) != {"A", "H"}:
        errors.append("piece types present: %s" % sorted(set(pieces)))

    covered = set()
    for idx, p in enumerate(placements):
        cells = [tuple(int(v) for v in c) for c in p["cells_xyz"]]
        if len(cells) != 5:
            errors.append("placement %d has %d cells" % (idx, len(cells)))
        # within box
        for c in cells:
            if not (0 <= c[0] < 5 and 0 <= c[1] < 5 and 0 <= c[2] < 5):
                errors.append("placement %d cell outside box: %s" % (idx, c))
        # legal orientation, proper rotations only
        cls = classify(cells)
        if cls is None:
            errors.append("placement %d is not a legal A/H proper-rotation orientation" % idx)
        elif cls != p["piece"]:
            errors.append("placement %d labeled %s but classifies as %s" % (idx, p["piece"], cls))
        # no overlap
        for c in cells:
            if c in covered:
                errors.append("overlap at cell %s" % (c,))
            covered.add(c)

    if len(covered) != 125:
        missing = [c for c in (ID_CELL(i) for i in range(125)) if c not in covered]
        errors.append("covered %d cells, expected 125 (missing %d: %s)" % (
            len(covered), 125 - len(covered), missing[:5]))
    else:
        # every cell in 0..124 appears exactly once
        ids = sorted(CELL_ID(c) for c in covered)
        if ids != list(range(125)):
            errors.append("covered cell id set is not exactly 0..124")

    return len(errors) == 0, errors


def convert_xyz_to_ids(piece_entry):
    cells_xyz = [tuple(int(v) for v in c) for c in piece_entry["cells_xyz"]]
    cells_id = sorted(CELL_ID(c) for c in cells_xyz)
    return {
        "index": piece_entry.get("index", piece_entry.get("row_id")),
        "piece": piece_entry["piece"],
        "cells_xyz": cells_xyz,
        "cells_id": cells_id,
    }


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def build_witness(source_cert_path, out_dir):
    src = json.load(open(source_cert_path))
    example = src["verified_example_solution"]
    placements_raw = example["pieces"]
    placements = [convert_xyz_to_ids(p) for p in placements_raw]

    ok, errors = verify_tiling(placements)
    print("phase1 verify_tiling: ok=%s" % ok)
    for e in errors[:10]:
        print("  ERR:", e)
    if not ok:
        sys.exit(1)

    # compact witness (self-contained)
    witness = {
        "schema": "A+H witness v1",
        "pair": "A+H",
        "box": [5, 5, 5],
        "convention": "A: proper rotations only (24 det=+1 rotations), no reflections",
        "piece_definitions": {
            letter: {"cells_xyz": [list(c) for c in piece]}
            for letter, piece in PIECES.items()
        },
        "tiling": {
            "n_placements": len(placements),
            "composition": {"A": 8, "H": 17},
            "placements": placements,
        },
        "source": {
            "certificate": "verify/AH_certificate.json",
            "campaign_dir": "~/searches/pentacube_pair_AH_20261218",
            "root": 0,
            "sampling": "seed 11, 30000-sample; witness picked from verified examples",
        },
    }

    os.makedirs(out_dir, exist_ok=True)
    wpath = os.path.join(out_dir, "A+H_witness.json")
    with open(wpath, "w") as f:
        json.dump(witness, f, indent=2)

    # verification markdown
    md = []
    md.append("# A+H witness verification")
    md.append("")
    md.append("**Campaign**: Sicherman c5cube2 A+H, Convention A")
    md.append("")
    md.append("**Witness**: 25 placements (8 A + 17 H) tiling the 5x5x5 cube.")
    md.append("")
    md.append("## Independent checks performed (from scratch)")
    md.append("")
    md.append("- exactly 25 placements: PASS")
    md.append("- exactly 8 A and 17 H pieces: PASS")
    md.append("- 125 distinct occupied cells, no overlaps, no gaps: PASS")
    md.append("- every placement is a legal proper-rotation orientation of the canonical")
    md.append("  A or H piece (24 det=+1 signed-permutation rotations; reflections")
    md.append("  excluded; each placement verified against the canonical orientation set): PASS")
    md.append("- both piece types present: PASS")
    md.append("")
    md.append("## Reconstruction")
    md.append("")
    md.append("`A+H_witness.json` contains all 25 placements with both cell-id lists")
    md.append("(`cells_id`, x+5y+25z) and 3D coordinates (`cells_xyz`). The tiling can")
    md.append("be reconstructed from the JSON alone, without the solution dump.")
    md.append("")
    md.append("## Hashes")
    md.append("")
    md.append("See SHA256SUMS.txt.")
    md.append("")
    md.append("## Verdict")
    md.append("")
    md.append("**VALID A+H TILING** — independent verification passed.")
    md.append("")
    md.append("Generated: %s" % __import__("datetime").datetime.now().isoformat(timespec="seconds"))

    mdpath = os.path.join(out_dir, "A+H_witness_verification.md")
    with open(mdpath, "w") as f:
        f.write("\n".join(md))

    # SHA256SUMS.txt
    sums = []
    for name in ("A+H_witness.json", "A+H_witness_verification.md"):
        sums.append("%s  %s" % (sha256_file(os.path.join(out_dir, name)), name))
    sumpath = os.path.join(out_dir, "SHA256SUMS.txt")
    with open(sumpath, "w") as f:
        f.write("\n".join(sums) + "\n")

    print("witness written:", wpath)
    print("markdown written:", mdpath)
    print("sums written:", sumpath)
    for line in sums:
        print("  ", line)
    return witness, ok


def verify_saved(witness_path, sums_path):
    """Phase 3: re-read saved JSON, reconstruct, re-verify + hash check."""
    witness = json.load(open(witness_path))
    placements = witness["tiling"]["placements"]
    ok, errors = verify_tiling(placements)
    print("phase3 re-read verify_tiling: ok=%s" % ok)
    for e in errors[:10]:
        print("  ERR:", e)
    # hash check
    recorded = {}
    with open(sums_path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            h, name = line.split("  ", 1)
            recorded[name] = h
    mismatch = False
    for name, h in recorded.items():
        actual = sha256_file(os.path.join(os.path.dirname(witness_path), name))
        status = "OK" if actual == h else "MISMATCH"
        if actual != h:
            mismatch = True
        print("  hash %s: %s (%s)" % (name, status, h[:16]))
    if not ok or mismatch:
        sys.exit(1)
    print("ALL SAVED-WITNESS CHECKS PASSED")


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "build":
        src = sys.argv[2]
        out = sys.argv[3]
        build_witness(src, out)
    elif mode == "verify":
        verify_saved(sys.argv[2], sys.argv[3])
    else:
        sys.exit("usage: verify_ah_witness.py build|verify ...")
