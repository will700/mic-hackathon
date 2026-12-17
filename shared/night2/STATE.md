# Night 2: state for whoever takes over

_17 Dec 00:25 UK. Run by a headless Claude (`night2-worker-*`), restarted by the `night2-keepalive` timer until 08:30 UK.
To stop it: `touch data/_work/night2/STOP` in the main checkout._

Jobs started 23:18 from Will's T3 worktree (`~/.t3/worktrees/mic-hackathon/t3-df7fee48-...`): `n2-cl-lam` writes its `out_*.md` and
`receipt_*.json` into THAT worktree's `shared/night2/`; copy them here before auditing. Jobs started by this runner write here. Caches: `data/_work/night2/`.

## Running
- `n2-cl-lam` (4A, GPU, cap 3 h from 23:18; ~9–12 min per fold×seed, 6 of 15 done at 00:10; if it times out, rerun the same command: it resumes from `rows.jsonl`).
- `n2-j100-audit2` (0.4, from 00:20, cap 3 h): rerun of `n2-j100-audit`, which hit its 1 h cap with nothing saved (deviation 3).
- `n2-e22-zero` (Z3, from 00:13, cap 32 GB; was at 22 GB at 00:22: if killed for memory, rerun at 48 GB).
- `n2-v7-em` (from 00:24): error maps of the judge v7 candidate on lamella `check`, through Yoel's `eval_errormaps.py`, to confirm the EM-3/EM-4 numbers end to end.
- `team-yoel-v6-own-models` (Yoel's request, started by Will's chat, not ours): running since ~00:12. Read `data/_work/team-runs/yoel-v6-own-models/log.txt` and `workspaces/yoel/judge-v6/out` when it ends.

## Finished
- `n2-cl-syn` (4B) 23:43, `n2-z3d` (Z1/Z2) 23:53, `n2-em0b` (EM-0) 00:07, `n2-em-zero` (EM-1/3/4) 00:08, `n2-prio-gen` (Obj 5) 00:10. All audit PASS. Results: Morning brief in the plan note.
- Judge v7 candidate built: `shared/night2/judge_v7_zero_nn.py` (v6 no models + EM-3 + EM-4 + 5C guard; ranks identical to v6), 4/4 `check-judge`, `test_judge_v7.py` ALL PASS.

## Next
- When `n2-v7-em` ends: torture tests `uv run workspaces/yoel/judge-audit/eval_suite.py --judge shared/night2/judge_v7_zero_nn.py:judge_v7_zero_nn --tasks torture`.
- When `n2-cl-lam`, `n2-j100-audit2`, `n2-e22-zero` end: copy outputs, audit, brief. Then figures (Rung 4), final report by 08:30.
