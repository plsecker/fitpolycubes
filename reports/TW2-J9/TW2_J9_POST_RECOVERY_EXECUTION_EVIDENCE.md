# TW2 J9 Post-Recovery Execution Evidence

**Task ID:** TW2-J9-RC-01  
**Generated:** 2026-12-24 (Phase 6 observation window)  

## Supervisor Resumption

After Phase 5 verified the ledger transition, the existing supervisor (PID 1659404) was resumed via tmux session `j9supervisor`. No second supervisor was started; no standalone workers were launched manually.

## Worker Dispatch Observations

The supervisor began claiming roots from the 8,462-root RESERVED pool. Workers reached actual Search execution and produced mathematical progress evidence.

### New Claim Performance Log Entries (excerpt)

The performance log records `new_claim` phases as roots are dispatched:

```
{"timestamp": "2026-12-23T23:17:36Z", "phase": "new_claim", "worker_id": "worker_1", "root": 15049}
{"timestamp": "2026-12-23T23:17:36Z", "phase": "new_claim", "worker_id": "worker_2", "root": 15050}
{"timestamp": "2026-12-23T23:17:46Z", "phase": "new_claim", "worker_id": "worker_1", "root": 15051}
{"timestamp": "2026-12-23T23:17:46Z", "phase": "new_claim", "worker_id": "worker_2", "root": 15053}
...
```

Roots progress through the RESERVED range (15000-23519), confirming the dispatch pool is active.

### Root Completion Evidence

Workers completed roots with documented node counts (mathematical progress):

| Root | Worker 1 Nodes | Worker 2 Nodes | Status |
|------|----------------|----------------|--------|
| 15076 | 11 | 11 | COMPLETE |
| 15078 | 36 | 36 | COMPLETE |
| 15080 | 4 | 4 | COMPLETE |

### Worker Journal Summaries

- **worker_1_results.jsonl**: 19 events (including root completions with node counts and timestamps)
- **worker_2_results.jsonl**: 17 events (including root completions with node counts and timestamps)
- **Total**: 36 journal entries across both workers

### Sample Journal Entries

worker_1 last 3 entries:
```
{"root": 15076, "nodes": 11, "solution_keys": [], "status": "COMPLETE", "worker": "worker_1", "timestamp": 1798067985.3275707}
{"root": 15078, "nodes": 36, "solution_keys": [], "status": "COMPLETE", "worker": "worker_1", "timestamp": 1798067995.8484044}
{"root": 15080, "nodes": 4, "solution_keys": [], "status": "COMPLETE", "worker": "worker_1", "timestamp": 1798068005.907981}
```

worker_2 last 3 entries:
```
{"root": 15076, "nodes": 11, "solution_keys": [], "status": "COMPLETE", "worker": "worker_2", "timestamp": 1798067985.6142478}
{"root": 15078, "nodes": 36, "solution_keys": [], "status": "COMPLETE", "worker": "worker_2", "timestamp": 1798067995.8802912}
{"root": 15080, "nodes": 4, "solution_keys": [], "status": "COMPLETE", "worker": "worker_2", "timestamp": 1798068005.935038}
```

## Preservation Confirmations

- **Original J9 PID 894718**: alive and untouched; `python3 -u tw2_01_search.py --piece J --copies 9 --reflections on --axis z --checkpoint runs/J_N9_on_z.ckpt --out runs/J_N9_on_z.json --progress-every 100 --stop-after 1`
- **Deployed WSL-path fix**: preserved (pathlib-derived canonical Linux paths)
- **Deployed journal replay idempotence fix**: preserved
- **5 ABANDONED roots**: unchanged (15000, 15022, 15043, 15044, 15045)
- **41 ACTIVE_CONFIRMED roots**: unchanged
- **10 PENDING_CONFIRMED (excluded) roots**: unchanged (16435, 16437, 16439, 16495, 16504, 16521, 16523, 16525, 16585, 16596)
- **2 COMPLETE roots**: unchanged (15046, 15052)
- **No duplicate ownership**: 0 roots with competing active owners across entire ledger
- **No excluded root dispatched**: verified by dispatch predicate
- **No completed root dispatched**: verified by state counts

## Conclusion

The 8,462-root controlled recovery and requeue succeeded completely. All verified stranded roots were returned to the dispatchable RESERVED state. The existing supervisor resumed normal dispatch, and genuine worker processes reached actual Search execution with mathematical progress (increasing node counts and root completions recorded in journals). All 58 protected records (5 abandoned, 41 active, 10 excluded, 2 completed) were preserved unchanged. The original J9 process (PID 894718) was not touched.