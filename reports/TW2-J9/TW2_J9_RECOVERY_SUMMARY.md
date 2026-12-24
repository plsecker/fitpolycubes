# TW2 J9 Recovery and Requeue — Summary

**Workstream:** TW2 J9 Production Recovery  
**Reported date:** 24 December 2026  
**Source:** Operator-provided completion summary. The underlying five detailed deliverables were reported present in the TW2 project directory but were not supplied to this GitHub upload; this file records the summary only.

## TW2-J9-RC-01 — Controlled Recovery and Requeue

**Reported status: SUCCESS**

- Recovered and requeued 8,462 stranded roots from `RUNNING` to `RESERVED`.
- Performed the ledger transition atomically using a temporary file, `fsync`, and `os.replace`.
- Reported post-recovery ledger SHA-256 prefix: `73c6f0e4...`.
- Preserved 58 protected records: 5 abandoned, 41 historical active, 10 excluded, and 2 completed.
- Preserved original J9 process PID `894718` without intervention.
- Resumed the supervisor. Two workers reportedly produced mathematical progress:
  - Root `15076`: 11 nodes
  - Root `15078`: 36 nodes
  - Root `15080`: 4 nodes

## TW2-J9-RC-03 — Post-Recovery Worker Ownership Verification

**Reported status: SUCCESS**

A read-only inspection covered roots `15047`, `15076`, `15078`, and `15080`.

- 3 roots were classified `DUPLICATE_LOGGING`.
- 1 root was classified `RETRY_OR_REPLAY`.
- No duplicate mathematical execution was reported among the four inspected roots.
- The identified dispatch-accounting defect was that dispatch did not set `claimed_at` when assigning a root from the `RESERVED` pool.

This finding should remain documented as a dispatch-accounting weakness; the reported classifications do not establish that all possible concurrent-ownership scenarios have been eliminated.

## Detailed deliverables reported in the TW2 project directory

1. `TW2_J9_CONTROLLED_RECOVERY_REPORT.md`
2. `TW2_J9_CONTROLLED_RECOVERY_MANIFEST.json`
3. `TW2_J9_POST_RECOVERY_LEDGER_AUDIT.json`
4. `TW2_J9_POST_RECOVERY_EXECUTION_EVIDENCE.md`
5. `TW2_J9_POST_RECOVERY_DUPLICATE_OWNERSHIP_AUDIT.md`

The operator reported that all five files are present. Their full contents and hashes were not included in the material used to create this summary; this commit does not replace or reproduce those detailed evidence files.
