# Best results for each deliverable: the metric, the number, what we tested

_2026-12-16, 13:15 UK, Will with Claude (reconciled 17:30 UK, Will with Gemini, against the judge currently shipped in `shared/app/mask_inbox/judge/`, `shared/app/mask_inbox/docs/what-it-cannot-do.md`, and `workspaces/will/submission-3d/`). Source: the notes and reports named in the last column and under each table. Status: current for the **shipped app judge** (`judge_with_reference_accept` + Fred's one-piece rule). Note: Yoel's unmerged **Judge v6** candidate (`docs/notes/2026-12-16-judge-audit-and-v6.md`) improves several rows and is pending team sign-off. When a number changes, change it in its own note first, then here and in `shared/explorer/web/explain.json`._

_Update 16 Dec, evening (Will with Claude): the team has adopted Judge v6 (`docs/decisions.md`, 16 Dec). The table below still describes the judge in the app today (version 5 with the one-piece rule). The Explain tab now leads with the Judge v6 numbers (lamella 72% per image / 62% per sequence, vesicles 0.98, placenta 0.94), whose home is `2026-12-16-judge-audit-and-v6.md`, and shows version 5 beside them._

One table for the write-up and the video: the organisers' four expected outputs, how we measure each, our best number per dataset, and whether it is in the judge today.

## The table

**Unless marked, every number is on the masks the organisers gave us, scored against real labels.** Lamella: 132 dev images from 42 milling sequences, 4 masks each. Vesicles: 5 labelled
volumes, 8 masks each. Placenta: 2 labelled volumes, 10 masks each. Brackets are 95% intervals.

| Deliverable (organisers' words) | What we measure | Lamella | Vesicles | Placenta | In shipped app judge (`shared/app/mask_inbox/judge/`)? |
|---|---|---|---|---|---|
| **1. Automated assessment of segmentation quality without ground truth** | **Spot:** can the score tell the worst quarter of masks from the rest? (AUROC: 0.5 is luck, 1 is perfect) | **0.93** (0.87 to 0.96) with the 3 model masks, by agreement. **0.84** (0.73 to 0.91) from one mask, by loose pieces (shipped 10-check average: 0.74; control using the image alone: 0.73) _(16 Dec, 21:55, day run, E52: judge v6's one-mask check, five shape and edge features, gets **0.89** (0.81 to 0.94) with its scales fitted in folds, 0.90 as shipped: the new best; `workspaces/will/dayrun/e52/report_e52.md`)_ | **0.94 to 0.98** by agreement, on masks from models we trained (held-back volumes, truth = vote). **0.97** on another microscope with real labels (SynapseNet) | As vesicles. The given 3D masks are graded by their order: row 2 | Lamella: yes. 3D: yes (agreement / optional ONNX reference model) |
| **2. Ranking of all predictions provided for each tomogram** | **3D, order:** does our order of the masks inside a volume match their true Dice? (Spearman: 0 is luck, 1 is perfect.) **This is what the organisers score.** **Lamella, corrected mask first:** how often the top pick of the 4 is the corrected one (luck 25%) | **66%** per image / **56%** per sequence (with Fred's one-piece rule in shipped judge; version 5 alone: **59 to 61%** img / **50%** seq). Order of all 4: 0.49 (shipped) vs 0.34 (v5), or 0.51 with image fit first and agreement for the rest | **0.89** with all 8 masks, by agreement (worst volume 0.77; **0.91** in tie-broken draft CSV). **0.66** (0.53 to 0.75) with one mask, against our reference model | **0.93** with all 10 masks (0.89 and 0.96; **0.92** in draft CSV). **0.95 and 0.96** with one mask, against our reference model (mask size alone: 0.90 and 0.57) | Several masks: yes (including Fred's one-piece rule). One 3D mask: yes, with `[models]` ONNX weights (without weights, v5 falls back to 0.27 / 0.10). Tested draft 3D CSVs in `workspaces/will/submission-3d/` |
| **3. Quality metrics and/or spatial maps identifying potentially incorrect regions** | **Map:** share of a mask's wrong pixels inside the 10% of the area the map marks first (measured on masks from models we trained). **Reason:** how often the mistake we name is the real main one | **63%** (random places near borders: 15%) | **58%** (17%). Reason for one mask right for 88 to 91% of given masks | **23%** (10%): weak. Reason right for 19 of 20 given masks (always naming the commonest: 16 of 20) | Map: yes. Reason from the other masks: yes. Placenta damage kinds (`judge_with_kinds`): proposed, not in app |
| **4. A strategy for prioritizing datasets or regions requiring expert review** | **Accept, Review or Reject:** the share of masks accepted with no person looking, and the share of bad masks among them (aim: 5 to 10%) | Accepts **63%** of given 3-mask images with **~4% bad** (`what-it-cannot-do.md`; v5 cross-fitted: 68% with 5.9% bad). Rejects: 33 masks, 97% truly bad (after reject-cut fix; v5 had 87%). Fails on own-model masks (see caveat below) | Accepts **5 of 5** labelled given volumes with **0 bad** (97% accepted on held-back given volumes, 0 of 42 bad vs vote). Fails on own-model masks (21–39% bad) | Accepts **2 of 2** labelled given volumes with **0 bad** (92% accepted on held-back given volumes, 0 of 16 bad vs vote; ≤7% bad on own models) | Lamella & 3D: yes (3D Accept switched on in shipped app judge; `--object other:NAME` sends every image to Review). Sure-first + blind A/B review built in app |

**Which check gives each number**

- **Agreement:** a mask's overlap with the other masks of the same image or volume. Needs three or more masks.
- **Image fit (`energy_l1`):** it learns what each material looks like from the pixels where all the masks agree, then scores each mask by how well its labels match that look in the disputed places,
  less a small cost for long borders. Needs the set of masks. _(Corrected 16 Dec 13:40: this line said it needs no other mask.)_
- **Loose pieces (`shape_frag`):** small stray pieces in the mask. Needs no other mask. It was the best single one-mask check on lamella (0.84) until judge v6's five-feature check (0.89 in folds, E52, 16 Dec 21:55); judge version 5 with one mask still averages ten
  one-mask checks, which gets 0.74, level with the image alone (0.73).
- **Reference model:** a small 2D U-Net we trained on the vote of the given masks of other volumes. A mask's score is its overlap with the model's output. This makes agreement possible with one mask.

**Where each number comes from**

| Row | Source |
|---|---|
| 1 | Lamella: "Check before agreeing" in `2026-12-15-judge-design-decision.md`. 3D: report at the top of `2026-12-15-overnight-plan.md` |
| 2 | `workspaces/will/overnight/judge/README.md`, `workspaces/yoel/given-masks/README.md`, `2026-12-16-team-call-roles-and-next-steps.md` (0.34 and 0.51), `2026-12-16-day-run-ml-checks.md` (one mask) |
| 3 | Maps: overnight report, question 8, on masks from models we trained. Reasons: `2026-12-16-day-run-ml-checks.md` and `2026-12-16-placenta-damage-kinds.md` |
| 4 | Lamella: `workspaces/will/overnight/judge/README.md` (balanced mode, cross-fitted over 5 folds). 3D: `workspaces/will/dayrun/e19/report_e19.md` |

## Read the numbers with these in mind

- **Lamella "corrected mask first" is our harshest yardstick.** The model masks match the corrected one on 99.7% of pixels, and the best model differs from it by a median of 0.18%. So 60% against
  25% by luck is a strong result. It is the only lamella test with a known answer, and it is the question the organisers ask.
- **3D rests on 7 labelled volumes,** and we have looked at them several times. Treat 0.89 and 0.93 as a check, not a test: roughly ±0.1 on vesicles, and two volumes on placenta.
- **The given 3D masks are copies of the answer with planted damage,** so their mistakes cancel in a vote and agreement wins partly by construction. The vesicle 0.89 mostly separates mild
  damage from severe (0.54 inside one level). Masks from real models can share a mistake (`2026-12-15-findings-audit.md`).
- **Accept does not carry over to masks from real models** (day run E22, E23, `workspaces/will/dayrun/results.tsv`). On masks from models we trained, 16 to 39% of accepted vesicle masks were bad (aim: 10%; with a fair line, audit 16 Dec), and on lamella few were accepted and 45% of those were bad by the strict line (none below 99% of pixels right). Placenta held. So the 3D Accept numbers (97%, 92%, none bad) describe the given masks only. A lab that checks 5 to 10 volumes of its own vesicle masks can set its own limit: with one model and 5 checked volumes the median lab accepts 43% with 0% bad, and 8% of labs end above 10%; with masks from many models it takes about 10 volumes and a stricter cut, and 1 in 4 labs ends above 10% (E32).
- **How far to trust each number, in one table:** the Explain tab, "What we did and tested". Lamella corrected mask first: solid. Other lamella numbers: fair. Every 3D number: shaky or weak.
- **"Truth = vote" numbers are optimistic.** Where both exist, quote the real-label number first.
- **Lamella choices were made on the dev images,** so expect a little less on new ones. The 37 holdout images are still shut, and the organisers test on 169 images we do not have.
- **Placenta, one mask:** the reference model is not proven better than "the bigger mask is better" on labels. It does see a misplaced blob, which size rewards.

- **The 3D order depends on how true quality is measured** (`workspaces/will/submission-3d/truth_metric_report.md`, 16 Dec). The organisers do not name their measure. Judge version 5's order against six measures of each mask's quality, real labels: Dice and IoU 0.89 vesicles and 0.93 placenta (identical, as they must be); surface Dice (borders within 1 voxel) 0.87 and 0.34; a count of whole objects found 0.14 and -0.06. So our numbers hold for overlap measures and for borders on vesicles, not for borders on placenta or for object counts. The first pick is the truly best mask by Dice in 2 of 5 and 1 of 2 volumes.

## What we tested

137 experiments are logged, each with its result, on the Results tab of https://seg-explorer.vercel.app (`shared/explorer/web/results/experiments.json`).

| When | What | On what | What came out |
|---|---|---|---|
| 15 Dec, sweeps | Label-free checks, one at a time: 38 for lamella, 34 for vesicles, 38 for placenta, 15 per lamella material | The given masks, and good masks we damaged on purpose | Image fit finds the corrected lamella mask. Agreement orders the 3D masks. No shape rule works on placenta |
| 15 Dec, audit | Every finding recomputed from the raw data by four independent checks | All notes up to then | Numbers hold. Several wins were smaller than written. The 3D masks are planted damage |
| 15 to 16 Dec, overnight | 16 checks and 10 ways of combining them | 2,167 masks from models we trained (8 lamella, 11 per 3D set), 55 tomograms from another microscope and mitochondria in 6 tissues, both with real labels | The simplest recipe wins: one check, chosen by the number of masks. Pillars beat random groupings in 0 of 15 tests |
| 16 Dec, given masks | The overnight judge on the masks we were given | 132 lamella images, 7 labelled volumes | It failed: 32% on lamella, and near luck with one 3D mask. Fixed in version 5 |
| 16 Dec, day run (E1 to E20) | Machine-learning checks for one mask: SAM2, micro-sam, DINOv2 and SAM2 features, reverse classification accuracy, our own reference model. Accept limits for 3D | Given masks first, real labels once at the end | The reference model works for one 3D mask. Ready-made models and features do not help on the given masks. Accepting the top 3D mask is safe |
| 16 Dec, by eye | Blind Claude agents ordering placenta masks from pictures | 2 labelled volumes, 4 rankings | Best mask found in 4 of 4, but order 0.80 against 0.93 for the judge. Not a ranker |

**Tried and dropped,** with the note that has the numbers:

| Idea | Why dropped | Note |
|---|---|---|
| Pillars inside the calculation | No better than random groupings of the same checks (0 of 15) | `2026-12-15-judge-design-decision.md` |
| A router that picks the check from the image | Never beat one fixed recipe; level with shuffled features | `2026-12-15-judge-router.md` |
| A trained mix of lamella checks (64%) | Not better than image fit alone (+3.8 points, -9 to +18) | `2026-12-15-findings-audit.md` |
| A 3D CNN that judges image and mask | No better than the simple checks | overnight report, "Also measured" |
| A small network trained on corrected lamella masks | 0.57 against 0.84 for loose pieces | `workspaces/yoel/second-opinion/README.md` |
| SAM2, micro-sam, DINOv2, reverse classification accuracy | 0.39 to 0.71 on the given masks; DINOv2 below luck on lamella | `2026-12-16-day-run-ml-checks.md` |
| Agreement for finding the corrected lamella mask | 30%: the models share mistakes and outvote the correction | `workspaces/yoel/given-masks/README.md` |

## Not tested or not built yet

Tests that somebody should still run are queued, most important first, in `shared/test-queue/`.

- **The CSV we submit for 3D** (one `file` column, best first in each volume): a tested draft from judge version 5 exists for all 67 volumes (`workspaces/will/submission-3d/`), updated on 16 Dec to use Unix LF line endings and break exact judge ties by `vote3` instead of filename. Not handed in; the format questions for the organisers are open. Read as files, its rows score **0.92** on placenta and **0.91** on vesicles on the labelled volumes (up from 0.89 before fixing alphabetical tie-breaks), and -0.92 and -0.91 upside down. These are rank correlations on 2 and 5 volumes, not percentages; the organisers score the hidden 18 and 42. A rule that gets 0.98 on the two placenta volumes is not used, because it turns WL006 and WL007 the other way (`2026-12-16-claude-looks-placenta.md`). If the team adopts Yoel's Judge v6 (`docs/notes/2026-12-16-judge-audit-and-v6.md`), regenerate the CSVs from it.
- **The lamella holdout** (37 images): shut. It is not a clean test for image fit (`2026-12-15-findings-audit.md`).
- **Placenta WL006 and WL007:** our two best rules order them opposite ways and there is no label. Both the reference model and Judge v6 side with judge version 5 (`2026-12-16-claude-looks-placenta.md`), still waiting on a blind eye check by two teammates.
- **16-bit lamella images:** version 5 / shipped image fit finds the corrected mask in 32% of them (26% per sequence), against 65% on 8-bit. Only 6 sequences. (Judge v6 raises this to 68% img / 70% seq via pure-core erosion + supermajority crack handling + IQR norm.)
- **Which places an expert sees first:** the app now puts sure places first (where >75% of other masks disagree) with blind A/B prompts and stops after them (`docs/decisions.md`, 16 Dec; `workspaces/yoel/review-order/EVAL.md`, `EVAL-2.md`), tested so far on simulated experts only (needs a quick real-human check).
- **Fred's "lamella in one piece first" (66% img / 56% seq):** now shipped in `shared/app/mask_inbox/judge/__init__.py`.

The same content, with pictures and demos on real masks, is the Explain tab of the explorer (`shared/explorer/web/explain.json`). Change a number there and here together.
