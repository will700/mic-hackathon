# E41: Fred's rule for 3 to 5 3D masks on judge v6, and v6's STAPLE switch at 5 vesicle masks

_16 Dec 2026, 19:40 UK, Will's day run (headless Claude). Test queue item `does-fred-s-2-to-5-mask-reference` (Fred). Status: done. Code `v6_small.py` (E41), `staple_k.py` (E41b); caches `data/_work/dayrun/e41*/`._

**Answer: yes, put Fred's rule into judge v6 for 3 to 5 masks: order by the average of the reference's rank and the median-overlap rank.** It beats v6 as it is on the given masks for both objects, with every interval above zero except vesicles with 4 masks (+0.04, 0.00 to +0.08), and is never clearly worse anywhere. From 6 masks keep v6 as it is.

| 3 to 5 given masks, order (Spearman) | v6 as it is | Fred's average of ranks | difference (95% interval, volumes redrawn) |
|---|---|---|---|
| Vesicles, 3 masks (42 volumes, truth = vote of the left-out given masks) | 0.41 | 0.50 | +0.09 (+0.04 to +0.14) |
| Vesicles, 4 | 0.46 | 0.50 | +0.04 (0.00 to +0.08) |
| Vesicles, **5** | **0.13** | 0.59 | **+0.46 (+0.39 to +0.52)** |
| Placenta, 3 (16 volumes; v6 before 19:02, see below) | 0.47 | 0.60 | +0.12 (+0.02 to +0.22) |
| Placenta, 4 | 0.32 | 0.55 | +0.23 (+0.15 to +0.30) |
| Placenta, 5 | 0.46 | 0.59 | +0.13 (+0.05 to +0.21) |

- **The big one is a v6 bug-like weakness, not a small-set effect: v6 switches vesicles to LOO-STAPLE at exactly 5 masks, and STAPLE with 5 given masks orders at 0.19, against 0.57 for v6's own median overlap** (E41b, +0.38, +0.32 to +0.43). Real labels (5 volumes, looked at again) agree: STAPLE 0.46, median 0.78. With 6 masks STAPLE and median are level (0.74 / 0.77 real labels); from 7 STAPLE is best (0.90 at 7, 0.98 with all 8). **So the submission CSV (all 8 masks) is unaffected; the app is affected whenever a user brings 5 vesicle masks.** Do not just raise STAPLE's threshold to 6: on real model masks STAPLE is the better score at 5 (E41b own vesicle masks 0.86 vs median 0.73; E44 SynapseNet with real labels 0.57 vs 0.43). Fred's average of ranks is level with STAPLE on model masks (0.86) and far better on the given ones (0.59 vs 0.19): use it for 3 to 5.
- **Robust to the choice of truth** (`loo_truth_check.py`): scored against each mask's fixed leave-one-out Dice instead of the draw's left-out vote, average of ranks minus v6 is vesicles +0.03 (-0.01 to +0.08) / +0.03 (-0.01 to +0.07) / **+0.37 (+0.31 to +0.43)** for 3 / 4 / 5 masks, placenta +0.13 / +0.17 / +0.14 (all above zero). So the vesicle gain at 3-4 masks is small and not certain; at 5 it is large either way.
- **Accept keeps its promise with either order** (E46, `../e46/report_e46.md`): 0 to 1.3% bad among accepted with 3 to 5 given masks; at 5 vesicle masks v6 puts a bad mask first in 38% of draws (caught by the floor, 40% accepted), the average of ranks never does (58% accepted).
- **Real labels** (looked at again; few volumes): vesicles average of ranks vs v6: 3 masks -0.09 (-0.29 to +0.11), 4 masks 0.00, 5 masks +0.28 (+0.15 to +0.40). Placenta (2 volumes) +0.33, +0.14, +0.17. The reference alone is worse than v6 on vesicle real labels at 4 masks (-0.15), which is why the average, not the reference alone, is the safer rule.
- **Our own models' masks** (11 models, truth = Dice with the vote of all given masks): vesicles average of ranks +0.02 / +0.17 / -0.01 for 3 / 4 / 5 masks (v6 0.87 / 0.63 / 0.84). Placenta -0.07 / -0.03 / -0.07, all intervals across zero (v6 0.43 / 0.42 / 0.44): no harm shown, no gain.
- **For `judge_general` (any object):** it also uses STAPLE from 5 binary masks. On given placenta masks STAPLE is the worst score at every count we could test (real labels, 2 volumes: 0.24 to 0.50 against median 0.61 to 0.72 and the average of ranks 0.88 to 0.94); on our placenta model masks it is the best (0.49 to 0.62). Its behaviour depends on how alike the masks are: worth a check before trusting it on a new object.
- **Which v6 for placenta.** All E41 runs imported v6 as it was before Yoel's 19:02 update, which ordered placenta by its image-coupled vote at every size. Since 19:02 v6 orders 3 or 4 placenta masks by its own reference (E36), close to the 'reference' rows here (different weights: v6's reference was trained on these loop and sealed volumes, so it cannot be scored fairly on them). On given placenta masks the average of ranks is level with the reference at 3 masks (0.60 / 0.57) and better at 4 (0.55 / 0.43); on the 2 labelled volumes the reference is slightly better (0.95 / 0.89, 0.86 / 0.82). So for placenta 3-4 the 19:02 change already captures most of the gain; at 5 placenta masks v6 still uses the image-coupled vote and the average of ranks gains +0.13 (+0.05 to +0.21). The vesicle code is the same in both versions.
- **Caveats.** Truth on unlabelled volumes is the vote of the given masks left out of each draw (never contains the ranked masks), optimistic but fair between rules. The reference is the cross-half reference (`e3sub_ens1_dice`, never trained on the volume); v6's own placenta reference for 3-4 masks was trained on these loop and sealed volumes, which can only flatter v6 here. 8 draws per size per volume; numbers are means over volumes.

