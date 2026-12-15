# Yoel's workspace

Only Yoel and Yoel's agents write here. Everyone can read it. Rules: `AGENTS.md`, "Workspaces".

## What's here

### `explorer/`: a web viewer for the three 1.8 datasets

**Open it: https://seg-explorer.vercel.app** (no setup, works on a phone).

A web app to look at every image beside all of its candidate segmentations, with the numbers that might tell
good candidates from bad ones without the answer. Works on a phone.

**State (15 Dec):** Overview, Lamella and Techniques work and are checked on desktop and at phone size. Vesicles is
being built, Placenta follows.

**Run it locally** (only needed to change it; needs the datasets in `data/`, see the top-level `README.md`, and [uv](https://docs.astral.sh/uv/)):
```
cd workspaces/yoel/explorer
uv run prep/fibsem.py      # once per dataset: builds the small browser files in data/_web/
uv run prep/cryoet.py
uv run prep/placenta.py
python3 serve.py           # then open http://localhost:8018 (it also prints the address for a phone)
./deploy.sh                # republish to https://seg-explorer.vercel.app (needs the Vercel CLI, logged in as the owner)
```

**Worth a teammate's look:** each `data/_web/<dataset>/index.json` is a ready table of per-candidate numbers,
agreement between every pair of candidates and, where the answer exists, each candidate's true score. Load it with
`json.load` for your own experiments instead of recomputing. How the parts fit: `explorer/CONTRACT.md`.
