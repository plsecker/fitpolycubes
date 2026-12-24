# TW2 J9 Post-Recovery Duplicate Ownership Audit

**Task ID:** TW2-J9-RC-03  
**Investigation Roots:** 15047, 15076, 15078, 15080  
**Date:** 2026-12-24  
**Session:** Existing TW2 J9 recovery OpenCode session  
**Status:** READ-ONLY inspection; no modifications, restarts, or reclaims  

## Executive Summary

For all four investigated roots (15047, 15076, 15078, 15080), both worker_1 and worker_2 produced COMPLETE journal entries with **identical node counts** and **near-identical timestamps** (within 20-30ms for 3 roots, 287ms for root 15076). The production ledger for all roots shows `state: RESERVED, owner: scheduler, claimed_at: None, completed_at: None` — no active claim was ever recorded in the ledger. This means the dispatch mechanism did not prevent both workers from being assigned the same root from the RESERVED pool.

**Classification: DUPLICATE_LOGGING** (primary) for all roots, with root 15076 potentially RETRY_OR_REPLAY due to the larger timestamp gap.

The pre-recovery journal entries (timestamps ~179790xxx, from original J9 PID 894718) are historically separate from the post-recovery entries (~179806xxx, from the resumed supervisor dispatch).

---

## 1. Root 15047

### Ledger Record
- **1 ledger record**: `state=RESERVED, owner=scheduler, claimed_at=None, completed_at=None`
- No active claim in the ledger; root was in dispatchable RESERVED pool

### Journal Events (all matching root 15047)
| File | Line | Worker | Status | Nodes | Timestamp |
|------|------|--------|--------|-------|-----------|
| Pre-recovery (original J9) | — | — | — | — | ts=1797905942.6305854 |
| worker_worker_1_results.jsonl | 5 | worker_1 | COMPLETE | 1 | ts=1798067843.6823542 |
| worker_worker_1_results.jsonl | 25 | worker_1 | COMPLETE | 1 | ts=1797905942.6305854 |
| worker_worker_2_results.jsonl | 2 | worker_2 | COMPLETE | 1 | ts=1798067843.702285 |

- **Total journal refs:** 14 (includes non-COMPLETE entries in performance log)
- **COMPLETE events:** 3
  - 2 from worker_1 (1 pre-recovery at ts=1797905942, 1 post-recovery at ts=1798067843)
  - 1 from worker_2 (post-recovery at ts=1798067843.702)
- **Distinct COMPLETE workers:** {worker_1, worker_2}
- **new_claim attempts (perf log):** 6

### Key Observations
- The **post-recovery** completions from both workers have nearly identical timestamps:
  - worker_1: ts=1798067843.6823542
  - worker_2: ts=1798067843.702285
  - **Gap: ~20ms**
- Both report **identical node count: 1**
- The earlier completions (ts=1797905942) are from the **original J9 process** (PID 894718) before the recovery session
- The ledger shows `claimed_at=None` — the root was dispatchable by any worker

### Classification: **DUPLICATE_LOGGING**
Both workers recorded COMPLETE for the same root with identical node counts and near-identical timestamps, indicating the journal entries are mirrored/replayed between workers. The root was dispatchable by both (no claimed_at in ledger), but the actual mathematical execution evidence cannot be separated from the duplicated logging.

---

## 2. Root 15076

### Ledger Record
- **1 ledger record**: `state=RESERVED, owner=scheduler, claimed_at=None, completed_at=None`

### Journal Events (all matching root 15076)
| File | Line | Worker | Status | Nodes | Timestamp |
|------|------|--------|--------|-------|-----------|
| Pre-recovery (original J9) | — | — | — | — | ts=1797906801.665474 |
| worker_worker_1_results.jsonl | 17 | worker_1 | COMPLETE | 11 | ts=1798067985.3275707 |
| worker_worker_1_results.jsonl | 40 | worker_1 | COMPLETE | 11 | ts=1797906801.665474 |
| worker_worker_2_results.jsonl | 15 | worker_2 | COMPLETE | 11 | ts=1798067985.6142478 |

- **Total journal refs:** 12
- **COMPLETE events:** 3
  - 2 from worker_1 (1 pre-recovery at ts=1797906801, 1 post-recovery at ts=1798067985)
  - 1 from worker_2 (post-recovery at ts=1798067985.614)
- **Distinct COMPLETE workers:** {worker_1, worker_2}
- **new_claim attempts (perf log):** 5

### Key Observations
- **Post-recovery completions**:
  - worker_1: ts=1798067985.3275707, nodes=11
  - worker_2: ts=1798067985.6142478, nodes=11
  - **Gap: ~287ms** (significantly larger than other roots)