Full tables follow (E41: v6 as it is vs the reference vs the average; E41b: STAPLE vs median vs reference vs average, 5 masks to all).

## E41: judge v6 against Fred's rule with 3 to 5 3D masks

### placenta, given masks: 16 volumes

| masks | rule | order | first is the best | Dice lost |
|---|---|---|---|---|
| 3 | average of reference and agreement ranks | 0.60 | 66% | 0.010 |
| 3 | reference | 0.57 | 65% | 0.013 |
| 3 | v6 as it is | 0.47 | 62% | 0.011 |
| 4 | average of reference and agreement ranks | 0.55 | 44% | 0.022 |
| 4 | reference | 0.43 | 38% | 0.030 |
| 4 | v6 as it is | 0.32 | 30% | 0.031 |
| 5 | average of reference and agreement ranks | 0.59 | 38% | 0.025 |
| 5 | reference | 0.57 | 48% | 0.024 |
| 5 | v6 as it is | 0.46 | 48% | 0.022 |

Difference from v6 as it is, order (95% interval from redrawing volumes):

- 3 masks, reference: +0.10 (-0.06 to +0.23)
- 3 masks, average of reference and agreement ranks: +0.12 (+0.02 to +0.22)
- 4 masks, reference: +0.11 (-0.01 to +0.21)
- 4 masks, average of reference and agreement ranks: +0.23 (+0.15 to +0.30)
- 5 masks, reference: +0.11 (-0.01 to +0.20)
- 5 masks, average of reference and agreement ranks: +0.13 (+0.05 to +0.21)

### placenta, labelled masks: 2 volumes

| masks | rule | order | first is the best | Dice lost |
|---|---|---|---|---|
| 3 | average of reference and agreement ranks | 0.89 | 94% | 0.000 |
| 3 | reference | 0.95 | 94% | 0.000 |
| 3 | v6 as it is | 0.56 | 88% | 0.004 |
| 4 | average of reference and agreement ranks | 0.82 | 75% | 0.001 |
| 4 | reference | 0.86 | 81% | 0.001 |
| 4 | v6 as it is | 0.68 | 62% | 0.003 |
| 5 | average of reference and agreement ranks | 0.88 | 75% | 0.007 |
| 5 | reference | 0.90 | 62% | 0.002 |
| 5 | v6 as it is | 0.71 | 62% | 0.005 |

