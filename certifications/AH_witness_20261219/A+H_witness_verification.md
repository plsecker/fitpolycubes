# A+H witness verification

**Campaign**: Sicherman c5cube2 A+H, Convention A

**Witness**: 25 placements (8 A + 17 H) tiling the 5x5x5 cube.

## Independent checks performed (from scratch)

- exactly 25 placements: PASS
- exactly 8 A and 17 H pieces: PASS
- 125 distinct occupied cells, no overlaps, no gaps: PASS
- every placement is a legal proper-rotation orientation of the canonical
  A or H piece (24 det=+1 signed-permutation rotations; reflections
  excluded; each placement verified against the canonical orientation set): PASS
- both piece types present: PASS

## Reconstruction

`A+H_witness.json` contains all 25 placements with both cell-id lists
(`cells_id`, x+5y+25z) and 3D coordinates (`cells_xyz`). The tiling can
be reconstructed from the JSON alone, without the solution dump.

## Hashes

See SHA256SUMS.txt.

## Verdict

**VALID A+H TILING** — independent verification passed.

Generated: 2026-12-19T07:26:04