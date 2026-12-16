# Day run, 16 Dec: machine-learning checks, especially for one mask

_2026-12-16, 09:20 UK, Will with Claude. Source: Will asked whether we test CNNs and other ML techniques; the overnight run tested only one learned
judge (a small 3D CNN, no better than the simple checks) and never used the ready-made models it downloaded. Status: **running on Will's
workstation, continuously, until Will says stop.** Code and trail: `workspaces/will/dayrun/`._

One headless Claude runs this plan on the workstation. A timer restarts it if it stops (usage limit, crash, or it ends its turn), and it carries
on from `workspaces/will/dayrun/STATE.md`. **To stop it:** `touch data/_work/dayrun/STOP` in the main checkout (stops new work and the timer).

## Morning brief

_Rewritten by the day-run Claude after every finished experiment and at least every 90 minutes. Last: 16 Dec 15:05 UK. Every number with its interval: `workspaces/will/dayrun/results.tsv`;
tables `report.md` (truth = vote), `report_final.md` (real labels, looked at once), `e5/` to `e9/`; the deliverable `reference/README.md`._

**Answer: for one or two given 3D masks, compare each with a reference model we trained; it is built, tested and ready for the judge's owner.** A small 2D U-Net
trained on the vote of the given masks of *other* volumes; a mask's Dice with it needs no other given mask. `workspaces/will/dayrun/reference/reference_check.py`
`ref_agree(image, mask, ctx, object=...)` (overnight technique format; weights 31 MB per object on the workstation; 80 s to train, 3 s a volume).

**Which check, when** (given masks; order = Spearman inside a volume; real labels on the 7 labelled volumes unless marked "vote"):

| Situation | Use | Evidence | Instead of (judge v5 / one-mask checks) |
|---|---|---|---|
| Vesicles, 1 mask | reference, with a small penalty for extra voxels (E25, now in `ref_agree`) | order 0.66 (0.53 to 0.75); vote, 42 volumes: 0.72. Penalty (w chosen in folds): vote 0.725 to 0.753 (+0.028, +0.008 to +0.050); real labels 0.61 to 0.71 (5 volumes, looked at once) | 0.27 / -0.09 |
| Placenta, 1 mask | reference (self-fit is an equal fallback without weights) | real labels: order 0.95, 0.96 (2 volumes), mask size alone 0.90, 0.57; by vote (16 volumes): reference 0.81, self-fit 0.81, size 0.70; a combination chosen in folds gains nothing held out (0.82). Prefer the reference to size: a smooth blob in the wrong place lowers the reference's score in 98% of masks, size rewards it (E20) | 0.10 / 0.38 |
| 3D, 2 masks | reference (agreement gives both the same number) | vote: Dice lost by the pick 0.004 vesicles, 0.002 placenta (random 0.020, 0.031) | |
| 3D, 3+ masks: Accept? | yes, the top mask by agreement when its agreement is at least the lowest seen (vesicles 0.748, placenta 0.792) | top is bad in 0 of 58 volumes with all masks (vote), 3-5% with 3 masks; real labels 7 of 7 good (E19) | always Review |
| Vesicles, 3+ masks | agreement | 0.88 order; adding the reference costs a little (vote: -0.019 spot) | |
| Placenta, 3+ masks | agreement or the reference, level | real labels: reference 0.95 / 0.96, judge with all masks 0.89 / 0.96; vote: level | |
| Lamella, 1 mask | loose pieces (unchanged) | nothing new beats 0.84: our fold models 0.79, SAM2 0.78, probes 0.72, RCA 0.5, combination +0.02 (-0.06 to +0.11) | |
| Lamella, 2 masks | borders on real edges (`fit_edge`) | picks the better of two given model masks in 75% (67 to 82%) of pairs; our fold models 70%, loose pieces 68% (best of 7, slightly optimistic) | |
| Lamella, corrected first | drop masks whose lamella is not in one piece (0.1% tolerance), then `energy_l1` (E24: +5.6 points per sequence, never worse) | every new check 11 to 38% per sequence (luck 25%, `energy_l1` 50%) | |
| Lamella, 16-bit images, corrected first | none: send to Review (E21) | 6 sequences: the best of 22 checks chosen on 5 and scored on the 6th gets 14% (luck 25%); `energy_l1` 26%, border smoothness 39% (11 to 72%), SAM2 47% (14 to 83%), all within luck | |
| New 3D data, 1 mask | train a reference on the lab's own multi-mask volumes: `reference/train_own.py` (about 5 volumes; 60 s) | SynapseNet, no labels used: spot 0.96 from 18 volumes, 0.91 from 2; ours transferred 0.90, SAM2 0.85. Vesicles from 2 volumes: order 0.44 on real labels (full reference 0.66); learning curve (vote): 0.59 from 2, 0.73 from 5, flat after; placenta 0.92 from 2. Mitochondria (never designed for), clean split, 3 volumes: 0.75, level with the one-mask average 0.79 (an earlier 0.96 had an indirect label path and is withdrawn) | 0.27 / -0.09 |