Difference from v6 as it is, order (95% interval from redrawing volumes):

- 3 masks, reference: +0.39 (+0.31 to +0.47)
- 3 masks, average of reference and agreement ranks: +0.33 (+0.25 to +0.40)
- 4 masks, reference: +0.18 (+0.15 to +0.20)
- 4 masks, average of reference and agreement ranks: +0.14 (+0.08 to +0.20)
- 5 masks, reference: +0.19 (+0.16 to +0.21)
- 5 masks, average of reference and agreement ranks: +0.17 (-0.02 to +0.36)

### placenta, own masks: 16 volumes

| masks | rule | order | first is the best | Dice lost |
|---|---|---|---|---|
| 3 | average of reference and agreement ranks | 0.36 | 41% | 0.021 |
| 3 | reference | 0.31 | 36% | 0.021 |
| 3 | v6 as it is | 0.43 | 37% | 0.019 |
| 4 | average of reference and agreement ranks | 0.39 | 34% | 0.028 |
| 4 | reference | 0.25 | 20% | 0.028 |
| 4 | v6 as it is | 0.42 | 35% | 0.023 |
| 5 | average of reference and agreement ranks | 0.38 | 27% | 0.026 |
| 5 | reference | 0.19 | 13% | 0.031 |
| 5 | v6 as it is | 0.44 | 35% | 0.026 |

Difference from v6 as it is, order (95% interval from redrawing volumes):

- 3 masks, reference: -0.12 (-0.27 to +0.04)
- 3 masks, average of reference and agreement ranks: -0.07 (-0.21 to +0.05)
- 4 masks, reference: -0.17 (-0.40 to +0.07)
- 4 masks, average of reference and agreement ranks: -0.03 (-0.20 to +0.13)
- 5 masks, reference: -0.25 (-0.54 to +0.04)
- 5 masks, average of reference and agreement ranks: -0.07 (-0.28 to +0.16)

### vesicle, given masks: 42 volumes

| masks | rule | order | first is the best | Dice lost |
|---|---|---|---|---|
| 3 | average of reference and agreement ranks | 0.50 | 59% | 0.012 |
| 3 | reference | 0.55 | 64% | 0.009 |
| 3 | v6 as it is | 0.41 | 59% | 0.014 |
| 4 | average of reference and agreement ranks | 0.50 | 43% | 0.023 |
| 4 | reference | 0.49 | 45% | 0.021 |
| 4 | v6 as it is | 0.46 | 42% | 0.024 |
| 5 | average of reference and agreement ranks | 0.59 | 35% | 0.023 |
| 5 | reference | 0.60 | 46% | 0.018 |
| 5 | v6 as it is | 0.13 | 21% | 0.052 |

Difference from v6 as it is, order (95% interval from redrawing volumes):

- 3 masks, reference: +0.14 (+0.05 to +0.22)
- 3 masks, average of reference and agreement ranks: +0.09 (+0.04 to +0.14)
- 4 masks, reference: +0.03 (-0.03 to +0.09)
- 4 masks, average of reference and agreement ranks: +0.04 (+0.00 to +0.08)
- 5 masks, reference: +0.47 (+0.40 to +0.54)
- 5 masks, average of reference and agreement ranks: +0.46 (+0.39 to +0.52)

### vesicle, labelled masks: 5 volumes

| masks | rule | order | first is the best | Dice lost |
|---|---|---|---|---|
| 3 | average of reference and agreement ranks | 0.42 | 52% | 0.008 |
| 3 | reference | 0.33 | 50% | 0.011 |
| 3 | v6 as it is | 0.51 | 65% | 0.004 |
| 4 | average of reference and agreement ranks | 0.64 | 52% | 0.007 |
| 4 | reference | 0.50 | 35% | 0.016 |
| 4 | v6 as it is | 0.65 | 62% | 0.006 |
| 5 | average of reference and agreement ranks | 0.72 | 45% | 0.008 |
| 5 | reference | 0.58 | 32% | 0.009 |
| 5 | v6 as it is | 0.44 | 30% | 0.035 |

Difference from v6 as it is, order (95% interval from redrawing volumes):

