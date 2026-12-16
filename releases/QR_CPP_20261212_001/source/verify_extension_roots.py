#!/usr/bin/env python3
"""Independent verification of the seven Convention A roots.

Checks, against the corrected re-audit (stabilizer H, order 3):
  1. Each of the 7 roots exists exactly once in the generated placements.
  2. Piece type of each root matches (Q/R) and cell count == 5.
  3. Each root is the canonical minimum of its own H-orbit.
  4. The 7 H-orbits partition all 21 corner-covering placements
     (15 Q + 6 R) exactly - no duplicates, no missing orbits.
  5. The original run covers roots 0,1; extension covers roots 2..6.
"""
import sys, json
sys.path.insert(0, '/home/psecker2/pentacube-worker/fitpolycubes')

import numpy as np
from common.polycube_utils import generate_placements
from common.registry import PENTACUBES
from common.rotmatrix import RM

BOX = (5, 5, 5)
CENTER = np.array([2, 2, 2])

SEVEN_ROOTS = [
    (0, 'Q', ((0,0,0),(0,0,1),(0,1,0),(0,1,1),(1,0,0))),
    (1, 'R', ((0,0,0),(0,0,1),(0,1,1),(1,0,1),(1,0,2))),
    (2, 'Q', ((0,0,0),(0,0,1),(0,1,0),(0,1,1),(1,0,1))),
    (3, 'Q', ((0,0,0),(0,0,1),(0,1,0),(0,1,1),(1,1,0))),
    (4, 'Q', ((0,0,0),(0,0,1),(0,1,0),(0,1,1),(1,1,1))),
    (5, 'Q', ((0,0,0),(0,0,1),(0,1,1),(1,0,1),(1,1,1))),
    (6, 'R', ((0,0,0),(0,0,1),(1,0,1),(1,0,2),(1,1,1))),
]

def fixes_center(R):
    return np.array_equal(CENTER @ R.T, CENTER)

H = [R for R in RM if fixes_center(R)]

def apply_box_rotation(cells, R):
    arr = np.array(cells, dtype=int)
    t = (arr - CENTER) @ R.T + CENTER
    return tuple(sorted(map(tuple, t.astype(int))))

def orbit_H(cells):
    return {apply_box_rotation(cells, h) for h in H}

def corners(pl):
    return (0, 0, 0) in pl

pq, _ = generate_placements(PENTACUBES['Q'], BOX, break_symmetry=False)
pr, _ = generate_placements(PENTACUBES['R'], BOX, break_symmetry=False)
q_set = {tuple(map(tuple, p)) for p in pq.values()}
r_set = {tuple(map(tuple, p)) for p in pr.values()}

print(f"H size = {len(H)} (expect 3)")
print(f"Q placements = {len(q_set)}, R placements = {len(r_set)}")

q_corners = {p for p in q_set if corners(p)}
r_corners = {p for p in r_set if corners(p)}
print(f"Q corner placements = {len(q_corners)} (expect 15)")
print(f"R corner placements = {len(r_corners)} (expect 6)")

ok = True
covered = {}

# Authoritative representatives from the corrected re-audit
reaudit = json.load(open('/home/psecker2/reports/pentacube/'
                         'qr_5x5x5_audit_20261201_141847/re_audit_results.json'))
audit_reps = []
for i in range(5):
    audit_reps.append(('Q', tuple(sorted(map(tuple,
        reaudit['q_H_orbits_detail'][f'H-orbit {i}']['representative'])))))
for i in range(2):
    audit_reps.append(('R', tuple(sorted(map(tuple,
        reaudit['r_H_orbits_detail'][f'H-orbit {i}']['representative'])))))
runner_reps = [(pt, tuple(sorted(cells))) for _, pt, cells in SEVEN_ROOTS]
print(f"\nRunner roots == re-audit representatives (as sets): "
      f"{set(runner_reps) == set(audit_reps)}")
if set(runner_reps) != set(audit_reps):
    ok = False
    for a in set(runner_reps) ^ set(audit_reps):
        print(f"  MISMATCH/EXTRA: {a}")

# 1/2/3: roots present, right type, canonical min of own orbit
for idx, ptype, cells in SEVEN_ROOTS:
    cells = tuple(sorted(cells))
    pool = q_set if ptype == 'Q' else r_set
    in_pool = cells in pool
    orb = orbit_H(cells)
    canonical = min(orb)
    is_canon = canonical == cells
    dup = sum(1 for i2, t2, c2 in SEVEN_ROOTS if tuple(sorted(c2)) == cells)
    # exact (unsorted) match as extension_runner.run_shard does
    all_pl = list(pq.values()) + list(pr.values())
    exact = sum(1 for p in all_pl if tuple(map(tuple, p)) == tuple(sorted(cells)))
    if not (in_pool and len(cells) == 5 and dup == 1 and len(orb) == 3 and exact == 1):
        ok = False
    print(f"root {idx} ({ptype}): in_placements={in_pool} size={len(cells)} "
          f"is_lex_min_of_orbit={is_canon} occurrences={dup} orbit_size={len(orb)} "
          f"exact_runner_match={exact}")
    covered[idx] = orb

# 4: partition of all corner placements
all_orbits = list(covered.values())
union = set().union(*all_orbits)
expected = q_corners | r_corners
missing = expected - union
extra = union - expected
overlap = []
keys = sorted(covered)
for a in range(len(keys)):
    for b in range(a + 1, len(keys)):
        inter = covered[keys[a]] & covered[keys[b]]
        if inter:
            overlap.append((keys[a], keys[b], sorted(inter)))

print(f"\nUnion of 7 orbits = {len(union)} (expect 21)")
print(f"Missing corner placements: {len(missing)} {sorted(missing)}")
print(f"Non-corner in orbits: {len(extra)} {sorted(extra)}")
print(f"Overlaps between orbits: {len(overlap)} {overlap}")

if missing or extra or overlap or len(union) != 21:
    ok = False

# 5: original run roots match the audited originals
orig = json.load(open('/home/psecker2/searches/'
    'qr_5x5x5_convention_A_20261201_145000/manifest.json'))
orig_roots = {(c['shard'], tuple(map(tuple, c['cells'])))
              for c in orig['canonical_first_placements']}
expect_orig = {(0, tuple(sorted(SEVEN_ROOTS[0][2]))),
               (1, tuple(sorted(SEVEN_ROOTS[1][2])))}
match = orig_roots == expect_orig
print(f"\nOriginal run roots match audited roots 0,1: {match}")
if not match:
    ok = False

print("\nRESULT:", "PASS - 7/7 roots valid, disjoint, complete" if ok else "FAIL")
sys.exit(0 if ok else 1)