- **Independent leak audit (11:25):** no leak found (every overnight model file checked against its training list; the deployed references never trained on the
  labelled volumes). Cautions it raised, which the numbers above should be read with: "truth = vote" numbers are optimistic (quote the real-label ones); the 7
  labelled volumes have been looked at several times today; for placenta the reference is not proven better than mask size (E16), while for vesicles it clearly is
  (size -0.08, reference 0.73); never score the deployed references on their own training volumes (3D loop and sealed, lamella dev images); the Accept cut-offs were set
  on half-trained models (fixed in E17: a loop-trained reference with cut-offs set on the sealed volumes; they moved by at most 0.03). Details: `results.tsv`, `e16/report_e16.md`.
- **Try it in the app:** `workspaces/will/dayrun/reference/judge_with_reference.py:judge_with_reference` = judge v5 unchanged, except vesicles and placenta with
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

## Will's priority queue (16 Dec, 13:55): these come before everything below, top one first

**Standing rule from Will (16 Dec, 13:55): the workstation is always running the highest-value test.** Highest value = a test whose result could change what ships
tonight or a number in the write-up, not a new method idea. Before each new experiment, re-rank in this order: (1) an open request to Will about the judge under
"Open questions" in `AGENTS.md`; (2) this list; (3) your own ideas. Do not sit in `launch --wait` with no jobs: when nothing is running, start the next item.
Mark each item done here with its result in one line.

**Why these:** Yoel decided at 13:55 that the app ships `judge_with_reference_accept` as it is (`workspaces/yoel/app-day-two.md`). Its Accept limits (E12, E17, E19, E12b) were
all set and tested on the masks we were given, which are copies of the answer with planted damage. A lab brings real model output. Also known since 13:20
(`workspaces/will/pick-best/README.md`): the vesicle reference's own mask is no better than the masks it grades (Dice 0.76 to 0.91 on the labelled volumes) and it draws too thick.

| # | Test | What it must answer | Time box |
|---|---|---|---|
| P1 (E22) | **The shipped judge's Accept on masks with real model mistakes, 3D.** `judge_with_reference_accept`, unchanged, on the masks from our own trained models (`t1/`, 11 per volume), vesicles and placenta: one mask; two masks; three masks drawn at random; three masks of one family (the three 2D seeds: shared mistakes); all 11; and 2 given + 1 own. Truth = vote of the given masks on the loop and sealed volumes; real labels on the 7 labelled volumes, reported apart, once, nothing chosen from them | Share accepted, and the share of accepted masks that are bad, against the target of each mode (bad line as in E12, and also true Dice below 0.75 and 0.70). Does the reference wave through masks of its own recipe (`u2d_s0` and the other 2D seeds) whatever their quality? Does a pool that shares a mistake get its top mask accepted? Look at the 10 worst accepted masks. If the promise breaks: the smallest rule that restores it (a higher floor, or "Review when the masks are all from one family" cannot be known, so a floor), chosen inside volume folds, as a proposal to the judge's owner and a line under "Open questions" for Yoel, because the app takes the judge as it is | 1.5 h |
| P2 (E23) | **The same for lamella.** The shipped judge on our 8 lamella model masks per dev image (real model mistakes, truth = the corrected mask): one mask, and three masks | Share accepted and bad share among accepted, each milling sequence once, against the 5.9% measured on the 3 given models | 1 h |
| P3 (E24) | **Fred's "lamella in one piece first" (67.4% against 60.6% for `energy_l1`), over 20 fold splits and seeds, per sequence with an interval.** First check `workspaces/fred/` and "Open questions": if Fred has done it, skip. Read his code, do not edit his workspace; report to Fred under "Open questions" | Is the gain real enough to go into the judge for first place? It is the organisers' lamella question and our weakest number | 45 min |

- **P2 (E23) done, 14:55:** the lamella Accept is cautious but its promise does not carry to worse models. With 3 of our own lamella model masks, balanced accepts 11% of draws (given models: 62%), and 45% (19 to 72%, 7 sequences) of the accepted tops are below the strict line it was calibrated on (99.57% of pixels right; target 10%); yet none is below 99% right (0 of 44, while 54% of our masks are). One family (3 seeds) or all 8: 3 to 4% accepted, none bad. Say "rarely accepts a lab's own lamella masks, and never one below 99% right", not "10% bad". `workspaces/will/dayrun/e23/report_e23.md`.
- **P3 (E24) done, 15:05:** Fred's "lamella in one piece (0.1% tolerance), then `energy_l1`" holds: per sequence 55.5% against 50.0% (+5.6 points, +0.4 to +12.7), +5.1 to +6.2 at every one of 20 seeds, no image made worse at any seed, the 0.1% limit chosen in 100 of 100 folds; only 3 to 5 sequences gain. Suggested for first place in the lamella judge. `workspaces/will/dayrun/e24/report_e24.md`.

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
