# Night 2: state for whoever takes over

_17 Dec 07:40 UK. Will (04:20, via AFTER_PRIMARY.md): 08:30 report checkpoint, then keep computing until 11:00._ Run by a headless Claude (`night2-worker-*`), restarted by the `night2-keepalive` timer until 08:30 UK.
To stop it: `touch data/_work/night2/STOP` in the main checkout. Results so far: Morning brief in `docs/notes/2026-12-16-overnight-plan-night-2.md`._

Jobs started 23:18 from Will's T3 worktree (`~/.t3/worktrees/mic-hackathon/t3-df7fee48-...`) wrote `out_*.md`/`receipt_*.json` into THAT
worktree's `shared/night2/` (all copied here). `n2-j100-audit2` was started by this runner and writes here. Caches: `data/_work/night2/`.

## Running
- `n2-cl-lam-curve-f34` (from 06:20, cap 4 h): same curve, folds 3 and 4 only (`run_curve_folds.py`), sharing rows.jsonl. When both end: rerun `closed_loop_lamella_curve.py` once (skips cached units) for the full report.
- `n2-cl-lam-curve2` (AFTER_PRIMARY GPU #2, from 05:10, cap 4 h, 8 GB RAM; two crash fixes logged): 5 folds × 5 seeds, K = 10/15/20; resumes from its rows if rerun. Its K = 10 is an independent replication of 4A's one clear win.
- Curve partial any time: `uv run shared/night2/curve_partial.py` (complete fold×seed units only; 13/25 at 07:35).
- CPU #2 robustness: done 05:53 (`out_robustness_v7.md`). Not claimed: CPU #3 triage savings, GPU #4 R2.
- `n2-j100-shards3` (Track 0.4, from 07:25, cap 3 h): resumes the sharded audit (291 of 396 done at 07:25); when all 396 are done run `uv run shared/night2/judge100_own_audit_sharded.py --merge` (writes the full report + receipt) and update the brief.
- `team-yoel-v6-own-models` ended 03:11 by its cap (hung since 01:24 after OOM kills); lamella complete, vesicles 33 volumes, placenta none. Not ours to restart.

## Another session also works here (Will's side; commits 7801a5a, 285697c)
- It runs `n2-cl-syn-v6` (GPU, 4B with 8 seeds + judge-v6 pick) and started `team-yoel-v6-own-models-volumes`. It wrote R1 (`out_r1_rcps_audit.md`),
  the EM-3 red calibration and the v7 placenta tie-break. This runner does not touch its jobs or files; it reads them for the final report.

## Finished (all copied, audited)
- 4B `n2-cl-syn` PASS; Z1/Z2 `n2-z3d` PASS (gates missed); EM-0 `n2-em0b`; EM `n2-em-zero` PASS (EM-3, EM-4 pass; EM-1 missed);
  Obj 5 `n2-prio-gen` PASS; Z3 `n2-e22-zero` PASS (gate not usable); 4A `n2-cl-lam` audit FAIL by its sanity flag (K=10 clear win, K=3/5 noise).
- MitoEM `n2-cl-mito` (own sanity pass, not significant); 4B 8-seed `n2-cl-syn-v6` (second session); robustness v7; 3D error maps labelled.
- Judge v7 candidate `shared/night2/judge_v7_zero_nn.py` + `test_judge_v7.py` (ALL PASS), 4/4 check-judge, torture 27/27 after the second session's placenta tie fix.
- Figures `shared/night2/figures/` (`figures.py`); explorer Results section + experiment list; deploy request in AGENTS.md.
- Unrun `shared/night2/eval_holdout_locked.py` (dev dry run OK).

## Next
- Morning Report draft is at the top of the plan note (pushed 07:30). 08:00–08:30: `audit_night2.py`, `figures.py`, `curve_partial.py`, refresh the report, push.
- After 08:30 until 11:00: full Track 0.4 merge when shards3 ends; curve partial/full; read Yoel's v6-own-models-volumes when it ends (read-only). Stop at 11:00 or STOP.
