# Overnight experiments, 15 to 16 Dec: draft plan

_2026-12-15 evening, Will with Claude. Status: **draft for Will to discuss, not agreed with the team.** Built on the
sweep results (`docs/notes/2026-12-15-{lamella,vesicle,placenta}-signal-sweep.md`) and on the call outcomes and
experiment list in `docs/notes/2026-12-15-team-call-outcomes.md`. Once agreed, it moves to `docs/notes/` and the
experiment list in the call note points to it._

**Goal for the 09:00 check-in on 16 Dec:** have enough evidence to decide what goes in each pillar, whether
single-mask mode is real, and where the accept, review and reject lines sit. Every experiment below answers one of
those three. Anything that doesn't is parked.

## What we know now (one line each)

- **Lamella:** image fit finds the proofread label (about 59%, a combination 64%). Agreement ranks the three models
  well but cannot find the proofread one (30%). 16-bit images behave differently.
- **Vesicles:** on the 5 labelled tomograms, agreement wins (0.89). Membrane thickness is the only useful physics check
  (0.43). Image fit and the CNN fail on real candidates.
- **Placenta:** on the 2 labelled volumes, Dice with the "3 or more of the others" vote wins (0.99, 0.96). Then a
  per-volume CNN. Geometry is noise.
- **Synthetic damage misleads on 3D.** It made image fit and the CNN look good, and they weren't.
- **Gap 1:** the tool must work with **one mask**, and every winner above needs several.
- **Gap 2:** everything so far *ranks* candidates within a case. Accept and reject need a score that means the same
  thing **across cases** ("this mask is about 90% right"). Nobody has measured that yet.
- **Gap 3:** the review queue and error map are the product, but whether flagged regions contain the real errors has
  only been measured on lamella patches.

## The experiments, in priority order

### E1. Can one mask be scored on its own? (decides single-mask mode)

- **What:** score each candidate *alone*, with no other candidates.
  - **Lamella:** image fit learned from the mask's own labels. Fit each class's brightness and contrast from pixels
    well inside that class (eroded a few pixels), then score how well the pixels near the boundaries fit their
    assigned class. Also boundary smoothness, which already works alone (45.5%).
  - **Vesicles and placenta:** reuse the per-mask signals already computed that don't use other candidates
    (thickness, image fit, shape). No new run.
- **Measured two ways:**
  1. **Within an image:** top-1 and Spearman, as in the sweep. Compare with the 4-candidate image fit (58.3%) to see
     what we lose without the others.
  2. **Across images (gap 2):** pool every candidate from every image, then compute the Spearman between score and
     true accuracy, plus the AUROC for "accuracy below X". This is the test of whether a single score can drive
     accept and reject.
- **Data:** lamella dev (132), 5 folds. On 3D, only a spot check on the 7 labelled volumes (60 candidates), with no
  search over settings.
- **Compute:** CPU, under an hour. **Owner:** Will (Claude).

### E2. Do the flagged regions contain the errors? (decides the error map and the queue)

- **What:** for each kind of map, rank regions by how suspicious they look, "review" the top 5, 10 and 20%, and count
  the share of all real error pixels or voxels caught. Compare with random regions as the baseline.
- **Maps to test:**
  - **disagreement:** where candidates differ, weighted by how many disagree;
  - **image-fit residual:** pixels whose label fits the image worst; this also works with one mask;
  - **boundary roughness**;
  - **3D only:** vesicles that are not closed shells or are too thin or thick; small isolated pieces; slice-to-slice
    breaks. The call note says continuity may be useful for marking regions even though it can't rank; this tests
    that.
- **Data:** lamella dev; spot check on the 7 labelled 3D volumes (allowed: scoring, no search).
- **Compute:** CPU, 1 to 2 hours, mostly the 3D volumes. **Owner:** Will (Claude). Giorgia could take the analysis of
  the results.

### E3. The smallest set of signals for lamella (Fred's idea)

- **What:** try every set of 1, 2 and 3 signals from the about 30 already scored (4,525 sets). Combine each set with
  the no-training z-score sum, which held up best on the hard fold. Pick the set inside 4 folds and score it on the
  fold left out (nested). Also drop one pillar at a time. Report top-1 per image **and per milling sequence**, since
  the per-sequence figure is about 9 points lower.
- **Why nested:** the best of 4,525 sets wins partly by luck. Only the left-out-fold score counts.
- **Lamella only** (team rule: no automated search on the labelled 3D volumes).
- **Compute:** CPU, minutes; the scores are saved already (`workspaces/will/sweep-lamella/scores.json`). **Owner:**
  Fred, if he wants it, otherwise Will (Claude).

### E4. Accept, review and reject lines (needs E1)

- **What:** on lamella dev, plot how accurate the accepted masks are against the share accepted, using the best
  score from E1 that works across images. Propose two cut-offs, for example "accept if the predicted accuracy is
  above A, reject if it is below B". Cut-offs are chosen on 4 folds and checked on the fifth.
- **Also:** a simple per-case rule for 3D, such as reject when the candidates disagree wildly or the best one still
  fails physics, as a proposal only. There is too little 3D truth to fit cut-offs.
- **Compute:** minutes, after E1. **Owner:** Will (Claude); Giorgia could check it.

### E5. Is the damage benchmark worth keeping at all? (cheap check)

- **What:** on lamella, where real model errors and the answers exist, damage the proofread labels the same way we
  damaged 3D masks. Score the signals on the damaged copies and on the real candidates, then compare the two
  rankings of the signals.
- **Why:** on 3D the benchmark ranked signals differently from reality. If it does the same on lamella, we drop it
  from the method and say so in the write-up. If it agrees, it stays as a test bench. This replaces "train on damaged
  data" from the call list, which our 3D results already answer: it did not transfer.
- **Compute:** CPU, about 1 hour. **Owner:** Will (Claude).

## Parked (not tonight)

- **Vision model on disputed lamella patches.** It costs paid API credits, so it needs the team's OK, and it is low
  priority on the call list.
- **Combining the best region of each candidate into one mask.** An extra, not in the brief.
- **More CNN work.** It fails on real 3D candidates, and the team wants readable scores.
- **GPU.** Nothing above needs it. The heavy lifting is already done, and tonight's jobs are CPU-light. If someone has
  a GPU idea that answers one of the three questions, it can run in parallel.

## How it runs

- **Order:** E1 and E3 first (fast), then E2 and E5 in parallel, then E4 once E1 is in.
- **Guardrails:**
  - the lamella holdout (37 images) is never loaded;
  - 3D labelled volumes are for spot checks only, with no search over settings;
  - every heavy job runs under `safe-run` with a cap, and the caps add up to less than free memory;
  - results are cached per case, so a killed job resumes;
  - logs are not committed while their job is running.
- **Outputs:** one results file per experiment in `workspaces/will/overnight/`, and one note per finished experiment
  in `docs/notes/`, pushed as each one finishes. A summary table goes on top of this file by about 08:30 for the
  09:00 check-in.

## For the two of us to settle first

1. Is gap 2 (a score that means the same across cases) as central as I think? If the hidden lamella test only asks
   "pick the proofread one", E1's second measure matters less for the competition, but it still matters for the
   product.
2. Should Fred and Giorgia get E3 and the analysis of E2 and E4, or do we run everything and they review in the
   morning?
3. Which goal does the lamella ranking aim at: find the proofread label, or the most accurate mask? This is an open
   question for the organisers. E1 and E3 can report both.
