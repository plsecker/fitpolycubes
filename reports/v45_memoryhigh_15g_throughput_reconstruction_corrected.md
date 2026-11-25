# V45 — Corrected Throughput Reconstruction (MemoryHigh 15G experiment)

**Date:** 2026-11-26
**Status:** COMPLETE — all three shard reconstructions passed validation.
**Data source:** live worker logs, snapshotted from
`data/ck6_reuse/run/v45_A/shard_00{3,4,5}.log` at ~10:42 NZDT (read-only;
production V45 untouched, not interrupted, no configuration change).

---

## 1. Summary

| Shard | Bucket | Baseline (09:58:29–10:13:28) | Treatment 15G (10:13:29–10:28:30) | Δ |
|---|---|---|---|---|
| 3 | 1641 | 2,375.1 states/s | 3,461.9 states/s | **+45.8%** |
| 4 | 1939 | 4,545.1 states/s | 4,106.5 states/s | **−9.7%** |
| 5 | 2394 | 5,481.4 states/s | 4,102.2 states/s | **−25.2%** |
| **Aggregate** | | **12,401.6 states/s** | **11,670.7 states/s** | **−5.9%** |

**Conclusion (published):** The MemoryHigh 15G change does **not** increase
aggregate V45 throughput in this window — it is associated with a slight
*decrease* (−5.9% aggregate), driven by throughput *decreases* on shards 4 and 5
with a *large increase* on shard 3. The result is mixed across shards and
carries the anomalies documented in §5; it is not evidence of a system-wide
improvement.

---

## 2. Anchoring and validation (per shard)

Each shard's current continuous run is pinned to its **independently verified
live reading** (observed 2026-11-26 ~09:33 NZDT). The raw log is validated
against that anchor.

| Shard | Anchor bucket | Anchor state (verified live) | Found in current run (line) | Elapsed at anchor |
|---|---|---|---|---|
| 3 | 1641 | 479,000,000 | 134732 | 2563 s |
| 4 | 1939 | 452,300,000 | 154838 | 2572 s |
| 5 | 2394 | 204,000,000 | 206573 | 2558 s |

Both the bucket identity and the exact state of each verified live reading are
present exactly once in the shard's current run. Wall-clock for every record is
then derived as `anchor_time + (elapsed_i − elapsed_anchor)`.

**Consistency checks (all passed):**
- Elapsed time is monotonic non-decreasing across the whole current run.
- Cumulative state counters are monotonic non-decreasing (no resets/reversals).
- The recorded segment spans the full experiment window
  (09:58:29 → 10:28:30) with margin on both sides.

---

## 3. Bracketing records (windows)

Each window boundary is bracketed by the actual log records on either side;
state at the boundary is linearly interpolated between them.

| Boundary | Shard 3 (before @ after) | Shard 4 | Shard 5 |
|---|---|---|---|
| Baseline start 09:58:29 | 481.3M @ 09:58:24 / 481.4M @ 09:59:15 | 458.4M @ 09:58:26 / 458.5M @ 09:59:05 | 209.4M @ 09:58:27 / 209.5M @ 09:58:36 |
| Baseline end 10:13:28 | 483.4M @ 10:13:10 / 483.5M @ 10:13:50 | 462.4M @ 10:13:13 / 462.5M @ 10:13:29 | 214.3M @ 10:13:21 / 214.4M @ 10:13:35 |
| Treatment start 10:13:29 | 483.4M @ 10:13:10 / 483.5M @ 10:13:50 | 462.5M @ 10:13:29 / 462.6M @ 10:13:43 | 214.3M @ 10:13:21 / 214.4M @ 10:13:35 |
| Treatment end 10:28:30 | 486.5M @ 10:27:56 / 486.6M @ 10:28:47 | 466.2M @ 10:28:30 / 466.3M @ 10:29:21 | 218.0M @ 10:27:49 / 218.1M @ 10:29:06 |

Throughput = interpolated state delta ÷ nominal window duration (899 s / 901 s).

---

## 4. Per-shard reconstruction detail

