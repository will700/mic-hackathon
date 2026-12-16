# Picking the best of the 8 given vesicle masks: every saved method side by side

_2026-12-16, Will with Claude. Source: `pick_best.py` (five existing methods, run unchanged on the 5 labelled tomograms), `compare_methods.py` (reads the saved scores of
the 15 Dec sweep and the 16 Dec day run; computes nothing but the true Dice), `luck_check.py`, `unseen_check.py`. Status: done; a comparison, nothing tuned, nothing chosen from it._

Methods that compare the mask with the other masks order the 8 masks at about 0.9; a trained reference model at 0.66; the best methods that compare it with nothing at 0.44 to 0.50, a little above luck, **and those fail on masks from real models** (second section).

**Numbers:** 5 labelled tomograms, 8 given masks each, real labels. Order = rank correlation with true Dice inside a tomogram (1 perfect, 0 luck), averaged over the 5.
Dice lost = true Dice of the best mask minus that of the method's pick; a random pick loses 0.044. All 58 methods: `compare_methods.csv`.

| What the method compares the mask with | Method | Order (lowest volume) | Dice lost by its pick | Best mask found |
|---|---|---|---|---|
| **The other masks** (needs several) | Overlap with the vote of the others (`vote`) | 0.92 (0.76) | 0.005 | 3 of 5 |
| | Overlap with the stand-in truth from how the masks nest (`bounds`) | 0.92 (0.79) | 0.002 | 3 of 5 |
| | Median overlap with the others (`agreement`, judge version 5) | 0.89 (0.77) | 0.005 | 2 of 5 |
| **A reference mask made from the image** (one mask is enough) | Our trained 2D U-Net (`reference`) | 0.66 (0.33) | 0.014 | 1 of 5 |
| | Dark-sheet detector (`img_sheet_dice`) | 0.31 (0.14) | 0.012 | 2 of 5 |
| | SAM2 and micro-sam, 6 variants | -0.10 to 0.18 | 0.022 to 0.081 | 0 or 1 of 5 |
| **Nothing: mask and image** (one mask is enough) | How much of the image brightness the mask explains (`fit_fisher`) | 0.50 (0.31) | 0.021 | 1 of 5 |
| | Ridge mix of the image signals (`combo_image_only`) | 0.35 (0.21) | 0.010 | 2 of 5 |
| | CNN that predicts the error from image and mask (`cnn_dice_hat`) | 0.34 (0.07) | 0.022 | 0 of 5 |
| | Judge version 5 given one mask (`one_mask`) | 0.27 (0.10) | 0.038 | 0 of 5 |
| | SAM2 and DINOv2 features, 4 variants | -0.16 to 0.21 | 0.040 to 0.077 | 0 or 1 of 5 |
| **Nothing: mask alone** (one mask is enough) | Even membrane thickness (`shape_thickness_cv`) | 0.44 (0.19) | 0.004 | 2 of 5 |
| | Even vesicle sizes (`shape_size_cv`) | 0.39 (0.00) | 0.033 | 0 of 5 |
| | Few specks (`shape_speck_frac`, `shape_frag`) | 0.33 (0.19) | 0.077 | 0 of 5 |
| | Closed shells, roundness, slice-to-slice checks, 9 variants | -0.28 to 0.14 | 0.020 to 0.082 | 0 of 5 |

- **Are the no-difference winners real?** 33 such methods were looked at on the same 5 volumes, so the best one flatters itself. With the true Dice shuffled inside each volume
  (2000 times), the best of the 33 scores 0.29 in the middle case and 0.46 in the top 5%; 2% of shuffles reach `fit_fisher`'s 0.50. Same for `shape_thickness_cv`'s 0.004 Dice lost (2%).
  So they are probably real and certainly weak. Neither was chosen before this look.
- **Even membrane thickness picks nearly as well as agreement** (0.004 against 0.005 Dice lost) although it orders the rest poorly: it sees the masks with specks and thickened
  membranes, which are never the best ones. Not checked on masks from real models.
- **How good is the reference model's own mask?** About as good as the masks it grades, no better (`reference_accuracy.py`, real labels): Dice 0.80, 0.89, 0.91, 0.86, 0.76 on
  CryoET008, 020, 024, 030, 042, against 0.79 to 0.90 for the given masks. It draws too much (precision 0.64 to 0.91, recall 0.89 to 0.95), which fits the day run's finding that it
  is too kind to masks that are too thick. Its order is worst where it is least accurate (CryoET042: Dice 0.76, order 0.33). So it can flag a mask that is far off; it cannot
  certify one that is better than itself.
- **Caveats:** the given masks are copies of the answer with planted damage in two severity levels, which favours comparing them with each other
  (`docs/notes/2026-12-15-findings-audit.md`). These 5 volumes have now been scored many times: a check, not a test.
- **One tomogram at random (CryoET008):** the best mask is `pred_293` (true Dice 0.888). `vote` and `reference` pick it; `agreement` and `bounds` pick `pred_356` (0.881);
  judge version 5 given one mask picks `pred_222` (0.824; average 0.847). Per-mask scores: `pick_best_CryoET008.csv`.

## Do the two no-difference leads hold elsewhere? On given masks yes, on real model masks no (16 Dec, 14:00)

`unseen_check.py`: the two leads (`fit_fisher`, `shape_thickness_cv`) fixed before the run, one run, the 5 labelled tomograms not used. Each volume once, 95% intervals.

| Data | `fit_fisher`: order, Dice lost | `shape_thickness_cv`: order, Dice lost | A random pick loses |
|---|---|---|---|
| Vesicles, the 8 given masks of the 42 unlabelled tomograms (truth = vote) | 0.39 (0.30 to 0.47), 0.028 | **0.49** (0.42 to 0.55), **0.005** | 0.044 |
| Vesicles, masks from the 11 models we trained, same 42 tomograms (truth = vote of the given) | 0.01 (-0.09 to 0.12), 0.129 | 0.24 (0.13 to 0.36), 0.371 | 0.110 |
| SynapseNet, our model masks, 55 tomograms (real labels) | -0.27 (-0.36 to -0.16), 0.315 | not meaningful (filled vesicles) | 0.121 |

- **They read the planted damage, not quality.** On the given masks both hold (agreement there: 0.93, Dice lost 0.001). On masks with real model mistakes `fit_fisher` is at luck or
  reversed, and the mask with the most even thickness is far worse than a random one. **Do not put either in the judge.**
- **No single no-difference check works on both kinds of mask** (`unseen_check.csv`): loose pieces (`shape_frag`) orders our model masks at 0.61 and 0.69 but the given masks at 0.10;
  border on real edges (`fit_edge`) is the only one positive on all three (0.32, 0.39, 0.63), and its pick on the given masks is worse than random (0.063). Seen after the run, so a lead only.

Run: `uv run workspaces/will/pick-best/pick_best.py [CASE]` (70 s, GPU for the reference), then `uv run workspaces/will/pick-best/compare_methods.py` and `luck_check.py`.
The day-run scores it reads are in `data/_work/dayrun/` on Will's workstation, not in git.
