# Overnight run, 15 to 16 Dec: state for whoever takes over

_Updated 15 Dec ~23:50 by the overnight Claude. Plan: `docs/notes/2026-12-15-overnight-plan.md` (morning brief at top).
Decision sheet: `docs/notes/2026-12-15-judge-design-decision.md`. Trail: `results.tsv`._

## Where things are
- Worktree `/home/will/code/mic-hackathon-overnight` (branch will/overnight; push with `git pull --rebase --autostash origin main && git push origin HEAD:main`).
- Heavy jobs only through `shared/overnight/launch` (max 4 at once); logs `data/_work/overnight/NAME.log`, exit code in `NAME.exit`.
- Track 1 (real model masks): `track1/prep3d.py` (votes + split, done: `data/_work/overnight/t1/split.json`), `track1/train3d.py ves|pla [recipes]`
  (8 recipes x 2 halves; finished pairs marked `t1/masks/_done_<ds>_<recipe>_h<h>`; resumable), `track1/trainlam.py` (8 recipes x 5 folds,
  `t1/lam/_done_<recipe>_f<fold>`; resumable). If a training job died, relaunch the same command: it skips finished parts.
- Techniques (16, one interface): `techniques.py`. Per-case values: `build_tables.py WORKERS [lamella vesicle placenta]` -> `data/_work/overnight/tab/<case>.pkl`
  (cached; recomputes a case when its mask list or techniques.py changes). Lamella: 32 workers, -m 40, ~2 min. 3D: try 12 workers, -m 64 (not yet measured).
- Then: `uv run assemble.py` (tables into `design/`), `uv run designs.py` (all designs, `design/designs.csv.gz`, `choices.csv`, `random_groups.csv`).
- Analyses in `design/` (each seconds): `compare.py` (FROZEN scorer, A1/D1/D2/D6), `scorer_check.py`, `verdict.py` (Q7), `r1.py`, `r6.py` (D9), `r7.py` (router),
  `track6.py` (Q8). Check: `uv run shared/overnight/check_design_data.py workspaces/will/overnight/design`.
- Visual loop: `visual/visual.py ROUND TRUE PRED`, log in `visual/visual-log.md` (rounds 1-2 done: lamella vs background, Pt).

## Done (see results.tsv for numbers)
- Safety check 22:25. Scorer frozen 22:47. Leak review: none. Rung 1 (lamella) and rung 2 (all three datasets, 3D with 8 recipes) pushed;
  morning brief at the top of the plan, decision sheet D1 to D9 first pass.
- Track 1: lamella 8 recipes x 5 folds; vesicles and placenta 11 recipes x 2 halves; SynapseNet (outside, real labels) 8 recipes x 2 halves.
- R7 (do not ship the router), R1, R6, D5, D8, Q7, track 3, track 6, break test without the broken model (`notes/robustness.md`),
  label-free mistake kinds (`est_err_*`, D7 lamella 79% vs 68% baseline), `design/explanations.html` (first version),
  **the recommended judge in the app's format: `judge/overnight_judge.py` + `judge/params.json` (`judge/make_judge.py`), passes check-judge.**

## Running (check `launch --status`)
- tab-ves3 (vesicle tables, 11 masks, 10 workers, ~15 min per case per worker), tab-pla2 (placenta, 5 workers), tab-syn (SynapseNet, 6 workers).
  If one dies (OOM): relaunch the same build_tables command with fewer workers; finished cases are cached.

## Next, in order
1. When the 3D tables finish: `uv run assemble.py`; `OUTSIDE=1 uv run assemble.py` (SynapseNet -> design_outside/); `uv run designs.py`;
   all analyses in design/ (compare, r7, r1, verdict, r6, track3, track6, d5, d8 with `d8.py ../design_outside`, per_tech);
   `judge/make_judge.py`; `explain.py`. Rewrite the morning brief (rung 3), update the decision sheet.
2. Rung 4: the ONE final look: `FINAL=1 build_tables.py N vesicle placenta` (labelled volumes get real truth), `FINAL=1 uv run assemble.py`,
   then `compare.py --part sealed` and `--part labelled` with the leading design, `pillars` and `one_check`. Do not change anything after it.
3. Rung 5 (by 08:30): report at the top of the plan (replaces the brief), decision sheet filled with a draft ledger entry,
   `check_design_data.py --final` passes, push.