- 3 masks, reference: -0.19 (-0.61 to +0.24)
- 3 masks, average of reference and agreement ranks: -0.09 (-0.29 to +0.11)
- 4 masks, reference: -0.15 (-0.34 to -0.00)
- 4 masks, average of reference and agreement ranks: -0.00 (-0.09 to +0.09)
- 5 masks, reference: +0.15 (-0.05 to +0.32)
- 5 masks, average of reference and agreement ranks: +0.28 (+0.15 to +0.40)

### vesicle, own masks: 42 volumes

| masks | rule | order | first is the best | Dice lost |
|---|---|---|---|---|
| 3 | average of reference and agreement ranks | 0.89 | 84% | 0.002 |
| 3 | reference | 0.90 | 86% | 0.001 |
| 3 | v6 as it is | 0.87 | 79% | 0.003 |
| 4 | average of reference and agreement ranks | 0.80 | 51% | 0.011 |
| 4 | reference | 0.89 | 77% | 0.001 |
| 4 | v6 as it is | 0.63 | 46% | 0.014 |
| 5 | average of reference and agreement ranks | 0.83 | 49% | 0.005 |
| 5 | reference | 0.89 | 58% | 0.002 |
| 5 | v6 as it is | 0.84 | 49% | 0.004 |

Difference from v6 as it is, order (95% interval from redrawing volumes):

- 3 masks, reference: +0.03 (+0.00 to +0.06)
- 3 masks, average of reference and agreement ranks: +0.02 (+0.01 to +0.04)
- 4 masks, reference: +0.26 (+0.22 to +0.30)
- 4 masks, average of reference and agreement ranks: +0.17 (+0.15 to +0.19)
- 5 masks, reference: +0.05 (+0.01 to +0.08)
- 5 masks, average of reference and agreement ranks: -0.01 (-0.03 to +0.02)

## E41b: LOO-STAPLE (judge v6 from 5 masks) against median Dice and the reference

staple = v6 as it is for 5+ binary masks; median = v6's own 3-4 mask score; ref = the cross-half reference; avg = average of the ref and median ranks (Fred's rule). Order = Spearman inside a draw, averaged per volume.

### placenta, given masks: 16 volumes

| masks | rule | order | first is the best | Dice lost |
|---|---|---|---|---|
| 5 | avg | 0.60 | 45% | 0.020 |
| 5 | median | 0.60 | 34% | 0.026 |
| 5 | ref | 0.55 | 48% | 0.023 |
| 5 | staple | 0.44 | 35% | 0.030 |

Order, difference from staple (95% interval from redrawing volumes):

- 5 masks, median: +0.16 (+0.06 to +0.26)
- 5 masks, ref: +0.11 (-0.08 to +0.27)
- 5 masks, avg: +0.16 (+0.03 to +0.28)

### placenta, labelled masks: 2 volumes

| masks | rule | order | first is the best | Dice lost |
|---|---|---|---|---|
| 5 | avg | 0.90 | 69% | 0.002 |
| 5 | median | 0.72 | 62% | 0.006 |
| 5 | ref | 0.96 | 81% | 0.001 |
| 5 | staple | 0.36 | 25% | 0.031 |
| 6 | avg | 0.88 | 50% | 0.008 |
| 6 | median | 0.61 | 25% | 0.015 |
| 6 | ref | 0.97 | 100% | 0.000 |
| 6 | staple | 0.24 | 12% | 0.034 |
| 7 | avg | 0.88 | 62% | 0.011 |
| 7 | median | 0.68 | 25% | 0.021 |
| 7 | ref | 0.95 | 94% | 0.000 |
| 7 | staple | 0.34 | 6% | 0.038 |
| 8 | avg | 0.90 | 81% | 0.002 |
| 8 | median | 0.65 | 25% | 0.024 |
| 8 | ref | 0.97 | 88% | 0.001 |
| 8 | staple | 0.46 | 31% | 0.019 |
| 9 | avg | 0.92 | 94% | 0.001 |
| 9 | median | 0.70 | 6% | 0.032 |
| 9 | ref | 0.97 | 94% | 0.000 |
| 9 | staple | 0.50 | 6% | 0.032 |
| 10 | avg | 0.94 | 100% | 0.000 |
| 10 | median | 0.63 | 0% | 0.033 |
| 10 | ref | 0.97 | 100% | 0.000 |
| 10 | staple | 0.41 | 0% | 0.032 |

