# Shared workspace

The team's combined work, and what we submit. Work moves here from a person's workspace once a teammate could build on it.
Rules: `AGENTS.md`, "Workspaces".

## What's here

### `splits/`: canonical dev / locked-holdout splits

Defines the anti-overfitting holdout splits that all experiments must obey (`AGENTS.md`, "Locked holdout sets").
- `splits/lamella_split.json`: 117 `dev` images (5 group-stratified CV folds) vs **52 `holdout` images (LOCKED)**,
  grouped across the 57 visual milling-sequence clusters so near-identical frames cannot leak across splits.
- `splits/README.md`: exact locked GT IDs for all three datasets (including the 5 CryoET and 2 Placenta GT cases)
  and usage snippet.

### `explorer/`: the team's ramp-up site and data viewer

**Open it: https://seg-explorer.vercel.app** (no setup, works on a phone).

A web app that shows every image beside all of its candidate segmentations, with the numbers that might tell good
candidates from bad ones without the answer, plus a list of techniques borrowed from other fields.

**State (15 Dec):** tabs: Learn (start here: a 26-minute question-first path that assumes no background), Task and
Samples (the challenge and the three samples in pictures, by Will), Lamella, Vesicles, Placenta, Techniques. Anyone
can edit: one file per tab in `explorer/web/views/`; the Learn lessons are data in `explorer/web/learn.json`.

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
python3 serve.py           # then open http://localhost:8018 (it also prints the address for a phone)
python3 live.py            # or this while editing: http://localhost:8019, the page reloads on every save
./deploy.sh                # republish to https://seg-explorer.vercel.app (needs the Vercel CLI, logged in as the owner)
```

**Worth a look for your own experiments:** each `data/_web/<dataset>/index.json` is a ready table of per-candidate
numbers, agreement between every pair of candidates and, where the answer exists, each candidate's true score. Load
it with `json.load` instead of recomputing. How the parts fit: `explorer/CONTRACT.md`.
