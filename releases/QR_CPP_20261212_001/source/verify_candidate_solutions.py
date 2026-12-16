#!/usr/bin/env python3
"""Independent verifier for raw candidate solutions (Convention A).

Usage:
    python3 verify_candidate_solutions.py SHARD_DIR [SHARD_DIR ...]

Reads each shard's solutions.dat. A non-empty file is a RAW CANDIDATE, never a
WIN by itself. For every candidate row this script independently checks:

  1. row contains exactly 25 distinct row ids
  2. each referenced placement is exactly 5 cells inside the 5x5x5 box
  3. each placement is connected (4-neighbour)
  4. each placement equals a PROPER-ROTATION (Convention A: det = +1, no
     reflections) image of the Q or R pentacube, translated into the box
     - the 24 rotation matrices are generated here from scratch
       (all 3x3 matrices with entries in {-1,0,1}, one non-zero per row and
       column, determinant +1), independent of common.rotmatrix
  5. no two placements share a cell (no overlaps)
  6. the union of all cells is exactly the 125 cells of [0,4]^3
  7. the first placement matches the shard's declared first-piece root
  8. Q/R multiplicities are unrestricted but must sum to 25

Exit codes: 0 = no candidates or all candidates fully valid
            1 = at least one candidate INVALID
            2 = usage / IO error
Only if a candidate passes ALL checks is it reported as
"INDEPENDENTLY VERIFIED" -> eligible to be called WIN.
"""
import itertools
import json
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, '/home/psecker2/pentacube-worker/fitpolycubes')

BOX = (5, 5, 5)
VOL = 125

# ---------------------------------------------------------------- rotations
def rotation_matrices():
    """All 24 proper rotation matrices, generated independently."""
    mats = []
    for perm in itertools.permutations(range(3)):
        for signs in itertools.product((1, -1), repeat=3):
            m = [[0, 0, 0] for _ in range(3)]
            for i, p in enumerate(perm):
                m[i][p] = signs[i]
            det = (m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1])
                   - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
                   + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0]))
            if det == 1:
                mats.append(tuple(tuple(r) for r in m))
    return mats

ROTS = rotation_matrices()
assert len(ROTS) == 24, len(ROTS)

def apply(m, c):
    return tuple(sum(m[i][j] * c[j] for j in range(3)) for i in range(3))

def normalize(cells):
    mn = tuple(min(c[i] for c in cells) for i in range(3))
    return tuple(sorted(tuple(c[i] - mn[i] for i in range(3)) for c in cells))

# ------------------------------------------------- base shapes (Convention A)
from common.registry import PENTACUBES  # base pentacube coordinates

def orbit(shape):
    """Set of all proper-rotation images, translated to origin."""
    base = [tuple(int(x) for x in c) for c in shape]
    return {normalize([apply(m, c) for c in base]) for m in ROTS}

Q_ORBIT = orbit(PENTACUBES['Q'])
R_ORBIT = orbit(PENTACUBES['R'])

def classify(cells):
    """Return 'Q', 'R' or None for a 5-cell placement (proper rotations only)."""
    n = normalize(cells)
    if n in Q_ORBIT:
        return 'Q'
    if n in R_ORBIT:
        return 'R'
    return None

def connected(cells):
    s = set(cells)
    seen = {next(iter(s))}
    stack = list(seen)
    while stack:
        c = stack.pop()
        for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            nb = (c[0] + d[0], c[1] + d[1], c[2] + d[2])
            if nb in s and nb not in seen:
                seen.add(nb)
                stack.append(nb)
    return len(seen) == len(s)

# ------------------------------------------------- runner row-id mapping
def load_mapping():
    """Rebuild the runner's row-id -> cells mapping (Q placements then R)."""
    from common.polycube_utils import generate_placements
    mapping = {}
    idx = 0
    for key in ('Q', 'R'):
        pl, _ = generate_placements(PENTACUBES[key], BOX, break_symmetry=False)
        for cells in pl.values():
            mapping[idx] = tuple(tuple(int(x) for x in c) for c in cells)
            idx += 1
    return mapping

