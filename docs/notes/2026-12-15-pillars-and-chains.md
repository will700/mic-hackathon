# Pillars report, chains do the work: how techniques combine

_2026-12-15, Will with Claude. Source: Will's question on 15 Dec ("are three pillars too restrictive, should we chain
features?"), checked against the sweep results. Status: proposal, not agreed. Track 5 of
`2026-12-15-overnight-plan.md` tests it._

**Audit, 15 Dec 22:00 (Will with Claude):** "A combination reaches 64%" is not better than one signal: +3.8 points [−9, +18], all of it in 19 16-bit images from 6 sequences. Details: `2026-12-15-findings-audit.md`.

Keep the three pillars (image fit, physics, disagreement) as what the tool *shows*, but let techniques feed each other
across pillars. Design each chain for a reason; don't let a model search free-form mixes.

## Why the pillars should not be walls

Our best techniques already cross pillars:

| Technique | Chain | Result |
|---|---|---|
| Lamella image fit | disagreement (the pixels all candidates agree on) teaches image fit what each class looks like, then image fit judges the disputed pixels | 58% top-1 (chance 25%) |
| Lamella image fit + short boundary | the above, plus a physics penalty on boundary length | 61% |
| Placenta voxel classifier / per-volume CNN | the majority vote trains an image model, which then judges each mask | 0.76 / 0.84 mean rank correlation on the 2 labelled volumes, best that is not a vote |

Source numbers: `2026-12-15-lamella-signal-sweep.md`, `2026-12-15-placenta-signal-sweep.md`.

## Why the chains should be designed, not searched

Free mixes of many techniques overfit on the few labelled cases we have:

- Lamella: logistic regression on all 32 signals reaches 64% overall but 8 to 15% on one of the 5 folds; a no-training
  sum of two signals holds 54% there (lamella sweep note).
- Vesicles: the mix of all signals (0.88) is no better than agreement alone (0.89) (vesicle sweep note).
- Placenta: the mix chosen on fake damage (0.63) is worse than its best member (0.98 for the loose vote) (placenta sweep note).
- Spotting bad lamella masks: adding image fit to agreement and physics gains nothing (`workspaces/yoel/pillar-combos/`).

## The proposal

1. **A chain is a technique.** It has a plain reason an expert can check, for example "learn what tissue looks like
   where the masks agree, then judge where they disagree". It is tested against its best single member and kept only
   if it beats it by more than the noise ("Simple first" in `2026-12-15-deliverable-hld-proposal.md`).
2. **It reports under the pillar whose question it answers.** The output stays three readable scores, each with a
   reason and an error map. The lamella image fit above is an image-fit technique, even though it uses the other masks.
3. **One chain decides which pillar to trust.** It looks at how many masks there are and whether they share mistakes.
   Several masks with scattered mistakes (our 3D candidates): disagreement leads. Shared mistakes (lamella models) or
   only one mask: image fit and physics lead. This is the split we measured between lamella and 3D, and it is why
   `2026-12-15-3d-agreement-as-stand-in.md` matters.
4. **The final combiner stays small** and is chosen by leave-one-dataset-out (track 5).

## Chains worth testing tonight

- Disagreement finds where to look; image fit judges each disputed patch (already in track 2 as W8).
- Image fit learned from agreed pixels, for one mask: learn from the mask's own interior, judge its border.
- A vesicle the mask leaves out, confirmed by the dark-sheet membrane detector (physics + image fit).
- The trust switch in point 3, measured as "does choosing the pillar per case beat any fixed pillar?".

## Addition, 15 Dec evening (Will with Claude)

The sweeps split on the situation, not the pillar: several masks with scattered mistakes (3D) means agreement wins; shared mistakes or one mask (lamella, a user's single mask) means image fit and physics. So the trust switch in point 3 should be the tool's **first** step (count masks, merge near-copies, estimate whether they share mistakes), with the three pillars kept as the labels each score is shown under. Two standard methods fill the routes and were missing from the adopted plan: reverse classification accuracy for one mask (lamella) and Dawid–Skene for several. Both are now in tracks 2 and 5 of `2026-12-15-overnight-plan.md`. Caveat: the 3D result rests on 7 labelled volumes whose candidates may be damaged copies of the truth, which is one more reason to measure "do they share mistakes?" rather than assume it.

## Are three pillars the right structure? (added 15 Dec, 22:10, Yoel with Claude)

_Proposal, not agreed. Source: Yoel's question, the notes linked below, and a new check, `workspaces/yoel/pillar-combos/pillar_similarity.py`._

**As labels that explain a score, yes. As the way the score is calculated, probably not.**

- **Different jobs need different techniques.** On lamella, image fit is best at finding the corrected mask, but adds nothing to agreement and physics for
  spotting a bad one (`workspaces/yoel/pillar-combos/README.md`). One weight per pillar cannot serve both jobs.
- **They are not independent.** Our best image fit learns from the other masks, and one of the thickness checks compares with them
  (`2026-12-15-findings-audit.md`).
- **The groups are only partly real (new check, 132 lamella dev images, 3 model masks, sequences counted once).** Likeness runs from -1 to 1:
  how often two techniques put two masks in the same order, minus how often in opposite order.

  | Pair of techniques | Likeness |
  |---|---|
  | Physics with physics | 0.26 |
  | Physics with disagreement | 0.25 |
  | Image fit that needs other masks, with itself (4 near-relatives) | 0.67 |
  | Image fit that needs other masks, with image fit on one mask | 0.15 |

  Overall the same pillar is 0.12 more alike than different pillars; random groups do that well in 1.7% of shuffles. Most of it comes from the four related
  brightness fits. "Image fit" is really two things, split by whether it needs other masks.
- **One pillar vanishes in the commonest case.** Most users have one mask, so there is no disagreement.
- **Something is missing: can this image be judged at all?** Darkness marks 36% of the pixels that all three lamella models get wrong, against 20% by luck
  (`2026-12-15-error-conditions.md`). It is not evidence for or against a mask. It says how far to trust the rest.

**Suggested structure:**

1. **Situation:** how many masks, do they share mistakes, is the image good enough?
2. **Recipe:** a small set of techniques for each job (pick the best, spot a bad one, mark where), chosen by the situation. A judge router would live here.
3. **Answer:** score, error map and verdict, explained under the same three headings, plus a line on image problems.

This keeps the screen, the mock-up and the judge's interface (`shared/interface/judgement.py`) as they are. Test A1 in track 5b of
`2026-12-15-overnight-plan.md` compares it with pillars, a flat average and random groups. Limits: one dataset, one kind of likeness, and only one
disagreement technique in the check.

## Open

- **All four:** agree this as the design? If so, record it in `docs/decisions.md`.
- **Fred:** the literature review is the place to find chains other fields already use.
