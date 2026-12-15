# Lamella set: a sweep of 32 label-free signals and their combinations

_2026-12-15, Will with Claude. Source: `workspaces/will/sweep-lamella/` (harness, 32 signals, cross-validated
combinations) on the 132 dev images of `shared/splits/lamella_split.json`. The holdout was never loaded, and
candidates were shuffled per image. The key was read only to score. Two signals were re-checked independently with
`shared/bench/` (59.1% and 58.3%, matching). Status: done, including a GPU judge from DINOv2 features._

**Audit, 15 Dec 22:00 (Will with Claude):** Image-fit numbers are reproduced, but cluster c03 (15 frames, moved from holdout to dev after the all-169 run) scores 15 of 15. Without it `energy_l1` is 55.6% and `fit_intensity3` 53.0%. Cluster-bootstrap 95% intervals are about [41, 75], not ±4. Seed noise in `_gauss_fit` (57.6 to 61.4%) covers the λ gap. The 64.4% combination is worse than `energy_l1` on 8-bit (59.3% against 65.5%), is +3.8 points [−9, +18] overall, and a no-training 8-bit/16-bit switch also scores 64.4%. Details: `2026-12-15-findings-audit.md`.

Judging each candidate by how well its labels fit the image, learned inside that image, is the best single idea at
about 59% (chance 25%). A combination trained across folds that treats 16-bit images separately reaches 64%. Agreement
between candidates ranks the models well but cannot find the proofread label. Edges, layout rules and trained pixel
classifiers do no better than chance.

## How to read the numbers

**Top-1 is a harsh yardstick** (Will, 15 Dec, measured on the 132 dev images from `data/_web/fibsem/index.json`): the
three model masks match the proofread label on 99.7% of pixels (median). The best model differs from it by a median of
0.18% of pixels, and by under 0.1% in 27 of 132 images; the models differ from each other by about the same. Finding
the proofread label means telling apart masks that differ by a few border pixels, so the ceiling is well below 100% and
58% (50% per sequence) against 25% is strong. Lead with the tool's jobs instead (spotting bad masks, review queue) and
give top-1 with this context.

- **top-1:** how often the top-scored candidate is the proofread one. Chance is 25%; one standard error is about 4
  points.
- **rank:** mean rank of the proofread label, 1 to 4 (chance 2.50).
- **rho:** within-image Spearman between the score and each candidate's pixel accuracy against the proofread label.
  This is "does it rank all four by accuracy", which is what the organisers suggest scoring on.
- **8b / 16b:** top-1 on the 113 8-bit and 19 16-bit dev images.
- **folds:** top-1 in each of the 5 group folds. Images from one milling sequence stay in one fold.

`shared/bench/` also reports top-1 counting each milling sequence once. For the best signal that is about 50%,
against 59% per image, so part of the score comes from large sequences of near-identical frames.

## Single signals (132 dev images)

