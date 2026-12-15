# Overnight experiments, 15 to 16 Dec: features for the three pillars (draft)

**Superseded (Will, 15 Dec 22:25):** the plan that runs is `docs/notes/2026-12-15-overnight-plan.md`. Keep this file only for the
technique details behind its item numbers (W1, W2 and so on).

_2026-12-15 evening, Will with Claude. Status: **draft for Will to discuss, not agreed with the team.** Built on the
sweep results (`docs/notes/2026-12-15-{lamella,vesicle,placenta}-signal-sweep.md`) and on the call outcomes
(`docs/notes/2026-12-15-team-call-outcomes.md`). Once agreed, it moves to `docs/notes/` and the experiment list in the
call note points to it._

**Goal for the 09:00 check-in on 16 Dec:** a filled-in table of pillar × dataset, giving the best one or two features
in each cell, with numbers. Tonight we build the features that are missing and score every candidate feature, old and
new, on the same scorecard.

## Where each pillar stands now

| Pillar | Lamella | Vesicles | Placenta |
|---|---|---|---|
| **Image fit** | strong: brightness and contrast fitted per image, 58–61% top-1 (needs the 4 candidates) | fails on real candidates (0.30 or less) | inconsistent (−0.16 and +0.41); a per-volume voxel classifier does better (0.91 and 0.60) |
| **Physics** | boundary smoothness 45.5%, and 58% on 16-bit | membrane thickness 0.43, the only one that works | geometry is noise; the true WL011 label has 525 pieces, so "one connected piece" is wrong |
| **Disagreement** | ranks the 3 models well (+0.54), but can't find the proofread label (30%) | wins (0.89) | "3 or more of the others" vote wins (0.99, 0.96); STAPLE drops to 0.35–0.55 |

The weak cells are image fit for 3D, physics everywhere, and anything that works with **one mask**. Tonight goes
there.

## The scorecard: every feature gets the same four numbers

A feature only goes into a pillar if we know what it can do, so one shared script (`workspaces/will/overnight/`)
reports these four for every feature:

1. **Ranks candidates:** within-case top-1 and Spearman. This is what the sweep measured.
2. **Works on one mask:** yes or no. If yes, the same numbers computed without the other candidates.
3. **Means the same across cases:** pool every candidate from every case, then compute the Spearman between score and
   true accuracy, and the AUROC for "accuracy below X". Accept and reject need this, and nothing has been measured on
   it yet.
4. **Finds the errors:** review the top 5, 10 and 20% of regions the feature flags, and count the share of the real
   error pixels caught, against random regions.

**Data:**
- **Lamella:** dev (132 images), 5 folds. The holdout is never loaded.
- **3D:** the 7 labelled volumes, as a spot check only, with no search over settings (team rule). The broken-copies
  benchmark is no longer used to pick features: it misled us on 3D.

## Features to build and test, by pillar

### Image fit: does the mask match the picture?

1. **Self-fit, one shared feature for all three datasets (top priority).** Learn each class's look from the mask's own
   interior (eroded, away from the boundary), then score how well the boundary band fits its assigned class. It needs
   only one mask, so it fills the biggest gap, and a single feature across all three datasets fits the generality
   story.
   - **Lamella:** brightness and contrast, as in the current winner. Compare with the 4-candidate version (58.3%).
   - **Placenta:** the per-volume voxel classifier, already 0.91 and 0.60 when trained on agreement voxels, retrained
     on the mask's own interior.
   - **Vesicles:** see the next item. A plain interior fit can't work on a membrane 2 to 3 px thick.
2. **Vesicles: membrane profile.** Take the intensity profile across the membrane, at right angles to the mask, at
   many points. The real membrane is a dark band with a measurable width. Measure where the mask's edges sit on that
   band (for example at half depth). This targets exactly how the real candidates differ: drawn too thin or too thick.
   Our CNN was blind to that, and mask-only thickness got 0.43. It works on one mask, and it doubles as a physics
   feature.
3. **Lamella, 16-bit:** image fit fails on 16-bit images (26–32%). Try per-image intensity normalisation (percentile
   stretch) before the fit. Only 19 dev images from a few sequences, so read the result as a hint.

### Physics: is it the right kind of object?

4. **Lamella: slab rules.** A lamella is one slab about 200 nm thick, with vacuum on either side and platinum (GIS) at
   the front edge. Features:
   - evenness of the lamella's thickness along its length;
   - platinum touching the lamella's front edge only;
   - no vacuum inside the slab except as cracks.

   The class-transition model failed (28%), but it learned the layout from other candidates. These are fixed rules,
   so they work on one mask.
5. **Vesicles: per-object checks.** Flag each vesicle separately rather than averaging over the whole mask:
   - membrane thickness outside the image-measured width (item 2);
   - diameter outside 0.5–2× the tomogram's median;
   - an open ring where the image shows a closed one.

   Scored on scorecard item 4 (finds errors), not on ranking. Whole-mask shape signals didn't rank, but they may mark
   the right places.
6. **Placenta: smoothness at the right scale.** The tissue boundary is smooth at the scale of villi but rough at the
   voxel level. Two features: surface-to-volume after a light smoothing, and the share of tiny pieces under N voxels.
   Do not use "one piece". Expect little here; if nothing works, physics on placenta only marks regions.

### Disagreement: where do the candidates differ?

7. **De-duplicate, then vote at a low threshold.** Merge near-identical candidates first: placenta has identical pairs.
   Then score each candidate against the "k or more of the others" map. Choose k on lamella dev, then apply the same
   rule (as a fraction of candidates) to 3D without tuning. "3 or more of 10" won on placenta, and the plain majority
   did worse.
