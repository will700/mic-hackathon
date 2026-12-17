# Night 2: state for whoever takes over

_17 Dec 10:05 UK. **Night 2 runner finished: no jobs running, backlog done.** Will (04:20, via AFTER_PRIMARY.md): 08:30 report checkpoint, then keep computing until 11:00._ Run by a headless Claude (`night2-worker-*`), restarted by the `night2-keepalive` timer until 08:30 UK.
To stop it: `touch data/_work/night2/STOP` in the main checkout. Results so far: Morning brief in `docs/notes/2026-12-16-overnight-plan-night-2.md`._

Jobs started 23:18 from Will's T3 worktree (`~/.t3/worktrees/mic-hackathon/t3-df7fee48-...`) wrote `out_*.md`/`receipt_*.json` into THAT
worktree's `shared/night2/` (all copied here). `n2-j100-audit2` was started by this runner and writes here. Caches: `data/_work/night2/`.

## Running
- Nothing.
- Earlier `team-yoel-v6-own-models` ended 03:11 by its cap (hung after OOM kills): lamella complete, vesicles 33 volumes, placenta none.

## Another session also works here (Will's side; commits 7801a5a, 285697c)
- It runs `n2-cl-syn-v6` (GPU, 4B with 8 seeds + judge-v6 pick) and started `team-yoel-v6-own-models-volumes`. It wrote R1 (`out_r1_rcps_audit.md`),
  the EM-3 red calibration and the v7 placenta tie-break. This runner does not touch its jobs or files; it reads them for the final report.

## Finished (all copied, audited)
- K = 3/5 extra complete 10:00 (`out_closed_loop_lamella_curve_small.md`): picks beat random at 5, not at 3.
- Yoel's `yoel-v6-own-models-volumes` ended by cap 07:52: vesicle report read-only in `out_v6_own_models_vesicle_partial.md`; placenta not run.
- Lamella curve complete 08:40 (25 runs): `out_closed_loop_lamella_curve.md`, figure `closed_loop_lamella_curve.png`; `curve2` stopped by the runner after fold 2 (deviations.md).
- Track 0.4 complete 08:18 (396 draws): `out_judge100_own_audit.md` + receipt (audit PASS).
- 4B `n2-cl-syn` PASS; Z1/Z2 `n2-z3d` PASS (gates missed); EM-0 `n2-em0b`; EM `n2-em-zero` PASS (EM-3, EM-4 pass; EM-1 missed);
  Obj 5 `n2-prio-gen` PASS; Z3 `n2-e22-zero` PASS (gate not usable); 4A `n2-cl-lam` audit FAIL by its sanity flag (K=10 clear win, K=3/5 noise).
- MitoEM `n2-cl-mito` (own sanity pass, not significant); 4B 8-seed `n2-cl-syn-v6` (second session); robustness v7; 3D error maps labelled.
- Judge v7 candidate `shared/night2/judge_v7_zero_nn.py` + `test_judge_v7.py` (ALL PASS), 4/4 check-judge, torture 27/27 after the second session's placenta tie fix.
- Figures `shared/night2/figures/` (`figures.py`); explorer Results section + experiment list; deploy request in AGENTS.md.
- Unrun `shared/night2/eval_holdout_locked.py` (dev dry run OK).

## After 10:00 (restarted runner)
- Checked the queue: nothing left that the runner may or should run (CPU #3 would repeat Yoel's adaptive-triage work; GPU #4 is R2, skip unless asked, and its window ended at 07:30; test-queue items need people). Logged in `deviations.md`. Runner stopped 10:10 UK.
- 10:10 restart by the keepalive timer checked again: no jobs running, GPU idle, nothing in the queue that fits before 11:00 (the shortest useful rerun, more MitoEM seeds, took 69 min last time, and the K = 3 lamella case needs a larger design, not a quick extra). Stopped without starting compute.

## Next (for people)
- Read the Night 2 Morning Report at the top of `docs/notes/2026-12-16-overnight-plan-night-2.md`. Final audit 10:05: 7 PASS, 1 FAIL (`closed_loop_lamella`, its own sanity flag).
- Open: placenta part of `yoel-v6-own-models-volumes` (needs Will's yes to rerun); deploy request for the Results tab; holdout run needs all four.
