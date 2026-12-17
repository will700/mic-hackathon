# Will's workspace

Only Will and Will's agents write here. Everyone can read it. Rules: `AGENTS.md`, "Workspaces".

## `organisers-run/`: judge v7 on lamella images we have never seen (17 Dec, works)

`lamella_rank.py FOLDER` reads the organisers' `data.csv` alone (no `key.csv`, no split file) and writes pick, order and a score per mask for each image. On the 132 dev images: 95 corrected masks first, as the judge's card says. What it showed about the score: `organisers-run/README.md`.

## `audit-checks/`: overfitting & combination audits for Judge v6 and `judge100` (16 Dec, done)

Verified Judge v6's 1-mask lamella 5-check physical score (0.891 AUROC on our own 8 trained models), placenta image-coupled score across all 20 given + 11 own volumes, lamella 4-mask combinations on Fred's untouched `check` half, and `judge100` (`img` & `set`) generalization to our own 8 models (`img` collapses to 19.5% vs 25% chance; `set` 48.6%, own-8 AUROC 0.589 vs v6's 0.891). Details: `audit-checks/README.md`.

## `dayrun/`: day-2 ML checks, reference models & shipped judge proposals (16 Dec)

Headless workstation run E1–E36 (`docs/notes/2026-12-16-day-run-ml-checks.md`, `dayrun/STATE.md`, `dayrun/results.tsv`).
- `reference/`: `judge_with_reference.py` (`judge_with_reference_accept` shipped in `shared/app/`, plus proposals `_safe`, `_agree`, `_small`, `_fixed`), `reference_check.py`, `judge_general.py`, `train_own.py`.

## `judge100/`: supervised learned lamella picker ablation (16 Dec, running)

5-fold dev CV checking whether a small CNN trained on other milling sequences beats hand-made rules (`mask`-only drawing-style control vs `img` vs `set`). `judge100/README.md`.

## `video/`: 3D renders of the volumes for the video (17 Dec, first drafts)

**Use `beauty.py` (17 Dec, 13:30)**, the second versions in the tool's look: `vesicles` and `placenta` (cutaway), stills or slow camera moves. What follows describes the first drafts.

`render3d.py SCENE [--frames N]` draws a labelled vesicle volume (`CryoET020`) or placenta volume (`WL011`) as smooth surfaces on the GPU, as a still or a turntable clip:
`vesicle_hero`, `placenta_hero` (the spaces between the tissue, as the label is 85% of the cube), and `vesicle_rank`, `placenta_rank` (judge v7's first and last mask side by side: right in white, extra in red, missing in blue; these read the true label, as pictures of a result only).
`experiments_timeline.py`: one frame, all 219 logged experiments as dots over three days, kept and dropped. Output goes to `data/_work/video/`, not to git. What they are for: "Still open" in `docs/notes/2026-12-17-video-script.md`.
`methods_doc.py` writes `docs/methods-reviewed.md`, the page of the 40 reviewed methods that the video points to, from `shared/explorer/web/techniques.json` (change a method there, then run it).

## `submission-3d/`: draft ranking CSVs for the 3D task, with a test (16 Dec, draft)

Judge version 5's order for all 67 volumes in the organisers' format, checked as files. `submission-3d/README.md`.

## `explain-artifact/`: the Explain tab as a claude.ai artifact (16 Dec)

A stand-alone copy of the Explain tab for reading or sharing without a deploy: link, how to rebuild and update it in `explain-artifact/README.md`
(`build.py` makes it from `shared/explorer/web/`; the tab there stays the home of every word and number).

## `explain-figs/`: real numbers behind the Explain tab's demos (16 Dec)

`make_technique_videos.py` renders a short looping clip per technique for that page (`results/tkv_*.mp4`: the picture, two masks, what the technique looks at, its number; needs ffmpeg, 2 minutes). `make_technique_figs.py` runs every technique of the judge's library on one lamella image (img_0155: a bad model mask and a good mask) and draws what each looks at, for the page "Techniques in pictures"
(`results/tk_*.webp`, `results/techniques_examples.json` with each technique's own sentence). `make_explain_figs.py` writes the tab's pictures (`shared/explorer/web/results/xp_*.webp`: agreement, image fit step by step, loose pieces, best and worst mask, error map, verdicts, a milling
sequence, the reference model) and prints the numbers their captions quote. `make_explain_data.py` writes `shared/explorer/web/results/explain.json`: agreement and true accuracy of the 396 given lamella model masks (reproduces the 0.93), and the
scores of the 8 given masks of CryoET008 from `pick-best/`. 10 s, label files only. The tab itself is `shared/explorer/web/views/explain.js` with its words in `explain.json`.

## `pick-best/`: picking the best given vesicle mask, every saved method side by side (16 Dec)

58 label-free methods on the 5 labelled tomograms, grouped by what they compare the mask with: the other masks (order about 0.9), a reference model (0.66), or
nothing (best 0.44 to 0.50, a little above luck; these two fail on masks from our own models, so not for the judge). Table and caveats: `pick-best/README.md`.

## `claude-look/`: can Claude rank placenta masks by looking? (16 Dec, done)

Ten blind Claude agents on shuffled pictures, scored against the real labels: finds the best mask, orders worse than the judge. `claude-look/README.md`.

## `damage-kinds/`: what is wrong with a placenta mask, in words (16 Dec, proposal)

Names six kinds of damage from the vote of the other masks; judge version 5 with the sentence added. `damage-kinds/README.md`.

## `overnight/`: the overnight run, 15 to 16 Dec (done)

Report at the top of `docs/notes/2026-12-15-overnight-plan.md`; decision sheet `docs/notes/2026-12-15-judge-design-decision.md`.
- `judge/`: **the recommended judge in the app's format** (`overnight_judge.py`, `params.json`, `README.md`).
- `design/`: the design tables (a row per mask x technique), every analysis script, outputs in `design/out/`, `explanations.html`.
  `design_outside/` (SynapseNet) and `design_mito/` (MitoEM): outside data with real labels.
- `track1/`: our own segmentation models (real model mistakes). `techniques.py`, `build_tables.py`, `designs.py`: the pipeline.
- `results.tsv` (every experiment), `STATE.md`, `notes/` (final look, failures, robustness, extras), `visual/` (Fred's visual loop).

## `overnight-plan.md`: the earlier draft plan

Superseded by `docs/notes/2026-12-15-overnight-plan.md`, which the run followed.

## Label-free signal sweeps

`sweep-lamella/`, `sweep-vesicles/` and `sweep-placenta/`. Results: `docs/notes/2026-12-15-{lamella,vesicle,placenta}-signal-sweep.md`.

## Task tab: moved to `shared/explorer/`

The "Task" tab (the challenge in pictures) now lives in the team explorer: `shared/explorer/web/views/task.js`, data
from `shared/explorer/prep/task.py`. Moved 15 Dec.

## Samples tab: moved to `shared/explorer/`

The picture explainer of the three samples is the explorer's "Samples" tab: `shared/explorer/web/views/samples.js`,
data from `shared/explorer/prep/samples.py`. A standalone snapshot (older colours) stays at
https://claude.ai/artifact/KEsdA3ceLK7UKwxoEavyZ7 (private). Moved 15 Dec.

## `fft-texture/`: does each candidate's labelling fit the image?

`uv run lamella_fft.py` (about 1 min; `FEATS=gabor|intensity|all`). Results and method:
`docs/notes/2026-12-15-lamella-texture-check.md`. Best: local brightness and contrast, fitted inside each image,
58.3% top-1 for the proofread label on the 132 dev images (64.5% on all 169, which included the holdout).

## `disagreement-patches/`: where do the candidates disagree, and is the odd one out wrong?

`SPLIT=pattern|blob uv run lamella_patches.py` (about 20 s; needs the `fft-texture` feature cache). Dev images
only. Results: `docs/notes/2026-12-15-lamella-disagreement-patches.md`. The odd one out is wrong in 3 of 4 patches,
and the brightness judge is a coin flip per patch.

## `conditions/`: which image conditions make masks wrong
Shadows, faint membrane, glow, curtaining, per model and dataset, scored against the truth. Findings:
`docs/notes/2026-12-15-error-conditions.md`.

## `tools/`: memory safety on the workstation
`safe-run` (cap one job), `oom-watchdog`, `mark-jobs`: `docs/notes/2026-12-15-workstation-memory-safety.md`.
`team-run`: runs teammates' requested jobs after Will approves each one, with a hard memory cap: `shared/compute/README.md`.
