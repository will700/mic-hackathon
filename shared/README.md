# Shared workspace

The team's combined work, and what we submit. Work moves here from a person's workspace once a teammate could build on it.
Rules: `AGENTS.md`, "Workspaces".

## What's here

### `splits/`: the lamella dev / holdout split

`splits/lamella_split.json` lists which lamella images to experiment on (`dev`, with 5 grouped folds) and which are
kept for a final check (`holdout`). Numbers, how it is built and a usage snippet: `splits/README.md`.

### `interface/`: what the judge must return

`interface/judgement.py` checks a judge's output and says in words what is wrong. The format, the input folder, the results
folder and the commands: `docs/notes/2026-12-15-product-system-design.md`, "The interface".

### `app/`: the product

Open a folder of images and masks, watch it judge, answer its questions, keep the decisions on disk: `uv run shared/app/run.py` (or `uv run shared/app/run.py demo`). Works on
all three raw datasets plus any other object (`--object other:NAME`). Ships the real built-in judge in `shared/app/mask_inbox/judge/` (based on `judge_with_reference_accept`, with Fred's one-piece lamella rule, 3D Accept, and optional ONNX reference models). How to run it and plug in another judge: `app/README.md`.

### `compute/`: workstation job queue

Request files (`compute/requests/*.req`) and published outputs (`compute/results/`) for heavy GPU/CPU runs on Will's workstation. How to submit a job: `compute/README.md`.

### `test-queue/`: what still needs testing

One file per test, most important first. Anyone adds, takes and closes items: `python3 shared/test-queue/tq.py`,
rules in `test-queue/README.md`.

### `bench/`: run many lamella experiments in parallel

Scores any number of experiment files on the lamella dev images across all cores and prints one ranked table.
A prototype that anyone may change. How to run it and write an experiment: `bench/README.md`.

### `video/`: how every clip of our video looks, and how to record yourself

**`video/README.md`: start here to work on the video.** Which file is for what, how to set up and render, what we learned, what is left.

`video/frame.md`: colours, type, spacing, motion, do's and don'ts, and code to paste. HyperFrames reads it by itself when it lies in the project folder.

`video/words-and-pictures.md`: how to make the voice and the picture help each other, with a check for every scene.

`video/recording.md`: record your face while your clip plays. `video/teleprompter.html` shows your words big at the top, near the camera, with your clip under them. Open it by double-clicking.

### `explorer/`: the team's ramp-up site and data viewer

**Open it: https://seg-explorer.vercel.app** (no setup, works on a phone).

A web app that shows every image beside all of its candidate segmentations, with the numbers that might tell good
candidates from bad ones without the answer, plus a list of techniques borrowed from other fields.

**State (16 Dec):** tabs: Learn (start here: a 26-minute question-first path that assumes no background), Explain (our methods, metrics and numbers in pictures), Results (logged experiments), Task and
Samples (the challenge and the three samples in pictures, by Will), Lamella, Vesicles, Placenta, Techniques. Anyone
can edit: one file per tab in `explorer/web/views/`; the Learn lessons are data in `explorer/web/learn.json`, and the Explain tab's words and numbers in `explorer/web/explain.json`.

**Run it locally** (only needed to change it; needs the datasets in `data/`, see the top-level `README.md`, and
[uv](https://docs.astral.sh/uv/)):
```
cd shared/explorer
uv run prep/fibsem.py      # once per dataset: builds the small browser files in data/_web/
uv run prep/cryoet.py
uv run prep/placenta.py
uv run prep/task.py        # pictures for the Task tab (after prep/fibsem.py)
uv run prep/learn.py       # pictures for the Learn tab
uv run prep/samples.py     # pictures for the Samples tab (about 10 s)
./deploy.sh                # republish the site's code to https://seg-explorer.vercel.app (a few seconds; Vercel CLI, logged in as Yoel)
./deploy.sh data           # republish the prepared data, after a prep script has changed data/_web
python3 serve.py           # then open http://localhost:8018 (it also prints the address for a phone)
python3 live.py            # or this while editing: http://localhost:8019, the page reloads on every save
```

**Worth a look for your own experiments:** each `data/_web/<dataset>/index.json` is a ready table of per-candidate
numbers, agreement between every pair of candidates and, where the answer exists, each candidate's true score. Load
it with `json.load` instead of recomputing. How the parts fit: `explorer/CONTRACT.md`.

`overnight/`: `launch` starts a heavy job on the workstation with a memory cap and a time limit, and refuses it if the
machine would run short. Used by `docs/notes/2026-12-15-overnight-plan.md` and Night 2. `test.sh` checks it in Docker.

### `night2/`: Night 2 pre-registered, self-auditing experiment suite

Pre-built, immutable scripts (`guards.py`, `audit_night2.py`, `closed_loop_lamella.py`, `closed_loop_synapsenet.py`, `judge100_own_audit.py`, `zero_nn_3d.py`, `error_maps_zero_nn.py`, `vesicle_e22_zero_nn.py`, `prioritization_v6.py`) targeting a **100% Zero-NN Shipped Judge** and **GPU Closed-Loop Active Retraining Proof** with runtime anti-leakage/anti-sabotage assertions and SHA-256 receipts. Plan and verbatim commands: `night2/README.md` and `docs/notes/2026-12-16-overnight-plan-night-2.md`.