8. **Disagreement weighted by image fit.** In a disputed region, trust the candidates whose labels fit the image better
   there. This joins two pillars without a black box, and it targets lamella, where plain agreement can't find the
   proofread label.
9. **Disagreement map as the error map.** Already easy to compute. Scored on scorecard item 4 for all three datasets.

### More features worth adding

These came from going back through the techniques note (`2026-12-15-label-free-evaluation-techniques.md`) and today's
results. Items 10, 13, 14 and 16 are the strongest: each one fills a gap that items 1 to 9 leave open.

**Image fit**

10. **Reverse classification accuracy** ([Valindria et al. 2017](https://arxiv.org/abs/1702.03407)). Treat the
    candidate as if it were true. Train the simple per-image class model on it, apply that model to the most similar
    *other* dev images, and score it against their proofread labels. A good mask teaches a model that works
    elsewhere. It needs one mask and gives an **absolute** score (scorecard item 3).
    - **Lamella only:** on 3D, the reference images would be the 7 labelled volumes, which the spot-check rule
      protects.
    - **Cost:** moderate CPU.

**Physics: the instrument and the way the masks were made**

11. **Slice-direction artefacts (3D).** If the candidates come from 2D models run slice by slice, their errors show as
    streaks and steps along one axis. Compare boundary roughness in the xy plane with xz and yz: a mask much rougher
    along z than in-plane is suspect. It needs one mask, and both 3D datasets. It is readable, and it fits Giorgia's
    point about `volume-segmantics`.
12. **Vesicles: missed-vesicle detector (recall).** Find dark closed rings of vesicle size in the image, using the
    sheetness map we already compute, that the mask does not mark. Every current vesicle feature checks what *is*
    marked; this one checks what is missing. It needs one mask, and each miss is a region for the error map.
13. **Lamella: image-difficulty score for each case.** FIB images have known artefacts: curtaining (vertical stripes
    from milling), charging, low contrast. Measure them per image (stripe energy in the Fourier transform, local
    contrast) and test whether they predict how accurate the candidates are. That gives a case-level reason to send
    an image to review ("heavy curtaining") that a microscopist recognises at once. It needs no mask.

**Disagreement**

14. **How much the candidates disagree, as case difficulty.** The mean pairwise disagreement in a case may predict the
    best candidate's accuracy there. That gives case-level triage (wide disagreement means review) on all three
    datasets, and it is exactly the scorecard's item 3.
15. **Per-class reliability for each candidate (Dawid–Skene).** In a lamella image, a candidate may be reliable on
    vacuum but poor on cracks. Dawid–Skene ([1979](https://doi.org/10.2307/2346806)) estimates that per class from
    the agreement table alone, with no truth. It is cheap and readable ("model C over-calls cracks"), and it gives a
    per-class reason in the UI.

**Combining features**

16. **A predictor of the quality score, for lamella** (item 2 of the techniques note). Fit a small, readable model
    (logistic or ridge regression, a few features) that predicts each candidate's pixel accuracy from the features
    above, cross-validated by fold. That gives the **calibrated** score that the accept and reject lines need. It
    differs from today's combination, which only picks the best candidate within an image.

**Deliberately left out**

- **A "was this edited by a human?" detector,** for example polygon-like straight runs or brush marks on the boundary.
  It would probably find the proofread lamella label well, but it measures where a label came from, not whether it is
  right. That games the test and does nothing for a real user. We should say this in the write-up rather than build
  it. `[?]` team view.

## Then, if the features are in (morning, minutes each)

- **Smallest set for lamella** (Fred's idea): every set of 1 to 3 features, chosen on 4 folds and scored on the fifth,
  plus dropping one pillar at a time.
- **Accept, review and reject lines:** from the best feature on scorecard item 3, chosen on 4 lamella folds and
  checked on the fifth.

## Parked

- Vision model on patches (paid API, needs the team's OK).
- More CNN work (fails on real 3D candidates; not readable).
- Training on damaged masks (our 3D results already say it does not transfer).
- Merging the best regions into one mask (not in the brief).

## How it runs

- **Order:**
  1. The scorecard script, run on the features we already have. That gives a baseline table within the hour.
  2. Self-fit (1) and the membrane profile (2): the two that fill the single-mask gap.
  3. Disagreement (7, 8, 9), with case difficulty (14) and image difficulty (13).
  4. The physics rules (4, 5, 6), with slice-direction artefacts (11) and missed vesicles (12).
  5. Reverse classification accuracy (10), Dawid–Skene (15) and 16-bit (3).
  6. In the morning, once the features exist: the quality predictor (16).
- **Pushing:** each feature is pushed with its four numbers as soon as it finishes, so a half-done night still
  leaves a usable table. A summary goes at the top of this file by 08:30.
- **Guardrails:**
  - lamella holdout untouched;
  - 3D labelled volumes for spot checks only;
  - heavy jobs under `safe-run` with caps that add up to less than free memory;
  - results cached per case;
  - logs committed only after the job ends.
- **Compute:** almost all CPU, a few hours in total. The workstation is far from full, so the features run in
  parallel.

## For the two of us to settle first

1. Is this the right feature list? Anything from the techniques note (`2026-12-15-label-free-evaluation-techniques.md`)
   or the call that should be added or cut?
2. Do Fred and Giorgia take pieces? For example, Fred the lamella slab rules (4) and the smallest-set search, and
   Giorgia the scorecard analysis in the morning.
3. Should the lamella ranking aim at "find the proofread label" or "find the most accurate mask"? This is open with
   the organisers, so the scorecard reports both.
