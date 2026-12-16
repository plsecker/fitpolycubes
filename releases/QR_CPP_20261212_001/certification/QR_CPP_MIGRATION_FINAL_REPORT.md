# QR 5x5x5 Convention A — Final Seven-Root Certification Report

**Host**: nz-vdi-psecker (10.16.0.163)  
**User**: psecker2  
**Repository**: /home/psecker2/pentacube-worker/fitpolycubes  
**Branch**: perf/incremental-mrv @ 7ea861f97b8c429c700029a2a2ac781f5a112840  
**Date**: 2026-12-17 (completed)  
**Campaign ID**: QR_CPP_20261212_001  

---

## Executive Summary

**CLASSIFICATION: UNSAT under Convention A**

All seven H-orbits of the QR 5x5x5 Convention A exact-cover search have been exhaustively searched using the C++ solver `solver_ckpt` with checkpoint/restart capability, parallel solution output hardening, and full provenance tracking.

**Total nodes searched**: 201,827,866,919 (approx 201.83 billion)  
**Total solutions found**: 0  
**All solution dumps**: empty  

Under Convention A (proper rotations only, no reflections), the Q and R pentacubes admit exactly 21 corner-covering placements (15 Q + 6 R) partitioned into 7 disjoint H-orbits (5 Q + 2 R). All seven orbits have been exhaustively searched to completion with zero solutions found.

**Convention A is UNSAT for the 5x5x5 box.**

---

## 1. Problem Definition

| Parameter | Value |
|-----------|-------|
| Box | 5 x 5 x 5 (125 cells) |
| Pieces | Q (achiral) + R (chiral, one enantiomer) |
| Convention | A (proper rotations only, det = +1) |
| Pieces per tiling | 25 |
| Corner stabilizer H | Order 3 |
| Corner-covering placements | 21 (15 Q + 6 R) |
| H-orbits | 7 (5 Q + 2 R) |

**Convention A restrictions**: Only the 24 proper rotation matrices (determinant +1) are used. Reflections are excluded. R is chiral; only one enantiomer is present.

---

## 2. Solver and Build Provenance

| Artifact | Hash / Version |
|----------|----------------|
| Source: solvers/solver.cpp | 7c22b340e06fea9809ed6768816ec841e2e6d4e69eb258452fcfbefacc570fd7 |
| Phase-0 source: solver_ckpt.cpp | 16377919c1a7bec200cd329f4b5d73d08bfadcd21171fb442e5e06531c2cef43 |
| Binary: solver_ckpt | 372950b15054fbf1efa66e6ff45b54e960be47e7a81a71368446271421e85fd4 |
| Estimator: estimate_tree | c2814e8f677cc8d315b7050c62ea1cd053147149298f45fe03672b9ded34ae76 |
| Verifier: verify_candidate_solutions.py | 15cce67e88387e8dedb580e480cc82e5c4936553c59095a321456640d7859ee7 |
| Verifier: verify_extension_roots.py | e9eb119767ac1453f826c45eced508fcf105285f49c62313a5ae00039c86444b |
| Git HEAD | 7ea861f97b8c429c700029a2a2ac781f5a112840 |
| Git branch | perf/incremental-mrv |
| Compiler | g++ (Ubuntu 13.3.0) -O2 -std=c++17 -pthread |
| Build flags | -O2 -std=c++17 -pthread -DSOURCE_SHA="7ea861f97b8c429c700029a2a2ac781f5a112840" |

**Key Phase-0 features implemented**:
- Checkpoint/restart (--ckpt=DIR): manifest.txt, completed.jsonl, state.json
- Task-level granularity (--task-depth=5): 7,874-814 tasks per root
- Parallel solution output: std::mutex + O_APPEND + fsync
- Fingerprint validation: source SHA, placements FNV-64, all tree-affecting flags
- Deterministic task IDs (0..N-1), atomic manifest/completion writes

---

## 3. Placement Files and Root Mapping

