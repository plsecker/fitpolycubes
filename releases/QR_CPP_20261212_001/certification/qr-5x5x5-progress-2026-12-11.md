# QR 5×5×5 (Convention A) — Progress & Search-Space Size

**Run:** `searches/qr_5x5x5_convention_A_20261201_145000`
**Started:** 2026-12-01 14:47:17 · branch `incremental-mrv` · commit `7ea861f`
**Report time:** 2026-12-12 07:45 (10.5 days in)
**Question:** how much of the search space has been covered, and when does it finish?

---

## 1. Headline

| | shard 0 (Q first) | shard 1 (R first) | total |
|---|---:|---:|---:|
| nodes visited | 6,499,649,871 | 6,594,200,383 | **13,093,850,254** |
| rate (measured) | 7,027 /s | 7,129 /s | 14,156 /s |
| solutions found | 0 | 0 | 0 |
| **estimated tree size** | **53.5 B** (45.9 – 61.1 B) | **9.70 B** (8.48 – 10.91 B) | **≈ 63.2 B** (54 – 72 B) |
| **fraction explored** | **12.2 %** | **68.0 %** | **20.7 %** |
| **ETA at current rate** | **≈ 77 days** | ≈ 5.0 days | **≈ 77 days** (shard-limited) |

**Bottom line:** the job is healthy, but ~79 % of the search space is still ahead of it,
and the two shards are badly unbalanced — shard 0 alone needs another ~11 weeks at current
speed, while shard 1 finishes in under a week.

---

## 2. Job health (checked 2026-12-12 07:43)

| check | result |
|---|---|
| both worker processes | 99.9 % CPU each, running since 2026-12-01 14:47 |
| `progress.json` (both shards) | written every 60 s, latest timestamp current |
| `final.json` (both shards) | absent → run still active, not crashed/finished |
| `solutions.dat` (both shards) | 0 bytes → no solutions (raw or verified) |
| CPU usage | 2 of 8 cores (`--workers 4`, but only 2 shards exist → 2 pool workers idle) |

---

## 3. Why an estimate was needed

There is no completed reference run for this problem: the only other artefact,
`searches/qr_5x5x5_test_shard0`, was interrupted after 28.4 s / 205,913 nodes.
The total size of this search tree was therefore unknown, and "12.3 B nodes visited"
could not be interpreted as a percentage of anything. (It now stands at 13.1 B.)

---

## 4. Method

### 4.1 Estimator

For a search tree, fix a cut depth `D`. Then

```
T  =  Σ_{d < D} N(d)  +  N(D) × mean( subtree size of a depth-D node )
```

`N(d)` (exact level counts) is obtained by enumerating the tree exactly down to depth
`D` — depth-*D* nodes are counted but not expanded. The mean subtree size comes from a
**uniform reservoir sample** of `K` depth-D nodes; each sampled node's subtree is then
solved to completion. With `K = 2000` the relative standard error is ~7 %.

### 4.2 Validation: the estimator reproduces the production tree exactly

The mirror solver was checked against `search_runner.run_shard`'s solver (same
placements, same exact-cover matrix, same MRV). Level counts are **identical at every
depth** for shard 0:

| depth | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Python mirror | 1 | 21 | 167 | 1,268 | 7,741 | 35,711 | 157,500 | 646,562 |
| C++ estimator | 1 | 21 | 167 | 1,268 | 7,741 | 35,711 | 157,500 | 646,562 |
| match | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |

This is exact, not approximate, because the column choice is identical in both:

* production Python iterates `X` — a dict built in `box_list` order (= ascending cell
  id) — with strict `<` and `break` on 0 → **lowest cell id wins ties**;
* `solvers/solver.cpp:176-222 choose_best_column` does the same ascending scan, the
  same strict `<`, the same break on 0.

Sibling order differs (Python set vs. ascending row id), but that only changes traversal
order — not the tree, its node count, or its solutions.

### 4.3 Tooling