def verify_candidate(row_ids, mapping, root=None, label=''):
    errors = []
    if len(row_ids) != 25:
        errors.append(f'{len(row_ids)} placements, expected 25')
    if len(set(row_ids)) != len(row_ids):
        errors.append('duplicate row ids')

    placements = []
    for rid in row_ids:
        if rid not in mapping:
            errors.append(f'unknown row id {rid}')
            continue
        cells = mapping[rid]
        if len(cells) != 5:
            errors.append(f'row {rid}: {len(cells)} cells')
        if any(not (0 <= c[0] < 5 and 0 <= c[1] < 5 and 0 <= c[2] < 5) for c in cells):
            errors.append(f'row {rid}: cell outside box')
        if len(set(cells)) != 5:
            errors.append(f'row {rid}: duplicate cells')
        if not connected(cells):
            errors.append(f'row {rid}: not connected')
        kind = classify(cells)
        if kind is None:
            errors.append(f'row {rid}: not a proper-rotation Q or R pentacube')
        placements.append((rid, cells, kind))

    # overlaps
    seen = {}
    for rid, cells, kind in placements:
        for c in cells:
            if c in seen:
                errors.append(f'cell {c} covered by both row {seen[c]} and row {rid}')
            seen[c] = rid

    # exact coverage
    if len(seen) != VOL:
        errors.append(f'covers {len(seen)} distinct cells, expected {VOL}')
    expected = {(x, y, z) for x in range(5) for y in range(5) for z in range(5)}
    if seen and set(seen) != expected:
        missing = expected - set(seen)
        extra = set(seen) - expected
        if missing:
            errors.append(f'{len(missing)} cells uncovered, e.g. {sorted(missing)[:3]}')
        if extra:
            errors.append(f'{len(extra)} cells outside box, e.g. {sorted(extra)[:3]}')

    # root
    if root is not None and placements:
        if placements[0][1] != tuple(tuple(c) for c in root):
            errors.append('first placement != declared shard root')

    qc = sum(1 for _, _, k in placements if k == 'Q')
    rc = sum(1 for _, _, k in placements if k == 'R')
    if qc + rc != 25 and not errors:
        errors.append(f'Q={qc} R={rc} does not sum to 25')

    return errors, qc, rc

def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2

    mapping = load_mapping()
    print(f'rotation matrices generated: {len(ROTS)} (proper only, det=+1)')
    print(f'Q proper-rotation images: {len(Q_ORBIT)}; R proper-rotation images: {len(R_ORBIT)}')
    print(f'row-id mapping entries: {len(mapping)}')

    any_candidates = False
    any_invalid = False

    for shard_dir in sys.argv[1:]:
        p = Path(shard_dir)
        sol_file = p / 'solutions.dat'
        root = None
        prog = p / 'progress.json'
        if prog.exists():
            root = json.load(open(prog)).get('first_piece_cells')
        n = 0
        if not sol_file.exists():
            print(f'\n[{p.name}] solutions.dat missing -> no candidates')
            continue
        raw = [ln.strip() for ln in open(sol_file) if ln.strip()]
        if not raw:
            print(f'\n[{p.name}] solutions.dat EMPTY -> no candidates')
            continue
        any_candidates = True
        print(f'\n[{p.name}] RAW CANDIDATES: {len(raw)} (not a WIN until verified)')
        for i, line in enumerate(raw, 1):
            try:
                row_ids = [int(x) for x in line.split()]
            except ValueError:
                print(f'  candidate {i}: UNPARSEABLE line -> INVALID')
                any_invalid = True
                continue
            errors, qc, rc = verify_candidate(row_ids, mapping, root, p.name)
            if errors:
                any_invalid = True
                print(f'  candidate {i}: INVALID ({len(errors)} problems)')
                for e in errors[:10]:
                    print(f'      - {e}')
            else:
                n += 1
                print(f'  candidate {i}: INDEPENDENTLY VERIFIED '
                      f'(25 pieces, 125 distinct cells, Convention A, Q={qc} R={rc})')
        print(f'  {p.name}: {n} verified / {len(raw)} raw')

    print('\n=== VERDICT ===')
    if not any_candidates:
        print('NO CANDIDATES. Nothing to report.')
        return 0
    if any_invalid:
        print('CANDIDATE(S) PRESENT BUT INVALID -> DO NOT REPORT WIN')
        return 1
    print('ALL CANDIDATES INDEPENDENTLY VERIFIED -> eligible to report WIN')
    return 0

if __name__ == '__main__':
    sys.exit(main())
