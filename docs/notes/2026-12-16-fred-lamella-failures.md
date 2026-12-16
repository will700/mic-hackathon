# Lamella: where the judge does not pick the proofread mask, and fixes that did and did not work

2026-12-16, Fred. Source: runs on Fred's laptop, code in `workspaces/fred/failures/` and `workspaces/fred/standalone/`. Status: ongoing; tagging the failures comes next.

None of today's new lamella border ideas beat judge version 5 or v6; Fred's verified wins that carry into the judges are listed in the summary table below.

## Fred's verified contributions for optimising the judges (tracker)

_Labelled as Fred's work so Will and Yoel can track what to keep or fold into Judge v6 and `shared/app/`._

| Fred's contribution | What it does / what it found | Evidence | Status in judges |
|---|---|---|---|
| **1. Fred's one-piece lamella rule** | Masks with >0.1% of lamella outside its biggest piece go last | +5.6 to +6.8 pts/seq, 0 broken (`standalone/shape_rules.py`, Will E24) | **In Judge v5, Judge v6, and `judge100`** (81.8% -> 84.8%) |
| **2. Fred's 2–5 mask 3D rule** | Use reference model / average rank instead of agreement when a volume has only 2–5 masks | 5 labelled vols (`fewer-masks/fred_3d_v6_smallsets.py`, k=3: 0.541 -> 0.640); confirmed on 58 vols in Will **E36** | **E41: yes for 3 to 5 masks** (average of the reference's rank and the median-overlap rank). In `workspaces/will/dayrun/reference/judge_v6_fixes.py`; end-to-end check E53 running (16 Dec, 20:45); not in the app yet |
| **3. Fred's weightless 1-mask error-map check (E42)** | Exposed Judge v6's weightless fallback catching only 23% of wrong pixels at 10% area (Fred step map 85%; plain border band 86%) | Will **E42** (`workspaces/will/dayrun/e42/report_e42.md`) | **Recommended for Judge v6:** swap weightless `fit_self` fallback to plain border band (+63 pts) |
| **4. Fred's stray-crack discovery** | Found v5's accidental `-1e9` crack penalty on `<20` unanimously agreed crack px | `failures/lines/why_0121.py` | Named as a reason in **Judge v5**; led to supermajority (`>= 3/4`) crack fix in **Judge v6** |
| **5. Fred's look/check half split & overfitting audits** | Kept lamella rule-building honest (`failures/split.csv`); caught in-sample 96.6% v6 error map & 2.5D E22 gap | `docs/notes/2026-12-16-overfitting-audit-recent-models.md` | Used to validate **Judge v6**; triggered `yoel-one-mask-folds.req` and `ws_ref_25d_staple.py` fixes |

## Read this first: these numbers use Fred's own split

Fred divided the 132 dev images again, by whole milling sequence (`workspaces/fred/failures/split.csv`). **Do not compare look or check numbers with
team numbers on all 132 dev images.** The 37 locked holdout images are not used anywhere here.

| Part | Images | Sequences | Use | Version 5: images right | Version 5: per sequence |
|---|---|---|---|---|---|
| look | 65 | 21 | open, tag, find ideas | 58% (38) | 48% |
| check | 67 | 21 | only scored, to test an idea | 60% (40) | 52% |

- The halves were drawn until they matched on images, 16 bit sequences and version 5's failures, so version 5 scoring alike on both proves nothing.
- "Per sequence" counts each milling sequence once. On one half, a single sequence can move it from 48% to 53%, so a smaller gain may be luck.
- The check half is a clean test only for ideas found after 16 December: version 5 and the one piece rule came from work on all 132 images, and both
  are already scored on it. Of the new ideas below, **only the enclosed-islands rule ($\ge 50$ px)** was scored on the check half (single locked run, 16 Dec evening).

## Results

