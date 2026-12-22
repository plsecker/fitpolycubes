# SICHERMAN A+H Publication Corrections (Deliverable 3)

**Known discrepancy** (not modified; reported for transparency):

The REPORT_FINAL.md §8 states: "**60,231,440 tilings found (both pieces present)**".
This figure counts *all* valid records from the A+H space (including all-H
(H-tiling-orthogonal) representatives). The exact pair census — requiring
≥1 A *and* ≥1 H — is **60,229,360 = 60,231,440 − 2,080**, i.e. the all-H H-orbits
must be subtracted.

| Level | Published | Exact pair | Overstatement |
|---|---|---|---|
| L1 (mod‑H) | 60,231,440 | 60,229,360 | **2,080** |
| L2 (raw = 3×L1) | 180,694,320 | 180,688,080 | **6,240** |
| L3 (G₂₄) | 7,528,670 | 7,528,670 | 0 |
| L4 (G₄₈ joint mirror family) | 7,528,670 | 7,528,670 | 0 |

**Explanation**: The A+H enumeration produced a valid all-H tiling (H pentacubes
alone can exactly cover the 5×5×5 cube). The published figure of 60,231,440
includes these all-H tilings; the exact-pair count requires filtering out the
2,080 all-H orbits. This does **not** affect the A+Q, A+R, or G+Q results
(all UNSAT or automatically mixed per the multiplicity convention).

**Why this was not corrected earlier**: The REPORT_FINAL.md and witness
certificates are prior-campaign certification artefacts. The counting
convention itself (L1 = mod H, one representative per corner-rotation orbit) is
unchanged and documented in `SICHERMAN_AQ_COUNTING_CONVENTION.md`. The
discrepancy is a reporting overstatement flagged in defect D5-adjacent
audit record, preserved here as a separate correction document per the
original task's `record changes on disk uncommitted` instruction.

**Impact on future reporting**: Henceforth, when reporting the A+H census at
L1, the exact-pair count (mixed only) MUST be stated alongside the mod-H total,
e.g. "60,229,360 mixed A+H tilings (60,231,440 mod-H total, including 2,080
all-H orbits)". The overstatement is quantifiable via the streaming filter
presented in this task.

**Verification**: Independent structural verification (Phase 4) confirmed
500 sampled mixed records with 0 failures and 2,080 all-H controls all
correctly classified as single-type; the campaign's own verify_ah_solutions.py
agrees on verdicts.
