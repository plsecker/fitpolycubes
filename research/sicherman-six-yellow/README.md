# Sicherman six-yellow-squares verification package

Independent exhaustive verification of the six yellow ("unique tiling")
entries of George Sicherman's *Tiling a Cubic Polycube with Two Pentacubes*
5×5×5 catalogue (https://sicherman.net/c5cube2/index.html).

Verified on 2026-12-22 on the VDI `nz-vdi-psecker` (user `psecker2`).

## Results summary

| Entry | Raw tilings | Proper-rotation classes | Unique up to all 48 cube symmetries |
|---|---|---|---|
| F+G | 24 | 8 | yes |
| F+G′ | 24 | 8 | yes |
| G+S′ | 24 | 8 | yes |
| I+S | 12 | 4 | yes |
| I+S′ | 12 | 4 | yes |
| S+T | 24 | 8 | yes |

The I+S / I+S′ counts exclude the 93 all-I tilings (I tiles the cube
alone). Four red (no-solution) controls — G+G′, G+T, T+W, F+X — were
independently reproduced as 0.

## Chirality convention

The source repository labels S as Sicherman S′ (mirror image). With the
corrected convention (S = mirror of repository S) every red/yellow cell of
the catalogue is reproduced exactly. See the audit and final report.

## Package contents

- `SICHERMAN_SIX_YELLOW_FINAL_REPORT.md` — publication report
- `SICHERMAN_SIX_YELLOW_SQUARES_AUDIT.md` — full audit
- `SICHERMAN_SIX_YELLOW_SQUARES_RESULTS.json` — machine-readable results
- `SICHERMAN_SIX_YELLOW_RESULTS_TABLE.csv` — results table
- `SICHERMAN_CONTRIBUTION_DRAFT.md` — draft letter to G. Sicherman
- `SICHERMAN_FINAL_TRANSMISSION_PACKAGE.md` — final transmission package
- `SICHERMAN_CERTIFICATE_MANIFEST.sha256` — sha256 manifest of certificates
  and verification products
- `certificates/` — six per-entry certificates with canonical representatives
- `bench/analysis/` — per-entry analysis and family class counts
- `bench/dumps/` — census logs and solution dumps
- `placements/` — placement files, full-union inputs, row maps, manifests
- `png/`, reference HTML/PNG/GIF sources — published catalogue artifacts
- `*.py`, `*.sh` — source code and verification scripts

All files are byte-identical to the archived research package
(`/home/psecker2/Work/sicherman-six-yellow/`).
