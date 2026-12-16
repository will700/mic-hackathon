# Will's workspace

Only Will and Will's agents write here. Everyone can read it. Rules: `AGENTS.md`, "Workspaces".

## `pick-best/`: one tomogram, five ways to pick its best mask (16 Dec, a spot check)

`uv run workspaces/will/pick-best/pick_best.py [CASE]` runs five existing methods, unchanged, on one vesicle tomogram and checks each pick against the
true answer. One draw, CryoET008 (`pick_best_CryoET008.csv`): the truly best mask is `pred_293` (Dice 0.888). The vote of the other masks and our
trained reference model both pick it; plain agreement and the nesting bounds pick the runner-up `pred_356` (0.881); judge v5 given one mask at a time
picks `pred_222` (0.824, below the 0.847 average). Order against true quality: vote and bounds 0.95, agreement 0.89, reference 0.64, one mask 0.50.
One tomogram, top two masks 0.007 apart: it agrees with the 5-volume numbers in `workspaces/yoel/given-masks/README.md` and adds nothing to them.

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
