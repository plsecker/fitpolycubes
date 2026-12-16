# QR 5x5x5 Convention A — Release Package

**Campaign ID**: QR_CPP_20261212_001
**Date**: 2026-12-17
**Classification**: UNSAT under Convention A
**Total nodes**: 201,827,866,919 (approx 201.83 billion)
**Total solutions**: 0

## Directory Structure

- `artifacts/` — Seven placement files + rowmaps
- `audit/checkpoints/` — Seven checkpoint state.json + manifest.txt
- `audit/` — (reserved for future audit logs)
- `certification/` — Final certification report, readiness assessment, progress report
- `source/` — Source code, binary, verification scripts
- `provenance/` — (reserved for compiler/build provenance)

## Quick Verification

```bash
# Verify all hashes
sha256sum -c SHA256SUMS.txt

# Quick root identity check
for i in 0 1 2 3 4 5 6; do
  echo "=== Root $i ==="
  head -1 artifacts/qr_placements_root$i.txt
  python3 -c "
import json
with open(f\"artifacts/qr_placements_root{i}.rowmap.json\") as f:
    d = json.load(f)
orig = d[\"root_original_row\"]
new_idx = d[\"derived_index_to_original_row\"].index(orig)
with open(f\"artifacts/qr_placements_root{i}.txt\") as f:
    lines = f.readlines()
print(f\"  Root row: {list(map(int, lines[new_idx + 1].split()))}\")
"
done
```

## Seven-Orbit Coverage

| Root | Piece | H-orbit | Nodes | Status |
|------|-------|---------|-------|--------|
| 1 | R | H0 | 10.27B | COMPLETE |
| 2 | R | H1 | 10.43B | COMPLETE |
| 3 | Q | H4 | 12.38B | COMPLETE |
| 4 | Q | H1 | 36.75B | COMPLETE |
| 5 | Q | H3 | 42.88B | COMPLETE |
| 6 | Q | H2 | 40.19B | COMPLETE |
| 7 | Q | H0 | 48.93B | COMPLETE |

**Total**: 201.83B nodes, 0 solutions, UNSAT under Convention A.

## Verification

See `certification/QR_CPP_MIGRATION_FINAL_REPORT.md` for complete certification report.
See `certification/QR_CPP_MIGRATION_READINESS.md` for readiness assessment.
See `audit/checkpoints/` for all seven checkpoint state.json and manifest.txt.
