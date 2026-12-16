# Day run, 16 Dec: state for whoever takes over

_Updated 16 Dec 19:36 UK (restarts at 13:50 and 18:50). Tests come from shared/test-queue (tq.py). Times: always from date +%H:%M. Changes to what judge_with_reference_accept returns need Will's yes: put them in a new function._ Plan and brief: `docs/notes/2026-12-16-day-run-ml-checks.md`. Trail: `results.tsv` (every experiment, one row).

## Where things are
- Worktree `/home/will/code/mic-hackathon-dayrun` (branch will/dayrun). Jobs via `shared/overnight/launch` (logs `data/_work/overnight/day-*.log`, max 4 jobs).
- **Launch jobs from the repo root with the script path (`uv run workspaces/will/dayrun/...`), never `cd` into a subfolder: a git rebase can recreate the folder and the job dies with "Current directory does not exist" (happened twice).**
- Use `date +%H:%M` for times in results.tsv (the Results tab sorts by them).
- Per-case caches under `data/_work/dayrun/{e1/<model>,e2,e3,e3sub,e4,e6,e8,e9,pairs,base}/` (rerun skips done cases); `truth.csv` = true quality of every mask (vote / proofread / SynapseNet label).
- `evaluate.py [prefixes]` -> `report.md` (truth = vote; loop + sealed). `FINAL=1 SHORTLIST='...'` -> `report_final.md` (labelled volumes, real labels; ALREADY USED ONCE, placenta there at 2x-down truth; full-res numbers in results.tsv row "Reference vs judge v5 by situation").
- Code: e1/sam_checks.py (SAM2, micro-sam), e1/baseline_given.py (overnight checks on given 3D masks), e2/feat_probe.py, e3/ensemble.py + e3/subsets.py, e4/rca.py, e5/pairs.py + pairs_analysis.py + lamella_combo.py, e6/maps.py, e7/robust.py, e8/transfer.py, e9/selftrain.py.
- **Deliverable:** `reference/`: reference_check.ref_agree (vesicle, placenta, lamella; torch or onnxruntime), judge_with_reference.py (judge v5 + reference for 1-2 masks;
  `_accept` variant opt-in), train_reference.py, train_lamella.py, export_onnx.py, calibrate.py (+calibration.json), validate.py, README. Weights + ONNX in `data/_work/dayrun/reference/`.
  Check: `uv run --with onnxruntime shared/app/run.py check-judge workspaces/will/dayrun/reference/judge_with_reference.py:judge_with_reference --object vesicle`.
- Results tab: day-run section in `shared/explorer/web/views/results.js`, pictures from `make_fig.py`; deploy request in AGENTS.md open questions.

## Done (numbers in results.tsv)
E1 (no use on given masks), E2 (same), E3 (lead: own-model reference), E3 small (1 model = 11), real-label look (holds), reference with weights + pipeline check, E4 (dead),
E5 (2 masks: reference picks; all masks: vesicles agreement, placenta level), lamella combination (no gain), E6 maps (75% in 10% vesicles), E7 seeds/damage (stable),
E8 transfer to SynapseNet (fails safe), E9 self-built reference on new data (0.96 spot), Results tab section + test group, E10 reasons, E11 SAM2 in energy_l1 (no),
E12 Accept with one 3D mask (possible), E13 failure modes, E14 stricter reference (no), lamella two masks (fit_edge 75%), E6b maps on real model mistakes, E6c lamella map,
lamella reference with weights, wrapper made lighter (3D 1-2 masks skip v5 checks), E9b (2 volumes enough), train_own.py (self-built reference, 0.44 vesicles real labels), lamella several masks (reference hurts), E15 learning curve (~5 volumes), E12b lamella Accept, E9c mito (WITHDRAWN: indirect label path) and E9d clean mito (no gain), independent leak audit (no leak; cautions recorded), E16 size baseline (placenta gain over 'bigger is better' not shown; vesicles clear), E17 loop-trained reference + sealed-set cut-offs for the opt-in Accept judge, E18 recipe choice (u2d_s0 fine), E19 3D Accept with 3+ masks (floors), E20 blobs (reference sees them, size does not), _accept extended to 3+ masks, E21 16-bit lamella (nothing works: Review), E25 thickness penalty for vesicles (in ref_agree as order_value; Accept still on plain Dice), E22 (P1) shipped Accept on own model masks: vesicles break, placenta holds; _safe variant, E23 (P2) lamella Accept on own masks, E24 (P3) Fred one-piece robust + in judge, E26 all 67 volumes end to end (order = draft CSV), E27 judge_general + E30 nuclei (general judge works), E28 placenta duplicates (no), E29 roughness alone (no), E31 two references (no rescue for vesicle Accept), E23b lamella rerun with current judge; risk figure on the Results tab; E32 lab calibration, E33 order on model masks, E34 lamella agreement for model-only pools (judge_with_reference_accept_agree, proposal), E25b penalty via shipped path, E35 absolute lamella line (no), stray-crack reason named in the judge, E32b (Yoel: a lab's own limit per model, works), E32c (check the middle first), E36 small sets (reference beats agreement for 3-5 masks; judge_with_reference_accept_small), expert-review checks E37 (wrap harmless), E38 (keep rounded accept limits), E39 (vesicle CSV ties harmless), E40 (exact placenta copies once: helps, Will's call), E41 + E41b (Fred's average of ranks for 3-5 3D masks beats v6; v6's STAPLE at 5 vesicle masks is weak; report_e41.md), E44 (STAPLE right on real model masks: SynapseNet, MitoEM), E46 (v6 3D Accept with 3-5 given masks holds; replays E41 cache, ids recovered by replaying seeded draws), E47 (exact copies lift a mask under STAPLE: judge copies once) + E47b (seed families: no), E48 (STAPLE error map: level, keep), E49 (v6 16-bit lamella: plateau over erode_r, wide interval), E50 (judge_general one-mask map: keep), E51 (v6 two-mask lamella 80.1% reproduced). AGENTS open questions now grouped by person under '- **Open questions**' (no blank-line anchor). Audit done (16 Dec ~15:00): 3D bad line now leave-one-out (evaluate.fair_line; e22/loo_line.py); E22/E32/fix/risk figure re-run and numbers corrected everywhere.

## Running
- nothing; open queue items all need people (eyes, drawing, Giorgia, Will's yes for SynapseNet install or model calls, paid calls). Waiting for new items or replies; check tq.py and AGENTS open questions every ~10 min.

## Rules learned
- Do not score the deployed references (ves/pla_u2d_s0: loop+sealed; lam_l_s0: dev) on their own training data. Labelled 3D volumes have been looked at several times: no new choices from them.

## Next ideas
- Lamella: still nothing beats loose pieces for one mask / energy_l1 for corrected-first; low expected return.
- MemBrain-seg: skipped (membranes, not vesicle labels; training data may overlap the vesicle data); in the brief.
