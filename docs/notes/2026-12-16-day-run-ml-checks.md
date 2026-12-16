# Day run, 16 Dec: machine-learning checks, especially for one mask

_2026-12-16, 09:20 UK, Will with Claude. Source: Will asked whether we test CNNs and other ML techniques; the overnight run tested only one learned
judge (a small 3D CNN, no better than the simple checks) and never used the ready-made models it downloaded. Status: **running on Will's
workstation, continuously, until Will says stop.** Code and trail: `workspaces/will/dayrun/`._

One headless Claude runs this plan on the workstation. A timer restarts it if it stops (usage limit, crash, or it ends its turn), and it carries
on from `workspaces/will/dayrun/STATE.md`. **To stop it:** `touch data/_work/dayrun/STOP` in the main checkout (stops new work and the timer).

## Morning brief

_Rewritten by the day-run Claude after every finished experiment and at least every 90 minutes. Last: 16 Dec 20:10 UK. Every number with its interval: `workspaces/will/dayrun/results.tsv`;
tables `report.md` (truth = vote), `report_final.md` (real labels, looked at once), `e5/` to `e9/`; the deliverable `reference/README.md`._

**Answer: for one or two given 3D masks, compare each with a reference model we trained; it is built, tested and ready for the judge's owner.** A small 2D U-Net
trained on the vote of the given masks of *other* volumes; a mask's Dice with it needs no other given mask. `workspaces/will/dayrun/reference/reference_check.py`
`ref_agree(image, mask, ctx, object=...)` (overnight technique format; weights 31 MB per object on the workstation; 80 s to train, 3 s a volume).

**Since 13:50 (afternoon run, tests from `shared/test-queue`):**
- **The app ships `judge_with_reference_accept`. Its promise holds on the given masks, and on real model masks for placenta and lamella, not for vesicles** (E22, E23, risk-coverage figure on the Results tab).
  Our own models' vesicle masks agree with the reference and with each other far more than given masks do: one mask, balanced accepts 83% with 39% bad (fair line, after the audit); no cut fixes it without accepting
  no given mask. Proposal for Will and Yoel: `judge_with_reference_accept_safe` (vesicles always Review). Yoel (15:43): the app keeps the vesicle Accept and warns in its docs that limits set on the given masks are no promise for a lab's own models. Placenta: 0 to 7% bad in every configuration. Lamella: rarely accepts our models' masks, never one below 99% right.
- **End to end on all 67 given volumes (E26):** the shipped judge's order equals the draft submission CSV in 67 of 67; vesicles 47 of 47 accepted (labelled firsts within 0.014 Dice of the best);
  placenta 17 accepted, Review for WL006, WL007 (the disputed pair) and WL009.
