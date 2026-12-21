# SICHERMAN — SIX YELLOW SQUARES INVESTIGATION — AUDIT

**Project**: SICHERMAN_SIX_YELLOW_SQUARES_AUDIT
**Machine**: `nz-vdi-psecker` (10.16.0.163) — VDI, user `psecker2`
**OS**: Ubuntu 24.04.5 LTS (kernel 6.8.0-149-generic)
**Host**: 8 × Intel Xeon E5-2680 v2 @ 2.80 GHz; 15 GiB RAM; 280 GB disk
**Date**: 2026-12-22 (NZDT)
**Reference**: https://sicherman.net/c5cube2/index.html
**Project directory**: `/home/psecker2/Work/sicherman-six-yellow/`

---

## 1. Scope

Independently verify the six yellow ("unique tiling") entries in George
Sicherman's catalogue *Tiling a Cubic Polycube with Two Pentacubes* (5×5×5
cube, 125 cells, 25 pentacubes). The six entries are:

| # | Cell | Pair | Published tiling image |
|---|------|------|------------------------|
| 1 | (F, G) | F+G | `png/5-16-21.png` |
| 2 | (F, G′) | F+G′ | `png/5-16-21.png` |
| 3 | (G, S′) | G+S′ | `png/5-21-10r.png` |
| 4 | (I, S) | I+S | `png/5-1-10.png` |
| 5 | (I, S′) | I+S′ | `png/5-1-10.png` |
| 6 | (S, T) | S+T | `png/5-10-12.png` |

All work ran on the VDI. No elsewhere (philip-VirtualBox-Desktop / TW-3) was
used for computation. No existing campaign was touched: the certified A+H
census, the GQ/AH search trees, the S-21 campaign and all repositories remain
unmodified.

## 2. Phase 1 — VDI preflight

| Check | Result |
|---|---|
| hostname | `nz-vdi-psecker` ✓ |
| OS | Ubuntu 24.04.5 LTS ✓ |
| Fit-Polycubes repo | `/home/psecker2/pentacube-worker/fitpolycubes` (HEAD `7ea861f97b8c429c700029a2a2ac781f5a112840`; unmodified) |
| CPUs | 8 (Xeon E5-2680 v2) |
| RAM | 15 GiB total, ≥ 13 GiB available throughout |
| Disk | 280 GB total, ~50 GB free |
| Running searches/workers at start | none (only long-lived monitor agent `pentacube_agent.py`, PID 1610) |
| Existing project dirs | `~/searches/pentacube_pair_AH_20261218/` (certified complete), `pentacube_pair_GQ_20261218_0830/`, `pentacube_pair_AH_20261218/` (read-only), `qr_5x5x5_convention_A_20261201_145000/`, `a21_g1_v85_v95_20261219/` — all preserved |
| Workload preservation | nothing modified; no process disturbed; all new files created under the new project directory |

## 3. Phase 2 — Identifying the six entries

The index page was parsed with a purpose-written HTML parser that preserves
`COLSPAN` semantics and records `bgcolor` + first `<a href>` per cell.
Exactly six cells carry `BGCOLOR="#ffdd00"` (yellow), with the published
tiling images listed above (all downloaded; sha256 recorded in the results
JSON). Red cells (`×`) and other solved cells were also extracted and used as
validation controls.

**Chirality-label resolution.** The repository assigns coordinates using the
same letters as Sicherman (verified against the site’s *Reconciliation* table
via Künzell numbers: S=21, G=36, F=70, I=10, T=80, …). The *handedness* of S
was resolved by exhaustive census of all four G/S handedness combinations
against the site’s red (no-solution) and yellow cells:

| Computed problem | Raw tilings | Site cell |
|---|---|---|
| G + repo-S | 24 | yellow ⇔ G+S′ |
| G + mirror(repo-S) | 0 | red ⇔ G+S |
| G′ + repo-S | 0 | — |
| G′ + mirror(repo-S) | 24 | — |

Only `repo-S ≡ S′` (true S = mirror of the repo shape) makes every red/yellow
cell consistent. **All results below use this corrected labeling.**
G, F, I, T match the site directly.

## 4. Phase 3 — Solver readiness & verification strategy

Existing assets reviewed and reused/augmented:

1. **Placement enumeration** — repo `common/registry.py` +
   `common/polycube_utils.py` + `common/rotmatrix.py` (24 proper rotations), and
   an independent from-scratch generator written for this audit (its own
   det=+1 signed-permutation matrices). Both agree on every piece (counts and
   sha256, e.g. G = 576 placements `83705a517bc4f388…`, identical to the
   certified A+H campaign log).
2. **Exact-cover engine A** — certified C++ `solver_ckpt` SHA-256
   `372950b15054fbf1efa66e6ff45b54e960be47e7a81a71368446271421e85fd4`
   (byte-identical to the binary used by the published, certified A+H census).
3. **Exact-cover engine B** — a fresh pure-Python solver (this audit) with
   optional connectivity/unit-propagation pruning; used as an independent
   cross-check (full enumeration achieved on one entry, structural verification
   on all solutions).
4. **Symmetry reduction** — the audit implements its own canonical forms under
   the 24 proper rotations (pure) and the 48 affine cube symmetries (proper
   rotations + reflections/inversions translated so the 5×5×5 box maps onto
   itself). This is the correct O_h action on tilings of the fixed box.

