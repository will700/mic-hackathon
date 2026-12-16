# Audit & Combination Checks (CPU, 94.9s)

## 1. Lamella 1-mask audit: Judge v6 5-check physical score & judge100 `pick_img`
_Fair out-of-fold bad-quarter line (never in-sample). Given: 396 masks (132 imgs x 3 models); Own: 1,056 masks (132 imgs x 8 trained models)._

### Given 396 model masks
| Method | Fair OOF Spot AUROC | 2-mask Pairwise Acc | Within-img Spearman |
|---|---|---|---|
| shape_frag alone | 0.846 | 70.6% | 0.637 |
| Judge v6 5-check phys (OOF) | 0.894 | 80.1% | 0.636 |
| judge100 pick_img (1-mask) | 0.323 | 48.2% | -0.045 |
| Untuned combo: v6_phys + pick_img | 0.732 | 71.7% | 0.462 |

### Own 8 trained lamella models (1,056 masks — completely unseen model families for v6 scaling)
| Method | Fair OOF Spot AUROC | 2-mask Pairwise Acc | Within-img Spearman |
|---|---|---|---|
| shape_frag alone | 0.803 | 71.3% | 0.550 |
| Judge v6 5-check phys (OOF, fit on given) | 0.891 | 75.0% | 0.627 |

### Judge v6 E23 Accept/Reject check (bad = top mask acc < given 25th pct 0.9957; also < 0.99)
| Pool & mode | Accepted | Bad (< Q25) among accepted | Below 99% among accepted | Rejected |
|---|---|---|---|---|
| Given 3-mask (balanced) | 84/132 (63.6%) | 8.3% | 0.0% | 5/132 |
| Given 3-mask (cautious) | 66/132 (50.0%) | 3.0% | 0.0% | 5/132 |
| Own 8-mask (balanced) | 4/132 (3.0%) | 0.0% | 0.0% | 95/132 |
| Own 8-mask (cautious) | 1/132 (0.8%) | 0.0% | 0.0% | 95/132 |

## 2. Lamella 4-mask combinations (split by Fred's 65 `look` / 67 untouched `check` halves)
_Zero parameters tuned on `check`. Note: `v5_min` uses E24's raw energy with correct sign (lower = better); `compare.py` had the sign flipped._

| Method | All 132 (img / seq [CI]) | `look` 65 (img / seq) | **Untouched `check` 67 (img / seq)** | 8-bit / 16-bit (all 132) |
|---|---|---|---|---|
| Shipped v5 (one-piece + E24 energy) | 21.2% / 20.5% (11–31) | 18.5% / 18.2% | **23.9% / 22.7%** | 21.2% / 21.1% |
| Judge v6 (one-piece + pure-core) | 70.5% / 60.3% (47–73) | 67.7% / 60.9% | **73.1% / 59.8%** | 70.8% / 68.4% |
| judge100 pick_img (1-mask!) | 63.6% / 63.8% (50–76) | 64.6% / 64.9% | **62.7% / 62.6%** | 61.1% / 78.9% |
| judge100 pick_img + one-piece | 71.2% / 73.7% (61–85) | 67.7% / 70.4% | **74.6% / 77.0%** | 69.9% / 78.9% |
| judge100 pick_set (4-mask) | 81.8% / 82.6% (73–91) | 75.4% / 76.5% | **88.1% / 88.7%** | 81.4% / 84.2% |
| judge100 pick_set + one-piece | 84.8% / 84.1% (75–92) | 78.5% / 79.6% | **91.0% / 88.7%** | 85.0% / 84.2% |
| Untuned mix: v6 + pick_img (+piece) | 78.0% / 70.5% (57–83) | 72.3% / 68.8% | **83.6% / 72.2%** | 77.0% / 84.2% |
| Untuned mix: v6 + pick_set (+piece) | 78.0% / 68.7% (56–81) | 73.8% / 70.9% | **82.1% / 66.5%** | 79.6% / 68.4% |
| Untuned mix: v6 + pick_set (no piece) | 73.5% / 67.2% (55–79) | 72.3% / 70.2% | **74.6% / 64.1%** | 74.3% / 68.4% |

## 3. Judge v6 Placenta Image-Coupled Soft Dice (0.75/0.25) audit (591.3s)
| Set | Shipped (`fitw >= 1/3`) Spear / Lost | **Judge v6 (`0.75 cons + 0.25 p_img`) Spear / Lost** |
|---|---|---|
| Given labelled (2 vols, real labels) | 0.927 / 0.0116 | **0.939 / 0.0000** |
| Given unlabelled (18 vols, LOO-vote) | 0.587 / 0.1038 | **0.584 / 0.1065** |
| Own 11 models, labelled (2 vols, real labels) | 0.905 / 0.0046 | **0.941 / 0.0000** |
| Own 11 models, unlabelled (16 vols, vote) | 0.565 / 0.0306 | **0.556 / 0.0306** |

- WL006 & WL007 top-1 mask sizes: WL006: shipped=0.86 / v6=0.86, WL007: shipped=0.84 / v6=0.67