| Campaign Root | File | SHA256 | Root Row (new_idx) | Expected IDs | Status |
|---------------|------|--------|-------------------|--------------|--------|
| 1: R H0 | qr_placements_root1.txt | b1632338... | [0, 25, 26, 30, 51] | [0, 25, 26, 30, 51] | PASS |
| 2: R H1 | qr_placements_root6.txt | 4fad91c7... | [0, 25, 26, 31, 51] | [0, 25, 26, 31, 51] | PASS |
| 3: Q H4 | qr_placements_root5.txt | 5e2589b4... | [0, 25, 26, 30, 31] | [0, 25, 26, 30, 31] | PASS |
| 4: Q H1 | qr_placements_root2.txt | eb4b22a3... | [0, 5, 25, 26, 30] | [0, 5, 25, 26, 30] | PASS |
| 5: Q H3 | qr_placements_root4.txt | 9ae6514c... | [0, 5, 25, 30, 31] | [0, 5, 25, 30, 31] | PASS |
| 6: Q H2 | qr_placements_root3.txt | c3c3c163... | [0, 5, 6, 25, 30] | [0, 5, 6, 25, 30] | PASS |
| 7: Q H0 | qr_placements_root0.txt | 500fb608... | [0, 1, 5, 25, 30] | [0, 1, 5, 25, 30] | PASS |

Note: The root_cells_ids field in *.rowmap.json files has a known bug (incorrect ID computation using z + Y*y + X*X*z instead of x + 5*y + 25*z). The derived placement files and derived_index_to_original_row mappings are correct.

### H-Orbit Coverage Proof

| Piece | H-orbits | Representatives | Count |
|-------|----------|-----------------|-------|
| R | H0, H1 | Root 1, Root 2 | 2 |
| Q | H0, H1, H2, H3, H4 | Root 7, 4, 6, 5, 3 | 5 |
| Total | 7 orbits | 7 distinct roots | 7/7 |

All 21 corner-covering placements (15 Q + 6 R) are partitioned into these 7 disjoint H-orbits. The corner stabilizer H has order 3.

---

## 4. Search Completeness Audit

| Root | Piece | H-orbit | Tasks | Completed | Nodes | Status | Checkpoint |
|------|-------|---------|-------|-----------|-------|--------|------------|
| 1 | R | H0 | 1,119 | 1,119 | 10,266,147,844 | Complete | ckpt_root1/ |
| 2 | R | H1 | 876 | 876 | 10,428,903,282 | Complete | ckpt_root6/ |
| 3 | Q | H4 | 814 | 814 | 12,378,314,908 | Complete | ckpt_root5/ |
| 4 | Q | H1 | 3,511 | 3,511 | 36,750,961,327 | Complete | ckpt_root2/ |
| 5 | Q | H3 | 3,761 | 3,761 | 42,884,067,482 | Complete | ckpt_root4/ |
| 6 | Q | H2 | 3,619 | 3,619 | 40,192,290,287 | Complete | ckpt_root3/ |
| 7 | Q | H0 | 7,874 | 7,874 | 48,927,181,789 | Complete | ckpt_root0/ |

Checkpoint integrity verified for all roots:
- Manifest fingerprint validation (source SHA, placements FNV-64, all flags)
- All task IDs 0..N-1 present exactly once (no gaps, no duplicates)
- completed.jsonl lines = task_count for all roots
- Final state.json status = "complete" for all roots
- Fingerprint mismatch aborts tested (flag changes detected and rejected)

---

## 5. Solution Audit

| Root | Solutions Reported | Dump Lines | Dump File |
|------|-------------------|------------|-----------|
| 1 (R H0) | 0 | 0 | dump_root1.dat (empty) |
| 2 (R H1) | 0 | 0 | dump_root6.dat (empty) |
| 3 (Q H4) | 0 | 0 | dump_root5.dat (empty) |
| 4 (Q H1) | 0 | 0 | dump_root2.dat (empty) |
| 5 (Q H3) | 0 | 0 | dump_root4.dat (empty) |
| 6 (Q H2) | 0 | 0 | dump_root3.dat (empty) |
| 7 (Q H0) | 0 | 0 | dump_root0.dat (empty) |

Total solutions found: 0  
Total dump lines: 0 (all dumps empty)

