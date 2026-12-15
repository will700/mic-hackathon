# Will's workspace

Only Will and Will's agents write here. Everyone can read it. Rules: `AGENTS.md`, "Workspaces".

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
64.5% top-1 for the proofread label.

## `disagreement-patches/`: where do the candidates disagree, and is the odd one out wrong?

`SPLIT=pattern|blob uv run lamella_patches.py` (about 20 s; needs the `fft-texture` feature cache). Dev images
only. Results: `docs/notes/2026-12-15-lamella-disagreement-patches.md`. The odd one out is wrong in 3 of 4 patches,
and the brightness judge is a coin flip per patch.
