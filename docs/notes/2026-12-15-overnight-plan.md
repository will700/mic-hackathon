# Overnight experiments, 15 to 16 Dec

_2026-12-15 evening, Yoel with Claude, revising Will's draft (`workspaces/will/overnight-plan.md`). Status: **Yoel's
version, waiting for Will's OK before the run starts.** Numbers in brackets such as (W2) are item numbers in Will's
draft, which has the longer description of each technique._

Tonight we fix how lamella is scored, then spend most of the time on judging a single vesicle or placenta mask, which
nothing does well yet.

**Goal for 09:00 on 16 Dec:** know which one or two rules go in each pillar for each dataset, with numbers.

## What we know now

| | Lamella | Vesicles | Placenta |
|---|---|---|---|
| **Several masks** | agreement spots bad masks (AUROC 0.93) [1] | agreement ranks them (Spearman 0.89) [2] | a "3 or more of the others" vote ranks them (0.99, 0.96) [3] |
| **One mask** | physics spots bad masks (AUROC 0.89) [1] | weak: membrane thickness (0.43) [2] | nothing holds up on both labelled volumes [3] |
| **Finds the human-corrected mask** | image fit, 58 to 61% [4] | not a task here | not a task here |
| **Marks the bad regions** | only disagreement tried, in one form [5] | untested | untested |

Sources: [1] `workspaces/yoel/pillar-combos/README.md`, [2] `2026-12-15-vesicle-signal-sweep.md`,
[3] `2026-12-15-placenta-signal-sweep.md`, [4] `2026-12-15-lamella-signal-sweep.md`,
[5] `2026-12-15-lamella-disagreement-patches.md`.

## Scoring rules

Every technique goes through one shared script and gets the same numbers:

1. **Ranks the masks of one case:** top-1 and Spearman.
2. **Spots a bad mask across cases:** pool all cases, then Spearman with true quality, and on lamella the AUROC for the
   worst quarter.
3. **Needs one mask or several.**
4. **Finds the errors:** share of wrong pixels caught when reviewing the 5, 10 and 20% most suspicious pixels. Compare
   with random pixels and with random pixels *near a mask border*. Most errors sit at borders, so beating plain random
   proves little.

Five rules keep the numbers honest:

- **The human-corrected lamella mask is not a candidate,** except when the test is finding it. It is the truth, so
  leaving it in inflates agreement, and a disagreement map then cannot miss an error.
- **Finding the corrected mask and spotting a bad mask are reported separately.** Different pillars win them.
- **Every error map reports its blind share:** wrong pixels where all candidates agree. On lamella this is 13 to 27% of
  a model's errors [4].
- **Lamella results count each milling sequence once as well as each image.** Image fit falls from 58% to 49% that way.
- **3D techniques are fixed before scoring:** at most three new ones per dataset, with the expected direction written
  down (table below). With 7 labelled volumes, the best of 16 could win by luck.

Data: lamella dev only, never the holdout. The 7 labelled 3D volumes are for a spot check, with no search over settings.
Damaged copies are not used to choose techniques.

## What to run, in order

**A. Baseline scorecard.** Run the saved techniques through the fixed scoring script. Merge near-duplicates first:
perimeter with layout, specks with pieces, and the two brightness fits. Drop identical placenta files.

**B and C. Judging one 3D mask. Most of the night goes here.**

| Dataset | Technique | In one sentence | Expected direction |
|---|---|---|---|
| Vesicles | Membrane profile (W2) | Do the mask's edges sit on the edges of the dark membrane band in the image? | closer is better |
| Vesicles | Missed vesicles (W12) | Are there dark closed rings of vesicle size that the mask leaves out? | fewer is better |
| Vesicles | Slice artefacts (W11) | Is the border much rougher between slices than within a slice? | less rough is better |
| Placenta | Self-fit (W1) | Does the border look like the side it was put on, judging by the mask's own inside and outside? | better fit is better |
| Placenta | Slice artefacts (W11) | Same as for vesicles | less rough is better |

For self-fit, run plain brightness and contrast first. Will's trained voxel classifier stays only if it clearly beats that.

Check the settings by eye on unlabelled volumes before scoring on the labelled ones.

**D. Error maps, all three datasets (W5, W9).** Score four maps: where the candidates disagree, breaks between slices
(3D only), small loose pieces, and rough borders. On vesicles, also flag single vesicles with an odd thickness or
diameter. Breaks between slices failed at ranking whole masks, but nobody has tested them for marking regions, and the
team asked for this on the call.

**E. One agreement rule for all datasets? (W7).** Compare two rules fixed in advance: median overlap with the other
masks, and overlap with a "one third or more of the others" vote. On placenta that vote is the rule that already won,
so vesicles are the real test. The vote does not apply to lamella, where only two other model masks remain.

**F. Which cases are hard? (W13, W14).** Test whether the spread between candidates, or curtaining and low contrast in
the image, predicts how good the best mask is. Lamella first, then a spot check on 3D.

**G. Combinations, rerun tonight whenever a lamella technique finishes.** Nested search over sets of 1 to 3, plus
dropping one pillar at a time. So far no set beats the best single technique at finding the corrected mask, and adding
physics to agreement barely helps at spotting bad ones (0.94 against 0.93).
- Finding the corrected mask: Fred, `workspaces/fred/smallest-set/`.
- Spotting a bad mask: `workspaces/yoel/pillar-combos/combos.py`, with the new technique added.
- On 3D there is no search. Score one fixed sum: agreement plus the membrane profile (vesicles) or self-fit (placenta).

**H. Only if time is left, all on lamella unless stated:**
- Reverse classification (W10), with reference images from *other* milling sequences only. The most similar images are
  near-identical frames, so their corrected masks almost give the answer away.
- Quality predictor (W16), trained on model masks only. Otherwise a quarter of its targets are exactly 100%.
- Slab rules (W4), agreement weighted by image fit (W8), Dawid-Skene (W15), 16-bit images (W3), placenta smoothness (W6).
- Self-fit on lamella (W1), only with new features. With brightness and contrast it was at chance [4].

**Not tonight:** the vision model on patches, more CNN work, training on damaged masks, merging candidates into one mask,
and a "was this edited by a human?" detector.

## Running it

- Push each technique with its numbers as soon as it finishes, so a half-done night still leaves a usable table.
- Heavy jobs go under `workspaces/will/tools/safe-run`. Cache results per case.
- Put a summary table at the top of this note by 08:30.

## What we decide at 09:00

- **Rules per pillar.** Keep the fewest that work, using the suggested test under "Simple first" in
  `2026-12-15-deliverable-hld-proposal.md`. Start from the best per dataset, then see which can be shared.
- **One-mask mode on 3D.** If B and C fail, the tool shows flags for a single 3D mask and no score, and we say so.
- **Accept, review and reject lines.** They can be fitted on lamella only. The labelled vesicle masks all score
  between 0.79 and 0.90 Dice, so there are no clearly bad ones to set a line with.

## Open

- **Will:** OK to run this version? If so, please replace your draft with a link here.
- **All four:** who runs the Valency literature review behind the rules we keep?
- **Organisers:** should the lamella ranking find the corrected mask or the most accurate one? We report both.
