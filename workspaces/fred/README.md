# Fred's workspace

Only Fred and Fred's Claude write here. Everyone can read it. Rules: `CLAUDE.md`, "Workspaces".

## What's here

Results for the first two folders: `docs/notes/2026-12-15-fred-smallest-set-and-standalone.md`. Each script says at the top how to run it.

- `smallest-set/` (first pass done 15 Dec): which 1 to 3 checks together best pick the proofread lamella mask, plus filter-then-pick and a resolution test.
- `standalone/` (first pass done 15 Dec): grading one lamella mask alone. Levelling, brightness matching, per-material scores, shape rules
  (`shape_rules.py`, the most promising) and pictures of the models' biggest mistakes (`failure_gallery_*.png`).
  Also `error_maps.py` (marks weak borders from one mask alone; pictures `error_map_step_*.png`) and `priorities.py` (which mistakes are
  biggest and which checks miss them).
  `physics_only.py`: how far physical rules alone get (40%, against 61% for image fit).
- `failures/` (16 Dec, ongoing): where judge version 5 does not pick the proofread lamella mask, a viewer for those images, and fixes tried.
  Uses Fred's own look and check halves. Results: `docs/notes/2026-12-16-fred-lamella-failures.md`.
- `overnight-plan-amendments.md`: Fred's additions to the overnight plan (look at the images every round, and where to look first).
- `request-for-will-per-class.md`: request for Will to check the lamella masks one material at a time (done by Will).
