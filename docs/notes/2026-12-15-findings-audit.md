# Audit of every finding so far: what holds, what is overstated, what is wrong

_2026-12-15, 22:00 UK, Will with Claude. Source: four independent audits (lamella, vesicles, placenta, facts and
consistency), each re-deriving the numbers from the raw data, the saved tables and the code. The main claims were then
re-checked by hand. Nothing touched the lamella holdout. Audit scripts are not committed; the method for each check is
given below. Status: done. The affected notes carry a dated line pointing here._

**Almost every number is reproduced exactly; what is wrong is what several of them are taken to mean.** On all three
datasets the headline "wins" are smaller, noisier or more circular than written. The 3D wins in particular hold only
for the organisers' damage generator, not for real model output. Three flaws in the overnight plan are fixed in the plan
itself.

## Most important, in order

1. **The 3D candidates are a fixed damage design, so agreement wins by construction.**
   - **Vesicles:** every tomogram has the same 8 candidates:
     - two remove-only (precision 1.00);
     - two add-only (recall 1.00);
     - two "large chunks removed";
     - two speckle;
     - each type at a mild level (true Dice 0.85 to 0.90) and a severe level (0.79 to 0.85), with the mild one's errors
       nested inside the severe one's.
   - Checked on `workspaces/will/sweep-vesicles/results/gt_rows.csv` and the raw TIFFs. The same pattern holds in 46 of
     the 47 tomograms.
   - Agreement separates mild from severe perfectly (AUROC 1.00 in all 5 labelled tomograms). Within one level its
     Spearman is only 0.54, and perfect level separation with a random order inside each level would already give about
     0.76.
   - **So the vesicle 0.89 mostly measures "mild or severe" in this generator.**
   - **Placenta:** 6 of 10 candidates are strict subsets of the truth (precision exactly 1.000), so a low-threshold vote
     rebuilds the truth.
   - Neither says anything about real model output, which shares its mistakes. On lamella, the only real model output we
     have, the vote is beaten by the best single model (`2026-12-15-3d-agreement-as-stand-in.md`).
2. **The lamella image-fit headline leans on one cluster that moved from holdout to dev after it had been seen.**
   - Cluster c03 (15 near-identical frames) scores 15 of 15 for both `energy_l1` and `fit_intensity3`.
   - | | All dev | Without c03 | Counting each sequence once |
     |---|---|---|---|
     | `energy_l1` | 60.6% | 55.6% | 50.0% |
     | `fit_intensity3` | 58.3% | 53.0% | 48.8% |
   - Cluster-bootstrap 95% intervals are [43, 75] and [41, 73], not the ±4 points (one standard error) the sweep note
     quotes, which treats near-identical frames as independent.
   - The texture note's 64.5% on all 169 images against 58.3% on the 132 dev images implies about 32 of 37 (86%) on the
     current holdout. **The holdout is not blind for image fit.** A final holdout check of image fit, or the "guarantee
     on Accept" checked once on the holdout, would not be a clean test.
3. **"A combination reaches 64%" is not better than one signal.**
   - Reproduced at 64.4%. On the 113 8-bit images it scores 59.3%, below `energy_l1` alone (65.5%).
   - All the gain is in 16-bit: 18 of 19, from 6 sequences, 15 of the images from two (c20, c26).
   - The difference from `energy_l1` is +3.8 points, 95% interval [−9, +18].
   - A rule with no training (image fit on 8-bit, boundary smoothness on 16-bit) scores the same 64.4%.
   - `meta_results.json` is also stale: rerun on the current `scores.json` (38 signals), it gives 62.9%.
4. **The lamella repair numbers (vote 17.5%, judge 40.9%, oracle 8.6% error on disputed pixels) all contain the
   truth.**
   - The pixel vote counts the proofread label as one of 4 voters (`lamella_patches.py:121`).
   - The disputed pixels and oracle patches are cut using the proofread label.
   - With the three models only, the vote errs on 27.2% of disputed pixels against 29.8% for model_1: a gain of 2.6
     points, not 12.
   - 8.1% of disputed pixels are wrong in all three models, and no repair from the three can fix them.
   - "Repair headroom to 8.6%" is not supported.