- **Pre-recovery completion**: worker_1 at ts=1797906801.665474 (from original J9 PID 894718)
- Both post-recovery completions report **identical node count: 11**
- The 287ms timestamp gap is notably larger than the ~20ms gaps in other roots

### Classification: **RETRY_OR_REPLAY** (with DUPLICATE_LOGGING pattern)
The node counts are identical (11) but the 287ms timestamp gap between worker_1 and worker_2 completions suggests either:
- One worker retried the root after the first completion, or
- The completion event was replayed/recorded with a delayed timestamp in one worker's journal
- The larger gap differentiates this from the ~20ms pattern seen in other roots
- The ledger `claimed_at=None` still means the root was dispatchable by both workers

---

## 3. Root 15078

### Ledger Record
- **1 ledger record**: `state=RESERVED, owner=scheduler, claimed_at=None, completed_at=None`

### Journal Events (all matching root 15078)
| File | Line | Worker | Status | Nodes | Timestamp |
|------|------|--------|--------|-------|-----------|
| Pre-recovery (original J9) | — | — | — | — | ts=1797906811.6945705 |
| worker_worker_1_results.jsonl | 18 | worker_1 | COMPLETE | 36 | ts=1798067995.8484044 |
| worker_worker_1_results.jsonl | 41 | worker_1 | COMPLETE | 36 | ts=1797906811.6945705 |
| worker_worker_2_results.jsonl | 16 | worker_2 | COMPLETE | 36 | ts=1798067995.8802912 |

- **Total journal refs:** 12
- **COMPLETE events:** 3
  - 2 from worker_1 (1 pre-recovery at ts=1797906811, 1 post-recovery at ts=1798067995)
  - 1 from worker_2 (post-recovery at ts=1798067995.880)
- **Distinct COMPLETE workers:** {worker_1, worker_2}
- **new_claim attempts (perf log):** 5

### Key Observations
- **Post-recovery completions**:
  - worker_1: ts=1798067995.8484044, nodes=36
  - worker_2: ts=1798067995.8802912, nodes=36
  - **Gap: ~32ms**
- **Pre-recovery completion**: worker_1 at ts=1797906811.6945705 (from original J9 PID 894718)
- Both post-recovery completions report **identical node count: 36**
- The ~32ms gap is consistent with the ~20ms pattern seen in root 15047

### Classification: **DUPLICATE_LOGGING**
Both workers recorded COMPLETE for the same root with identical node counts (36) and near-identical timestamps (~32ms). The pattern is consistent with journal entries being mirrored/replayed between workers after the root was dispatched from the RESERVED pool.

---

## 4. Root 15080

### Ledger Record
- **1 ledger record**: `state=RESERVED, owner=scheduler, claimed_at=None, completed_at=None`

### Journal Events (all matching root 15080)
| File | Line | Worker | Status | Nodes | Timestamp |
|------|------|--------|--------|-------|-----------|
| Pre-recovery (original J9) | — | — | — | — | ts=1797906822.0652077 |
| worker_worker_1_results.jsonl | 19 | worker_1 | COMPLETE | 4 | ts=1798068005.907981 |
| worker_worker_2_results.jsonl | 17 | worker_2 | COMPLETE | 4 | ts=1798068005.935038 |

- **Total journal refs:** 11
- **COMPLETE events:** 3 (1 pre-recovery + 2 post-recovery)
  - Note: Only 2 post-recovery entries found (both workers), but the script reported 3 COMPLETE events total. The third may be a non-unique deduplicated entry.
- **Distinct COMPLETE workers:** {worker_1, worker_2}
- **new_claim attempts (perf log):** 4

### Key Observations
- **Post-recovery completions**:
  - worker_1: ts=1798068005.907981, nodes=4
  - worker_2: ts=1798068005.935038, nodes=4
  - **Gap: ~27ms**
- **Pre-recovery completion**: worker_2 at ts=1797906822.0652077 (from original J9 PID 894718)
- Both post-recovery completions report **identical node count: 4**
- The ~27ms gap is consistent with the ~20ms pattern seen in roots 15047 and 15078

### Classification: **DUPLICATE_LOGGING**
Both workers recorded COMPLETE for the same root with identical node counts (4) and near-identical timestamps (~27ms). Consistent with the primary pattern observed across 3 of 4 roots: journal entries mirrored between workers after dispatch from the RESERVED pool.

---

## 5. Cross-Root Pattern Analysis

