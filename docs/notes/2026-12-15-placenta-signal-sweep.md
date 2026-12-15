# Placenta: a sweep of label-free signals on deliberately damaged masks

_2026-12-15, Will with Claude. Source: `workspaces/will/sweep-placenta/` (`make_sets.py`, `signals.py`, `cnn.py`,
`evaluate.py`), run on the 18 unlabelled volumes at 256³. WL011 and WL019, the two labelled volumes, are excluded in
`common.py`. Status: benchmark results in; the final check on WL011 and WL019 is running._

On damaged copies of a stand-in truth, STAPLE and majority-vote agreement rank masks almost perfectly (Spearman
0.97 to 0.98). Learned image models come next (0.89 to 0.90), then plain image fit (0.75 to 0.80). Geometry signals
are weak or useless (0.55 at best, and many near 0). As with vesicles (`2026-12-15-vesicle-signal-sweep.md`), the
agreement lead is partly circular, because the stand-in truth is built from the candidates.

## What was tested

- **Stand-in truth:** voxels that 3 or more of the 10 real candidates mark.
- **Damage:** 15 types (cut or paste cubes and balls, erode, dilate, speckle, boundary noise, remove thin parts,
  random holes, slab delete, smooth, shift, blob delete, blob add). They are scored in three sets per volume:
  - `indep`: 10 masks, each with 1 to 3 random damages.
  - `paired`: 5 recipes × 2 seeds, which copies the real data, where candidates come as 5 near-duplicate pairs.
  - `pertype`: one damage type at a time at 5 severities, to see which damage each signal catches.
- **Signals:** agreement (leave-one-out Dice, majority, STAPLE, support, coverage, containment), image fit (Fisher,
  Otsu and Bhattacharyya separation of intensity and texture, edge gradient and step), geometry (surface-to-volume,
  flat faces, curvature spread, sphere caps, components, holes, flicker, skeleton ends and branches, depth). There are
  also learned per-volume image models: a gradient-boosted voxel classifier trained on the voxels the candidates agree
  on, and a small CNN trained to map the image to a randomly chosen candidate, scored by soft Dice or by agreement on
  the disputed voxels. Orientations were fixed before any result was seen (`FAMILY_ORIENT` in `evaluate.py`).
- **Score:** within-volume Spearman with the true Dice to the stand-in truth, and top-1, averaged over the 18 volumes.

## Results (18 volumes)

| Signal | Family | Spearman, indep | Spearman, paired | Top-1, indep |
|---|---|---|---|---|
| `dice_loo_staple` | agreement | 0.98 | 0.98 | 94% |
| `dice_loo_majority` | agreement | 0.97 | 0.96 | 89% |
| composite (STAPLE, majority, `clf_maj_disputed`, `cnn_softdice`, `otsu_int`; members chosen on `indep`) | composite | 0.97 | 0.96 | 89% |
| `mean_dice` | agreement | 0.96 | 0.91 | 89% |
| `clf_maj_disputed` (voxel classifier, judged on disputed voxels) | learned | 0.90 | 0.91 | 67% |
| `cnn_softdice` | learned | 0.89 | 0.77 | 67% |
| `otsu_int` | image | 0.80 | 0.83 | 56% |
| `edge_step`, `bhatt_int`, `fisher_int` | image | 0.75 to 0.76 | 0.72 to 0.75 | 56 to 72% |
| `surf_vol`, `mean_depth` (best geometry) | geometry | 0.54 to 0.55 | 0.36 | 17 to 22% |
| `flat_face`, `skel_end`, `skel_branch`, `sphere_cap` | geometry | −0.20 to 0.04 | about 0 | 0 to 11% |
| `support`, `containment` | agreement | 0.12 to 0.16 | 0 to 0.11 | 0 to 17% |

The full table and the per-damage-type matrix are in `workspaces/will/sweep-placenta/pla-eval.log`,
`out/eval_signals.csv` and `out/eval_pertype_matrix.csv`.

- **Most geometry signals are reversed on some damage types.** For example, `vol` is +1 on one type and −1 on
  another, so geometry only helps inside a combination.
- **The image-fit signals are the readable middle ground:** `otsu_int` and `edge_step` catch most damage types without
  using the other candidates.
- WL006 and WL007, the two volumes whose candidates collapse in coverage (`2026-12-15-placenta-first-look.md`), barely
  change the results: compare `rho_paired` with `rho_paired_no_odd` in the log.

## Still running (results will be added here)

- **Final check on WL011 and WL019** (`gt_check.py`). It scores the fixed signals and composite against the real
  labels, once.
