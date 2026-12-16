# Overnight run, 15 to 16 Dec: state for whoever takes over

_Updated 16 Dec 03:10 by the overnight Claude. Plan: `docs/notes/2026-12-15-overnight-plan.md` (morning brief at top).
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

## Done (numbers in results.tsv; the report is at the top of docs/notes/2026-12-15-overnight-plan.md)
- All rungs: safety check, frozen scorer, track 1 (lamella 8 recipes, vesicles and placenta 11, SynapseNet 8), tables for every mask,
  all ten designs, R1, R6, R7 (do not ship), D5, D8, Q7, tracks 3 and 6, break test, failure search (`notes/failures.md`),
  new random folds x3, four visual rounds, **the one final look done (03:00; `notes/final_look.md`) — do not look again or change choices
  because of it**, judge in the app's format (`judge/`, simple recipe, params overnight-3-simple), decision sheet filled with a draft
  ledger entry, report written (03:15), `check_design_data.py --final` passes, explorer Results tab updated + deploy request in AGENTS.md.

## Running
- t1-mito (MitoEM training, 8 recipes, cross-tissue), then a waiting shell launches `run_mito.sh` (tables -> design_mito/, designs,
  compare_mito.md, d8_mito.md in design/out/). If the chain is lost: `shared/overnight/launch -n run-mito -m 60 -t 3 -- workspaces/will/overnight/run_mito.sh`.

## Next (reserve list, until 08:30)
1. M2: can a mask show whether a 2D or 3D method made it (one-mask values, test on held-out recipe families)?
2. Keep the report current; at 08:25 a last pass: re-run `check_design_data.py --final`, push.