| Idea | Base | Versions tried | Best result | Compare with | Verdict |
|---|---|---|---|---|---|
| One piece first, then image fit, over 20 random samplings | all 132 dev | 1 | better at every seed, +5.1 to +6.2 points per sequence | 50% per sequence | holds; agrees with Will's E24 |
| Physical rules only, no image (rank sum of six) | all 132 dev | 1 main, 243 settings for a second | 40% per image, 38% per sequence | image fit 61%, 50% | no |
| Borders follow image lines: strength, direction, Fourier, edges blurred by 1 to 8 px | look, n = 65 | 31 | 23 images; another version 33% per sequence | 38 images, 48% | no |
| Sides carry on in a straight line where the edge is faint | look, n = 65 | 8 | 22 images, 29% per sequence | 38 images, 48% | no |
| Faint Pt sides count less in version 5 | look, n = 65 | 4 | 37 images, 48% per sequence | 38 images, 48% | no |
| Every disputed place counts by how visible its edge is | look, n = 65 | 1 (+ Will E43 on v6) | v5 + 1pc: 42 imgs, 51% (5 seeds 50.4%); **v6 (Will E43): 55.4% img, 50.8% seq** | v5 + 1pc 49%; **v6 60.9% seq** | **no, dropped** (hurts v6 by -10.1 pts, fixes 2 / breaks 10) |
| No single pixel can cost more than 10, 5 or 3 points | look, n = 65 | 3 | 27 images, 26% per sequence | 38 images, 48% | no, much worse |
| Disputed strips thinner than 3 px do not count | look, n = 65 | 1 | 16 images, 17% per sequence | 38 images, 48% | no, much worse |
| No stray enclosed islands ($\ge 50$ px, allowing `vacuum` in `Pt`), stacked with one piece | look (65) -> **locked check (67)** | 6 on look; **1 locked on check** | look: v5 53.7%, v6 **71.1%** (+10.2 pts); **check: v5 62.9% (0.0), v6 53.8% (-6.0 pts)** | check: v5 62.9%, v6 59.8% | **no** (failed check half; 7/67 check proofread masks have real enclosed patches) |
| Sharper blur ($\sigma=1,3$), covariance floor ($0.05I$), vertical curtaining lines | look, n = 65 | 5 (5 seeds) | curtaining +1.4 pts (50.3%); sharper 40.8% (-8.1); floor 39.5% (-9.4) | 39.2 images, 48.9% | **no** (worse or unproven noise) |
| Fred's idea: each border sits on the brightness ramp (offset along the border's normal to the steepest brightness change, near disputed places; `failures/lines/ramp_test.py`, scores in `ramp_scores_look.csv`) | look, n = 65 | 7 listed before scoring (R 5 / 10 px, mean / median / edge-weighted, whole border), each alone, averaged with v5 and as a re-pick of v5's top two, with and without one piece | best 33.5 images (with v5); the proofread mask has the smallest offset in only 7 of 65 | v5 + one piece 39 images | **no** (check half not used) |
| Mask 2D Fourier high-frequency power (smoothest or roughest mask) | look, n = 65 | 2 | 23% smoothest, 14% roughest | 25% luck | **no** (favours `model_1`) |
| A small network trained per image on the pixels all masks agree on, scoring the disputed pixels (`visual-puzzles/ws_gpu_ttt_lamella.py`, run on Will's workstation 16 Dec, 19:52) | look, n = 65 | 6 (3 networks, each alone and added to v6) | best with v6: 56.9% per image, 55.7% per sequence (fixes 5, breaks 12); alone 40.0%, 44.2% | v6 (before Yoel's 19:00 change) 67.7%, 60.9% | **no** (check half not touched; `shared/compute/results/fred-gpu-ttt-lamella/report.md`) |

### Borders against lines in the image (`lines/lines_test.py`)
- Combining any of the 31 with version 5 (average of ranks, or choosing between its top two) stays below version 5 alone.
- Border strength at 1 px prefers model_1 (first on 32 of 65 images; the proofread mask on 17). Will's two edge checks do no better here (13 of 65).
- Chunkier (blurred) edges do not help: the masks' borders are often only a few pixels apart, so blurring hides the difference.
- A plain Fourier transform keeps the direction of lines but not their place, and two masks of one image look almost the same in it.

