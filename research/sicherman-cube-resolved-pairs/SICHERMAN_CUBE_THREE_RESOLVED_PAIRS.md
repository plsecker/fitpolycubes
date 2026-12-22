# SICHERMAN — THREE RESOLVED CUBE PAIRS

**Report**: SICHERMAN_CUBE_THREE_RESOLVED_PAIRS
**Machine**: `nz-vdi-psecker` (10.16.0.163) — VDI, user `psecker2`
**Date**: 2026-12-22 (NZDT)
**Catalogue**: https://sicherman.net/c5cube2/index.html (5×5×5 cube, 125 cells, 25 pentacubes, ≥ 1 copy of each pair piece)
**Status**: exhaustive computations, original evidence untouched; this report is a new artifact.

---

## 1. Exact mathematical conclusions

| # | Pair | Conclusion | Mirror equivalence |
|---|---|---|---|
| 1 | **A+H** | **SAT — tilings exist.** The 5×5×5 cube can be tiled using only A and H pieces: **8 A + 17 H** = 25 pentacubes = 125 cells, every piece in a proper rotation. The full census found **60,231,440 distinct tilings** under Convention A (so the entry is *not* unique/yellow). | A is achiral; whole-cube reflection maps A+H ↔ A+H′ ⇒ **A+H′ also has tilings** (mirror images). |
| 2 | **A+R** | **UNSAT — no tiling exists** (Convention A). | Reflection maps A+R ↔ A+R′ ⇒ **A+R′ also has none**. |
| 3 | **G+Q** | **UNSAT — no tiling exists** (Convention A). | Reflection maps G+Q ↔ G′+Q ⇒ **G′+Q also has none** (G chiral; Q achiral). |

Convention A: proper rotations only (the 24 signed-permutation matrices with determinant +1); no reflected orientations of pieces; chiral pieces used in a single handedness; at least one copy of each of the two named pieces.

## 2. Search-space coverage

- **Box**: 5×5×5; cell id = x + 5y + 25z; 125 cells; exactly 25 pentacubes.
- **Symmetry break / exhaustiveness**: every tiling must cover the corner (0,0,0). The origin-covering placements are partitioned into disjoint orbits under the three proper rotations fixing that corner; one root per orbit includes exactly one orbit representative plus all non-origin placements. The roots are jointly exhaustive and mutually disjoint by construction.
- **Rationale**: each cell level row is a valid proper-rotation placement of one of the two pieces; the exact-cover search consumes all 125 cells.
- **Solver**: `bin/solver_ckpt` (SHA-256 `372950b15054fbf1efa66e6ff45b54e960be47e7a81a71368446271421e85fd4`), checkpointed per task, 2 workers, `nice 10`, `--task-depth=5`, no pruning flags (`conn=0 conn_thr=0 sym=0 pcol=0 pcolcomp=0 pprop=0`).

## 3. Node counts and completeness

| Pair | Roots | Tasks | Nodes | Solutions | Wall time | Complete |
|---|---|---|---|---|---|---|
| A+R | 7 | 3,546 | **171,828,526** | 0 | ~7 min | 7/7 roots exit=0 |
| G+Q | 6 | 7,855 | **10,099,482,738** | 0 | ~4 h 51 m | 6/6 roots exit=0 |
| A+H | 9 | 19,623 | **19,413,232,572** | **60,231,440** | ~31 h 30 m | 9/9 roots exit=0 |

A+H census per-root reconciliation: all 9 roots complete; dump line counts equal checkpoint solution totals; root2 resume-split reconciled exactly; task IDs uniquely cover manifests (see `AH_FULL_CAMPAIGN_FINAL_AUDIT_20261220.md`).

## 4. Certificate references

