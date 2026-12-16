# E44: STAPLE (judge_general from 5 masks) against median overlap, MitoEM mitochondria with real labels, our own models' masks

21 volumes. Order = Spearman inside a draw, averaged per volume; interval from redrawing volumes.

| masks | staple order | median order | difference (median - staple) | first is best: staple / median | Dice lost: staple / median |
|---|---|---|---|---|---|
| 3 | 0.16 | 0.34 | +0.18 (+0.05 to +0.31) | 36% / 39% | 0.063 / 0.050 |
| 4 | 0.46 | 0.43 | -0.03 (-0.11 to +0.05) | 36% / 39% | 0.058 / 0.059 |
| 5 | 0.40 | 0.34 | -0.06 (-0.13 to -0.00) | 26% / 22% | 0.070 / 0.071 |
| 6 | 0.52 | 0.40 | -0.12 (-0.18 to -0.07) | 36% / 23% | 0.059 / 0.083 |
| 7 | 0.58 | 0.47 | -0.11 (-0.18 to -0.05) | 35% / 24% | 0.057 / 0.073 |
| all | 0.61 | 0.52 | -0.09 (-0.18 to -0.00) | 38% / 33% | 0.047 / 0.065 |