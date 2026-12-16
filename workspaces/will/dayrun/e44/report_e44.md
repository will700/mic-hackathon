# E44: judge_general's STAPLE (5+ masks) against median overlap, on real labels (SynapseNet, MitoEM) with real model masks

_16 Dec 2026, 19:40 UK, Will's day run (headless Claude). Test queue item `staple-general-synapsenet`. Status: done. Code `staple_general.py`; cache `data/_work/dayrun/e44/`._

**Answer: keep STAPLE in `judge_general` from 5 masks; it is right for masks that come from real models.** On SynapseNet (55 volumes, real labels, our 11 models' masks, none trained on the volume) STAPLE orders better than median overlap from 4 masks on, and the gap grows with the number of masks (5 masks 0.57 vs 0.43; all 11: 0.88 vs 0.57). With 3 masks median overlap is better (+0.09), which is what the judge already uses. **MitoEM mitochondria (21 volumes, real labels, our 9 models' masks) agree:** median better at 3 (+0.18), level at 4, STAPLE better from 5 (5: 0.40 vs 0.34; 6: 0.52 vs 0.40; all 9: 0.61 vs 0.52). So judge_general's switch at 5 is right on both objects.

**What this means with E41b:** STAPLE is strong whenever the masks are outputs of real models (SynapseNet here; our own vesicle masks in E41b: 0.86 vs 0.73 at 5 masks) and weak on the given vesicle masks at 5 (0.19 vs 0.57) and the given placenta masks (made damage: the given vesicle masks are copies of the label that only remove or only add, precision or recall exactly 1.000 on the labelled volumes, `docs/notes/2026-12-15-vesicle-first-numbers.md`). So for judge v6 with 5 vesicle masks **do not** simply raise STAPLE's threshold to 6 (it would cost 0.13 on real model masks); Fred's average of the reference's rank and the median-overlap rank is level with STAPLE on model masks (0.86) and far better on the given ones (0.59). That is the recommendation in `../e41/report_e41.md`.

Caveat: our own models are one family trained on similar data; a lab's models may agree with each other more or less.

## E44: STAPLE (judge_general from 5 masks) against median overlap, SynapseNet vesicles with real labels, our own models' masks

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

## E44: STAPLE (judge_general from 5 masks) against median overlap, MitoEM mitochondria with real labels, our own models' masks

21 volumes. Order = Spearman inside a draw, averaged per volume; interval from redrawing volumes.

| masks | staple order | median order | difference (median - staple) | first is best: staple / median | Dice lost: staple / median |
|---|---|---|---|---|---|
| 3 | 0.16 | 0.34 | +0.18 (+0.05 to +0.31) | 36% / 39% | 0.063 / 0.050 |
| 4 | 0.46 | 0.43 | -0.03 (-0.11 to +0.05) | 36% / 39% | 0.058 / 0.059 |
| 5 | 0.40 | 0.34 | -0.06 (-0.13 to -0.00) | 26% / 22% | 0.070 / 0.071 |
| 6 | 0.52 | 0.40 | -0.12 (-0.18 to -0.07) | 36% / 23% | 0.059 / 0.083 |
| 7 | 0.58 | 0.47 | -0.11 (-0.18 to -0.05) | 35% / 24% | 0.057 / 0.073 |
| all | 0.61 | 0.52 | -0.09 (-0.18 to -0.00) | 38% / 33% | 0.047 / 0.065 |