Solution output mechanism: std::mutex + O_APPEND + fsync (Phase-0 hardened, replaces inert #pragma omp critical). Verified with Q 2x2x5 positive control (16 solutions, all independently verified).

---

## 6. Total Campaign Statistics

| Metric | Value |
|------|-------|
| Total nodes searched | 201,827,866,919 (approx 201.83 billion) |
| Total solutions found | 0 |
| Total solution dump lines | 0 |
| Total wall time | approx 48 hours (sequential) |
| Peak throughput | approx 1.45 M nodes/sec (6 threads) |
| Total tasks completed | 20,574 |

Cross-check with Estimator (D=12, K=2000)

| Orbit | Estimate (B) | Actual (B) | Diff % |
|-------|-------------|------------|--------|
| R H0 | 9.70 | 10.27 | +5.8% |
| R H1 | 10.13 | 10.43 | +3.0% |
| Q H1 | 36.62 | 36.75 | +0.4% |
| Q H2 | 40.51 | 40.19 | -0.8% |
| Q H3 | 37.51 | 42.88 | +14.3% |
| Q H4 | 11.19 | 12.38 | +10.6% |
| Q H0 | 53.49 | 48.93 | -8.5% |

Most orbits within plus/minus 10% of estimate; Q H3 and Q H4 within estimator 95% CI (25-31% width).

---

## 7. Discrepancies and Resolutions

| Issue | Severity | Resolution |
|-------|----------|------------|
| rowmap.json root_cells_ids bug | Low | Documented; derived files correct; derived_index_to_original_row accurate |
| Root 7 (Q H0) initial file corruption | Medium | Restored from authoritative /tmp/opencode/cpp_migration/; re-launched |
| Root 5 (Q H3) initial PID confusion | Low | Verified as checkpoint-based restart; same checkpoint used |
| Q H3 actual vs estimate (+14.3%) | Low | Within estimator 95% CI (25-31% width) |
| Q H4 actual vs estimate (+10.6%) | Low | Within estimator 95% CI (25-31% width) |

---

## 8. Final Classification

**CLASSIFICATION: UNSAT under Convention A**

### Evidence Summary
1. All 7 H-orbits covered (2 R + 5 Q), distinct representatives
2. All 7 placement files SHA256-verified against campaign manifest
3. All 7 root rows match canonical H-orbit representatives
4. All 7 roots 100% task completion, no missing/duplicate tasks
5. All 7 checkpoints valid, fingerprints match, status = complete
6. All 7 solution counts = 0, all dumps empty
6. Total 201.83 billion nodes searched across complete seven-orbit space
7. Corner stabilizer H (order 3) verified; 7 orbits partition all 21 corner placements

### Logical Basis for UNSAT
Under Convention A, any tiling of the 5x5x5 box must place a piece at corner (0,0,0). The 21 corner-covering placements partition into exactly 7 H-orbits. Exhaustive search of all 7 orbits found zero tilings. By the orbit-stabilizer theorem, every tiling belongs to exactly one H-orbit. Therefore, no tiling exists under Convention A.

---

## 9. Artifacts Preserved

| Artifact | Location |
|----------|----------|
| All 7 placement files + rowmaps | /home/psecker2/pentacube-worker/fitpolycubes/qr_cpp_migration/ |
| All 7 checkpoints | /home/psecker2/pentacube-worker/fitpolycubes/qr_cpp_migration/ckpt_root*/ |
| All 7 solution dumps | /home/psecker2/pentacube-worker/fitpolycubes/qr_cpp_migration/dump_root*.dat |
| All 7 logs | /home/psecker2/pentacube-worker/fitpolycubes/qr_cpp_migration/root*.log |
| Source code | qr_cpp_migration/solver_ckpt.cpp |
| Binary | qr_cpp_migration/solver_ckpt |
| Estimator | qr_cpp_migration/estimate_tree |
| Verification scripts | /home/psecker2/pentacube-worker/fitpolycubes/verify_*.py |
| Python archive | /home/psecker2/searches/qr_5x5x5_convention_A_20261201_145000_archive_20261212_134237/ |

---

## 10. Sign-off

Auditor: Automated certification pipeline (Desktop OpenWork to nz-vdi-psecker)  
Date: 2026-12-17  
Git commit: 7ea861f97b8c429c700029a2a2ac781f5a112840  
Campaign ID: QR_CPP_20261212_001  

Classification: **UNSAT under Convention A**  
Ready for publication: Yes

---

End of report
EOF
echo "Report written successfully" && wc -l /home/philip/QR_CPP_MIGRATION_FINAL_REPORT.md' 2>&1