| Signal | Family | top-1 | rank | rho | 8b | 16b | folds |
|---|---|---|---|---|---|---|---|
| Image fit + boundary penalty (λ = 1) | energy | **60.6%** | 1.71 | +0.34 | 65% | 32% | 59 63 31 73 77 |
| Image fit + boundary penalty (λ = 5) | energy | 59.8% | 1.73 | +0.38 | 65% | 26% | 59 67 31 69 73 |
| Image fit: brightness + contrast, 3 features (texture-note check) | image fit | 58.3% | 1.74 | +0.33 | 64% | 26% | 56 59 31 73 73 |
| Image fit: 11 multiscale brightness/contrast/gradient features | image fit | 57.6% | 1.82 | +0.32 | 65% | 11% | 48 63 35 69 73 |
| Image fit: local mean only | image fit | 54.5% | 1.77 | +0.28 | 58% | 37% | 59 63 15 73 62 |
| Least vacuum area | tidiness | 47.0% | 1.89 | +0.11 | 46% | 53% | 63 67 8 54 42 |
| Smoothest lamella boundary | tidiness | 45.5% | 1.95 | +0.46 | 43% | **58%** | 48 37 58 23 62 |
| Image fit: raw pixel value | image fit | 45.5% | 2.06 | +0.29 | 53% | 0% | |
| Image fit learned only within 30 px of the disputes | image fit | 39.4% | 2.03 | +0.31 | 42% | 26% | |
| Image fit, one model per disputed patch | image fit | 34.1% | 2.23 | +0.29 | 35% | 32% | |
| Fewest connected pieces | tidiness | 33.3% | 2.15 | +0.46 | 36% | 16% | |
| Fewest lamella pieces | tidiness | 31.1% | 2.12 | +0.33 | 34% | 16% | |
| Agrees most with the others (pixels) | agreement | 30.3% | 2.27 | **+0.54** | 35% | 0% | |
| Fewest specks | tidiness | 30.3% | 2.24 | +0.29 | 35% | 5% | |
| Most even grey level inside each class | image fit | 29.5% | 2.35 | +0.22 | 35% | 0% | |
| Random forest / logistic / kNN pixel classifier on agreement pixels | image fit | 21 to 28% | 2.3 to 2.6 | ~0.05 | | | |
| Rare class transitions (layout model from other folds' candidates) | layout | 28.0% / 15.9% | | | | | |
| Shortest total boundary | tidiness | 19.7% | 2.54 | +0.28 | | | |
| Agrees least with the others | agreement | 15.9% | 2.73 | -0.54 | 10% | 53% | |
| Strongest image edges on the label boundaries | edges | 15.9% | 2.62 | +0.23 | 19% | 0% | |
| Image fit with DINOv2 features (ViT-B/14, PCA to 4, 8 or 16 dims within each image) | image fit (GPU) | 15 to 19% | 2.7 | ~0 | | | |
| The same, plus brightness and contrast | image fit (GPU) | 28 to 39% | 2.1 to 2.5 | +0.1 | | | |

## Combinations (5-fold group cross-validation on dev; each fold scored by a model trained on the other four)

| Combination | top-1 | rank | rho | 8b | 16b | folds |
|---|---|---|---|---|---|---|
| Logistic regression on all 32 signals, separate weights for 16-bit | **64.4%** | 1.65 | +0.47 | 59% | 95% | 81 70 15 73 81 |
| Logistic regression on all 32 signals | 59.8% | 1.70 | +0.46 | 59% | 63% | 81 52 12 77 77 |
| Boosted trees, separate 16-bit | 59.8% | 1.74 | +0.38 | 61% | 53% | |
| No training: sum of within-image z-scores of image fit + boundary smoothness | 60.6% | 1.67 | +0.50 | 63% | 47% | 67 56 54 50 77 |

The no-training sum was picked after seeing the 117-image table, so treat it as slightly optimistic.

## What this says

- **Image fit is the core signal.** The candidate whose labels best match each class's local brightness and contrast,
  learned from that image's undisputed pixels, is the proofread one about 59% of the time. Adding a small penalty on
  boundary length helps a little.
- **Learned from the image's own pixels, not across images.** Pooling class models across images, and every trained
  pixel classifier (random forest, logistic, kNN), does worse. The disputes sit on class edges, which the
  interior-trained classifiers extrapolate to badly. The Gaussian judge degrades more gracefully.
- **16-bit images behave differently.** Image fit fails there (26 to 32%). Boundary smoothness (58%) and even "agrees
  least" (53%) work instead. A combination with separate 16-bit weights gets 18 of 19. But the 19 images come from
  only a few milling sequences, so this is a strong hint, not a result.
- **Fold 2 is hard for everything trained.** Learned combinations score 8 to 15% there, while the no-training sum
  scores 54%. A trained combination can overfit to sequences, and the hidden test set will have new ones.
- **Agreement measures a different thing.** It ranks the three models by accuracy best of all (rho +0.54), but it
  cannot find the proofread label (30%). The organisers' suggestion, "score on likely accuracy", favours agreement.
  "Which is the proofread one" favours image fit. We need to know which the hidden test scores. See the open question
  for the organisers in `AGENTS.md`.
- **Dead ends:** DINOv2 features (below chance alone, and they drag brightness and contrast down from 58% to 28-39%; its 14 px patches are too coarse for the thin disputed bands), edge strength on the boundaries, the class-layout transition model, near-dispute and per-patch class
  models, and the FFT filter bank (`2026-12-15-lamella-texture-check.md`).

## Checks before the overnight run

_Added 2026-12-15, Yoel with Claude. Source: `workspaces/yoel/overnight-checks/`, 132 dev images, half resolution. Quick
checks, not cluster-corrected unless stated._

- **Image fit finds the proofread label but does not measure accuracy.** Among the three model outputs only, the
  58.3% signal (`fit_intensity3`) has Spearman -0.05 with pixel accuracy pooled across images and +0.08 within an
  image. It should not set accept and reject lines on its own.
- **A first single-mask image fit is at chance.** Fitting each class on the mask's own interior and scoring the band at
  its edge gave 18.9 to 28.0% top-1 over five erosion and band widths (34.8% at best when scored as the share of
  band pixels whose best-fitting class is their label). Pooled Spearman with accuracy was negative at every setting
  (-0.26 to -0.54). This used the same three brightness and contrast features; other features are untested.
- **For spotting a bad mask from one mask, use the physics checks** (pieces, border smoothness, layout):
  `workspaces/yoel/pillar-combos/README.md`.
- **The proofread label is one of the 4 candidates, which flatters agreement.** Pooled Spearman for pixel agreement is
  +0.80 with it among the voters and +0.65 without it (AUROC 0.95 and 0.93). Within an image it falls from +0.87 to
  +0.65, and it then picks the best model in 52% of images, less than always answering model 1 (66%).
- **A disagreement map scored with all 4 candidates cannot miss an error,** because every error is by definition a
  pixel where a model differs from the proofread label. With the three models only, 27%, 19% and 13% of the error
  pixels of models 1, 2 and 3 lie where all three agree, so no disagreement map can show them.
- **Searching all sets of 1 to 3 signals does not beat one signal.** Over 9,177 sets of the 38 saved signals, chosen on
  4 folds and scored on the fifth: 47.7% when chosen by image, 60.6% when chosen by milling sequence. The single signal
  `energy_l1` gives 60.6%. The best set without holding a fold out reads 66.7%, so about 6 to 19 points of that is luck.
- **Model accuracies are bunched together:** median 99.74% of pixels, 5th percentile 98.4%. A cut-off on pixel accuracy
  is hard to read; IoU of the lamella class (median 0.986, 5th percentile 0.911) spreads more.

## Run it

```
cd workspaces/will/sweep-lamella
uv run run_sweep.py            # all signals on dev, about 40 s on 40 cores; writes results.json, scores.json
uv run meta.py                 # cross-validated combinations
uv run dino.py                 # GPU: DINOv2 features as the judge
uv run shared/bench/run.py workspaces/will/sweep-lamella/bench_image_fit.py   # the best signal through the team bench
```