`estimate_tree.cpp` (C++ port of the estimator, **240,642 nodes/s** single thread vs.
Python's ~7,000/s) made exact level enumeration to depth 12 plus 2,000-sample subtree
solving cheap (largest single measurement: 92.4 M enum nodes in 685 s).

---

## 5. Measurements

### 5.1 Exact level counts (whole tree, both shards)

| depth *d* | N(d) shard 0 | N(d) shard 1 |
|---:|---:|---:|
| 1 (fixed first piece) | 1 | 1 |
| 2 | 21 | 11 |
| 3 | 167 | 35 |
| 4 | 1,268 | 191 |
| 5 | 7,741 | 1,091 |
| 6 | 35,711 | 4,574 |
| 7 | 157,500 | 22,470 |
| 8 | 646,562 | 103,411 |
| 9 | 2,281,912 | 369,352 |
| 10 | 7,364,181 | 1,198,343 |
| 11 | 21,788,532 | 3,544,620 |
| 12 | 60,130,374 | 10,158,711 |
| 13 | not enumerated | 30,276,806 |
| **Σ_{d≤11}** | **32,283,596** | **5,244,099** |

### 5.2 Estimates at several cut depths (convergence check)

| shard | cut D | K | N(D) | mean subtree | rel SE | **T estimate** | 95 % CI |
|---|---:|---:|---:|---:|---:|---:|---|
| 0 | 9 | 200 | 2,281,912 | 19,949.4 | 15.9 % | 45.5 B | 31.3 – 59.8 B |
| 0 | 10 | 200 | 7,364,181 | 7,424.1 | 16.5 % | 54.7 B | 37.0 – 72.4 B |
| 0 | 11 | 200 | 21,788,532 | 2,457.9 | 23.3 % | 53.6 B | 29.1 – 78.0 B |
| 0 | 12 | 200 | 60,130,374 | 810.2 | 19.7 % | 48.7 B | 29.9 – 67.6 B |
| **0** | **12** | **2000** | **60,130,374** | **889.0** | **7.3 %** | **53.5 B** | **45.9 – 61.1 B** |
| 1 | 9 | 200 | 369,352 | 33,501.8 | 20.7 % | 12.4 B | 7.3 – 17.4 B |
| 1 | 10 | 200 | 1,198,343 | 10,152.8 | 18.4 % | 12.2 B | 7.8 – 16.6 B |
| 1 | 11 | 200 | 3,544,620 | 3,210.9 | 25.3 % | 11.4 B | 5.7 – 17.0 B |
| 1 | 12 | 200 | 10,158,711 | 792.4 | 19.1 % | 8.1 B | 5.0 – 11.1 B |
| **1** | **12** | **2000** | **10,158,711** | **955.1** | **7.0 %** | **9.71 B** | **8.38 – 11.04 B** |
| **1** | **13** | **2000** | **30,276,806** | **319.9** | **6.4 %** | **9.70 B** | **8.48 – 10.91 B** |

Independent cuts agree within their (heavy-tailed) error bars; the K = 2000 rows are the
selected estimates. For shard 1 the two large cuts at *different* depths (D=12 and D=13)
agree to **0.1 %** (9.708 B vs. 9.699 B), which is the strongest evidence that the
estimator is unbiased. Honest overall uncertainty is wider than the nominal CI — call it
**±15–20 %**.

### 5.3 Structural findings

* **Level-1 sampling is infeasible:** only 21 (shard 0) / 11 (shard 1) children of the
  root, and not one level-1 subtree completed in 240 s of Python search (> 1.8 M nodes
  each). Hence the deeper cut.
* **The tree is narrow at the top and deep:** a 240 s mirror prefix (shard 0) had 1 node
  at depths 2–4, mass at depths 20–22, and 6,355 nodes at depth 24 (24 of 25 pieces
  placed, i.e. near-complete packings) — with 0 solutions.
* **Dead ends grow with depth:** at the depth-12 cut, 32.0 % (shard 0) and 30.6 %
  (shard 1) of depth-12 nodes are already MRV dead ends.
* **Subtree sizes are heavy-tailed:** at depth 12, mean 889 / 955 but sd 2,896 / 2,992
  and maxima of 52,386 / 76,532 — which is why K = 200 was only good to ±20 % and
  K = 2000 was needed.

---

## 6. Progress & ETA

| | shard 0 | shard 1 |
|---|---:|---:|
| tree | 53.49 B | 9.70 B |
| done | 6.500 B (**12.2 %**) | 6.594 B (**68.0 %**) |
| remaining | 46.99 B | 3.11 B |
| ETA @ 7,027 / 7,129 nodes/s | **77.4 days** | 5.0 days |

The two shards are separate processes running in parallel, so **wall-clock ETA = the
slowest shard ≈ 77 days** (≈ 0.21 y). Shard 1 completes in ~5.0 days, after which 6 of
8 cores sit idle while shard 0 continues single-threaded for another ~72 days — a shard-0
DFS cannot use them without task splitting.

With the CI bounds, shard 0 is between 10.6 % and 14.2 % done and the combined run
between 18 % and 24 % complete.

---

## 7. Options (measured, not speculative)

### 7.1 Continue as-is
**≈ 77 more days.** Nothing is broken; this is the zero-risk option.

### 7.2 Switch to the C++ kernel (same tree; measured 34× serial, 4.3× at 6 threads)

`solver.cpp` compiled against this run's placement matrix measures:

* **245,203 nodes/s** single-threaded (2,000,107 nodes / 8.157 s on the shard-union
  matrix; an earlier run gave 240,642/s) — **34–35×** production's 7,027/s;
* **1,056,000 nodes/s** with `--parallel=6` — measured in a bounded 360 s run
  (380 progress milestones = 380 M nodes; per-worker steady state 171–188 K/s),
  i.e. **4.3× serial, ~72 % per-core efficiency**.

Both measurements were taken *while the production job ran*; production's rate was
unchanged before, during and after (7,027 / 7,129 nodes/s).

**Running a shard needs no source patch.** `solver.cpp` starts from the empty board, but
the shard roots are reproduced by a *derived placements file*: delete every placement
covering cell (0,0,0) except the shard's first piece. This is exact because
(a) MRV at the empty board then has count(0) = 1 (2 for the two-shard file) versus
min-other = 21, so cell 0 is forced as the root column, and
(b) rows covering (0,0,0) are inactive from depth 2 onward in the real shard anyway, so
deleting them changes no MRV count below the root.

Validated — the derived files reproduce the production tree **node-for-node at every
level 1–8**:

| file | level counts 1–8 |
|---|---|
| `qr_placements_s0.txt` | 1, 21, 167, 1,268, 7,741, 35,711, 157,500, 646,562 ✓ |
| `qr_placements_s1.txt` | 1, 11, 35, 191, 1,091, 4,574, 22,470, 103,411 ✓ |
| `qr_placements_canon.txt` (both shards) | 2, 32, 202, 1,459, 8,832, 40,285, 179,970, 749,973 = exact sums ✓ |

Three further code-level facts close the argument: column index = file cell id with no
renumbering (`build_x_csr` uses `p.cells[j]` directly), `choose_best_column` is
algorithm-identical to production's MRV (ascending scan, strict `<`, break on 0), and
every pruning/symmetry flag defaults **off** — so the C++ run explores the *same* tree.

Parallel mode is sound: `gen_tasks_rec`'s `target` stops *subdividing* prefixes, never
*covering* them (a capped prefix is emitted whole), and `parallel_worker` resets state
and replays each prefix before searching, with dynamic work-stealing.

| option | wall clock | status |
|---|---:|---|
| continue as-is (2 cores, Python, measured) | **77.4 days** | zero risk |
| restart in C++, 6 threads (measured 1.056 M/s) | **≈ 16.6 h** | same tree, validated |
| restart in C++, 8 threads (~1.3 M/s assumed) | ≈ 13 h | scaling unmeasured |
| restart shard-by-shard, 6 threads | shard 1 answered in **2.6 h**, both in 16.6 h | early partial result |

Restarting discards the 13.09 B nodes already visited — but that is only **3.4 h** of
C++ time, against 77 days for continuing.

Remaining caveats: the C++ kernel is a different implementation (correctness rests on the
validation above, not on shared code); if a solution is ever found, its
solution-reporting path should be exercised before trusting it; the 8-thread row is an
assumption; and stopping the current run is the user's decision, not this report's.

### 7.3 SAT decision run
CaDiCaL is available at `/home/psecker2/qscratch/bin/cadical`, and the repo has a
certificate workflow under `tools/sat/`. A decision (exists / does not exist) may be
cheaper than exhaustive enumeration — but the repo's own SAT reports show plain ALO+AMO
decided some boxes in seconds while exceeding 2–3 h budgets on frontier boxes. Worth a
**bounded** trial (e.g. 2–4 h cap with an honest TIMEOUT record), not a commitment.

### 7.4 Rebalance / task-split
After shard 1 finishes (~5.0 days), shard 0 is the only work left. Task-splitting it
(`solver.cpp --parallel`, or the hybrid solver's depth-≤4 task prefixes) is the only way
to use the idle cores — combined with 7.2 it is what turns "77 days" into "hours".

---

## 8. Caveats

* The estimates are statistical (sampling) — nominal 95 % CI at ±7 % relative SE for
  K = 2000; cross-cut scatter indicates ±15–20 % is the honest range.
* Tree identity with the production run was verified **exactly through depth 8** and by
  code-level identity of the column choice thereafter (same code path, same inputs).
* The figure is for **this** tree — this MRV, tie-break and column ordering. A different
  column ordering produces a different tree size (repo benchmarks: ±5–46 %).
* 0 solutions in 13.1 B nodes is consistent with an UNSAT instance, but says nothing
  about proximity to a proof; only exhaustion does.

---

## 9. Artifacts

| what | path |
|---|---|
| estimator (C++) | `/tmp/opencode/estimate_tree.cpp`, binary `estimate_tree` |
| estimator (Python mirror) | `/tmp/opencode/estimate_tree_size.py`, `/tmp/opencode/sample_subtrees.py` |
| placement matrix export (2,688 × 5 cells) | `/tmp/opencode/qr_placements.txt` |
| raw estimates (JSON) | `/tmp/opencode/est_s0_d{9,10,11,12}[_k2000].json`, `est_s1_d{9,10,11,12,13}[_k2000].json`, `val_{cpp,py,s0,s1,canon}.json` |
| aggregation / ETA table | `/tmp/opencode/aggregate_est.py` |
| C++ benchmark binary | `/tmp/opencode/solver_qr` (built from `solvers/solver.cpp`) |
| derived shard matrices (force the shard root) | `/tmp/opencode/qr_placements_s0.txt`, `_s1.txt`, `_canon.txt` |
| matrix-equivalence validation (level counts) | `/tmp/opencode/val_s0.json`, `val_s1.json`, `val_canon.json` |
| 6-thread scaling benchmark | `/tmp/opencode/solver_bench.cpp` (progress-every-1M copy), `par6.err` (380 milestones), `par6.log` |

*Scripts live in scratch (`/tmp/opencode`); move them into the repo if they are to be kept.*