| Pair | Certificate | SHA-256 |
|---|---|---|
| A+H | `searches/pentacube_pair_AH_20261218/verify/AH_certificate.json` | `f78143ca6fae22f25506ed7994bc1e411d7e0f9e9e579aa6dd13aecf3cbc946c` |
| A+H witness | `searches/pentacube_pair_AH_20261218/witness_cert/A+H_witness.json` | `dbbdb2a3576811b304ae02923bd1c14cba67825298164407208cdbf435b9cb0c` |
| A+R | `searches/pentacube_pair_20261218_074900/verify/AR_certificate.json` | `470ca3dfcf46ae2c10820b42798fae12f2e860728268f90342a45287aaecf146` |
| G+Q | `searches/pentacube_pair_GQ_20261218_0830/verify/GQ_certificate.json` | `7d28ae9b635b50f47daef49fd20a8618e270d3e0e7568104d90d498d73d4ec32` |

Supporting audit records (sha256): `AH_FULL_CAMPAIGN_FINAL_AUDIT_20261220.md` `d0cda5cefa82dceb978b616ca384b20ced9a84ac130e5a6a1454df3bd6b1b124`; A+R `REPORT.md` `0fa3ef7efb620d52edbde6a6e3aac5db5fd893d84437e2e50c155b4f45a9f3d1`; G+Q `REPORT.md` `98924983e4fabf6fed796ac7dcc01edc172acfb99e6ccb5ca8db756afdb9706a`; G+Q `logs/audit_gq.log` → "ALL COMPLETENESS CHECKS PASSED -> UNSAT (Convention A)".

## 5. Mirror-equivalence reasoning

A and Q are achiral (their mirror-placement set equals the proper set). Reflecting the entire cube is a symmetry of the 5×5×5 box and maps any tiling of a pair involving a chiral piece to a tiling of the mirror pair:

- A (achiral) + H (chiral) → A+H′ (H′ = mirror of H): the reflection of an A+H tiling is an A+H′ tiling, and conversely.
- A (achiral) + R (chiral) → A+R′.
- G (chiral) + Q (achiral) → G′+Q.

Therefore each exhaustive search settles the mirror pair simultaneously. This is exactly the convention used in the archived campaigns (mirror collapse) and matches the catalogue's pairing of enantiomorphic entries.

## 6. Independent verification methodology

1. **Independent placement generation**: two independent generators (repository `common/polycube_utils.generate_placements` vs a from-scratch implementation with its own 24 det=+1 matrices) produced identical placement sets for A, H, G, Q, R; per-piece chirality asserted (mirror sets disjoint for chiral pieces, equal for achiral).
2. **Positive controls**: Q in 2×2×5 → 16/16 solutions (dump lines = 16) for the A+R and G+Q solver builds; A/H placements likewise validated.
3. **A+H witness — independent, external verifier** (`verify_ah_witness.py`, published on GitHub): re-reads the 25 placements (8 A + 17 H), verifies every piece is a proper rotation of A or H, and verifies the 125 cells are covered exactly once (no overlap, no gap). **Re-run during this audit (2026-12-22, read-only): `ALL SAVED-WITNESS CHECKS PASSED`**, and `sha256sum -c SHA256SUMS.txt` → all OK. The witness is published on GitHub branch `certification/AH_witness_20261219` @ commit `211e2c3031ca8cfff2ee049f8deae2c900e6e44a`.
4. **Completeness audit**: per-campaign audit logs confirm task coverage (completed = task_count, unique task IDs, per-task node sums equal checkpoint totals, exit=0 for every root); the A+H full-campaign audit reconciles all nine dumps digit-for-digit against checkpoints.
5. **Statement of epistemic status**: the existence of A+H tilings is *independently verified* (witness + external verifier). The UNSAT results (A+R, G+Q) and the A+H census count are *computationally certified* by the exhaustive searches and audits; they have not been re-derived by a second independent solver implementation.

## 7. Publication references (GitHub)

- This report and certificates: branch `research/sicherman-cube-resolved-pairs` (this package).
- A+H witness (existing): branch `certification/AH_witness_20261219`, commit `211e2c3031ca8cfff2ee049f8deae2c900e6e44a`, path `certifications/AH_witness_20261219/` (referenced, not duplicated here).
