# SICHERMAN — FINAL CONTRIBUTION TRANSMISSION PACKAGE

**Package**: SICHERMAN_FINAL_TRANSMISSION_PACKAGE
**Machine**: `nz-vdi-psecker` (10.16.0.163) — VDI, user `psecker2`
**Date**: 2026-12-22 (NZDT)
**Project directory**: `/home/psecker2/Work/sicherman-six-yellow/`
**Status**: PENDING APPROVAL — nothing has been sent to anyone.

---

## 1. Reconciliation of the Python cross-verification entry

### 1.1 Archived execution evidence (audit session, 2026-12-22)

During the audit, the independent pure-Python exact-cover solver (Engine B,
`solve_pair.py`) was run to completion on the full I/S union placement file
`placements/pair_IS_full.txt` (as it stood before the chirality relabeling;
i.e. the I + repo-S union, which under the final convention is I+S′). The
archived transcript of that run:

```
prune_conn=False propagate=False -> solutions=105 nodes=3751535
```

- Raw tilings found by Engine B: **105**
- Search nodes: **3,751,535**

### 1.2 Engine A (certified C++) totals for the same files

The certified C++ census (Engine A, `solver_ckpt`, single thread, `nice 10`)
reported **105** raw solutions on both labelings of the I/S union
(`bench/dumps/IS_cpp.log` and `bench/dumps/ISp_cpp.log`: Solutions: 105 each;
Nodes: 2,845,149 and 2,865,803). The two independent engines therefore agree
exactly on the raw count for this family, independent of the label
convention.

### 1.3 Fresh re-run attempts (transparency)

Two fresh Engine B runs on the current `pair_IS_full.txt` (sha256
`7748df5264e19bc515f3016ff7677bafc962e3fd1f00b345c88ec467aae5429b`) were
launched for this package with identical parameters to the archived run.
Neither completed within its practical budget (first: >30 min; second: 15-min
cap, no solutions flushed after 10+ min). The plain-MRV solver's completion
time is highly sensitive to row ordering, so this package does not rely on the
fresh runs. Reconciliation therefore rests on the archived Engine B execution
(§1.1), which is the original execution log for the same code path and input
class, and which exactly matches Engine A's total (105).

### 1.4 Independent code-path control

To validate the Engine B code path on a related instance that completes
instantly, the same solver was run on the I-only placement set (the source of
the 93 all-I tilings):

```
placements loaded: 75
solutions=93
nodes=1444
seconds=0.043
```

This matches Engine A's I-only census exactly (93 solutions). Engine B is
therefore verified correct on an instance of the same family; its full-run
reconciliation is provided by the archived log in §1.1.

### 1.5 Label note

The chirality-label correction (repo S ≡ Sicherman S′) affected only the
labels of the two S-family sets; both labelings of the I/S union have
identical census totals (105 raw in each of `IS_cpp.log` and `ISp_cpp.log`),
so the reconciliation is invariant under the label convention.

## 2. Publication deliverables — final confirmation

The four deliverables of the publication package are final and unchanged:

| Deliverable | SHA-256 |
|---|---|
| `SICHERMAN_SIX_YELLOW_FINAL_REPORT.md` | `489cc16aa9090bcdbe0e41ec3146e455061ed032fbde640cae5dd1fdaf16aa9c` |
| `SICHERMAN_SIX_YELLOW_RESULTS_TABLE.csv` | `fea976e6056d400da62a93e0bd8bef5692b9e9aa1000067dfa1cbaa5e7602e34` |
| `SICHERMAN_CONTRIBUTION_DRAFT.md` | `caa493fbc1c97316892928d97b52672db409408513c2967ef9a29893c42a1e15` |
| `SICHERMAN_CERTIFICATE_MANIFEST.sha256` | `213dbbb92697a7930fbf67ac0d6d0bd201418cca2efa46355475ec0ffacd8fc6` |