### Shard 3 (bucket 1641)
- Baseline: 481,309,804 → 483,445,000 states over 899 s ⇒ **2,375.1 states/s**
- Treatment: 483,447,500 → 486,566,667 states over 901 s ⇒ **3,461.9 states/s**
- Δ = **+45.76%**

### Shard 4 (bucket 1939)
- Baseline: 458,407,692 → 462,493,750 states over 899 s ⇒ **4,545.1 states/s**
- Treatment: 462,500,000 → 466,200,000 states over 901 s ⇒ **4,106.5 states/s**
- Δ = **−9.65%**

### Shard 5 (bucket 2394)
- Baseline: 209,422,222 → 214,350,000 states over 899 s ⇒ **5,481.4 states/s**
- Treatment: 214,357,143 → 218,053,247 states over 901 s ⇒ **4,102.2 states/s**
- Δ = **−25.16%**

---

## 5. Anomalies reported

1. **Anchor vs file-mtime offset (~65–76 s).** The raw logs carry no
   timestamps; wall-clock is reconstructed from the verified live anchor. As a
   cross-check, anchoring the *last* record to the file mtime places the
   verified anchor states at ~09:31:32–09:31:58, i.e. ~65–76 s *earlier* than
   the stated 09:33 reading. Conversely, a strict 09:33:00 anchor places the
   reconstructed last-write ~63–76 s *after* the file's actual mtime (physically
   impossible if the elapsed counter tracks wall-clock). The two cannot both be
   exact; the offset is within the coarseness of a minute-level observation.
   **Sensitivity is therefore reported** (§6); the qualitative conclusion is
   unchanged under either anchor.

2. **Sampling gaps.** Inter-record progress gaps (log lines are emitted roughly
   every 100k states, and gaps are normal; flags are for >90 s):
   - Shard 3: **530 s stall ~09:40–09:48** (before the baseline window); a
     **114 s gap inside the treatment window** (10:24:57 → 10:26:51); a 107 s
     gap before baseline; short tail gaps.
   - Shard 4: a **113 s gap inside the baseline window** (10:10:14 →
     10:12:07); 144 s and 123 s gaps before baseline; short tail gaps.
   - Shard 5: a 213 s gap before baseline; a 109 s gap ~09:28–09:30 (near the
     anchor); a 106 s gap before baseline; an 86 s gap inside the treatment
     window (~10:23–10:25); short tail gaps.

3. **Bucket transitions:** none inside the experiment windows — each shard stays
   on a single bucket (1641 / 1939 / 2394) for the whole 09:58–10:28 window.

4. **Resets:** none inside the windows. The only elapsed reset is the current
   run's start (~08:49, before the windows); elapsed and counters are monotonic
   from there through 10:28:30 and beyond.

---

## 6. Sensitivity to anchor choice (mtime-anchored comparison)

| Shard | Baseline | Treatment | Δ |
|---|---|---|---|
| 3 | 2,511.5 | 3,518.9 | +40.1% |
| 4 | 4,766.8 | 3,812.2 | −20.0% |
| 5 | 5,567.7 | 3,647.7 | −34.5% |
| Aggregate | 12,845.9 | 10,978.8 | −14.5% |

Direction of the result is identical under both anchors: aggregate treatment
throughput does not increase; shards 4 and 5 decline; shard 3 increases.

---

## 7. Evidence completeness

- All three shards (3, 4, 5) pass anchor validation, monotonicity checks, and
  window coverage → **a performance conclusion is published**.
- No unvalidated automatic segment selection is used: the selected run segment is
  pinned to the verified live state, and the segment's identity/timing is
  cross-checked against the file mtime.
- Production was not altered; V45 was not interrupted; all reads were read-only.

## 8. Artifacts

- Corrected reconstruction script: `/tmp/opencode/audit_mh_throughput_corrected.py`
  (fixes the `VAL` → `VALID` reference bug in the earlier
  `audit_mh_throughput.py`; adds the verified 09:33 anchor, per-boundary
  bracketing, and anomaly reporting).
- Log snapshot used: `/tmp/opencode/v45_snapshot/shard_00{3,4,5}.log`.
- Raw run output: `/tmp/opencode/v45_throughput_corrected_output.txt`.
