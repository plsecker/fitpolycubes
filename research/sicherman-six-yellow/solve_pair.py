#!/usr/bin/env python3
"""Independent exact-cover solver for the 5x5x5 two-pentacube problem.

Input  : placements file (first line = count N, then N lines of 5 cell ids)
Output : dump file with one line per solution = 25 placement ids (sorted)
Also prints final counts + statistics to stdout.

Algorithm: recursive MRV exact cover over 125 cells (bit masks as Python int).
- nodes = number of recursion nodes visited
- exactly one solution per complete cover (each found by construction)
No symmetry breaking, no reliance on any repo code.
"""
import sys
import time

# ---------------------------------------------------------------- helpers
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

def make_masks(rows):
    masks = []
    for r in rows:
        m = 0
        for c in r:
            m |= 1 << c
        masks.append(m)
    return masks

def solve(rows, masks, max_solutions=0, max_nodes=0, dump_cb=None):
    """Return (solutions_list_of_id_tuples, nodes).  If dump_cb given, call it."""
    n = len(rows)
    # for each cell, list of row ids covering it
    cell_rows = [[] for _ in range(125)]
    for ri, m in enumerate(masks):
        mm = m
        while mm:
            b = mm & -mm
            cell_rows[b.bit_length() - 1].append(ri)
            mm -= b

    solutions = []
    nodes = 0
    used = 0  # bitmask of used rows (0..n-1), n<=~2000 so big int fine
    covered = 0

    def rec(depth):
        nonlocal nodes, used, covered
        nodes += 1
        if max_nodes and nodes > max_nodes:
            raise RuntimeError("node limit reached")
        if covered == (1 << 125) - 1:
            sol = tuple(
                i for i in range(n) if (used >> i) & 1
            )
            solutions.append(sol)
            if dump_cb:
                dump_cb(sol)
            if max_solutions and len(solutions) >= max_solutions:
                raise RuntimeError("solution limit reached")
            return
        # MRV cell
        best = None
        best_list = None
        rem = ((1 << 125) - 1) ^ covered
        mm = rem
        while mm:
            b = mm & -mm
            ci = b.bit_length() - 1
            lst = cell_rows[ci]
            # prune rows already used
            cand = [ri for ri in lst if not ((used >> ri) & 1)]
            if not cand:
                return  # dead end
            if best is None or len(cand) < len(best_list):
                best = ci
                best_list = cand
                if len(cand) == 1:
                    break
            mm -= b
        for ri in best_list:
            m = masks[ri]
            if covered & m:
                continue
            used |= 1 << ri
            covered |= m
            rec(depth + 1)
            covered ^= m
            used ^= 1 << ri

    try:
        rec(0)
    except RuntimeError as e:
        print("STOP:", e, file=sys.stderr)
    return solutions, nodes

# ------------------------------------------------------------------ main
def main():
    placements_file = sys.argv[1]
    dump_file = sys.argv[2] if len(sys.argv) > 2 else None
    max_solutions = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    max_nodes = int(sys.argv[4]) if len(sys.argv) > 4 else 0

    t0 = time.time()
    rows = load_placements(placements_file)
    masks = make_masks(rows)
    n = len(rows)
    print("placements loaded: %d" % n)

    f = open(dump_file, "w") if dump_file else None
    def dump_cb(sol):
        f.write(" ".join(str(i) for i in sol) + "\n")

    sols, nodes = solve(rows, masks, max_solutions, max_nodes, dump_cb if f else None)
    if f:
        f.close()
    dt = time.time() - t0
    print("solutions=%d" % len(sols))
    print("nodes=%d" % nodes)
    print("seconds=%.3f" % dt)

if __name__ == "__main__":
    main()