5. **The placenta "3 or more of the others" vote threshold was picked with the truth in view.**
   - Leave-one-out Spearman with true Dice at each threshold:

     | Threshold | WL011 | WL019 |
     |---|---|---|
     | ≥1 | 0.90 | 0.57 |
     | ≥2 | 0.90 | 0.71 |
     | ≥3 | 0.99 | 0.96 |
     | ≥4 | 0.93 | 0.77 |
     | ≥5 | 0.76 | 0.56 |

   - Only ≥3 picks the best in both volumes. It was set after the first-look note had scored WL011 against its truth,
     and the reason in `make_sets.py` points to a `RESULTS.md` that was never committed.
   - With about 37 signals tried, one picking the best in 2 of 2 by luck has odds of about 1 in 3.
   - The same "3 or more" and "4 of 8" levels are reused as the stand-in truth for track 1.
6. **The overnight plan had three flaws, now fixed in the plan** (`2026-12-15-overnight-plan.md`, "Corrections from the
   audit"):
   - **Track 1 was circular for the disagreement pillar.** New masks are scored against the vote of the given
     candidates, so a disagreement technique fed those same candidates scores against its own target.
   - **It contradicted the ledger on the lamella holdout:** "open the lamella holdout once, at the end" against "no
     lamella holdout". An unattended run could have opened it.
   - **It checked the held-back part "a few times", keeping or reverting each time.** Choosing between versions on
     repeated looks turns it into a validation set.

## Per dataset

### Lamella (`2026-12-15-lamella-signal-sweep.md`, `-per-material.md`, `-disagreement-patches.md`)

- **Confirmed exactly:**
  - all 38 single-signal rows (top-1, rank, rho, 8-bit and 16-bit, folds) from `scores.json` and `key.csv`;
  - the first-numbers statistics;
  - the harsh-yardstick numbers (median 99.74%, 0.18%, 27 of 132);
  - the split (132/37 images, 42/15 clusters, 113/19 and 28/9 by bit depth; no overlap; folds grouped by cluster);
  - Yoel's nested subset search (60.6% by sequence, 66.7% without nesting);
  - the guarantee bounds (5.3% with 42 cases, 9.9% with 22, 14% with 15).
- **No leakage found in the signals.** None reads the key, slot letters or the holdout. Candidates are shuffled per
  image. Roles do not differ in metadata, dtype or values. The nearest dev and holdout thumbnails correlate at 0.840,
  under the 0.85 cut, and are visibly different lamellae.
- **Monte Carlo noise is as big as the gaps we report.**
  - `signals._gauss_fit` shares a mutable default random generator, so scores depend on worker call order.
  - Over six seeds, `energy_l1` scores 57.6 to 61.4% and `fit_intensity3` 59.1 to 60.6%.
  - "The boundary penalty helps a little" (60.6 against 58.3) is within that noise, and λ = 1 was picked from five
    values.
- **Agreement is at chance per sequence:** 33.3% per image, 24.3% counting each sequence once. The techniques note and
  the Learn tab say "29 to 34% against 25%" without this.
- **Per-material, "one mask alone finds the worst mask in 78% / 90%" is overstated.**
  - The hit rate ranks the three masks of one image, so it needs at least two masks.
  - The edge grade blames model_2 in 88 of 129 images, close to the base rate. When the worst mask is not model_2,
    lamella hits fall to 57% (n = 44).
  - On the 39 large failures, edges get 31; always blaming model_3 gets 35.
  - Vacuum is 89% in `results.md`, 90% in the note.
- **The physics checks' "one-mask AUROC 0.89" mostly measures how hard the image is.** Giving every mask its image's
  mean score keeps most of the AUROC (0.84 against 0.88 for pieces). The within-image part alone is 0.66 to 0.72.
- **The disagreement-patches note is on the old 117 images.** Rerun on 132: model_1 29.8%, vote 17.7%, judge 40.6%,
  oracle 8.7%. The per-image pick falls to 20.5%, below chance, against 27.4% reported. The "random order" queue is a
  single random draw.
- **Duplicate signals:**
  - `even_grey` and `otsu_like` are the same signal;
  - so are `agree_pixels` and `plurality_support`;
  - `neg_lamella_pieces` ties in 118 of 132 images, and the ties are broken by slot position.

### Vesicles (`2026-12-15-vesicle-signal-sweep.md`, `-vesicle-first-numbers.md`)

- **Agreement variants are tied** (bootstrap over tomograms, 95%):

  | Signal | Mean Spearman | Interval |
  |---|---|---|
  | Median Dice | 0.89 | 0.82 to 0.95 |
  | Soft vote | 0.85 | 0.71 to 0.97 |
  | Mean Dice | 0.82 | 0.70 to 0.93 |

  The paired tests give p = 0.44 and 0.25. The soft vote has the better top-1 (3 of 5 against 2 of 5). Agreement
  against thickness is clearly separated: higher in all 5 tomograms.
- **Membrane thickness is two signals, and the 0.43 is not a one-mask number.**
  - `shape_thickness_dev` compares with the median of the 8 candidates, so it is a consensus signal. It is the 0.52 on
    the unlabelled tomograms.
  - The true one-mask signal is `shape_thickness_cv`: 0.44, interval 0.31 to 0.52.
  - It mostly detects damage type: level AUROC 0.69, within-level Spearman 0.34.
  - Other "non-agreement" signals also use the candidates: the CNN's missed-voxel region is their union, and
    `img_sheet_*` and `img_logreg_ll` use it too.
- **The synthetic benchmark's agreement score (0.99) is circular.** The stand-in truth is built from the same 8
  candidates that agreement compares against (`pseudo.py`). The "robustness" check (a 5-of-8 vote) uses the same
  candidates again, so it is not independent.
- **The CNN:**
  - 0.34 on the real candidates is real;
  - its held-out protocol is clean (trained on the 42 unlabelled tomograms, folds grouped by tomogram);
  - the type-held-out table reproduces exactly, but each per-type number is a Spearman over 5 masks.
- **The logs are empty.** `ves-gt.log`, `ves-cnn.log`, `ves-cnnho.log` and `ves-bench.log` are empty. The numbers live
  only in `results/*.csv`, which do match the note.
- **Wording:**
  - "Slice-to-slice checks are reversed" is not quite right: `z_slice_dice` is +0.07.
  - Ring closure and roundness differ between `-vesicle-first-numbers.md` (+0.42, +0.34) and the sweep (0.10, 0.11),
    with different definitions and no reconciliation.

### Placenta (`2026-12-15-placenta-signal-sweep.md`, `-placenta-first-look.md`)

- **Confirmed:**
  - 10 candidates per volume;
  - truth fraction 84.6% and 85.7%;
  - true Dice 0.727 to 0.912 and 0.819 to 0.936;
  - exactly 4 byte-identical pairs (WL011 035 = 073, WL019 017 = 030, WL010 009 = 152 and 081 = 087), none others above
    Dice 0.99;
  - every number in the sweep's truth table against `pla-gt.log`;
  - no leakage (the truth is used only to score).
- **STAPLE 0.35 to 0.55 is right, not a bug.** An independent EM gives 0.549 and 0.354. The truth is 85% foreground and
  most candidates only remove tissue, so STAPLE gives remove-only candidates specificities of 0.53 to 0.76, although
  their true precision is 1.00. It rewards conservative masks.
- **"Then a per-volume CNN" is not supported.**
  - Retrained with 6 seeds at 256³: WL011 0.50 to 0.96, WL019 0.66 to 0.82.
  - The logged seed's own rerun gives 0.96 at rank 1, against 0.89 at rank 3 in the log.
  - One run cannot separate it from median Dice (0.84).
- **The Results tab mislabels it.** "The majority vote trains a small image model … 0.84" is `cnn_softdice`, which
  trains on a random candidate per patch. The majority-trained model, `clf_maj_softdice`, averages 0.76. "Mean
  agreement 0.78" matches no logged signal; `mean_dice` is 0.756. Both are fixed in `results.js`.
- **"Synthetic damage overrates non-agreement signals on 3D" is wrong for placenta.**
  - The biggest falls from benchmark to real are agreement signals: STAPLE 0.98 → 0.45, majority 0.97 → 0.72,
    composite 0.97 → 0.63.
  - The CNN barely moves (0.89 → 0.85). Image fit does collapse (0.78 → 0.15).
- **The vote holds without the duplicates.** With exact copies collapsed, "3 or more" still picks the best in both
  volumes (0.939 and 0.988), and so does every threshold from 1 to 4. With each candidate's near-twin left out (Dice
  0.86 to 0.98 pairs, 4 or 5 per volume), median Dice falls to 0.84 and 0.59 while the vote holds.
