# Judge router: can the image tell us which technique to trust?

_2026-12-15, Yoel with Claude. Source: Yoel's idea, tested on the 132 lamella dev images with the saved scores of Will's
sweep; code in `workspaces/yoel/judge-router/`. Status: first test done on lamella, 3D untested. Proposal, not agreed._

Routing on image features does not reliably beat one fixed technique on lamella. The best technique does seem to stay the same
within a milling sequence, so one frame checked by a person may be a better router than any image feature.

This extends the trust switch in `2026-12-15-pillars-and-chains.md` (layer D of the overnight plan), which routes on how many
masks there are and whether they share mistakes. Here the question is whether to route on **what the image looks like**.

## Test

Eight techniques, 11 image features (bit depth, pixel size, contrast, noise, sharpness, stripes and so on), and 5 mask features in
a second version. The fixed technique and every router are chosen on four folds and scored on the fifth. Each milling sequence
counts once (42). Brackets are 95% intervals from redrawing sequences.

| Image features only | Find the corrected mask (top-1) | Rank the 3 model masks (Spearman) |
|---|---|---|
| Best fixed technique | 0.50 (image fit + short boundary) | 0.65 (agreement) |
| Router: random forest | 0.40, gain -0.11 [-0.24, +0.01] | **0.71, gain +0.06 [-0.02, +0.16]** |
| Router: 9 most similar images | 0.53, gain +0.02 [-0.09, +0.13] | 0.56, gain -0.09 [-0.22, +0.03] |
| Router: one readable rule | 0.37, gain -0.14 [-0.27, -0.02] | 0.66, gain +0.02 [-0.06, +0.09] |

- **No router has a gain clear of zero,** and none helps on both jobs. The one-rule version learns a different rule on almost every
  fold. Adding mask features does not change this.
- **One hint:** the forest on the ranking job beats the same forest given shuffled features (0.71 against 0.51 to 0.68). It is
  the best of several tries, so not a result.
- **The same answer from a second test (added 15 Dec, 22:05):** Will tried routing between *models*, region by region, on brightness,
  contrast and border distance. Brightness cut wrong pixels by about 7.5%, but gave no reliable gain on disputed pixels
  (`2026-12-15-error-conditions.md`). So image conditions say **where mistakes are likely** more clearly than **which technique to trust**.
- **"A perfect pick per image scores 0.88" is not evidence for routing.** Eight techniques failing at random would give 1.00.

## The pattern that is there: one checked frame

For the 113 images with other frames from their sequence, use whichever technique did best on **one** other frame:

| | Fixed pick | One checked frame, same sequence | Checked frame from another sequence |
|---|---|---|---|
| Find the corrected mask | 0.62 | **0.72**, gain +0.10 [+0.01, +0.21] | 0.54 |
| Rank the 3 model masks | 0.58 | 0.73, gain +0.15 [-0.03, +0.36] | 0.53 |

Only 23 sequences. The first gain comes from 6 sequences that improve and 1 that gets worse; the second has 8 better and 10
worse. Frames of one sequence are nearly identical, so this says "calibrate within a session", not "works on new samples".

**Product idea:** the expert corrects the first frame of a session, and the tool weights its techniques for the rest of it. This
uses the review step we already have and needs no trained router.

## Will's idea: recommend another segmentation method

- **On the given data we cannot name a method.** We do not know what any model is. Lamella does have stable labels (`model_1` to
  `model_3` are the same model in every image, in `key.csv`); the vesicle and placenta candidates do not even have that.
- **We can say what a source is bad at, without its name (added 15 Dec, 22:05).** Will's `workspaces/will/conditions/model_report.py`
  lists each source's weak spots by material and image condition, without the truth: "dark lamella called vacuum, correct these
  cases first". On lamella it finds 2 of the 3 true top weaknesses in its top 3. This needs masks grouped by source and at least
  three sources to compare, or an expert's corrections.
- **The user can tell us the method.** In real use they know which tool made each mask, so an optional "made with" label per source
  would let the tool build that evidence over time. The hackathon data has no such label.
- **We can compare the user's own sources.** The product's input has one folder per mask source, so "source B does better
  than A on this session" needs no method name.
- **Small gain on lamella:** choosing the Pt source from one checked frame gives Dice 0.975 against 0.955 for the best fixed source
  (gain +0.02 [+0.01, +0.04]). Lamella and vacuum are already above 0.99. Cracks are in too few images to say.
- **Tonight we will know the methods:** track 1 trains about 8 models per dataset with recipes we choose, and adds named
  ready-made ones. That can give a table of method against kind of mistake, the evidence needed for "you have breaks between
  slices, try a 3D model".
  It would hold for the methods we trained, not for every tool.

## What tonight has to show

The experiments are in track 5b of `2026-12-15-overnight-plan.md`: R1 to R6 test parts of routing, **R7 is the go / no-go test of the whole feature**, and M1 and M2
test suggesting a method. An image-feature router goes in the product only if it beats the best
fixed technique on sequences or volumes it never saw, with an interval clear of zero, and its rule can be read by a person.
Otherwise ship the trust switch, plus the one-checked-frame calibration if that holds on real-model 3D masks.

**Limits:** the saved image-fit scores learned from pixels where all four masks agree, including the corrected one. Agreement in the
ranking job was recomputed without it.