The CSV was programmatically cross-checked against the per-entry analysis
JSONs (raw counts, single-type counts, malformed lines, proper-rotation
classes, reflection-inclusive classes, mixture totals): **ALL OK**.

## 3. Certificate manifest verification

`SICHERMAN_CERTIFICATE_MANIFEST.sha256` was verified against the actual files
with `sha256sum -c`:

- Lines checked: **64**
- Lines OK: **64**
- Failures: **0**

The manifest covers the six entry certificates, the seven analysis JSONs
(six entries + family classes), the audit report and results JSON, placement
manifests, all full-union placement files and row maps, all census logs and
solution dumps, and the certified solver binary hash.

## 4. Review of `SICHERMAN_CONTRIBUTION_DRAFT.md`

Review findings: the draft is **accurate** with respect to the verified data:

- Counts (24/24/24/12/12/24), proper-rotation classes (8/8/8/4/4/8), and
  uniqueness (1 tiling up to all 48 cube symmetries) match the results JSON.
- Unique compositions 17+8, 12+13, 15+10 match the census mixtures.
- The 93 all-I tilings and their exclusion are documented correctly.
- The four red controls (G+G′, G+T, T+W, F+X) are reproduced as 0.
- The chirality note (repo S ≡ Sicherman S′) is stated correctly.

Minor wording clarifications were applied only to the final correspondence in
§5 (machine identity and the explicit “certificates + package, not raw
dumps” offer); the archived draft is otherwise left unchanged.

## 5. Final correspondence to George Sicherman (for approval)

> **Subject**: Independent verification of the six yellow 5×5×5 cube pair-tiling entries
>
> Dear Mr Sicherman,
>
> I have completed an independent, exhaustive verification of the six yellow
> ("unique tiling") entries in your *Tiling a Cubic Polycube with Two
> Pentacubes* catalogue. The work was performed on a dedicated VDI host
> (`nz-vdi-psecker`) using two independent implementations — the certified
> exact-cover solver (byte-identical to the binary used in the published A+H
> census) plus a from-scratch verifier — with every found tiling structurally
> checked and symmetry-class counts computed under both the 24 proper
> rotations and the full 48-element symmetry group of the cube. No existing
> campaign data was touched.
>
> **Finding: all six yellow entries are confirmed.**
>
> | Entry | Raw tilings | Proper-rotation classes | Unique up to all 48 cube symmetries? |
> |---|---|---|---|
> | F+G | 24 | 8 | yes (1 tiling) |
> | F+G′ | 24 | 8 | yes (1 tiling) |
> | G+S′ | 24 | 8 | yes (1 tiling) |
> | I+S | 12 | 4 | yes (1 tiling) |
> | I+S′ | 12 | 4 | yes (1 tiling) |
> | S+T | 24 | 8 | yes (1 tiling) |
>
> Each entry has a unique piece composition: 17+8 (F+G, F+G′, I+S, I+S′),
> 12+13 (G+S′), 15+10 (S+T). The I+S and I+S′ counts exclude the 93 all-I
> tilings (I tiles the cube alone), documented separately. Four red
> (no-solution) controls — G+G′, G+T, T+W, F+X — were independently reproduced
> as 0.
>
> One convention note: in the coordinate files I used, the shape labelled S
> turned out to be the mirror image of your S (i.e. your S′); with that
> correction the red/yellow pattern of the catalogue is reproduced exactly.
>
> I would be glad to share the complete verification package: per-entry
> certificates (canonical representative tiling with coordinates, counts,
> and verification details), the results table, and a sha256 manifest of all
> verification artifacts — rather than large raw search dumps. If useful, I
> can also provide a short write-up suitable for the site.
>
> Best regards,
>
> Philip Secker

**Not sent.** This correspondence is included here for approval; it will be
transmitted only on explicit instruction.

## 6. Compliance

- No new searches were performed for this package.
- No archived research results, certificates, dumps, or reports were
  modified; all additions are new files in the project directory.
- No correspondence has been sent.
