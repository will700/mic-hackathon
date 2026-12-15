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

## Done
- Safety check 22:25. Scorer frozen 22:47 (self-check passed). Leak review: none.
- Rung 1 pushed (lamella, 3 given models + l_s0): D1, D6, D9, Q7, R1, R6, R7 first pass, track 6. Morning brief written.
- `shape_layer` (Pt covers lamella width) added 23:35 after visual round 2.

## Running (check `launch --status`)
- t1-ves (all 8 vesicle recipes in order), t1-ves3d (u3d_few, u3d_s1, u3d_s0), t1-pla (all 8 placenta), t1-lam (8 lamella recipes).

## Next, in order
1. As soon as a launch slot frees: `build_tables.py 12 vesicle placenta` (cases need >= 3 masks), then lamella again (techniques changed),
   assemble, designs, then all analyses. **First 3D answer: does agreement still win on real model masks (compare.py spot/pick, many)?**
2. Rung 2 (by 03:00): rewrite the morning brief, fill decision sheet (D2, D3=R7, D7), Q7 with all masks, R1/R7 with 11 lamella masks and 3D.
3. Rung 3 (by 05:30): track 3 mistakes x technique (`masks.csv.gz` err_* vs scores), R5, check_design_data passes.
4. Rung 4-5: break the leading design; ONE final look: `FINAL=1` build for labelled volumes + `FINAL=1 assemble.py`, then `compare.py --part sealed/labelled`;
   explanations.html; report at top of the plan; `check_design_data.py --final`.
