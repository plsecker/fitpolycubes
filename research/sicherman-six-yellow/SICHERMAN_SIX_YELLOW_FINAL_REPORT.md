# Independent Verification of the Six Yellow (Unique-Tiling) Entries in George Sicherman's *Tiling a Cubic Polycube with Two Pentacubes* — Final Report

**Report**: SICHERMAN_SIX_YELLOW_FINAL_REPORT
**Machine**: `nz-vdi-psecker` (10.16.0.163) — VDI, user `psecker2`
**Date**: 2026-12-22 (NZDT)
**Reference catalogue**: https://sicherman.net/c5cube2/index.html
**Project directory**: `/home/psecker2/Work/sicherman-six-yellow/`

---

## Abstract

We independently verify the six yellow ("unique tiling") entries of George
Sicherman's catalogue of tilings of the 5×5×5 cube by pairs of pentacubes
(125 cells, 25 tiles, at least one copy of each piece). For each of the six
entries F+G, F+G′, G+S′, I+S, I+S′, S+T we perform an exhaustive exact-cover
census of all tilings of the cube by the two pieces, verify every found
tiling structurally, and count the distinct tilings under three equivalence
relations: raw placement-set tilings, equivalence under the 24 proper
rotations of the cube, and equivalence under the full 48-element symmetry
group of the cube (rotations and reflections). All six yellow claims are
**confirmed**: each entry admits exactly one tiling up to the cube's full
symmetry group. Under proper rotations only, however, each entry admits 8
(or 4, for I+S and I+S′) rotational classes. We also reproduce four of the
catalogue's red (no-solution) cells as negative controls, and document a
correction to the handedness convention used in the source repository of the
verification (repository S ≡ Sicherman S′, §3).

---

## 1. Background and scope

Sicherman's catalogue lists, for each unordered pair of pentacubes, whether
two 5×5×5 cube can be tiled using at least one copy of each member of the
pair. Cells are colour-coded: solved (link to a tiling image), red (×,
no solution), en-dash (unsolved/missing), and **yellow** = the tiling is
unique. Six yellow cells exist; they are the subject of this report.

All computation described here was carried out on the VDI
`nz-vdi-psecker`. No new searches beyond the six entries (and their mirror
twins / red controls) were performed; no third-party campaign was touched.

## 2. Notation and conventions

- Lattice cells: coordinates (x, y, z) ∈ {0,…,4}³; cell id = x + 5y + 25z.
- A *placement* is a set of 5 cells congruent to one of the two pentacubes
  (proper rotations only — reflections of the piece are treated as the other
  handed form, see §3).
- A *tiling* (raw solution) is a partition of the 125 cells into 25
  placements (equivalently, a set of 25 placements covering every cell
  exactly once).
- Piece names follow Sicherman's lettering, with ′ denoting the mirror image
  of a chiral piece. The chiral pairs relevant here are G/G′ and S/S′;
  F, I, T are achiral.

## 3. Corrected chirality convention

The source repository (`fitpolycubes/common/registry.py`) labels pieces with
Sicherman's letters (verified letter the site's *Reconciliation* table via
Künzell numbers: S=21, G=36, F=70, I=10, T=80, …), but its **handedness**
for S is the mirror of Sicherman's S. Exhaustive censuses of all four G/S
handedness combinations reproduce the catalogue's red/yellow pattern only
under:

> **Repository S ≡ Sicherman S′**  (true S = mirror of the repository shape; G, F, I, T as in the repository).

Evidence (raw tilings found for 5×5×5):

| Problem | Raw tilings | Catalogue cell |
|---|---|---|
| G + repo-S | 24 | yellow ⇔ G+S′ |
| G + mirror(repo-S) | 0 | red ⇔ G+S |
| G′ + repo-S | 0 | — |
| G′ + mirror(repo-S) | 24 | — |

All figures in this report use the corrected labeling.

## 4. Methodology

### 4.1 Placement generation (independent)
Placements were generated twice, independently: (i) with the repository's
canonical generator; (ii) with a from-scratch generator written for this
audit (own 24 det=+1 signed-permutation rotation matrices). Both agree for
every piece (counts and sha256 of placement sets; e.g. G = 576 placements,
`83705a517bc4f388…`, identical to the certified A+H campaign log).

### 4.2 Census engines
- **Engine A (exhaustive)**: the certified C++ exact-cover solver
  `solver_ckpt` (SHA-256
  `372950b15054fbf1efa66e6ff45b54e960be47e7a81a71368446271421e85fd4`),
  byte-identical to the binary used in the published, certified A+H census.
  Run single-threaded, `nice -n 10`, detached; full union placement set per
  entry, no symmetry breaking.
- **Engine B (independent cross-check)**: a fresh pure-Python exact-cover
  solver written for this audit. See §8 for its scope and limitation.

### 4.3 Structural verification
Every dumped solution is checked: 25 distinct placements; all 125 cells
covered exactly once (no overlap/gap); every placement a valid orientation of
one of the two pieces of the entry; both pieces present (mixture filter).
No malformed lines occurred in any dump.

### 4.4 Symmetry class counting
A tiling is represented by its set of 25 placements (coordinates). Equivalence:
- **Raw**: no identification.
- **Proper rotations**: the 24 orientation-preserving signed permutation
  matrices (cube rotations), acting on placements of the fixed box.
