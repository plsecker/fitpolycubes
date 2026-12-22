# SICHERMAN A+H Census Corrigendum

**Date:** 2026-12-23
**Repository:** plsecker/fitpolycubes (branch `research/sicherman-ah-census-correction`)
**Status:** Correction to previously published census figures

## 1. Corrected Figures

The following values replace or clarify the previously published A+H census figures:

| Category | Previously Published | Corrected | Notes |
|---|---|---|---|
| **L1 (mod‑H stored census)** | 60,231,440 | 60,231,440 | Mod‑H count is unchanged; includes all‑H orbits |
| **Exact pair L1 (≥1 A and ≥1 H)** | *not separately stated* | **60,229,360** | 60,231,440 − 2,080 all‑H orbits |
| **L2 (raw Convention‑A arrangements)** | 180,694,320 | 180,694,320 | = 3 × L1; H acts freely (h_fixed_point_flags = 0) |
| **L2 raw mixed‑only** | *not separately stated* | **180,688,080** | = 3 × 60,229,360 |
| **L3 (G₂₄ classes)** | 7,528,670 | 7,528,670 | Unchanged; mixed records only; A achiral under G₂₄ |
| **L4 (G₄₈ joint mirror family)** | 7,528,670 | 7,528,670 | Unchanged; A achiral, H chiral; improper maps leave A+H space |
| **All‑H L3/L4** | *not separately stated* | 260 / 260 | G₂₄/G₄8 classes of H‑only tilings |
| **Duplicate / extra records** | 1,320 (reported) | 1,320 | root ↔ test2 overlap; each record appears twice |

## 2. All‑H Exclusion

The A+H enumeration produced valid all‑H tilings (H pentacubes alone can exactly cover the 5×5×5 cube). The exact‑pair census (requiring ≥1 A and ≥1 H) requires subtracting the 2,080 all‑H H‑orbits from the stored mod‑H total of 60,231,440. This does **not** affect the G₂₄/G₄8 symmetry counts (L3/L4 remain 7,528,670).

## 3. 1,320 Duplicate Records

The production census total of 60,232,760 dump lines resolves to 60,226,073 production lines + 5,367 test-phase solutions + 1,320 aborted/in-flight duplicate records (root ↔ test2 overlap). The 1,320 extra records each appear twice across the root and test2 dumps, inflating the raw line count.

## 4. Unchanged Quantities

- **G₂₄ classes (L3 = 7,528,670):** These count tilings under the 24 proper rotations of the cube. The count is the same for mixed and all‑H records; the A achirality under G₂₄ and the mirror‑label map for G₄₈ mean L4 = L3 = 7,528,670 for the mixed family. All‑H G₂₄/G₄8 classes (260) are a separate subset.
- **G₄₈ classes (L4 = 7,528,670):** The joint A+H/A+H′ mirror‑family count remains 7,528,670 because the chirality‑reversing improper maps send H → H′ (a distinct piece), so an A+H tiling and its mirror A+H′ belong to the same G₄₈ orbit. This structural property is unchanged by the all‑H exclusion.
- **Witness certificate:** The published witness on branch `certification/AH_witness_20261219` (commit `211e2c3`) is **preserved unchanged**. The witness counts 8 A + 17 H mixed tilings, which are a subset of the exact‑pair census and remain valid.

## 5. Reference

- Original REPORT_FINAL.md §6–§8: `60,231,440 tilings found (both pieces present)`
- Convention doc: `SICHERMAN_AQ_COUNTING_CONVENTION.md` §2–§7
- Phase-1 preservation manifest: `AH_CENSUS_SOURCE_MANIFEST.sha256`
- Independent verification: `SICHERMAN_AH_EXACT_PAIR_CENSUS.md`; `phase4_verification.json` (500 mixed samples, 0 failures)
