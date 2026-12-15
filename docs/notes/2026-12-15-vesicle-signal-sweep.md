# Vesicles: a sweep of 30 label-free signals on deliberately damaged masks

_2026-12-15, Will with Claude. Source: `workspaces/will/sweep-vesicles/` (`bench.py`, `features.py`, `cnn.py`,
`evaluate.py`), run on the 42 unlabelled tomograms. The 5 labelled tomograms were never opened by these steps.
Status: done._

**Audit, 15 Dec 22:00 (Will with Claude):** Every tomogram's 8 candidates are 4 damage types × 2 nested severity levels. Agreement separates the levels perfectly (AUROC 1.00), and its within-level Spearman is 0.54, so 0.89 mostly measures mild against severe in this generator. Median Dice, soft vote and mean Dice are tied (intervals 0.82–0.95, 0.71–0.97, 0.70–0.93). `shape_thickness_dev` uses the other candidates; the one-mask thickness signal is `shape_thickness_cv` at 0.44. The synthetic benchmark's agreement score is circular (the stand-in truth comes from the same 8 candidates). The `ves-*.log` files are empty; the numbers live in `results/*.csv`. Details: `2026-12-15-findings-audit.md`.

**On the 5 labelled tomograms, agreement wins and nothing else comes close.** The median Dice with the other
candidates ranks the 8 real candidates with mean Spearman 0.89 (worst tomogram 0.77). The ridge combination of all
signals reaches 0.88. Every signal that does not use agreement scores 0.44 or less: membrane-thickness consistency
0.42 to 0.44, the CNN 0.34, image fit 0.30 or less. Closed-shell and slice-to-slice checks are reversed. On the
damaged copies, the CNN (0.95) and image fit (0.86) had looked strong, so **for vesicles, the synthetic benchmark
overrates the non-agreement signals.** Our damage does not look like the real candidates' errors. The benchmark's
ranking of the signals does not depend on how the stand-in truth was built (see "Robustness").

## What was tested

- **Signals:** 30 numbers per mask, each oriented "higher = better" before any result was seen, in four families:
  agreement with the other candidates (7), shape (12), image fit (9) and slice-to-slice consistency (3). Their
  definitions are in `SIGNALS` at the top of `features.py`. There are also three ridge combinations, each refit with
  one damage type left out (`_lodo`), and a CNN that predicts false-positive and false-negative maps from image and
  mask, cross-validated by tomogram (6 folds).
- **Stand-in truth ("bounds"):** the 8 candidates nest. The two supersets' intersection is an upper bound, and the
  union of the subsets is a lower bound. Between the two, a voxel counts if 4 or more of the 8 candidates mark it
  (`pseudo.py`). The candidates score Dice 0.84 to 0.85 against it on average.
- **Damage:** 11 types × 4 severities applied to the stand-in truth (`damage.py`): thin, thicken, speckle, delete
  vesicles, punch holes, false rings, false blobs, false membrane (real dark sheets from the image), merge, box
  cut-out and shift. That makes 45 masks per tomogram and 1,890 in total.
- **Score:** within each tomogram, the Spearman correlation between the signal and the mask's true Dice to the
  stand-in truth, averaged over the 42 tomograms. "Realistic" is the same, using only masks with Dice 0.75 to 0.95,
  the range of the real candidates.

## Results (42 tomograms)

| Signal | Family | Spearman, all | Spearman, realistic |
|---|---|---|---|
| `agree_mean_dice`, `agree_soft_dice_vote`, `agree_bounds`, `agree_median_dice` | agreement | 0.99 | 0.95 to 0.97 |
| `combo_all` (ridge, all signals) | combination | 0.98 (0.90 with a damage type left out) | 0.95 |
| CNN error predictor (`cnn_dice_hat`) | learned | 0.95 | 0.79 |
| `combo_image_only` | combination | 0.95 (0.84 with a damage type left out) | 0.76 |
| `img_sheet_dice` (overlap with the dark-sheet membrane detector) | image | 0.86 | 0.51 |
| `img_logreg_ll`, `img_auc_band`, `img_contrast_band` | image | 0.65 to 0.67 | 0.32 to 0.40 |
| `img_edge` | image | 0.54 | 0.32 |
| best shape signal: `shape_thickness_dev` | shape | 0.32 | 0.21 |
| `shape_euler_shell` (closed shells) | shape | 0.21 | 0.22 |
| best slice-to-slice signal: `z_slice_dice` | z | 0.10 | 0.07 |
| `shape_sphericity`, `shape_radius_spread`, `shape_size_cv`, `shape_size_outlier` | shape | −0.05 to −0.11 | about 0 |

The full table, broken down per damage type, is in `workspaces/will/sweep-vesicles/ves-eval.log` and
`results/eval_bounds_synthetic.csv`.