### Straight sides (`lines/sides_test.py`)
- The proofread mask is not reliably the straightest: its sides bend the most of the four masks on 23 of 65 images.
- img_0121, beside the Pt: the proofread border is 1 px from the line on the left (the judge's pick 7 px), but 10 px on the right (the pick 5 px). Where the
  edge cannot be seen, the label itself may be some pixels out.

### Faint borders count less (`lines/weights_test.py`)
- Weight = brightness change near the pixel against that at clear borders, at most 1, the same for all four masks. It uses no answer.
- With the one piece rule, the candidate fixes 5 images in 3 sequences (c05, c20, c23) and breaks 2 (c02). Two fixes are 16 bit, both from c20. Over 5 random
  samplings the gain shrinks: 50% against 49% per sequence. Not scored on the check half.
- Pt sides alone: leaving them out makes the wrong pick's lead bigger on img_0121. No line is visible there, but brightness still differs a little across it.
- Other objects: nothing in the weighting is specific to lamellae, but it is untested elsewhere. The straight sides idea is for lamellae only.

### What version 5 really uses (`lines/why_0121.py`, `lines/cap_test.py`)
- On img_0121 the pick (model_2) leads the proofread mask by 665 points of about 247,000. One strip of 28 pixels (half resolution) at the edge of the vacuum gives it 937.
- Such hairline strips are noise on that image but not in general: without them version 5 falls to luck or below (table above).
- **A side effect acts as a "no stray cracks" rule.** If fewer than 20 pixels are called cracks by all four masks, version 5 has no model of cracks and gives
  every crack pixel -1,000,000,000 points, so any mask with a few crack pixels loses. This hits 26 masks in 12 of the 65 look images (often about 12 pixels):
  model_1 12 times, model_3 10, model_2 2, the proofread mask 2 (img_0067, img_0140).
- Without that penalty version 5 gets about 32 of 65 images instead of 38, and 43% per sequence instead of 48%. So it helps, by accident. It should be a rule with a
  name, so that the judge can give it as a reason, and it would wrongly reject a mask that alone finds a real small crack.

### Enclosed islands, sharper blur, vertical lines and mask FFT (Fred's ideas, 16 Dec, evening)
- **No stray enclosed islands (`lines/islands_test.py`, `lines/v6_islands_look.py`, `lines/fred_islands_check.py`):** on the look half ($n = 65$), 0 of 65 proofread masks had an interior enclosed island $\ge 20$ px (once `vacuum` pores inside `Pt` are allowed, Boltje 2025), while model masks had 186. Stacked with one piece, the rule lifted look-half per-sequence hit rate from 48.9% to 54.4% (+5.5 pts) on Judge v5 and from 60.9% to 71.1% (+10.2 pts at $\ge 50$ px) / 71.8% (+10.9 pts at $\ge 20$ px) on Yoel's Judge v6, with 0 broken images.
  - **Locked single check-half test ($\ge 50$ px, $n = 67$, 21 sequences):** **failed to generalise and dropped.** Seven of 67 check-half proofread masks (`c31`, `c45`, `c47`, `c49`, up to 23,004 px) contain genuine enclosed regions. On the check half, Judge v6 fell from **59.8% to 53.8% per sequence** ($-6.0$ pts, 95% CI $-16.7$ to $0.0$; 0 fixed, 2 broken: `img_0110/c45`, `img_0162/c31`), and Judge v5 + one piece stayed flat at **62.9%** (5-seed mean $+1.4$ pts). All 132 dev combined: v6 60.3% to 62.5% (+2.1 pts, CI $-5.9$ to $+11.1$, within luck). *(Secondary note: on the 3 given model masks alone with no proofread mask, it raised check-half best-model-first from 40.3% to 47.8% and cut mean wrong pixels from 0.330% to 0.291%, because noisy models create far more stray islands than real proofread masks.)*
  - **Takeaway:** Fred's look/check split caught an overfit before it could be shipped. Drop the enclosed-islands filter for 4-mask proofread picking.
- **Sharper blur, covariance floor and vertical curtaining (`lines/features_test.py`, look half only, 5 seeds):** diagnosing why Judge v5 failed on several look images showed that $\sigma = 3, 8$ blur smears bright edges into flat-black vacuum, while dark background slabs (e.g. `img_0052`) show strong vertical curtaining anisotropy ($+1.27$ vs vacuum $+0.14$). However, shrinking the blur to $\sigma = 1, 3$ dropped Judge v5 + one piece from **48.9% to 40.8%** ($-8.1$ pts), raising the covariance floor from $10^{-3}I$ to $0.05I$ dropped it to **39.5%** ($-9.4$ pts), and adding vertical-line anisotropy as a 4th feature gave only **50.3%** ($+1.4$ pts, fixes 5 / breaks 5, unproven). All dropped.
- **Mask 2D Fourier high-frequency power (look half only):** picking the smoothest mask (lowest high-frequency power) puts proofread first on 23% of look images (`model_1` 39%, `model_3` 35%); roughest gets 14%. Dropped.
- **Small 3D sets in Judge v6 (`fewer-masks/fred_3d_v6_smallsets.py`):** Judge v6 falls back to plain median Dice for 3–4 vesicle masks (0.541 Spearman at $k=3$ on the 5 labelled volumes); Fred's average rank (reference + median Dice) scores **0.640** (+0.099), and Will's E36 confirmed Fred's small-set rule on 58 other volumes. Asked Yoel (`AGENTS.md`) to test adding it to Judge v6.

## Proposal (Fred, 16 Dec, evening): rank on each mask's own score, not on comparisons between masks

**Status: a proposal for all four, not a decision.** It would change parts of "Keep judge version 5" and "What an expert checks first" in `docs/decisions.md`.
Fred recalls the 10:24 call on 16 Dec leaning this way; the call note (`2026-12-16-team-call-roles-and-next-steps.md`) does not record it.

- **The proposal:** every check and every ranking should rest on scores each mask earns on its own (fit to the image, physics, a reference model).
  Comparing the masks with each other (agreement, disagreement, votes) should not be the main measure. It can stay as extra evidence.
- **Why:** models built alike make the same mistakes, so agreement rewards the shared mistake. A lab often has one mask, or several from one family of models.
- **For it (numbers from `docs/notes/2026-12-16-best-results-by-deliverable.md` unless named):**
  - Lamella: agreement finds the corrected mask in 30% of the 132 dev images (luck 25%); image fit, a score per mask, in 59 to 66%.
  - Vesicles, on masks from our own 11 models: the Accept, which leans on agreement, lets through 16 to 25% bad masks with three or more masks (target 10%; `workspaces/will/dayrun/e22/report_e22.md`).
  - Placenta: one mask against our reference model orders the masks at 0.95 and 0.96 on the 2 labelled volumes, level with agreement of all 10 (0.93).
- **Against it:**
  - Vesicles: agreement of all 8 masks orders them at 0.89; the best score per mask (the reference model) at 0.66. The 3D order is what the organisers score.
  - Placenta rests on 2 labelled volumes, and mask size alone gets 0.90 on one of them.
  - Published support for agreement: Zenk et al. 2025 ([arXiv 2406.03323](https://arxiv.org/abs/2406.03323)), a benchmark of failure detection
    on 3D medical segmentation, found pairwise Dice between ensemble predictions best (found again by Giorgia with Valency, Slack #b4, 16 Dec).
    That was one score per case from five ensemble members, not choosing among few candidates, and the paper names the same weak spot: members
    that agree on a wrong region fail silently.
  - Version 5's image fit itself learns what each class looks like from pixels where all masks agree, so it is not fully independent.
- **With fewer masks (Fred, 16 Dec, 17:00; code `workspaces/fred/fewer-masks/`):** a lab often has two or three techniques, not eight or ten.
  So every group of k given masks was ranked again, on the labelled data only. Agreement = each mask's mean Dice (lamella: share of equal pixels)
  with the others in the group. Own score in 3D = Dice with Will's reference model (`workspaces/will/dayrun/reference/validate.csv`).
  Numbers are averaged over every group of that size, then over volumes. 3D order = Spearman with true Dice; with 2 masks, how often the better one is picked.

  | Vesicles (5 volumes) | 2 masks | 3 | 5 | 8 (all) | worst volume, 3 to 8 masks |
  |---|---|---|---|---|---|
  | Agreement | 50% (cannot choose) | 0.54 | 0.49 | **0.82** | 0.36 to 0.65 |
  | Own score | **73%** | 0.53 | 0.61 | 0.66 | 0.26 to 0.33 |
  | Average of the two ranks | **73%** | **0.64** | **0.67** | 0.81 | **0.58 to 0.70** |

  | Placenta (2 volumes) | 2 masks | 3 | 5 | 10 (all) |
  |---|---|---|---|---|
  | Agreement | 51% | 0.48 | 0.48 | 0.76 |
  | Own score | **94%** | **0.91** | **0.94** | **0.96** |
  | Average of the two ranks | 94% | 0.81 | 0.81 | 0.93 |

  | Lamella, look half (n = 65, 21 sequences): proofread mask first, per image | 2 masks (luck 50%) | 3 (33%) | 4 (25%) |
  |---|---|---|---|
  | Agreement | 50% | 36% | 31% |
  | Version 5, refitted on only the masks in the group | **72%** | **64%** | **59%** |
  | Version 5 as it is (fitted on all four) | 74% | 65% | 59% |

  - **Agreement only works with many masks:** with 2 it cannot choose, and it rises steadily to 8 or 10. On lamella it is at luck at every size.
  - **Own scores barely depend on how many masks there are,** so a lab with two techniques gets about the ranking a lab with ten does.
  - **Version 5's image fit is an own score in practice:** refitted on 2 masks it loses only 2 to 4 points against all four.
  - **Vesicles are where agreement still adds something, from about 7 masks.** "Own score, with comparisons as extra evidence" (the average of the
    two ranks) is best or near best at every size there, and has by far the best worst volume.
  - **Caveats:** 7 labelled 3D volumes, only 2 of them placenta. This plain agreement is weaker than the judge's at full size (vesicles 0.82 against 0.89,
    placenta 0.76 against 0.93, where the judge weights the vote by the image), so the judge's own agreement may hold up somewhat better with fewer masks: untested.
    The reference model is learned, and Will's E31 found that learned references share the models' bias on masks from our own models, so these
    given masks do not test robustness to shared mistakes; only lamella does. Version 5 on lamella uses one seed here. The check half was not used.
- **To settle:** all four say yes or no (open question in `AGENTS.md`). If yes, the lamella order and the 3D order with several masks need a new judge function, and the review queue needs a new way to choose places.

## Tools
- A failure viewer, in Jupyter and as a private web page: look half only, with a place to tag causes. How to run it: `workspaces/fred/failures/README.md`.
- Version 5 fails on 27 of the 65 look images, and on 7 of the 8 that are 16 bit.