- **With n = 10, intervals are wide** (95% Fisher-z):
  - vote3: 0.95 to 1.00 (WL011) and 0.85 to 0.99 (WL019);
  - CNN: 0.60 to 0.97 and 0.34 to 0.95;
  - STAPLE: −0.12 to 0.88 and −0.40 to 0.81.

  A random pick of the best in both volumes has p = 0.01. The best candidate wins by only 0.018 and 0.031 Dice.
- **Possible blind spot `[?]`:** in WL006, eight masks agree on about 1% tissue and two mark 86 to 89%, close to the
  85% of both labelled volumes. If tissue fraction is similar across volumes, the vote is confidently wrong there.
- **Minor:** `geom_outlier` does pick the best in WL019 (Spearman 0.54); the note's "no" is wrong there.

### Facts, references and consistency

- **Confirmed against data and sources:**
  - lamella: 169 images, all 1024×1536, uint8 (141) or uint16 (28), 4 labels each, one of each role per image;
  - vesicles: 47 tomograms × exactly 8 candidates;
  - placenta: 20 volumes × exactly 10 candidates, 512³;
  - md5 sums of the zips;
  - the board text and track counts;
  - Zenodo 24786597, 24830753 and 24831145 (licences and sizes);
  - the event site (submission deadline 11:59 pm EST, so 04:59 UK, not 05:00);
  - the split file;
  - the bench chance level (25.0%, 2.50).
