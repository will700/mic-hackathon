# E28: placenta agreement with near-duplicate masks counted once

- WL001: 10 masks in 10 groups
- WL002: 10 masks in 10 groups
- WL003: 10 masks in 10 groups
- WL004: 10 masks in 10 groups
- WL005: 10 masks in 10 groups
- WL008: 10 masks in 10 groups
- WL009: 10 masks in 10 groups
- WL010: 10 masks in 7 groups
- WL011: 10 masks in 9 groups
- WL012: 10 masks in 9 groups
- WL013: 10 masks in 9 groups
- WL014: 10 masks in 9 groups
- WL015: 10 masks in 10 groups
- WL016: 10 masks in 10 groups
- WL017: 10 masks in 10 groups
- WL018: 10 masks in 10 groups
- WL019: 10 masks in 9 groups
- WL020: 10 masks in 10 groups

## Order against the vote (16 loop + sealed volumes)

| agreement | mean Spearman | per volume |
|---|---|---|
| plain | 0.655 | 0.58 0.58 0.78 0.32 0.54 0.66 0.40 0.40 0.72 0.59 0.84 0.90 0.83 0.80 0.75 0.81 |
| dedup_0.95 | 0.634 | 0.50 0.53 0.65 0.54 0.47 0.88 0.22 0.52 0.65 0.47 0.73 0.84 0.85 0.78 0.71 0.81 |
| dedup_0.98 | 0.683 | 0.58 0.58 0.78 0.32 0.54 0.66 0.40 0.80 0.65 0.70 0.84 0.90 0.83 0.80 0.75 0.81 |
| dedup_0.995 | 0.665 | 0.58 0.58 0.78 0.32 0.54 0.66 0.40 0.56 0.72 0.59 0.84 0.90 0.83 0.80 0.75 0.81 |

## Order against the real label (WL011, WL019; looked at once)

| agreement | mean Spearman | per volume |
|---|---|---|
| plain | 0.566 | 0.57 0.56 |
| dedup_0.95 | 0.323 | 0.37 0.28 |
| dedup_0.98 | 0.396 | 0.37 0.43 |
| dedup_0.995 | 0.396 | 0.37 0.43 |