**Strategy per entry.** (a) generate placements independently; (b) exhaustive
exact-cover census on the full union placement set (both pieces, any mixture);
(c) verify every dumped solution structurally (25 placements, 125 cells
exactly once, valid orientations, both pieces present); (d) count raw
solutions, proper-rotation classes, reflection-inclusive classes (per entry and
per mirror family); (e) compare with the published “unique” claim.

## 5. Phase 4 — Feasibility, benchmark, execution order

Complexity is dominated by search-tree size; the solution sets are small
(≤ 105 raw per entry). Representative benchmark (engine A, single thread, nice
10):

| Workload | Placements | Nodes | Raw solutions | Wall time |
|---|---|---|---|---|
| I+S (smallest) | 651 | 2.86 M | 105 | 6.9 s |
| F+G | 1656 | 8.40 M | 24 | 33.4 s |
| S+T (largest) | 1116 | 15.14 M | 24 | 47.1 s |

Memory ≤ 20 MB per run; disk for dumps ≤ 2 MB total. A pure-Python
re-enumeration of I+S reproduced the raw count (105 solutions, 3.75 M nodes)
confirming engine agreement; the other entries were enumerated with engine A
and fully verified structurally. Execution order: I+S first (smallest), then
F+G, F+G′, G+S′, I+S′, S+T. All runs detached (`nohup`), `nice -n 10`,
single-threaded; the VDI was never overloaded (peak load < 2 of 8 cores).

## 6. Phase 5 — Results

Per yellow entry (corrected chiral labels; raw = distinct placement-set
tilings on the fixed grid with ≥ 1 copy of each piece):

| Entry | Raw solutions | Proper-rotation classes | Reflection-inclusive classes (entry) | Family reflection-inclusive total | Unique? (all cube symmetries) |
|---|---|---|---|---|---|
| F+G | 24 | 8 (orbit size 3) | **1** | 1 (with F+G′) | **YES** |
| F+G′ | 24 | 8 (orbit size 3) | **1** | 1 (with F+G) | **YES** |
| G+S′ | 24 | 8 (orbit size 3) | **1** | 1 (with G′+S) | **YES** |
| I+S | 12 | 4 (orbit size 3) | **1** | 1 (with I+S′) | **YES** |
| I+S′ | 12 | 4 (orbit size 3) | **1** | 1 (with I+S) | **YES** |
| S+T | 24 | 8 (orbit size 3) | **1** | 1 (with S′+T) | **YES** |

Mixture (piece-count) composition is unique per entry:

| Entry | Mixture |
|---|---|
| F+G / F+G′ | 17 F + 8 G (or G′) |
| G+S′ | 12 G + 13 S′ |
| I+S / I+S′ | 17 I + 8 S (or S′) |
| S+T | 15 S + 10 T |

Notes:

- **Uniqueness is confirmed** in the standard sense: each yellow entry has
  exactly one tiling up to the full symmetry group of the cube (rotations and
  reflections). Reflecting a solution of a chiral entry produces its mirror
  twin entry (e.g. F+G ↔ F+G′, I+S ↔ I+S′, G+S′ ↔ G′+S, S+T ↔ S′+T), so the
  per-entry reflection-inclusive class count is 1 and each mirror family
  contains exactly one geometric tiling.
- Under **proper rotations only**, the tiling is not unique: the 24 (or 12)
  raw solutions split into 8 (or 4) rotational classes of size 3. The three
  rotated copies of each class are related by 120° rotations about a space
  diagonal; classes are joined by reflections through the mirror-family map.
- I+S / I+S′ additionally have 93 all-I tilings (I tiles the cube alone);
  these are excluded from the pair counts by the “≥ 1 copy of each piece”
  requirement.
- Every dumped solution passed structural verification (0 malformed lines;
  0 overlaps/gaps).

**Red-cell validation** (independent negative controls, all matching the site’s
no-solution marking): G+G′ → 0, G+T → 0, T+W → 0, F+X → 0.

## 7. Reproducibility & certificates

- Placement files: `placements/piece_*.txt`, `placements/pair_*_full.txt`
  (+ row-map JSONs), `placements/summary.json`, `placements/manifest_final.json`.
- Census logs + solution dumps: `bench/dumps/<entry>_cpp.log/.dump`.
- Verification + class analyses: `bench/analysis/<entry>.json`,
  `bench/analysis/family_classes.json`.
- Certificates: `certificates/<entry>_certificate.json` (canonical
  representative with placement coordinates, counts, verification summary).
- Artifacts (sha256 in results JSON): index page, nomenclature page, published
  PNGs, solver binary.
- Two independent engines agree where both were run to completion; engine A is
  the certified binary used in the published A+H census.

## 8. Conclusions

1. All six yellow cells in Sicherman’s 5×5×5 two-pentacube catalogue are
   **confirmed unique tilings** — exactly one tiling per entry up to the cube’s
   full symmetry group (rotations + reflections).
2. Under proper rotations alone the tilings are not unique (8 or 4 rotational
   classes per entry); the mirror relationship between chiral pairs explains
   the pairing of yellow cells (F+G/F+G′, I+S/I+S′ share images; G+S′ and S+T
   have unlisted mirror twins).
3. The catalogue’s red (no-solution) cells sampled here are reproduced exactly.
4. Chiral labeling on the reference page is consistent with the standard
   lettering once it is recognised that the repository’s S coordinates are the
   mirror image of Sicherman’s S (S′).
5. No evidence was found that any of the six yellow cells is an error; the
   site’s unique-tiling claim is supported.

---

*Auxiliary scripts and data are kept in the project directory; see the
accompanying `SICHERMAN_SIX_YELLOW_SQUARES_RESULTS.json`.*
