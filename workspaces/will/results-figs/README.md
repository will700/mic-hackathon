# Results-tab pictures

`make_figs.py` draws the example pictures on the explorer's Results tab (`shared/explorer/web/results/*.webp`, about
300 kB in all). Lamella: the dev image where agreement and image fit disagree most visibly (img_0031). Vesicles: CryoET008,
the slice with most membrane. Placenta: WL011, middle slice; strict vote (6+ of 10) has Dice 0.81 to the answer on this
slice, the loose vote (3+) 0.95. Run from the repo root: `uv run workspaces/will/results-figs/make_figs.py`.