- **Lamella first place: Fred's one-piece rule is in the shipped judge** (E24: +5.6 points per sequence over 20 seeds, never worse; end to end 65.9% / 55.8% against 59.1% / 50.1%). The lamella reject step
  rounding slip is fixed in the wrapper (33 given masks sent back, 97% bad; waiting for Will's yes, as it changed verdicts after his rule).
- **16-bit lamella (E21):** no check finds the corrected mask there (best chosen in folds 14%, luck 25%): send to Review.
- **A general judge for any object (E27):** `reference/judge_general.py`, no settings: from one real model mask it spots bad masks at 0.91 SynapseNet, 0.75 mitochondria (all masks 0.97, 0.83); at luck on one given 3D mask.
- **The order carries to real model masks in 3D** (E33: first mask loses 0.00 to 0.03 Dice against the best, random 0.03 to 0.11). **Lamella model-only pools: order by agreement, not image fit** (E34: 0.4% of pixels lost against 2.1%; image fit only wins at finding a human-corrected mask). Proposal `judge_with_reference_accept_agree`.
- **No Accept promise set on the given masks carries to model output, for any object but placenta:** not the vesicle limits (E22), not a second reference (E31), not the lamella strict line (E23) or an absolute 99% line (E35, 26 to 43% of accepts below it). A lab sets its own limits on its own checked images.
- **A lab's own vesicle Accept limit** from about 5 checked volumes of one model's masks: median 43% accepted, 0% bad, 8% of labs above 10%; mixed models need about 10 (E32). A second reference from another model family does not rescue the vesicle Accept (E31).
- **With 3 to 5 given 3D masks, order by the reference, not agreement** (E36, 58 volumes, truth = vote of the masks left out; confirms Fred): 3 masks 0.55 / 0.61 against 0.38 / 0.46. Proposal `judge_with_reference_accept_small`.
- **A lab's own limit from good / not-good answers works for most models** (E32b: 3 to 5 checked volumes, about half accepted, median under 10% bad for 11 of 11 vesicle models); check from the middle first (E32c).
- **The 3D bad line was biased against model masks** (audit): now leave-one-out; vesicle Accept on model masks 16 to 39% bad (was 20 to 48%).
- **Judge v6 with 3 to 5 3D masks: use Fred's average of the reference's rank and the median-overlap rank** (E41): on given masks it beats v6 clearly for vesicles at 5 masks (+0.46 order; +0.37 against a fixed truth), a little at 3-4 (+0.03 to +0.09, not certain), and placenta at 5 (+0.13); Accept still holds (0 to 1.3% bad) and accepts more at 5 vesicle masks (58% vs 40%, E46); no clear harm on our own models' masks. v6 switches vesicles to LOO-STAPLE at exactly 5 masks, where it orders at 0.19 against median overlap 0.57 (real labels 0.46 vs 0.78); from 7 masks STAPLE is best, so the 8-mask submission CSV is unaffected (E41b). On real model masks STAPLE is the better score from 4 to 5 masks on (E44, SynapseNet, real labels: all 11 masks 0.88 vs median 0.57), so keep it in `judge_general`; the weakness is on the given masks. For Yoel: `e41/report_e41.md`, `e44/report_e44.md`.
- **Judge exact copies once** (E47): one extra copy of a bad vesicle mask puts it first under v6's STAPLE in 18% of cases (two copies 49%; median overlap 0%); judging byte-identical masks once undoes it exactly (with E40 for placenta). For Yoel.
- **16-bit lamella, corrected first: judge v6 beats luck, not by one tuned setting** (E49): 63 to 68% per image for every erode_r from 1 to 5 (70% per sequence, interval 37 to 98%, 6 sequences; luck 25%). Supersedes E21 for ordering; Accept on 16-bit still goes to Review.
- **Ready for Yoel: `reference/judge_v6_fixes.py`** (E53): v6 plus identical masks judged once and Fred's rule for 3-5 vesicle / 5 placenta masks; end to end with the shipped weights, 5 vesicle masks 0.30 to 0.72 (real labels +0.28), more accepted, the rest level; passes check-judge.
- **Judge v6's other 3D parts hold on real labels:** STAPLE for 5+ real model masks (E44: SynapseNet, mitochondria), its STAPLE error map (E48: level with disagreement), and judge_general's one-mask map (E50: about a quarter of wrong voxels in 10% of the volume, as good as all masks together). Nothing to change there.
- **Expert review items measured:** energy wrap-around harmless (E37); keep the rounded lamella Accept limits (E38: full precision admits steps 29 to 65% bad); vesicle CSV ties are between near-equal masks, harmless (E39); judging exact placenta copies once helps WL011 0.89 to 0.95 (E40, Will's call).
- **The general judge also works on nuclei** (E30, Data Science Bowl 2018: spot 0.86 from one mask, 0.88 from all).
- **Dropped:** counting near-duplicate placenta masks once (E28, worse on real labels); border roughness alone as a fuzzy-area grade (E29).

**Which check, when** (given masks; order = Spearman inside a volume; real labels on the 7 labelled volumes unless marked "vote"):

| Situation | Use | Evidence | Instead of (judge v5 / one-mask checks) |
|---|---|---|---|
| Vesicles, 1 mask | reference, with a small penalty for extra voxels (E25, now in `ref_agree`) | order 0.66 (0.53 to 0.75); vote, 42 volumes: 0.72. Penalty (w chosen in folds): vote 0.725 to 0.753 (+0.028, +0.008 to +0.050); real labels 0.61 to 0.71 (5 volumes, looked at once) | 0.27 / -0.09 |
| Placenta, 1 mask | reference (self-fit is an equal fallback without weights) | real labels: order 0.95, 0.96 (2 volumes), mask size alone 0.90, 0.57; by vote (16 volumes): reference 0.81, self-fit 0.81, size 0.70; a combination chosen in folds gains nothing held out (0.82). Prefer the reference to size: a smooth blob in the wrong place lowers the reference's score in 98% of masks, size rewards it (E20) | 0.10 / 0.38 |
| 3D, 2 masks | reference (agreement gives both the same number) | vote: Dice lost by the pick 0.004 vesicles, 0.002 placenta (random 0.020, 0.031) | |
| 3D, 3+ masks: Accept? | placenta yes; vesicles no (E22: on real model masks 16 to 25% bad, no cut fixes it without accepting no given mask; proposal `judge_with_reference_accept_safe`); was: yes, the top mask by agreement when its agreement is at least the lowest seen (vesicles 0.748, placenta 0.792) | top is bad in 0 of 58 volumes with all masks (vote), 3-5% with 3 masks; real labels 7 of 7 good (E19) | always Review |
| 3D, 3 to 5 masks (judge v6) | average of the reference's rank and the median-overlap rank (Fred; E41) | given masks, order vs v6: vesicles +0.03 to +0.09 / +0.03 to +0.04 / +0.37 to +0.46 for 3 / 4 / 5 masks (two truths), placenta +0.13 at 5 (at 3-4 v6's own reference since 19:02 gets most of it); own model masks: no clear change | v6: median overlap (3-4), STAPLE at 5 (0.19 on given vesicle masks) |
| Any other object, 5+ real model masks | STAPLE, as `judge_general` does; median overlap with 3 (E44) | real labels: SynapseNet all 11 masks 0.88 vs median 0.57; MitoEM all 9 0.61 vs 0.52; 3 masks median better (+0.09, +0.18) | |
| Vesicles, 3+ masks | agreement | 0.88 order; adding the reference costs a little (vote: -0.019 spot) | |
| Placenta, 3+ masks | agreement or the reference, level | real labels: reference 0.95 / 0.96, judge with all masks 0.89 / 0.96; vote: level | |
| Lamella, 1 mask | judge v6's five shape and edge features: 0.90 (0.83 to 0.94; 0.89 with scales fitted in folds), +0.06 over loose pieces (E52); was: loose pieces | nothing new beats 0.84: our fold models 0.79, SAM2 0.78, probes 0.72, RCA 0.5, combination +0.02 (-0.06 to +0.11) | |
| Lamella, 2 masks | judge v6's five shape and edge features: 80.1% per pair, 78% per sequence (70 to 85%), rechecked in E51; was `fit_edge` | picks the better of two given model masks in 75% (67 to 82%) of pairs; our fold models 70%, loose pieces 68% (best of 7, slightly optimistic) | |
| Lamella, corrected first | drop masks whose lamella is not in one piece (0.1% tolerance), then `energy_l1` (E24: +5.6 points per sequence, never worse) | every new check 11 to 38% per sequence (luck 25%, `energy_l1` 50%) | |
| Lamella, 16-bit images, corrected first | judge v6 (erode_r 1 to 5 all give 63 to 68% per image; E49); was: none, send to Review (E21) | 6 sequences: the best of 22 checks chosen on 5 and scored on the 6th gets 14% (luck 25%); `energy_l1` 26%, border smoothness 39% (11 to 72%), SAM2 47% (14 to 83%), all within luck | |
| New 3D data, 1 mask | train a reference on the lab's own multi-mask volumes: `reference/train_own.py` (about 5 volumes; 60 s) | SynapseNet, no labels used: spot 0.96 from 18 volumes, 0.91 from 2; ours transferred 0.90, SAM2 0.85. Vesicles from 2 volumes: order 0.44 on real labels (full reference 0.66); learning curve (vote): 0.59 from 2, 0.73 from 5, flat after; placenta 0.92 from 2. Mitochondria (never designed for), clean split, 3 volumes: 0.75, level with the one-mask average 0.79 (an earlier 0.96 had an indirect label path and is withdrawn) | 0.27 / -0.09 |

- **Independent leak audit (11:25):** no leak found (every overnight model file checked against its training list; the deployed references never trained on the
  labelled volumes). Cautions it raised, which the numbers above should be read with: "truth = vote" numbers are optimistic (quote the real-label ones); the 7
  labelled volumes have been looked at several times today; for placenta the reference is not proven better than mask size (E16), while for vesicles it clearly is
  (size -0.08, reference 0.73); never score the deployed references on their own training volumes (3D loop and sealed, lamella dev images); the Accept cut-offs were set
  on half-trained models (fixed in E17: a loop-trained reference with cut-offs set on the sealed volumes; they moved by at most 0.03). Details: `results.tsv`, `e16/report_e16.md`.
- **In the app (shipped since 13:55 as `judge_with_reference_accept`):** `workspaces/will/dayrun/reference/judge_with_reference.py:judge_with_reference` = judge v5, except vesicles and placenta with
  one or two masks are ordered, explained and mapped by the reference, and lamella with one or two masks gets the lamella reference's map (order unchanged). Passes
  `check-judge` and runs end to end with `maskcheck run`; needs only `onnxruntime` added (2 s a vesicle volume on CPU).
- **Where to look, one mask:** blocks where the mask differs from the reference hold 75% of a vesicle mask's wrong voxels in the first 10% of the volume
  (all-mask disagreement 80%, random 33%); placenta 20% (26%, 11%). On real model mistakes (our models' masks) it equals all-mask disagreement: vesicles 61% (58%),
  placenta 26% (27%), SynapseNet with real labels 26% (26%). Lamella, one given model mask: a map from our fold models finds 80% of its wrong pixels in 10% of the image
  (the judge's self-fit map 72%, random 59%; 54% against 34% at 5%). Picture on the Results tab.
- **Reason, one mask:** the main kind of difference from the reference (missed objects, extra, too thick, too thin) is right for 88 to 91% of given vesicle masks
  (base rate 55 to 65%); for placenta no better than always saying "too thin".
- **A promise with one 3D mask is possible** (E12, cross-fitted by volume, truth = vote): cautious mode would accept 43% of vesicle and 50% of placenta masks with 5 to 6%
  bad among them (25% bad overall). Cut-offs in `e12/report_e12.md`; not switched on (the team decides promises). Lamella, one mask (E12b): the lamella reference
  keeps a promise better than loose pieces (cautious: 52% accepted with 7% bad, against 14% with 17%; its cut does not carry across folds).
- **Trust:** stable over training seeds (within 0.02); strong noise or blur lowers vesicle order from 0.76 to 0.60 (still far above 0.16). Given vesicle masks come in two
  quality tiers; the reference separates the tiers but orders masks inside a tier by noise (its worst volume, 0.33). Nothing added to it helps (self-fit, edges, SAM2: level); a stricter (thinner) reference is not a reliable gain (+0.02, -0.00 to +0.04). It was too kind to vesicle masks that are too thick (11 of the 15 bad masks it trusts); a small penalty for extra voxels fixes part of it (E25). Any well-trained 2D model serves (E18: the best of 11 recipes chosen in folds adds +0.007 vesicles, +0.018 placenta; 3D models are worse on vesicles).
- **Ready-made segmenters (SAM2, micro-sam, two tries) and pretrained features (SAM2 encoder, DINOv2): no use on the given masks** (0.39 to 0.71), though they catch our own
  models' real mistakes (0.88 to 0.97). SAM2 features in `energy_l1` lower the corrected-lamella hit rate (-7 points per sequence). Reverse classification accuracy: dead.
  MemBrain-seg skipped: it marks all membranes, not the vesicle labels, and its training data may overlap the vesicle data.
- **For the team:** open question in `AGENTS.md` for the judge's owner (how the app ships 30 MB of weights per object); Results tab has a day-run section (deploy requested).

## For the Claude running this

You run alone; nobody answers questions. Work in the worktree `/home/will/code/mic-hackathon-dayrun` (branch `will/dayrun`). Push to `main`
with `git pull --rebase --autostash origin main && git push origin HEAD:main` after every finished experiment and at least every 30 minutes.

**You run headless: ending your turn ends you.** Never end your turn. When you only have jobs to wait for, run `WAIT=540 shared/overnight/launch --wait`
in the foreground and repeat. If the queue below is done, choose the next experiment from what you learned (it must answer "which check should
the judge use, and when?") and keep going. Stop only when `data/_work/dayrun/STOP` exists in the main checkout
(`/home/will/code/mic-hackathon/data/_work/dayrun/STOP`).

**Start by reading:** the report at the top of `2026-12-15-overnight-plan.md`, `2026-12-15-judge-design-decision.md` (including Yoel's "Check
before agreeing" and the judge version 5 notes), `workspaces/yoel/given-masks/README.md`, `workspaces/will/overnight/STATE.md`, and then this
file's `STATE.md` if it exists (you may be a restart).

**Same rules as the overnight run** (its "For the Claude running this" and "Scoring rules"): heavy jobs only through `shared/overnight/launch`; measure one
worker's memory first; no lamella holdout; no Zenodo 21804785; no paid APIs; no Slack or email; no `sudo`; no force push; do not stop processes
you did not start; count each milling sequence or volume once, with intervals from redrawing them; choose inside folds; at most two tries per idea.

**Do not touch** `workspaces/will/overnight/` (another session is working on the judge there; read and import only),
`workspaces/yoel/`, `workspaces/fred/`, or `shared/`. Write only in `workspaces/will/dayrun/`, this note, and the "In progress" and "Open questions" lines
in `AGENTS.md`. If a check should go into the judge, say so in the brief with its numbers; the judge's owner decides.

**Reuse the overnight run's data and scorer,** so numbers are comparable: the masks in `data/_work/overnight/t1/`, the tables in
`workspaces/will/overnight/design/`, the technique interface in `workspaces/will/overnight/techniques.py`, and `design/compare.py`. Add new
checks as extra columns in your own copy of the tables (`workspaces/will/dayrun/design/`), never by editing the overnight ones.

**Test on the masks we were given first.** Yoel showed this morning that numbers on our own model masks overstate what a user gets. For every check report:
- **Lamella, given masks:** (a) the corrected mask first among the 4 given (top-1 per image, and per sequence with an interval; bar: `energy_l1`, 61% / 50%);
  (b) spot the worst quarter of the 3 given model masks (bar: agreement 0.93, loose pieces 0.84, image-only control 0.73). Code to copy:
  `workspaces/yoel/given-masks/judge_on_given_lamella.py`, `workspaces/yoel/pillar-combos/given_models_check.py`.
- **3D, given candidates** on the loop volumes (truth = vote, with its caveat), and on **SynapseNet** (real labels): one mask and several.
- **Our own model masks** second, with the overnight tables.
- The 5 vesicle and 2 placenta labelled volumes: once per check, at the end, for a shortlist only.

## Where the next test comes from: the team's test queue (Will, 16 Dec, 14:10)

**Standing rule from Will: the workstation is always running the highest-value test.** The one list of tests, most important first, is now `shared/test-queue/`
(`python3 shared/test-queue/tq.py`; rules in its `README.md`). It replaces the priority list that stood here from 13:52 to 14:10; those three items are in the queue
(two closed with their results, the 3D one taken by you).

- **Before each new experiment:** pull, run `tq.py`, and take the top open item whose "Needs" you can meet alone (the workstation: yes; a person's eyes or yes, paid
  calls, the lamella holdout: no, skip it). `tq.py take ID "Will (day run)"`, commit, push, then run it. An open request to Will about the judge under "Open questions"
  in `AGENTS.md` still comes first when it is a test; a request to publish or post something is Will's to answer, not yours.
- **When it is finished:** `tq.py done ID "the result in one line" --note <report>`, with the usual row in `results.tsv`.
- **A test you think of goes into the queue first** (`tq.py add`, with an honest importance), then you take it if it is at the top. Importance 1 = could change what
  we hand in; 2 = could change what we say; 3 = good to know.
- **Do not sit in `launch --wait` with no jobs:** when nothing is running, take the next item. If only items that need a person are left, add the best test you can
  think of and run that.
- You may write in `shared/test-queue/` (an exception to "do not touch `shared/`", like the Results tab).
- **The app now ships `judge_with_reference_accept` straight from your file, so its behaviour is no longer yours to change** (Will's Claude, 14:30). The one-piece
  rule went into it at 14:17 without a yes from Will or Fred; it stays unless Will says otherwise. From now on a change to what that function returns goes into a
  new function beside it, with a line under "Open questions" for Will (as you did with `judge_with_reference_accept_safe`). Bug fixes that do not change verdicts or order are fine.
- **Times:** take every time you write from `date +%H:%M`. The times in your 14:01 to 14:23 entries were 60 to 80 minutes ahead (corrected in `AGENTS.md`).

## The queue, highest return first

| # | Experiment | Why | Time box |
|---|---|---|---|
| E1 | **Ready-made models as a reference mask.** SAM2 (`data/outside/models/sam2/`) and micro-sam's EM organelles model (`data/outside/models/micro-sam/`); MemBrain-seg for vesicle membranes if it installs within 30 minutes (its download failed: `data/outside/download_models.log`, a `gdown --fuzzy` error). Two ways each: **independent** (automatic segmentation, or prompts from a grid, not from the mask) and **prompted from the mask** (points or boxes sampled from it; a self-consistency check). One-mask score = agreement of the mask with the reference. Also try the reference as one more "other mask" for agreement with several masks | Agreement is our best check (0.94 to 0.98 on 3D) but needs other masks; one mask is where we fail. A reference turns one mask into agreement | 3 h |
| E2 | **Pretrained image features as image fit.** _Correction 09:40 (Will with Claude): DINOv2 was already tried on lamella on 15 Dec and scored below chance at finding the corrected mask (15 to 19%; its 14 px patches are too coarse for the thin disputed bands; `2026-12-15-lamella-signal-sweep.md`), and its 67 GB feature cache nearly filled the disk. So: do not repeat it on lamella for that job; test it for spotting bad masks and on 3D, prefer the SAM2 encoder (finer), and never cache full-size features (keep a few GB at most)._ DINOv2 (small, Apache 2.0, from torch hub or Hugging Face) and the SAM2 image encoder: how well the mask's classes separate in feature space (a linear probe trained on the mask's own labels, scored by how much of the mask it reproduces, like `fit_self` but on learned features; and a Fisher ratio) | `fit_self` on raw pixels is our best one-mask check on placenta (0.96) and weak elsewhere; learned features may carry it to lamella and vesicles | 2 h |
| E3 | **Uncertainty from our own trained models, 3D only.** Where the overnight models (11 per 3D dataset, all predictions in `t1/`) disagree, and how far a mask sits from their mean. One-mask score and error map | A learned reference that needs no outside model. Lamella was left out because of Yoel's claim. **Released 16 Dec, 09:30:** his small network failed (`workspaces/yoel/second-opinion/README.md`). Lamella may be added here with the stronger overnight models `l_s0` and `l_s1`, one try, for big mistakes only | 1.5 h |
| E4 | **Reverse classification accuracy, lamella** ([Valindria 2017](https://arxiv.org/abs/1702.03407)): train a per-image classifier on the candidate as if true, apply to the most similar dev images in other folds, score against their proofread labels | The standard published one-mask method; planned overnight, never built | 1.5 h |
| E5 | **Combine:** add the winners of E1 to E4 to the overnight designs (`one_check`, `flat`, `by_job`), on the same folds, and compare with judge version 5 by situation (object, one mask or several, given or own masks) | Is any of it worth putting in the judge? | 1 h |
| E6 | **Error maps:** the best new reference or uncertainty map against disagreement, review gain at 5, 10, 20% of the area | Question 8 with one mask | 1 h |

**Then keep going** (pick by what E1 to E6 showed): other ready-made models (e.g. CryoVesNet, SynapseNet's own vesicle model for vesicles, nnU-Net-style
generic models), feature extractors at several scales, the reference on worse images (noise, blur), new seeds and folds for the winners, and the 50 cases
where the best new check is most wrong, sorted by cause. A small network trained on corrected lamella masks was tried and failed (Yoel, 16 Dec), so do not repeat that. Every job must answer which
check the judge should use, and when.

**Check licences and training data before using a ready-made model.** Drop any trained on our images or on Zenodo 21804785, and say so.

## Keeping a trail

- `workspaces/will/dayrun/results.tsv`: one row per experiment, including failures (time, experiment, why, result with interval and number of sequences
  or volumes, seconds, kept or not).
- `workspaces/will/dayrun/STATE.md`: done, running, next, and where things are, good enough for a restart to take over.
- **Morning brief** above: rewrite it (do not append) after every finished experiment.
- **Every experiment appears on the Results tab by itself:** after each row you add to `results.tsv`, run
  `python3 workspaces/will/results-figs/make_experiments.py` and commit `shared/explorer/web/results/experiments.json` with it. (The keepalive timer also
  does this every 30 minutes, and pushes `workspaces/will/dayrun/` if you have not.)
- When a check is finished, add it to the Results tab of the explorer the same way the overnight run did (`shared/explorer/`, see the overnight
  commits "Results tab"), then add a deploy request line under "Open questions" in `AGENTS.md`. This is the one exception to "do not touch `shared/`".
