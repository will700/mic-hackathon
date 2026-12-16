# Day run, 16 Dec: machine-learning checks, especially for one mask

_2026-12-16, 09:20 UK, Will with Claude. Source: Will asked whether we test CNNs and other ML techniques; the overnight run tested only one learned
judge (a small 3D CNN, no better than the simple checks) and never used the ready-made models it downloaded. Status: **running on Will's
workstation, continuously, until Will says stop.** Code and trail: `workspaces/will/dayrun/`._

One headless Claude runs this plan on the workstation. A timer restarts it if it stops (usage limit, crash, or it ends its turn), and it carries
on from `workspaces/will/dayrun/STATE.md`. **To stop it:** `touch data/_work/dayrun/STOP` in the main checkout (stops new work and the timer).

## Morning brief

_Rewritten by the day-run Claude after every finished experiment and at least every 90 minutes. Last: 16 Dec 09:57 UK. Tables: `workspaces/will/dayrun/report.md`
(truth = vote), `report_final.md` (real labels, looked at once), `e5/report_e5.md`; trail `results.tsv`._

**Lead: our own trained 3D models are the check for one given 3D mask, and it holds on real labels.** The overnight run trained 11 models per 3D dataset
on the vote of the given masks of *other* volumes. Comparing a given mask with their majority (`ens_dice`, E3) needs no other given mask:

| One given mask at a time | Our models' majority (E3) | Overnight one-mask average | Judge v5 with one mask (Yoel) |
|---|---|---|---|
| Vesicles, order inside a volume, **real labels** (5 volumes) | **0.66** (0.53 to 0.75) | -0.09 | 0.27 |
| Placenta, order inside a volume, **real labels** (2 volumes) | **0.82** (0.84, 0.80) | 0.38 | 0.10 |
| Vesicles, order, truth = vote (42 volumes) | 0.72 (0.67 to 0.76) | 0.16 | |
| Placenta, order, truth = vote (16 volumes) | 0.82 (0.65 to 0.95) | 0.44 | |
| Vesicles / placenta, spot worst quarter, truth = vote | 0.72 (soft version 0.78) / 0.83 | 0.54 / 0.69 | |

- **Two given masks** (agreement gives both the same number, so it cannot order them): our models' majority picks the better one, Dice lost 0.004 against 0.020 for
  a random pick (vesicles) and 0.002 against 0.031 (placenta). **Three:** on placenta adding our models as one more "other mask" spots better (+0.095, +0.048 to
  +0.142); on vesicles no gain. **All given masks:** agreement stays best on vesicles (real labels 0.89 order); on placenta our models beat it (0.82 against 0.57, 2 volumes).
- **Suggestion for the judge's owner:** for 3D with one or two masks, order and spot by Dice with our models' majority; for placenta also add it as an "other mask".
  Needs model weights in the app: the overnight run saved only masks, so the day run is now retraining a small reference with saved weights and testing whether
  1 or 3 models keep the gain.
- **Lamella, one given mask: nothing new beats loose pieces (0.84).** Our 8 fold models as reference 0.79 (0.62 to 0.91), SAM2 border match 0.78, feature probes
  0.72 to 0.73, reverse classification accuracy 0.47 to 0.53 (dead). **Corrected mask first among 4:** every new check 11 to 38% per sequence (luck 25%, `energy_l1` 50%).
- **Ready-made segmenters (SAM2, micro-sam) and pretrained features (SAM2 encoder, DINOv2): no use on the given masks** (E1, E2: 0.39 to 0.71 on given 3D, real labels
  0.07 to 0.60). They do catch our own models' real mistakes (placenta 0.94 to 0.97, SynapseNet with real labels 0.88 to 0.97), so they may matter for users' real
  model output, which looks more like ours than like the given masks. MemBrain-seg not tried yet.
- **Running:** micro-sam second try, small-reference test. **Next:** reference with saved weights for the app, error maps from the reference (E6).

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