Order, difference from staple (95% interval from redrawing volumes):

- 5 masks, median: +0.36 (+0.25 to +0.48)
- 5 masks, ref: +0.60 (+0.51 to +0.69)
- 5 masks, avg: +0.54 (+0.51 to +0.56)
- 6 masks, median: +0.37 (+0.33 to +0.41)
- 6 masks, ref: +0.73 (+0.65 to +0.81)
- 6 masks, avg: +0.63 (+0.60 to +0.67)
- 7 masks, median: +0.35 (+0.27 to +0.42)
- 7 masks, ref: +0.61 (+0.41 to +0.81)
- 7 masks, avg: +0.55 (+0.43 to +0.67)
- 8 masks, median: +0.19 (+0.09 to +0.30)
- 8 masks, ref: +0.51 (+0.45 to +0.58)
- 8 masks, avg: +0.45 (+0.42 to +0.47)
- 9 masks, median: +0.21 (+0.16 to +0.25)
- 9 masks, ref: +0.47 (+0.25 to +0.69)
- 9 masks, avg: +0.42 (+0.27 to +0.58)
- 10 masks, median: +0.22 (+0.12 to +0.33)
- 10 masks, ref: +0.57 (+0.40 to +0.73)
- 10 masks, avg: +0.53 (+0.43 to +0.63)

### placenta, own masks: 16 volumes

| masks | rule | order | first is the best | Dice lost |
|---|---|---|---|---|
| 5 | avg | 0.36 | 20% | 0.025 |
| 5 | median | 0.43 | 32% | 0.027 |
| 5 | ref | 0.23 | 12% | 0.029 |
| 5 | staple | 0.49 | 34% | 0.022 |
| 7 | avg | 0.44 | 14% | 0.034 |
| 7 | median | 0.54 | 31% | 0.030 |
| 7 | ref | 0.34 | 2% | 0.037 |
| 7 | staple | 0.61 | 34% | 0.029 |
| 9 | avg | 0.45 | 9% | 0.040 |
| 9 | median | 0.58 | 34% | 0.035 |
| 9 | ref | 0.30 | 2% | 0.041 |
| 9 | staple | 0.62 | 25% | 0.034 |
| 11 | avg | 0.42 | 0% | 0.043 |
| 11 | median | 0.59 | 44% | 0.033 |
| 11 | ref | 0.26 | 0% | 0.041 |
| 11 | staple | 0.62 | 31% | 0.038 |

Order, difference from staple (95% interval from redrawing volumes):

- 5 masks, median: -0.06 (-0.09 to -0.02)
- 5 masks, ref: -0.26 (-0.41 to -0.12)
- 5 masks, avg: -0.13 (-0.19 to -0.07)
- 7 masks, median: -0.07 (-0.12 to -0.02)
- 7 masks, ref: -0.27 (-0.40 to -0.16)
- 7 masks, avg: -0.17 (-0.26 to -0.09)
- 9 masks, median: -0.04 (-0.11 to +0.04)
- 9 masks, ref: -0.32 (-0.46 to -0.19)
- 9 masks, avg: -0.17 (-0.26 to -0.09)
- 11 masks, median: -0.02 (-0.14 to +0.12)
- 11 masks, ref: -0.36 (-0.53 to -0.20)
- 11 masks, avg: -0.19 (-0.33 to -0.07)

### vesicle, given masks: 42 volumes

| masks | rule | order | first is the best | Dice lost |
|---|---|---|---|---|
| 5 | avg | 0.59 | 32% | 0.024 |
| 5 | median | 0.57 | 25% | 0.028 |
| 5 | ref | 0.59 | 41% | 0.019 |
| 5 | staple | 0.19 | 23% | 0.048 |

Order, difference from staple (95% interval from redrawing volumes):

- 5 masks, median: +0.38 (+0.32 to +0.43)
- 5 masks, ref: +0.40 (+0.33 to +0.47)
- 5 masks, avg: +0.40 (+0.34 to +0.46)