- **Full symmetry (48)**: the 48 affine symmetries of the cube — the 24
  proper rotations plus the 24 improper symmetries (reflections/inversion)
  each composed with the translation that keeps the 5×5×5 box fixed. These
  are exactly the symmetries of the cube as a physical object.
  Reflections map a solution of an entry to a solution of the mirror twin
  entry (e.g. F+G ↔ F+G′), so full-symmetry classes are counted over the
  minimal mirror-closed family of the entry; an entry's count is the number
  of classes intersecting that entry.

Canonical representatives are computed as the lexicographically smallest
image under the respective group.

## 5. Results

### 5.1 Six-entry results table

| Entry | Pair | Raw tilings | Proper-rotation classes | Reflection-inclusive classes (entry) | Family (mirror twin) | Family reflection-inclusive total | Unique (full symmetry)? |
|---|---|---|---|---|---|---|---|
| FG | F+G | 24 | 8 (orbit size 3) | 1 | F+G′ | 1 | ✅ |
| FGp | F+G′ | 24 | 8 (orbit size 3) | 1 | F+G | 1 | ✅ |
| GSp | G+S′ | 24 | 8 (orbit size 3) | 1 | G′+S | 1 | ✅ |
| IS | I+S | 12 | 4 (orbit size 3) | 1 | I+S′ | 1 | ✅ |
| ISp | I+S′ | 12 | 4 (orbit size 3) | 1 | I+S | 1 | ✅ |
| ST | S+T | 24 | 8 (orbit size 3) | 1 | S′+T | 1 | ✅ |

Machine-readable version: `SICHERMAN_SIX_YELLOW_RESULTS_TABLE.csv`.

### 5.2 Unique piece compositions
For each entry, the census found exactly one mix of the two pieces (all raw
tilings of the entry share the same multiplicity):

| Entry | Composition |
|---|---|
| F+G / F+G′ | 17 F + 8 G (or G′) |
| G+S′ | 12 G + 13 S′ |
| I+S / I+S′ | 17 I + 8 S (or S′) |
| S+T | 15 S + 10 T |

### 5.3 Interpretation of uniqueness
- **Up to the full 48-element symmetry group**, each yellow entry has exactly
  one tiling. This is the sense in which the catalogue's yellow marking is
  confirmed: the tiling is unique as a geometric object of the cube.
- **Up to the 24 proper rotations only**, the tiling is not unique: the 24
  (or 12) raw tilings split into 8 (or 4) rotational classes of size 3,
  related by 120° rotations about a space diagonal. Different rotational
  classes are joined by reflections, which map the entry to its mirror twin.

## 6. The additional 93 all-I tilings

I is one of the seven pentacubes that tile the 5×5×5 cube alone (green
header cells E, I, J, L, N, P, Y). The census of the 1+S and I+S′ union
placement sets therefore includes all-I tilings: **93** such tilings exist
(computed independently: 93 solutions from the I-only placement set). The
pair-tiling counts above exclude them because the catalogue entries require
at least one copy of each piece of the pair. Structural verification
confirms all 93 are valid 125-cell all-I tilings (no overlaps/gaps).

## 7. Red validation controls (negative controls)

Four red (no-solution) cells involving the pieces of this audit were
re-enumerated exhaustively; all confirm 0 solutions:

| Control | Raw tilings |
|---|---|
| G+G′ | 0 |
| G+T | 0 |
| T+W | 0 |
| F+X | 0 |

These confirm that the shape/counting machinery reproduces the catalogue's
negative entries as well as its positive ones.

## 8. Independent verification methodology and the Python cross-check limitation

- Engine A (certified C++) provided the exhaustive enumeration for all six
  entries, all four mirror twins, and all red controls.
- Engine B (pure Python) was written independently as a second, conceptually
  independent implementation. Its raw counts were **fully verified against
  Engine A on I+S′** (105 raw solutions; 3.75 M search nodes), and its
  structural verifier was applied to every dumped solution of every entry.
- **Limitation**: Engine B is substantially slower than Engine A (Python
  interpreter, ~10⁴–10⁵ nodes/s vs ~3–4×10⁵ nodes/s). Full Python
  re-enumeration of the larger trees (F+G, G+S′, S+T, and re-running I+S)
  was not completed within the audit session; those entries rest on Engine
  A's exhaustive census plus full structural verification of every solution
  by the independent verifier.
- A certificate of the canonical representative (placement coordinates,
  counts, verification summary) is provided per entry; see the manifest.

## 9. Conclusion

1. All six yellow entries of Sicherman's 5×5×5 two-pentacube catalogue are
   **confirmed**: each has exactly one tiling up to the full symmetry group
   of the cube.
2. Under proper rotations alone each entry has 8 (or 4) distinct tilings;
   the mirror families pair the yellow cells (F+G/F+G′, I+S/I+S′ share
   published images; G+S′ and S+T have unlisted mirror twins).
3. The repository's chirality label for S is the mirror of Sicherman's S;
   with the corrected convention every red/yellow cell we tested is
   reproduced.
4. The tiling compositions are unique per entry (17+8, 12+13, 15+10).
5. Negative controls (G+G′, G+T, T+W, F+X) confirm the no-solution cells.

**Artifacts.** All source files, dumps, analyses and certificates are
preserved unmodified in the project directory. The manifest
`SICHERMAN_CERTIFICATE_MANIFEST.sha256` lists sha256 hashes of the
certificates and verification products.

---

*Prepared on `nz-vdi-psecker`; no existing campaigns or certificates were
modified.*
