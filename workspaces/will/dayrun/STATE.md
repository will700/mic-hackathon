# Day run, 16 Dec: state for whoever takes over

_Updated 16 Dec 10:50 UK._ Plan and brief: `docs/notes/2026-12-16-day-run-ml-checks.md`. Trail: `results.tsv` (every experiment, one row).

## Where things are
- Worktree `/home/will/code/mic-hackathon-dayrun` (branch will/dayrun). Jobs via `shared/overnight/launch` (logs `data/_work/overnight/day-*.log`, max 4 jobs).
- **Launch jobs from the repo root with the script path (`uv run workspaces/will/dayrun/...`), never `cd` into a subfolder: a git rebase can recreate the folder and the job dies with "Current directory does not exist" (happened twice).**
- Use `date +%H:%M` for times in results.tsv (the Results tab sorts by them).
- Per-case caches under `data/_work/dayrun/{e1/<model>,e2,e3,e3sub,e4,e6,e8,e9,pairs,base}/` (rerun skips done cases); `truth.csv` = true quality of every mask (vote / proofread / SynapseNet label).
- `evaluate.py [prefixes]` -> `report.md` (truth = vote; loop + sealed). `FINAL=1 SHORTLIST='...'` -> `report_final.md` (labelled volumes, real labels; ALREADY USED ONCE, placenta there at 2x-down truth; full-res numbers in results.tsv row "Reference vs judge v5 by situation").
- Code: e1/sam_checks.py (SAM2, micro-sam), e1/baseline_given.py (overnight checks on given 3D masks), e2/feat_probe.py, e3/ensemble.py + e3/subsets.py, e4/rca.py, e5/pairs.py + pairs_analysis.py + lamella_combo.py, e6/maps.py, e7/robust.py, e8/transfer.py, e9/selftrain.py.
- **Deliverable:** `reference/` (reference_check.ref_agree, train_reference.py, validate.py, README). Weights `data/_work/dayrun/reference/{ves,pla}_u2d_s0.pt`.
- Results tab: day-run section in `shared/explorer/web/views/results.js`, pictures from `make_fig.py`; deploy request in AGENTS.md open questions.

## Done (numbers in results.tsv)
E1 (no use on given masks), E2 (same), E3 (lead: own-model reference), E3 small (1 model = 11), real-label look (holds), reference with weights + pipeline check, E4 (dead),
E5 (2 masks: reference picks; all masks: vesicles agreement, placenta level), lamella combination (no gain), E6 maps (75% in 10% vesicles), E7 seeds/damage (stable),
E8 transfer to SynapseNet (fails safe), E9 self-built reference on new data (0.96 spot), Results tab section.

## Running
- nothing.

## Next ideas
- Reference map vs one-mask maps on OUR model masks (E6 used given masks only).
- Lamella: still nothing beats loose pieces for one mask / energy_l1 for corrected-first; low expected return.
- MemBrain-seg: skipped (membranes, not vesicle labels; training data may overlap the vesicle data); say so in the brief.
