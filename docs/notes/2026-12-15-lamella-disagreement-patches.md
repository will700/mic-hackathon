# Lamella set: patches where the candidates disagree, and the odd one out

_2026-12-15, Will with Claude. Source: `workspaces/will/disagreement-patches/lamella_patches.py` on the 117 `dev`
lamella images only (`shared/splits/lamella_split.json`), slot order shuffled per image; the key was read only to
score. Status: computed once per variant (two ways of cutting patches), nothing tuned. An earlier run used all 169
images before the holdout rule landed; only the dev numbers are reported here._

**Audit, 15 Dec 22:00 (Will with Claude):** Every error rate here contains the truth: the vote counts the proofread label, and disputed pixels and oracle patches are cut using it. With the three models only, the vote errs on 27.2% of disputed pixels against 29.8% for model_1, and 8.1% are wrong in all three. Rerun on 132 dev images: the per-image pick is 20.5%, below chance. Details: `2026-12-15-findings-audit.md`.

On the lamella the odd one out is usually wrong, but one time in four it is the proofread label. A cheap brightness
judge can't tell those cases apart patch by patch (52%, a coin flip). Patch-level choice still has a lot of headroom
(oracle 8.6% error against 18% for majority), which a stronger judge (a vision model, say) could aim at.

## Method

1. **Disputed pixels** are those where the 4 candidates don't all agree: 1.1% of all pixels, at half resolution.
2. **Patches**, cut two ways:
   - **pattern** (main): connected pixels that share the same 4 labels, so each patch has one disagreement pattern.
   - **blob**: any connected piece of disputed pixels.
3. **Kinds of patch:** in each patch, candidates are grouped by identical labels. For example, 3-1 is an odd one out
   and 2-2 is a split.
4. **Judge:** the within-image brightness and contrast check from `2026-12-15-lamella-texture-check.md`. It fits a
   Gaussian per class on the pixels where all 4 candidates agree. Each candidate's patch score is the mean
   log-posterior of its labels in that patch.

## Results (117 dev images, pattern patches)

| Patch kind | Share of disputed pixels | Majority group is the proofread one | Judge's pick is the proofread one |
|---|---|---|---|
| 3-1 (odd one out) | 80.7% | 73.5% of patches | 51.8% |
| 2-2 | 17.9% | 49.8% (random tie-break) | 51.5% |
| 2-1-1 | 1.4% | 55.3% | 31.2% |

- **The lone candidate is the proofread one** in 26.5% of 3-1 patches, and in 10% of their pixels. Small patches
  (2 to 20 px) are the likeliest: 30 to 33%. Large ones (over 100 px) are the least likely: 9%. So large odd-one-out
  regions are almost always a model error, and small boundary disputes are where the person corrected the models.
- **Error on disputed pixels against the proofread label:**

  | Rule | Error |
  |---|---|
  | model_1 | 29.7% |
  | model_2 | 42.6% |
  | model_3 | 63.7% |
  | Pixel majority vote | 17.5% |
  | Patch majority | 18.0% |
  | Judge's pick per patch | 40.9% |
  | Best candidate per patch (oracle) | 8.6% |

  Majority is strong partly because the proofread label is one of the 4 voters.
- **As a review queue:** start from the patch majority, then review patches in order of how strongly the judge
  prefers another labelling.

  | Share of disputed pixels reviewed | Errors caught, judge order | Errors caught, random order |
  |---|---|---|
  | 5% | 9% | 7% |
  | 20% | 30% | 19% |
  | 50% | 57% | 51% |

  Reviewing the biggest patches first catches 0% up to 20%: they are model blunders that the majority already fixes.
- **Picking one candidate per image** by counting patches won finds the proofread label in 27.4% of images (pattern
  patches) or 35.0% (blob patches). The whole-image texture score in the texture note does much better, so judging
  patch by patch loses the evidence that adds up across a whole image.
- **Blob patches** mix patterns: 88% of their pixels are 1-1-1-1. There the judge beats majority (31.7% against
  40.2% error) but is far worse than the pixel vote (17.5%). The queue ordering is better: 40% of errors at 20%
  reviewed, against 14% for random. Cutting patches by pattern is the cleaner unit.

## What this says

- **Use disagreement as the review queue, not as the answer.** Patch majority is a good default output. The open
  problem is the 26% of odd-one-out patches where the lone candidate is right.
- **The brightness judge is too weak for patches.** Most patches are 1 to 9 px wide bands at class edges, finer than
  its σ = 3 px features. It reaches 60% only on patches over 100 px.
- **A vision-model or crop-classifier judge is worth testing only on patches of about 20 px or more.** Single-pixel
  boundary disputes are unlikely to be judged reliably from a picture by anything. Cost: about 6,000 patches over 20
  px on dev; the median image has a few dozen.

## Next steps worth trying

- A judge that looks at the edge itself: does the boundary of each candidate sit on the image gradient inside the
  patch?
- A small crop classifier trained on dev folds (`dev_folds`) to predict "lone one is right" from the crop and patch
  shape.
- A vision model on a sample of 3-1 patches over 20 px, as a measured trial. Needs API credit; ask the team first.
