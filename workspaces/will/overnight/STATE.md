# Overnight run, 15 to 16 Dec: state for whoever takes over

_Updated by the overnight Claude. Plan: `docs/notes/2026-12-15-overnight-plan.md`. Decision sheet: `docs/notes/2026-12-15-judge-design-decision.md`._

## Where things are
- Worktree `/home/will/code/mic-hackathon-overnight` (branch will/overnight, pushed to main). Stop file: `data/_work/overnight/STOP`.
- Jobs go through `shared/overnight/launch`; logs in `data/_work/overnight/NAME.log`.
- Track 1 (real model masks): `track1/prep3d.py` (votes, split), `track1/train3d.py ves|pla` (8 recipes x 2 halves),
  `track1/trainlam.py` (8 recipes x 5 dev folds). Masks in `data/_work/overnight/t1/`.
- Techniques: `techniques.py` (15, one interface). Per-case values: `build_tables.py WORKERS [datasets]` -> `data/_work/overnight/tab/*.pkl`.
- Tables: `assemble.py` -> `design/*.csv.gz`. Designs: `designs.py` -> `design/designs.csv.gz`. Scorer (FROZEN 22:47): `design/compare.py`,
  checked by `design/scorer_check.py`.

## Done
- Safety check passed 22:25. Scorer frozen 22:47.

## Running
- t1-ves, t1-pla, t1-lam (GPU).

## Next
- 3D tables once track 1 masks exist; rung 1 push by 01:00 with lamella + first 3D.