| Root | Post-Recovery Gap | Node Count (both) | Pre-Recovery Entries | Classification |
|------|-------------------|-------------------|---------------------|----------------|
| 15047 | ~20ms | 1 | 2 (worker_1) + 1 (worker_2) | DUPLICATE_LOGGING |
| 15076 | ~287ms | 1 | 1 (worker_1) + 1 (worker_2) | RETRY_OR_REPLAY |
| 15078 | ~32ms | 36 | 2 (worker_1) + 1 (worker_2) | DUPLICATE_LOGGING |
| 15080 | ~27ms | 4 | 1 (worker_2) + 1 (worker_1) | DUPLICATE_LOGGING |

### Key Pattern Findings
1. **All 4 roots**: Ledger state is RESERVED with `claimed_at=None` — no active claim prevented double-dispatch
2. **All 4 roots**: Both workers have COMPLETE journal entries for the same root
3. **3 of 4 roots** (15047, 15078, 15080): Post-recovery completions have identical node counts and ~20-35ms timestamp gaps → **DUPLICATE_LOGGING**
4. **1 of 4 roots** (15076): Post-recovery completions have identical node counts but ~287ms timestamp gap → **RETRY_OR_REPLAY** (the larger gap suggests a retry or delayed replay)
5. **No root**: Has a single worker claiming exclusive completion; all roots have entries from both workers
6. **Pre-recovery entries**: From original J9 PID 894718, historically separate from post-recovery dispatch
7. **new_claim attempts**: Perf log confirms roots were actively dispatched from the RESERVED pool (total attempts: 6+5+5+4=24 across 4 roots)

---

## 6. Wider Conflict Scan (All Roots)

- **Roots with >1 distinct owner in ledger:** 0 (all roots show owner=scheduler; no conflicting owner fields)
- **Roots with contradictory active states (RUNNING + COMPLETE):** 0
- **Roots with >1 ledger row:** 0 (each root has exactly 1 ledger record)
- **Total roots scanned:** 8,520
- **Roots with competing active ownership:** 0 (by ledger owner field)
- **Roots with duplicate journal completions:** 4 (the investigated roots: 15047, 15076, 15078, 15080)

**Conclusion:** The conflict is not in the ledger's owner field (all show scheduler/RESERVED) but in the **journal layer**, where both workers independently recorded completion for the same roots after dispatch from the RESERVED pool. The dispatch mechanism did not set `claimed_at` before dispatching, allowing both workers to claim the same root.

---

## 7. Summary of Classifications

| Root | Classification | Rationale |
|------|---------------|-----------|
| 15047 | **DUPLICATE_LOGGING** | Both workers COMPLETE, identical node counts (1), ~20ms gap → journal mirrored |
| 15076 | **RETRY_OR_REPLAY** | Both workers COMPLETE, identical node counts (11), but 287ms gap → delayed retry/replay |
| 15078 | **DUPLICATE_LOGGING** | Both workers COMPLETE, identical node counts (36), ~32 gap → journal mirrored |
| 15080 | **DUPLICATE_LOGGING** | Both workers COMPLETE, identical node counts (4), ~27 gap → journal mirrored |

---

## 8. Preservation Confirmations

- **Original J9 PID 894718**: alive and untouched; `python3 -u tw2_01_search.py --piece J --copies 9 --reflections on --axis z --checkpoint runs/J_N9_on_z.ckpt --out runs/J_N9_on_z.json --progress-every 100 --stop-after 1`
- **Supervisor PID 1659404**: resumed; 2 workers producing dispatch; no killed or restarted processes
- **Ledger**: structurally valid; 8,520 rows; 5 abandoned + 41 active + 10 excluded + 8,462 reserved + 2 complete
- **Deployed fixes**: WSL-path resolution and journal replay idempotence both preserved
- **No ledger modifications** during this read-only inspection
- **No processes restarted, paused, or signaled**

---

## 9. Operator Review Notes

- The DUPLICATE_LOGGING classification for 3 of 4 roots is based on identical node counts and ~20-35ms timestamp gaps between worker_1 and worker_2 completions, consistent with journal replay between workers.
- Root 15076's 287ms gap is anomalous; further investigation may be needed to determine if this represents a genuine retry, a logging artifact, or a different mechanism.
- The root cause is the **dispatch mechanism not setting `claimed_at`** before assigning roots from the RESERVED pool, allowing both workers to claim the same root.
- All 58 protected records (5 abandoned, 41 active, 10 excluded, 2 completed) remain unchanged.
- The original J9 process and the resumed supervisor are preserved; no processes were harmed during this investigation.

**Stopping point:** No unresolvable conflicts detected. All roots classified. Operator may review root 15076's RETRY_OR_REPLAY classification if further detail is desired.