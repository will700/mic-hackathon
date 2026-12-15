# Vesicles: a sweep of 30 label-free signals on deliberately damaged masks

_2026-12-15, Will with Claude. Source: `workspaces/will/sweep-vesicles/` (`bench.py`, `features.py`, `cnn.py`,
`evaluate.py`), run on the 42 unlabelled tomograms. The 5 labelled tomograms were never opened by these steps.
Status: benchmark results in; the check on the 5 labelled tomograms and two robustness runs are still running (see
the end)._

On damaged copies of a stand-in truth, the "do the other candidates agree?" signals rank masks almost perfectly
(Spearman 0.99). The best signal that does not use agreement is a small 3D CNN (0.95), then "does the mask sit on the
dark membrane lines" (0.86). Shape signals (closed shells, round, right size) are weak, 0.3 or less, against our
expectation. **Agreement's lead is partly circular**, because the stand-in truth is built from the same candidates.
Only the labelled check can settle the order.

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

## Still running (results will be added here)

1. **Final check on the 5 labelled tomograms** (`gt_check.py`, after `cnn.py gt`). It reports, for every signal, the
   Spearman with the true Dice and how often its top pick is the true best. This is the test that is not circular.
2. **CNN on damage types it never saw** (`HOLDOUT_TYPES=1 cnn.py train`).
3. **The same benchmark with a plain majority-vote stand-in truth** (`PT=maj5`), to see whether the ranking of the
   signals depends on how the stand-in truth was built.
