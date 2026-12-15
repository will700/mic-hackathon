# 3D: agreement can stand in for the truth when screening techniques, and how many masks it needs

_2026-12-15, Yoel with Claude. Source: `workspaces/yoel/overnight-checks/proxy.py`, reading Will's saved tables for the 42
unlabelled and 5 labelled vesicle tomograms and the 18 unlabelled and 2 labelled placenta volumes. Status: quick check,
done once._

**Audit, 15 Dec 22:00 (Will with Claude):** The vote levels (4 of 8, 3 of 10) are the ones that work best against the truth on these same volumes. Track 1 must not feed the given candidates to a disagreement technique, or it is scored against its own target (fixed in the overnight plan). Details: `2026-12-15-findings-audit.md`.

We can screen one-mask techniques on the 60 unlabelled 3D volumes by asking whether they agree with the agreement
ranking, instead of relying only on the 7 labelled ones. It is a filter, not proof.

## Limit: this probably holds only for these masks

_Added 2026-12-15. Source: `workspaces/yoel/overnight-checks/shared_errors.py`._ The 3D candidates look like copies of the
answer, each damaged in its own way (`2026-12-15-vesicle-first-numbers.md`). Their mistakes are scattered, so voting
cancels them. Masks from real models share mistakes, and voting cancels far fewer.

| | Wrong voxels or pixels left after a majority vote, as a share of a typical mask's |
|---|---|
| Vesicles, 5 tomograms, 8 masks | 3 to 8% |
| Placenta, 2 volumes, 10 masks | 41 and 45% (the damage mostly removes tissue, so it overlaps) |
| Lamella, 132 images, 3 real models | 60%, and the best single model beats the vote |

The number of masks differs, so the rows are not a clean comparison. Even so, do not assume that agreement will be this
strong on real 3D model output, or that a technique which tracks agreement here tracks quality there.

## The vote is almost the true answer, so 3D has far more than 7 usable volumes

_Added 2026-12-15. Source: `workspaces/yoel/overnight-checks/vote_as_truth.py`, labelled volumes only._

| | Single masks, Dice with the truth | Vote, Dice with the truth |
|---|---|---|
| Vesicles, 4 or more of 8 (5 tomograms) | 0.79 to 0.90 | **0.982 to 0.994** |
| Placenta, 3 or more of 10 (2 volumes, half size) | 0.73 to 0.94 | **0.980 and 0.989** |

- **Use:** train models on the votes of some unlabelled volumes, predict others, and score those predictions against the
  vote. That gives real model mistakes on our own 3D images with a nearly true answer, for 42 tomograms and about 16 placenta
  volumes.
- **Do not** judge the given candidates against their own vote: agreement would win by construction. Judge new masks only.
- **Limits:** the vote is 1 to 2% off, so it cannot separate masks closer than about 0.02 Dice. The vote levels were checked
  on the same 7 volumes. WL006 and WL007 must be left out: eight of their ten masks mark only 1 to 5% of the volume, so the
  vote fails there.

## Does agreement judge techniques the way the truth does?

Each technique that looks at one mask (23 for vesicles, 19 for placenta) was scored by its within-volume Spearman, once
against the true Dice and once against agreement (median Dice for vesicles, the "3 or more of the others" vote for
placenta). The numbers below compare the two rankings of the techniques.

| | Vesicles | Placenta |
|---|---|---|
| Both judged on the same labelled volumes | 0.70 | 0.93 |
| Agreement on the unlabelled volumes, truth on the labelled ones | 0.59 | 0.66 |

- **Use it to drop weak techniques and shortlist good ones,** then check the shortlist once on the labelled volumes.
- **Its blind spot:** a technique that catches mistakes all candidates share will look bad. Do not drop a technique for
  that reason alone if it was built to find shared mistakes (missed vesicles, for example).

## What it already shows

- **Placenta, texture separation (`fisher_tex`: is the texture inside the mask different from outside?)** is the best
  one-mask lead. Against the "3 or more" vote on the 18 unlabelled volumes it averages 0.79 and is positive in all 18. Not just
  mask size: 0.62 after removing volume. Against median Dice it is 0.48. On the labelled volumes against the truth it
  is 0.68 (WL011) and 0.20 (WL019), so it is a lead, not a result.
- **Vesicles, membrane thickness** stays the best one-mask technique: 0.52 on the 42 unlabelled, 0.42 on the truth.
- **Some unlabelled placenta volumes contain clearly bad masks.** The gap in median overlap between best and worst
  candidate is 0.76 in WL006, 0.71 in WL007 and 0.35 in WL016, against about 0.1 elsewhere. They are our only real 3D
  examples for testing Reject.

## How many masks does agreement need?

Random subsets of the candidates on the labelled volumes, ranked by median Dice with the others. "Lost" is the true Dice
given up by taking the top-ranked mask instead of the best one in the subset.

| Masks | Vesicles: lost (random pick) | Placenta: lost (random pick) |
|---|---|---|
| 2 | 0.020 (0.020) | 0.022 (0.022) |
| 3 | 0.005 (0.031) | 0.008 (0.030) |
| 5 | 0.006 (0.039) | 0.012 (0.039) |
| 8 | 0.005 (0.044) | 0.023 (0.049) |
| 10 | | 0.033 (0.054) |

- **Three masks are enough to pick a good one. Two say nothing about which is better,** because each agrees with the
  other equally. With two masks the tool must fall back on one-mask techniques.
- **On placenta more masks make median Dice worse.** Likely because the candidates come as near-duplicate pairs that
  vouch for each other `[?]` not tested. The "3 or more" vote picks the best in both volumes.
