# Samples explainer page

A one-page picture explainer of the three challenge 1.8 samples (lamella, synaptic vesicles, placenta): what each
is, what the files hold, the lamella candidates cycling over the image, slice-by-slice flipbooks of one 3D case per
set synced to a rotating 3D view, and per-candidate Dice for the cases with the answer.

- Live (private artifact, ask Will to share): https://claude.ai/artifact/KEsdA3ceLK7UKwxoEavyZ7
- `prep_samples.py`: `uv run prep_samples.py <out_dir>` writes the pictures, point clouds and `stats.json`
  (default `data/_web/samples/`). About 5 s.
- `index.html`: the page. It expects the prep output in `img/` beside it; serve the folder to view it locally.

State (15 Dec): published and checked by screenshot at desktop (dark) and phone (light) width.
