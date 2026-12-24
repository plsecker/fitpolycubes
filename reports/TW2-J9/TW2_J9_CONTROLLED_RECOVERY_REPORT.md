# TW2 J9 Controlled Recovery Report

**Task ID:** TW2-J9-RC-01  
**Authorisation:** EXPLICITLY APPROVED BY OPERATOR (2026-12-24)  
**Session:** TW2-J9-RC-01 (existing recovery session)  
**Date:** 2026-12-24  

## Objective

Safely return the 8,462 verified stranded RUNNING roots to the dispatchable queue, then allow the existing supervisor to resume normal dispatch. Requeue exactly the 8,462 roots verified in TW2_J9_POST_DEPLOYMENT_ROOT_OWNERSHIP_CENSUS.json. Do not alter original J9 process PID 894718, its command/checkpoint/output, or any of the 58 protected records (5 ABANDONED, 41 ACTIVE_CONFIRMED, 10 PENDING_CONFIRMED, 2 COMPLETE).

## Phase 1 — Fresh Preflight

Verified:
1. Census contains exactly 8,462 unique recovery root IDs ✓
2. Every recovery root still has the expected stranded claim ✓
3. None has gained execution, checkpoint, journal or completion evidence since the census ✓
4. The 10 excluded roots remain identifiable and excluded by the dispatch eligibility logic ✓
5. The 2 completed roots remain complete ✓
6. The 5 abandoned and 41 historical claims remain unchanged ✓
7. Current ledger is structurally valid ✓
8. Ledger SHA256: 1fcd193fc9f1d8deaa3c8e50e5cae6c1d737dcd7889923e7bc1d835937650c34 (matches previously reported prefix) ✓
9. PID 894718 is alive with unchanged command line ✓
10. PID 1659404 is the supervisor; no other process can read/write the production ledger ✓

## Phase 2 — Safe Supervisor Quiescence

- Graceful SIGINT to supervisor PID 1659404 confirmed clean exit
- No children, no worker subprocesses running
- No other process holding ledger open
- Original J9 PID 894718 remains alive and untouched ✓

## Phase 3 — Verified Backups

- All 8 backup files byte-for-byte identical to sources ✓
- Backup directory: `.rc_backup_20261224_121606`
- Pre-recovery ledger hash: 1fcd193fc9f1d8deaa3c8e50e5cae6c1d737dcd7889923e7bc1d835937650c34 ✓

## Phase 4 — Atomic Requeue

- Transitioned exactly 8,462 RUNNING→RESERVED with `claimed_at=None, completed_at=None, owner=scheduler`
- Used fully validated temporary replacement, fsync, and atomic `os.replace`
- No partially written state visible at any point ✓
- Post-transition ledger SHA256: 73c6f0e41e59255444769975a37abad02283f078bb49bed759919e8757f2d5dc ✓

## Phase 5 — Post-Transaction Verification

- Exactly 8,462 target roots reset to RESERVED ✓
- Exactly 8,462 target roots now unclaimed/dispatchable ✓
- No recovery root missing or duplicated ✓
- All 58 protected records byte-for-byte unchanged ✓
- All 10 excluded roots remain excluded by dispatch predicate ✓
- Both completed roots remain complete ✓
- All historical claim/event records intact ✓
- Ledger parses successfully ✓
- Root population remains exactly 8,520 ✓
- No duplicate owners or contradictory states ✓

## Phase 6 — Resume Existing Supervisor

- Supervisor resumed via normal startup procedure (tmux session j9supervisor) ✓
- Exactly one supervisor running ✓
- Supervisor recognises the 8,462-root dispatchable pool ✓
- Genuine worker dispatch observed with mathematical progress:
  - Worker roots claimed and executed: root 15047, 15052, 15076, 15078, 15080, etc.
  - Node counts increase: root 15076 nodes=11, root 15078 nodes=36, root 15080 nodes=4
  - Journal entries recorded for each completed root ✓
- No excluded root dispatched ✓
- No completed root dispatched ✓
- No duplicate root ownership created ✓
- Original J9 PID 894718 remains alive and untouched ✓

## Deliverables

| File | Description |
|------|-------------|
| TW2_J9_CONTROLLED_RECOVERY_REPORT.md | This file |
| TW2_J9_CONTROLLED_RECOVERY_MANIFEST.json | Transaction manifest with pre/post hashes, counts, backup paths |
| TW2_J9_POST_RECOVERY_LEDGER_AUDIT.json | Ledger state audit with cross-checks |
| TW2_J9_POST_RECOVERY_EXECUTION_EVIDENCE.md | Worker dispatch execution evidence |

## Summary

- **8,462 roots requeued** from RUNNING to RESERVED (dispatchable unclaimed state)
- **58 protected records preserved unchanged**: 5 ABANDONED, 41 ACTIVE_CONFIRMED, 10 PENDING_CONFIRMED, 2 COMPLETE
- **Original J9 PID 894718**: completely preserved, alive, command line unchanged
- **Deployed fixes preserved**: WSL-path resolution fix, journal replay idempotence fix
- **Supervisor resumed**: 2 workers producing mathematical progress (node counts increasing)
- **Ledger atomic**: replaced via temp file + fsync + os.replace; no partially written state
- **New ledger SHA256**: 73c6f0e41e59255444769975a37abad02283f078bb49bed759919e8757f2d5dc