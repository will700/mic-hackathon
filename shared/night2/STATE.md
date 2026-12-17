# Night 2: state for whoever takes over

_17 Dec 02:45 UK. Run by a headless Claude (`night2-worker-*`), restarted by the `night2-keepalive` timer until 08:30 UK.
To stop it: `touch data/_work/night2/STOP` in the main checkout. Results so far: Morning brief in `docs/notes/2026-12-16-overnight-plan-night-2.md`._

Jobs started 23:18 from Will's T3 worktree (`~/.t3/worktrees/mic-hackathon/t3-df7fee48-...`) wrote `out_*.md`/`receipt_*.json` into THAT
worktree's `shared/night2/` (all copied here). `n2-j100-audit2` was started by this runner and writes here. Caches: `data/_work/night2/`.

## Running
- `n2-j100-audit2` (Track 0.4, from 00:20, cap 3 h → 03:20; prints only at the end, caches nothing). If it times out: rerun with `-t 4` (the maximum); if that also fails, report it as not measured.
- `team-yoel-v6-own-models` (Yoel's request, Will's chat; NOT ours): hung since 01:24 after OOM kills; ends 03:11 by its cap. Lamella read (above). Do not restart it.

## Finished (all copied, audited)
- 4B `n2-cl-syn` PASS; Z1/Z2 `n2-z3d` PASS (gates missed); EM-0 `n2-em0b`; EM `n2-em-zero` PASS (EM-3, EM-4 pass; EM-1 missed);
  Obj 5 `n2-prio-gen` PASS; Z3 `n2-e22-zero` PASS (gate not usable); 4A `n2-cl-lam` audit FAIL by its sanity flag (K=10 clear win, K=3/5 noise).
- Judge v7 candidate `shared/night2/judge_v7_zero_nn.py` + `test_judge_v7.py` (ALL PASS), 4/4 check-judge, torture 26/27 (v6's own failure).
- Figures `shared/night2/figures/` (`figures.py`); explorer Results section + experiment list; deploy request in AGENTS.md.
- Unrun `shared/night2/eval_holdout_locked.py` (dev dry run OK).

## Next
- Read `n2-j100-audit2` when it ends; brief.
- 08:00–08:30: `uv run shared/night2/audit_night2.py`, final Morning Report (replace the brief), push. Stop at 08:30.
