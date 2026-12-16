import sys
sys.path.insert(0, '/home/philip/Work/fitpolycubes')
import numpy as np
from common.rotmatrix import RM
from common.registry import PENTACUBES
from common.symmetry import normalize

q = PENTACUBES['Q']
r = PENTACUBES['R']

def get_placements_at_origin(piece):
    placements = set()
    for rot in RM:
        rp = piece @ rot.T
        rp = rp - rp.min(axis=0)
        for pt in rp:
            offset = -pt
            shifted = rp + offset
            if (0,0,0) in [tuple(map(int,c)) for c in shifted]:
                cells = tuple(sorted(map(tuple, shifted.astype(int))))
                if all(0<=x<5 and 0<=y<5 and 0<=z<5 for x,y,z in cells):
                    placements.add(cells)
    return placements

q_at_0 = get_placements_at_origin(q)
r_at_0 = get_placements_at_origin(r)

print(f'Q placements at (0,0,0): {len(q_at_0)}')
print(f'R placements at (0,0,0): {len(r_at_0)}')

def canonical_orbit(placement, mats):
    orbits = set()
    for m in mats:
        transformed = normalize(tuple(m @ np.array(c) for c in placement))
        orbits.add(transformed)
    return min(orbits)

canonical_q = set()
canonical_r = set()
for p in q_at_0:
    canonical_q.add(canonical_orbit(p, RM))
for p in r_at_0:
    canonical_r.add(canonical_orbit(p, RM))

print(f'Canonical Q at (0,0,0): {len(canonical_q)}')
print(f'Canonical R at (0,0,0): {len(canonical_r)}')
print(f'Total canonical first placements: {len(canonical_q) + len(canonical_r)}')

for i, c in enumerate(sorted(canonical_q)):
    print(f'  Q[{i}]: {c}')
for i, c in enumerate(sorted(canonical_r)):
    print(f'  R[{i}]: {c}')