- **The shape signals are blind to whole damage types, not merely noisy.** Each one catches some damage types and is
  reversed on others. For example, `shape_euler_shell` (closed shells) catches `false_blobs` (0.97) and
  `false_membrane` (0.96) but is fully reversed on `false_rings` (−1.00): a closed-shell check rewards adding fake
  closed shells. Shape works only as part of a combination, or as a per-object flag for the error map.
- **Most image signals are fooled by extra membrane that really is in the image.** `img_sheet_mean`, `img_dark`,
  `img_edge` and `img_lumen_contrast` are reversed on `false_membrane` (−0.91 to −0.95), which adds real dark sheets
  that no candidate marked. `img_sheet_dice` is the exception (0.96), because it also penalises the extra volume.
- **The CNN holds up best among the signals that do not use agreement**, but it was trained on these same damage types.
  The type-held-out run below tests whether it generalises.

## Final check on the 5 labelled tomograms

`gt_check.py`, run once after everything was fixed. Every signal was computed on the 8 real candidates as for the
unlabelled tomograms, with leave-one-out agreement. Combinations were trained on the synthetic masks of the 42
unlabelled tomograms only, and the CNN was trained on all 42. Each signal is scored by its within-tomogram Spearman
with the true Dice, and by top-1, which counts how many of the 5 tomograms it picks the truly best candidate in.

| Signal | Mean Spearman | Worst tomogram | Top-1 (of 5) |
|---|---|---|---|
| Dice to the stand-in truth (reference, not label-free in spirit) | 0.92 | 0.79 | 3 |
| `agree_median_dice` | 0.89 | 0.77 | 2 |
| `combo_all` | 0.88 | 0.74 | 3 |
| `agree_soft_dice_vote` | 0.85 | 0.62 | 3 |
| `agree_mean_dice` | 0.82 | 0.62 | 2 |
| `agree_bounds` | 0.62 | 0.48 | 2 |
| `shape_thickness_cv`, `shape_thickness_dev` | 0.42 to 0.44 | 0.19 | 2 |
| `combo_image_only`, `combo_no_agree` | 0.34 to 0.35 | 0.14 to 0.21 | 0 to 2 |
| CNN (`cnn_dice_hat`) | 0.34 | 0.07 | 0 |
| `img_sheet_dice` | 0.30 | 0.14 | 2 |
| other image signals | −0.05 to 0.20 | | 0 |
| `shape_euler_shell`, `z_end_taper`, `z_area_smooth` | −0.12 to −0.28 | | 0 |

Full table: `workspaces/will/sweep-vesicles/results/gt_eval_bounds.csv`. With 5 tomograms and 8 candidates each, one
standard error on a mean Spearman is roughly 0.1.

- **What to use for vesicles:** agreement (median Dice with the others, or the soft vote) for the ranking. Membrane
  thickness is the only non-agreement signal with a consistent positive sign, so it is the one physics check worth
  showing.
- **Why the CNN did not transfer:** it learned to find our synthetic damage. The real candidates differ from each other
  mainly by thin or thick membranes and speckle, which is the same family as the thickness signal.

## Robustness: does the stand-in truth matter?

The whole benchmark was rerun with a plain majority vote (5 or more of 8) as the stand-in truth (`PT=maj5`). The
signals' scores barely move: the Spearman between the two rankings of all 36 signals is 0.996, and no signal moves by
more than 0.05 (`results/eval_maj5_synthetic.csv` against `results/eval_bounds_synthetic.csv`).

## Does the CNN generalise to damage it never saw?

The CNN was retrained twice with 6-fold cross-validation (`HOLDOUT_TYPES=1`, run fold by fold with `ONLY_VARIANT` and
`ONLY_FOLD`). Run A was trained on `thin`, `speckle`, `punch_holes`, `false_rings`, `merge` and `shift`, run B on the
other five types. Each was then scored on the types it never saw. The numbers are Spearman with the true Dice, each
type scored together with the undamaged mask.

| Unseen type | Held-out model | Model trained on all types |
|---|---|---|
| `thin` | **0.38** | 1.00 |
| `thicken` | **0.75** | 1.00 |
| `delete_vesicles` | 0.89 | 0.99 |
| `false_membrane` | 0.94 | 0.99 |
| `merge` | 0.97 | 1.00 |
| `speckle`, `punch_holes`, `false_rings`, `false_blobs`, `box_cutout`, `shift` | 0.99 to 1.00 | 1.00 |

When all unseen types are pooled in one ranking, the held-out models drop to 0.54 (A) and 0.68 (B), against 0.92 and
0.97 for the full model. The CNN catches most unseen damage, but its scores are not comparable across damage types.
Its blind spot is **membrane thickness**: it cannot judge a membrane drawn too thin or too thick unless it was shown
that damage. That is also how the real vesicle candidates differ from each other (subsets are thinner, supersets
thicker), which explains why it falls to 0.34 on the labelled tomograms. It is also why `shape_thickness_*` is the
only physics signal that works there. Results: `results/cnn_bounds.csv` (columns `cnn_typeheldout_A` and `_B`).