- **One misattributed reference** in `2026-12-15-label-free-evaluation-techniques.md`: "disagreement predicts error" is
  Jiang et al. 2022 ("Assessing generalization of SGD via disagreement"), not Baek et al. 2022 (arXiv 2206.13089,
  "Agreement-on-the-line"). Several smaller wording points (SegAE's "CT and MRI", Robinson 2018's 0.03 being a mean
  absolute error) are minor. Every other reference is real and correctly described.
- **Stale or inconsistent:**
  - the "117 dev / 52 holdout" docstrings in `harness.py`, `run_sweep.py` and `lamella_patches.py` (behaviour is fine,
    they read the split file);
  - 64.5% still quoted as the bar in `shared/bench/README.md` and `workspaces/will/README.md` (it was on all 169,
    including holdout; 58.3% on dev);
  - status lines in the brief and placenta first-look notes;
  - membrane thickness given as 0.42, 0.43 or 0.42 to 0.44 in different places;
  - the brief note's "up to 8 / up to 10" candidates (it is exactly 8 and exactly 10).
- **Outside data may overlap ours `[?]`:** Zenodo 24830753 is derived from Glynn et al. 2025 (mouse hippocampus).
  Nobody has checked whether SynapseNet or MemBrain-seg data or weights include those tomograms. The overnight plan
  requires the check. It must happen before any outside-model result is believed.
- **`shared/interface/judgement.py`** accepts contradictory verdicts (`cautious: accept, balanced: reject`). A pillar
  with no `reason` raises a `KeyError` instead of the promised plain-words error. (Yoel's file; open question for Yoel.)
- **Memory safety gaps:**
  - `shared/overnight/launch` reserves room only for its own `on-*` jobs, not for team-run or other sessions' safe-run
    jobs;
  - the watchdog kills the largest process, not the largest job, so with worker pools it can kill one worker and leave
    a pool hung.

## What this changes for the 09:00 check-in

- Present 3D agreement as "best on the organisers' candidates, which are damaged copies of the truth". Track 1 (real
  model masks) is the real test. Don't put 0.89 or 0.99 on a slide without that sentence.
- Report lamella image fit as about 50% counting each sequence once (interval roughly 40 to 75%), and drop "a
  combination reaches 64%" unless the 8-bit / 16-bit switch is the thing presented.
- Repair: the honest number is a 2.6-point gain from a three-model vote. It is not a lead without a better judge.
- The lamella holdout is no longer a clean test for image fit. The team should decide whether it still serves as one.
- Fix the random generator in `signals._gauss_fit` before any further lamella comparisons, and report seed spread.