### vesicle, labelled masks: 5 volumes

| masks | rule | order | first is the best | Dice lost |
|---|---|---|---|---|
| 5 | avg | 0.67 | 40% | 0.008 |
| 5 | median | 0.78 | 50% | 0.005 |
| 5 | ref | 0.52 | 28% | 0.012 |
| 5 | staple | 0.46 | 32% | 0.032 |
| 6 | avg | 0.71 | 28% | 0.011 |
| 6 | median | 0.77 | 42% | 0.008 |
| 6 | ref | 0.58 | 20% | 0.013 |
| 6 | staple | 0.74 | 55% | 0.011 |
| 7 | avg | 0.71 | 12% | 0.015 |
| 7 | median | 0.83 | 35% | 0.008 |
| 7 | ref | 0.58 | 18% | 0.015 |
| 7 | staple | 0.90 | 68% | 0.003 |
| 8 | avg | 0.77 | 20% | 0.015 |
| 8 | median | 0.90 | 40% | 0.005 |
| 8 | ref | 0.62 | 20% | 0.016 |
| 8 | staple | 0.98 | 80% | 0.001 |

Order, difference from staple (95% interval from redrawing volumes):

- 5 masks, median: +0.32 (+0.17 to +0.49)
- 5 masks, ref: +0.06 (+0.01 to +0.10)
- 5 masks, avg: +0.21 (+0.09 to +0.34)
- 6 masks, median: +0.03 (-0.02 to +0.09)
- 6 masks, ref: -0.15 (-0.32 to -0.02)
- 6 masks, avg: -0.03 (-0.09 to +0.02)
- 7 masks, median: -0.07 (-0.15 to -0.00)
- 7 masks, ref: -0.32 (-0.50 to -0.17)
- 7 masks, avg: -0.19 (-0.26 to -0.12)
- 8 masks, median: -0.08 (-0.15 to -0.01)
- 8 masks, ref: -0.36 (-0.50 to -0.24)
- 8 masks, avg: -0.20 (-0.25 to -0.16)

### vesicle, own masks: 42 volumes

| masks | rule | order | first is the best | Dice lost |
|---|---|---|---|---|
| 5 | avg | 0.86 | 64% | 0.004 |
| 5 | median | 0.73 | 37% | 0.031 |
| 5 | ref | 0.93 | 74% | 0.001 |
| 5 | staple | 0.86 | 59% | 0.007 |
| 7 | avg | 0.86 | 40% | 0.006 |
| 7 | median | 0.74 | 20% | 0.022 |
| 7 | ref | 0.95 | 50% | 0.002 |
| 7 | staple | 0.87 | 43% | 0.008 |
| 9 | avg | 0.86 | 39% | 0.008 |
| 9 | median | 0.71 | 17% | 0.028 |
| 9 | ref | 0.94 | 51% | 0.002 |
| 9 | staple | 0.83 | 32% | 0.013 |
| 11 | avg | 0.87 | 45% | 0.002 |
| 11 | median | 0.74 | 12% | 0.031 |
| 11 | ref | 0.95 | 36% | 0.003 |
| 11 | staple | 0.87 | 24% | 0.008 |

Order, difference from staple (95% interval from redrawing volumes):

- 5 masks, median: -0.13 (-0.16 to -0.10)
- 5 masks, ref: +0.07 (+0.05 to +0.08)
- 5 masks, avg: -0.00 (-0.01 to +0.01)
- 7 masks, median: -0.13 (-0.16 to -0.11)
- 7 masks, ref: +0.07 (+0.04 to +0.11)
- 7 masks, avg: -0.02 (-0.04 to +0.02)
- 9 masks, median: -0.11 (-0.14 to -0.08)
- 9 masks, ref: +0.11 (+0.07 to +0.15)
- 9 masks, avg: +0.03 (-0.00 to +0.07)
- 11 masks, median: -0.13 (-0.18 to -0.07)
- 11 masks, ref: +0.08 (+0.04 to +0.14)
- 11 masks, avg: +0.01 (-0.04 to +0.06)
