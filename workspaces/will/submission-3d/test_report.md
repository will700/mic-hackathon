# Test of the draft 3D ranking CSVs (`test_csv.py`)

**Format checks: all pass.**

## placenta: `placenta_ranking_draft.csv`

### 1. Format

- PASS: header is exactly `file`, one column
- PASS: Unix LF line endings (no CRLF)
- PASS: every given mask file exactly once (200 files)
- PASS: each volume's rows are together (20 volumes)
- PASS: byte-identical masks sit next to each other (4 pairs)

### 2. Against the real labels

| Volume | Order of the CSV rows | First row is the truly best mask | True Dice lost by the first row | Same file upside down |
|---|---|---|---|---|
| WL011 | 0.95 | yes | 0.000 | -0.95 |
| WL019 | 0.96 | yes | 0.000 | -0.96 |

- Mean order over the 2 labelled volumes: **0.95**.

### 3. Without labels: agreement of the CSV's order with other label-free orders

- CSV order against the vote rule: median 0.99, lowest 0.01; below 0.5 in 2 of 20 volumes.
- Placenta, the 9 volumes the reference model never saw: CSV order agrees with it at a mean of 0.94; the vote rule agrees with it at 0.72.
- Volumes to look at (any agreement below 0.5):
  - WL006: with the vote rule 0.02; with the reference model 0.99 (the vote rule with the reference model 0.01; the model never saw this volume)
  - WL007: with the vote rule 0.01; with the reference model 1.00 (the vote rule with the reference model 0.01; the model never saw this volume)

## vesicle: `vesicle_ranking_draft.csv`

### 1. Format

- PASS: header is exactly `file`, one column
- PASS: Unix LF line endings (no CRLF)
- PASS: every given mask file exactly once (376 files)
- PASS: each volume's rows are together (47 volumes)
- PASS: byte-identical masks sit next to each other (0 pairs)

### 2. Against the real labels

| Volume | Order of the CSV rows | First row is the truly best mask | True Dice lost by the first row | Same file upside down |
|---|---|---|---|---|
| CryoET008 | 1.00 | yes | 0.000 | -1.00 |
| CryoET020 | 0.95 | no | 0.007 | -0.95 |
| CryoET024 | 0.98 | yes | 0.000 | -0.98 |
| CryoET030 | 1.00 | yes | 0.000 | -1.00 |
| CryoET042 | 0.95 | yes | 0.000 | -0.95 |

- Mean order over the 5 labelled volumes: **0.98**.

### 3. Without labels: agreement of the CSV's order with other label-free orders

- CSV order against the vote rule: median 0.95, lowest 0.79; below 0.5 in 0 of 47 volumes.
- No volume below 0.5.

