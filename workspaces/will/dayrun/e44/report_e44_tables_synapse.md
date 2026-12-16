# E44: STAPLE (judge_general from 5 masks) against median overlap, SynapseNet vesicles with real labels, our own models' masks

55 volumes. Order = Spearman inside a draw, averaged per volume; interval from redrawing volumes.

| masks | staple order | median order | difference (median - staple) | first is best: staple / median | Dice lost: staple / median |
|---|---|---|---|---|---|
| 3 | 0.36 | 0.45 | +0.09 (+0.04 to +0.14) | 40% / 43% | 0.029 / 0.023 |
| 4 | 0.56 | 0.50 | -0.06 (-0.09 to -0.03) | 28% / 22% | 0.051 / 0.056 |
| 5 | 0.57 | 0.43 | -0.13 (-0.15 to -0.12) | 29% / 22% | 0.034 / 0.052 |
| 6 | 0.56 | 0.47 | -0.09 (-0.12 to -0.06) | 19% / 14% | 0.045 / 0.062 |
| 7 | 0.54 | 0.37 | -0.16 (-0.18 to -0.14) | 22% / 11% | 0.051 / 0.077 |
| 9 | 0.67 | 0.46 | -0.20 (-0.24 to -0.17) | 10% / 5% | 0.042 / 0.078 |
| all | 0.88 | 0.57 | -0.31 (-0.36 to -0.27) | 15% / 7% | 0.012 / 0.084 |