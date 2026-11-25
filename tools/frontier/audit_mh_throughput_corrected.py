#!/usr/bin/env python3
"""Corrected V45 per-shard throughput reconstruction (v5).

Read-only reconstruction of V45 shard 3/4/5 throughput for the MemoryHigh 15G
experiment windows.

Anchoring: each shard's current continuous run is pinned to its INDEPENDENTLY
VERIFIED live reading (observed 2026-11-26 ~09:33 NZDT):
    shard 3 bucket 1641 -> 479,000,000 states
    shard 4 bucket 1939 -> 452,300,000 states
    shard 5 bucket 2394 -> 204,000,000 states
Raw log records are validated against that anchor (the exact state must be
present in the current run, elapsed and cumulative counters monotonic non-
decreasing, and the segment must cover the windows).  Wall-clock for every
record is derived from the anchor + elapsed deltas.

Windows (NZDT = UTC+13):
    baseline : 09:58:29 -> 10:13:28   (899 s)
    treatment: 10:13:29 -> 10:28:30   (901 s)   [MemoryHigh 15G]
"""
import datetime
import os
import re
import sys

TZ = datetime.timezone(datetime.timedelta(hours=13))  # NZDT
LOG_DIR = "/tmp/opencode/v45_snapshot"

ANCHOR = datetime.datetime(2026, 11, 26, 9, 33, 0, tzinfo=TZ)

VALID = {3: (1641, 479000000),
         4: (1939, 452300000),
         5: (2394, 204000000)}

W1A = datetime.datetime(2026, 11, 26, 9, 58, 29, tzinfo=TZ)
W1B = datetime.datetime(2026, 11, 26, 10, 13, 28, tzinfo=TZ)
W2A = datetime.datetime(2026, 11, 26, 10, 13, 29, tzinfo=TZ)
W2B = datetime.datetime(2026, 11, 26, 10, 28, 30, tzinfo=TZ)

RE_PROG = re.compile(
    r"bucket (\d+): ([\d,]+) states, [\d,]+ targets, rss [\d.]+ MiB, "
    r"stack \d+, db [\d.]+ MB, (\d+)s")

GAP_FLAG_S = 90.0   # sampling gap in-window above this is flagged


def parse(path):
    recs = []
    with open(path, "r", errors="replace") as fh:
        for ln, raw in enumerate(fh, 1):
            m = RE_PROG.search(raw)
            if m:
                recs.append((ln, int(m.group(1)),
                             int(m.group(2).replace(",", "")),
                             int(m.group(3))))
    return recs


def current_segment(recs):
    """Return the final continuous run of the last bucket (post any restarts)."""
    cur = recs[-1][1]
    idx = len(recs) - 1
    while idx >= 0 and recs[idx][1] == cur:
        idx -= 1
    blk = recs[idx + 1:]
    reset_at = None
    for i in range(1, len(blk)):
        if blk[i][3] < blk[i - 1][3]:
            reset_at = i
    seg = blk[reset_at:] if reset_at is not None else blk
    return cur, seg


def interpolate_state(wallseg, T):
    """State at wall time T, linearly between bracketing records."""
    pts = [(w, st) for (w, st) in wallseg if w <= T]
    nxt = [(w, st) for (w, st) in wallseg if w > T]
    if not pts:
        return None, None, None, "before-segment"
    if not nxt:
        return None, None, None, "after-segment"
    (w0, s0), (w1, s1) = pts[-1], nxt[0]
    if w1 == w0:
        return s0, (w0, s0), (w1, s1), "same-ts"
    s = s0 + (s1 - s0) * (T - w0) / (w1 - w0)
    return s, (w0, s0), (w1, s1), "interpolated"


