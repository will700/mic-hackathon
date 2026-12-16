# Results-tab pictures

`make_figs.py` draws the example pictures on the explorer's Results tab (`shared/explorer/web/results/*.webp`, about
300 kB in all). Lamella: the dev image where agreement and image fit disagree most visibly (img_0031). Vesicles: CryoET008,
the slice with most membrane. Placenta: WL011, middle slice; strict vote (6+ of 10) has Dice 0.81 to the answer on this
slice, the loose vote (3+) 0.95. Run from the repo root: `uv run workspaces/will/results-figs/make_figs.py`.

`make_tests.py` builds `shared/explorer/web/results/tests.json`: all 110 tests from the three sweeps (38 lamella, 34
vesicles, 38 placenta), each with a plain name, what it asks, how it is computed, and its results on the real answers
and on fake damage. Rerun it after a sweep changes: `uv run workspaces/will/results-figs/make_tests.py`.

`make_experiments.py` builds `shared/explorer/web/results/experiments.json`, the "Every experiment we ran" list: the hand-written
`experiments_earlier.tsv` (15 Dec and teammates' checks; add a row when someone finishes one) plus every `results.tsv` run log under
`workspaces/` (overnight run, day run). The day run's keepalive reruns it every 30 minutes. Run: `python3 workspaces/will/results-figs/make_experiments.py`.
