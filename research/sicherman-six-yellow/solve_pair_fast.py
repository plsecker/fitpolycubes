#!/usr/bin/env python3
"""Fast independent exact-cover solver for two-pentacube 5x5x5 census (v2).

Semantics identical to solve_pair.py (raw census, no symmetry breaking).
Optional sound prunes:
  - connectivity: every uncovered connected component size must be divisible
    by 5
  - unit propagation: an uncovered cell with exactly one compatible placement
    is committed
Both prunes only remove states that cannot be completed.

State handling: forced placements are committed locally at each recursion node
and always undone before returning to the caller.
"""
import sys
import time

ALL = (1 << 125) - 1

def load_placements(path):
    rows = []
    with open(path) as f:
        n = int(f.readline())
        for _ in range(n):
            parts = [int(v) for v in f.readline().split()]
            assert len(parts) == 5
            rows.append(tuple(sorted(parts)))
    assert len(rows) == n
    return rows

def solve(rows, prune_conn=True, propagate=True,
          max_solutions=0, max_nodes=0, dump_cb=None):
    n = len(rows)
    masks = []
    for r in rows:
        m = 0
        for c in r:
            m |= 1 << c
        masks.append(m)

    cell_rows = [[] for _ in range(125)]
    for ri, m in enumerate(masks):
        mm = m
        while mm:
            b = mm & -mm
            cell_rows[b.bit_length() - 1].append(ri)
            mm -= b

    solutions = []
    nodes = 0
    used = 0
    covered = 0

    def components_fail(rem):
        while rem:
            b = rem & -rem
            start = b.bit_length() - 1
            queue = [start]
            rem ^= b
            size = 1
            while queue:
                frontier = queue.pop()
                x = frontier % 5
                y = (frontier // 5) % 5
                z = frontier // 25
                if x > 0:
                    nb = frontier - 1
                    if rem >> nb & 1:
                        rem ^= 1 << nb; size += 1; queue.append(nb)
                if x < 4:
                    nb = frontier + 1
                    if rem >> nb & 1:
                        rem ^= 1 << nb; size += 1; queue.append(nb)
                if y > 0:
                    nb = frontier - 5
                    if rem >> nb & 1:
                        rem ^= 1 << nb; size += 1; queue.append(nb)
                if y < 4:
                    nb = frontier + 5
                    if rem >> nb & 1:
                        rem ^= 1 << nb; size += 1; queue.append(nb)
                if z > 0:
                    nb = frontier - 25
                    if rem >> nb & 1:
                        rem ^= 1 << nb; size += 1; queue.append(nb)
                if z < 4:
                    nb = frontier + 25
                    if rem >> nb & 1:
                        rem ^= 1 << nb; size += 1; queue.append(nb)
            if size % 5 != 0:
                return True
        return False

    def rec():
        nonlocal nodes, used, covered
        nodes += 1
        if max_nodes and nodes > max_nodes:
            raise RuntimeError("node limit reached")

        # phase 1: unit propagation (local forces)
        pushes = []
        if propagate:
            progressed = True
            while progressed:
                progressed = False
                rem = ALL ^ covered
                mm = rem
                while mm:
                    b = mm & -mm
                    ci = b.bit_length() - 1
                    lst = cell_rows[ci]
                    cand = [ri for ri in lst
                            if not ((used >> ri) & 1) and not (masks[ri] & covered)]
                    if not cand:
                        # dead end: undo pushes and stop
                        for ri in reversed(pushes):
                            covered ^= masks[ri]
                            used ^= 1 << ri
                        return
                    if len(cand) == 1:
                        ri = cand[0]
                        used |= 1 << ri
                        covered |= masks[ri]
                        pushes.append(ri)
                        progressed = True
                        break
                    mm -= b

        if covered == ALL:
            sol = tuple(i for i in range(n) if (used >> i) & 1)
            solutions.append(sol)
            if dump_cb:
                dump_cb(sol)
            if max_solutions and len(solutions) >= max_solutions:
                for ri in reversed(pushes):
                    covered ^= masks[ri]
                    used ^= 1 << ri
                raise RuntimeError("solution limit reached")
            for ri in reversed(pushes):
                covered ^= masks[ri]
                used ^= 1 << ri
            return

        if prune_conn and components_fail(ALL ^ covered):
            for ri in reversed(pushes):
                covered ^= masks[ri]
                used ^= 1 << ri
            return

        # MRV cell
        best = None
        best_list = None
        rem = ALL ^ covered
        mm = rem
        while mm:
            b = mm & -mm
            ci = b.bit_length() - 1
            lst = cell_rows[ci]
            cand = [ri for ri in lst
                    if not ((used >> ri) & 1) and not (masks[ri] & covered)]
            if not cand:
                best = ci
                best_list = None
                break
            if best is None or len(cand) < len(best_list):
                best = ci
                best_list = cand
                if len(cand) == 1:
                    break
            mm -= b

        if best_list:
            for ri in best_list:
                used |= 1 << ri
                covered |= masks[ri]
                rec()
                covered ^= masks[ri]
                used ^= 1 << ri

        for ri in reversed(pushes):
            covered ^= masks[ri]
            used ^= 1 << ri

    try:
        rec()
    except RuntimeError as e:
        print("STOP:", e, file=sys.stderr)
    return solutions, nodes

def main():
    placements_file = sys.argv[1]
    dump_file = sys.argv[2] if len(sys.argv) > 2 else None
    max_solutions = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    max_nodes = int(sys.argv[4]) if len(sys.argv) > 4 else 0

    t0 = time.time()
    rows = load_placements(placements_file)
    print("placements loaded: %d" % len(rows))

    f = open(dump_file, "w") if dump_file else None
    def dump_cb(sol):
        f.write(" ".join(str(i) for i in sol) + "\n")

    sols, nodes = solve(rows, True, True, max_solutions, max_nodes,
                        dump_cb if f else None)
    if f:
        f.close()
    dt = time.time() - t0
    print("solutions=%d" % len(sols))
    print("nodes=%d" % nodes)
    print("seconds=%.3f" % dt)

if __name__ == "__main__":
    main()
