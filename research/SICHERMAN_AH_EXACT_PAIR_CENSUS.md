# SICHERMAN A+H Exact Pair Census (Deliverable 1)

**Valid mixed A+H tilings** (≥1 A and ≥1 H; exactly 25 pentacubes, 125 cells).

| Quantity | Value |
|---|---|
| Stored census (L1, modulo H) | 60,231,440 — one representative per 3-corner-rotation H-orbit |
| Mixed-pair L1 | 60,229,360 — excludes all-H orbits |
| All-H L1 (single-type) | 2,080 — 2,080 H-only tilings in the census |
| Raw Convention-A arrangements (L2) | 180,694,320 = 3 × 60,231,440 (H acts freely on all tilings) |
| Raw mixed only (L2) | 180,688,080 = 3 × 60,229,360 |
| G₂₄-classes (L3, mixed only) | 7,528,670 |
| G₄₈-classes (L4, mixed joint family) | 7,528,670 = 7,528,670 (A achiral under G₄₈ with mirror label map) |
| all-H G₂₄-classes (L3) | 260 |
| all-H G₄₈-classes (L4) | 260 |
| Duplicate / extra records | 1,320 records appearing twice (root ↔ test2 overlap) |
| Malformed / zero-cell-overlap | 0 (zero) |
| All-A tilings | 0 (A ∅ Sicherman solo-tiler list; A+R UNSAT certified) |
| Single-type rejection | 2,080 all-H tilings; verified independent & expected-failure |

**HistA composition** (mixed only): {'1': 24192, '2': 144512, '3': 546251, '4': 1492869, '5': 3164571, '6': 5444036, '7': 7784940, '8': 9402470, '9': 9712304, '10': 8572152, '11': 6443288, '12': 4060514, '13': 2113793, '14': 902972, '15': 312552, '16': 87600, '17': 18976, '18': 2560, '19': 128}

**Cross-checks**: Phase 4 independent sampling verified 500 mixed candidates with 0 failures; all 2,080 all-H controls structurally valid but correctly rejected as single-type; campaign verifier cross-check agrees.

**File provenance**: 10 dump files (`verify/root{0..8}_dump.dat`, `test_root2_dump.dat`) processed via streaming C filter (`ah_census_filter.c`); key files (`*.k_exact`, `*.k_h`, `*.k_g24`, `*.k_g48`) deduplicated via `sort -u`; independent Python structural verifier (`phase4_verification.json`).

**References**: Convention doc `SICHERMAN_AQ_COUNTING_CONVENTION.md` §2–§7;
Phase-1 preservation manifest `AH_CENSUS_SOURCE_MANIFEST.sha256`;
witness certificate `certification/AH_witness_20261219` head `211e2c3`.
