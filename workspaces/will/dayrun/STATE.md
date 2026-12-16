# Day run, 16 Dec: state for whoever takes over

_Updated 16 Dec 09:45._ Plan: `docs/notes/2026-12-16-day-run-ml-checks.md`. Trail: `results.tsv`.

## Where things are
- Worktree `/home/will/code/mic-hackathon-dayrun` (branch will/dayrun). Jobs via `shared/overnight/launch` (logs in `data/_work/overnight/day-*.log`).
- E1 code: `e1/sam_checks.py MODEL DATASET` (SAM2 / micro-sam; per-case cache `data/_work/dayrun/e1/{model}/{case}.json`, rerun skips done cases).
  `e1/baseline_given.py` = overnight one-mask checks + agreement on the GIVEN 3D masks (`data/_work/dayrun/base/`).
- **Launch jobs from the repo root with the script path (`uv run workspaces/will/dayrun/...`), never `cd` into a subfolder: a git rebase can recreate the folder and the job dies with "Current directory does not exist" (happened twice).**
- Memory: sam_checks ~2.5 GB RSS, ~3 GB GPU; baseline_given ~2.2 GB per worker (placenta 42 s per volume).
- Notes: DINOv2 for lamella top-1 is already a dead end (15 Dec sweep, `docs/notes/2026-12-15-lamella-signal-sweep.md`), so E2 on lamella tests spotting bad given model masks only, and 3D.

## Running (10:45)
- day-e1-sam2 (synapse left), day-e1-msamlo (micro-sam second try: automatic-segment thresholds 0.4/0.7 because at 0.7/0.9 it kept none), day-e2 (SAM2-encoder and DINOv2-small probe), day-e4 (RCA lamella).
- Done: day-e1-microsam, day-base-given, E3 (`e3/ensemble.py`, all four datasets incl. lamella: Yoel released that claim 09:24).

## First numbers (lamella, `report.md`)
- One given lamella model mask, spot worst quarter: nothing new beats loose pieces 0.84; sam2_amg_bf 0.78, e3_ens_dice 0.79. Corrected-mask-first: all new checks 25-37%, near luck.

## Next
- e1/evaluate.py: lamella (a) top-1 of the corrected mask among 4, (b) spot worst quarter of the 3 given models; 3D given (truth = vote), own masks, SynapseNet.
- E2 DINOv2 features, E3 uncertainty from own 3D models, E4 RCA lamella.