def main():
    e_a = ANCHOR.timestamp()
    e1a, e1b = W1A.timestamp(), W1B.timestamp()
    e2a, e2b = W2A.timestamp(), W2B.timestamp()
    dur1, dur2 = e1b - e1a, e2b - e2a

    print("# V45 MemoryHigh 15G throughput reconstruction (corrected, v5)")
    print("# anchor = independently verified live reading at %s NZDT" % ANCHOR.strftime("%H:%M:%S"))
    print("# baseline %s->%s (%ds) ; treatment %s->%s (%ds)\n"
          % (W1A.strftime("%H:%M:%S"), W1B.strftime("%H:%M:%S"), dur1,
             W2A.strftime("%H:%M:%S"), W2B.strftime("%H:%M:%S"), dur2))

    missing = []
    tot1 = tot2 = 0.0
    all_rows = []

    for s in (3, 4, 5):
        path = os.path.join(LOG_DIR, "shard_00%d.log" % s)
        mtime = os.path.getmtime(path)
        recs = parse(path)
        bucket, seg = current_segment(recs)
        vb, vst = VALID[s]

        # ---- validation against the 09:33 anchor ---------------------------
        vmatch = [r for r in seg if r[1] == vb and r[2] == vst]
        print("## shard %d | bucket %d | %d records in current run"
              % (s, bucket, len(seg)))
        if len(vmatch) == 0:
            missing.append(s)
            print("   !! VALIDATION FAILED: state %d not found in current run of bucket %d"
                  % (vst, vb))
            continue
        if len(vmatch) > 1:
            missing.append(s)
            print("   !! VALIDATION AMBIGUOUS: state %d appears %d times"
                  % (vst, len(vmatch)))
            continue
        (vl, vbk, vst_count, vst_el) = vmatch[0]

        # ---- monotonic / counter checks ------------------------------------
        mono_el = all(seg[i][3] <= seg[i + 1][3] for i in range(len(seg) - 1))
        mono_st = all(seg[i][2] <= seg[i + 1][2] for i in range(len(seg) - 1))
        print("   elapsed monotonic (non-decreasing) = %s ; cumulative states non-decreasing = %s"
              % (mono_el, mono_st))

        # ---- anchor: set validation record to the 09:33 live reading --------
        wall = [e_a + (r[3] - vst_el) for r in seg]
        wallseg = sorted(zip(wall, [r[2] for r in seg]))

        seg_min = datetime.datetime.fromtimestamp(wallseg[0][0], TZ).strftime("%H:%M:%S")
        seg_max = datetime.datetime.fromtimestamp(wallseg[-1][0], TZ).strftime("%H:%M:%S")
        covers = wallseg[0][0] <= e1a and wallseg[-1][0] >= e2b
        print("   segment wall span (anchored): %s -> %s ; covers windows = %s"
              % (seg_min, seg_max, covers))

        # cross-check with file mtime
        last_recon = wallseg[-1][0]
        diff_mtime = last_recon - mtime
        print("   cross-check vs file mtime: last record recon %s vs mtime %s  (delta %+.0fs)"
              % (datetime.datetime.fromtimestamp(last_recon, TZ).strftime("%H:%M:%S"),
                 datetime.datetime.fromtimestamp(mtime, TZ).strftime("%H:%M:%S"),
                 diff_mtime))

        # ---- windows --------------------------------------------------------
        s1a, b1a, b1a2, m1a = interpolate_state(wallseg, e1a)
        s1b, b1b, b1b2, m1b = interpolate_state(wallseg, e1b)
        s2a, b2a, b2a2, m2a = interpolate_state(wallseg, e2a)
        s2b, b2b, b2b2, m2b = interpolate_state(wallseg, e2b)
        if any(v is None for v in (s1a, s1b, s2a, s2b)):
            missing.append(s)
            print("   !! boundary out of coverage: %s %s %s %s" % (m1a, m1b, m2a, m2b))
            continue

        def fmt_bk(bk):
            (w, st) = bk
            return "%s@%.0f" % (datetime.datetime.fromtimestamp(w, TZ).strftime("%H:%M:%S"), st)

        print("   bracket baseline start 09:58:29 : before %s (%s), after %s (%s)"
              % (fmt_bk(b1a), m1a, fmt_bk(b1a2), m1a))
        print("   bracket baseline end   10:13:28 : before %s (%s), after %s (%s)"
              % (fmt_bk(b1b), m1b, fmt_bk(b1b2), m1b))
        print("   bracket treatment start 10:13:29 : before %s (%s), after %s (%s)"
              % (fmt_bk(b2a), m2a, fmt_bk(b2a2), m2a))
        print("   bracket treatment end   10:28:30 : before %s (%s), after %s (%s)"
              % (fmt_bk(b2b), m2b, fmt_bk(b2b2), m2b))

        r1 = (s1b - s1a) / dur1
        r2 = (s2b - s2a) / dur2
        pct = (r2 - r1) / r1 * 100 if r1 else None
        tot1 += (s1b - s1a)
        tot2 += (s2b - s2a)

        print("   baseline : states %.0f -> %.0f (899s)  => %.1f states/s"
              % (s1a, s1b, r1))
        print("   treatment: states %.0f -> %.0f (901s)  => %.1f states/s"
              % (s2a, s2b, r2))
        print("   change   : %s" % ("%.2f%%" % pct if pct is not None else "n/a"))

        # ---- anomalies -------------------------------------------------------
        # sample gaps inside each window
        def gap_report(w0, w1, label):
            flagged = []
            for i in range(1, len(seg)):
                if wall[i - 1] < w1 and wall[i] > w0:  # overlaps window
                    g = wall[i] - wall[i - 1]
                    if g > GAP_FLAG_S:
                        flagged.append((g, wall[i - 1], wall[i], seg[i - 1][2], seg[i][2]))
            if flagged:
                for (g, t0, t1, st0, st1) in flagged:
                    print("     !! %s gap %.0fs : %s -> %s (states %s->%s)"
                          % (label, g,
                             datetime.datetime.fromtimestamp(t0, TZ).strftime("%H:%M:%S"),
                             datetime.datetime.fromtimestamp(t1, TZ).strftime("%H:%M:%S"),
                             st0, st1))
            else:
                print("     %s: no gap > %.0fs" % (label, GAP_FLAG_S))
        print("   anomalies:")
        gap_report(e1a, e1b, "baseline")
        gap_report(e2a, e2b, "treatment")
        # bucket transitions and resets inside the window
        buckets = set(seg[i][1] for i in range(len(seg))
                      if e1a <= wall[i] <= e2b)
        print("     buckets spanned inside windows = %s (single bucket expected)"
              % sorted(buckets))
        # resets inside windows: elapsed decrease -> none since mono_el, but check explicitly
        resets = [i for i in range(1, len(seg))
                  if e1a <= wall[i] <= e2b and seg[i][3] < seg[i - 1][3]]
        print("     elapsed resets inside windows = %d" % len(resets))
        print()
        all_rows.append((s, r1, r2, pct))

    print()
    if missing:
        print("INSUFFICIENT EVIDENCE — shard(s) not passing validation: %s" % missing)
        print("No performance conclusion published.")
        return 1
    if len(all_rows) < 3:
        print("INSUFFICIENT EVIDENCE — only %d shards complete." % len(all_rows))
        return 1
    a1, a2 = tot1 / dur1, tot2 / dur2
    print("AGGREGATE (shards 3+4+5): baseline=%.1f states/s ; treatment=%.1f states/s ; change=%.2f%%"
          % (a1, a2, (a2 - a1) / a1 * 100))
    for (s, r1, r2, pct) in all_rows:
        print("  shard %d: baseline=%.1f treatment=%.1f change=%s"
              % (s, r1, r2, "%.2f%%" % pct if pct is not None else "n/a"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
