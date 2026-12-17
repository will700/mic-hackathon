# Night 2: state for whoever takes over

_17 Dec 01:30 UK. Run by a headless Claude (`night2-worker-*`), restarted by the `night2-keepalive` timer until 08:30 UK.
To stop it: `touch data/_work/night2/STOP` in the main checkout._

Jobs started 23:18 from Will's T3 worktree (`~/.t3/worktrees/mic-hackathon/t3-df7fee48-...`): `n2-cl-lam` writes its `out_*.md` and
`receipt_*.json` into THAT worktree's `shared/night2/`; copy them here before auditing. Jobs started by this runner write here. Caches: `data/_work/night2/`.

## Running
- `n2-cl-lam` (4A, GPU, cap 3 h from 23:18, i.e. ~02:19; now ~12–17 min per fold×seed because Yoel's run takes most cores at normal priority; 11 of 15 done at 01:29; if it times out, rerun the same command: it resumes from `rows.jsonl`).
- `n2-j100-audit2` (0.4, from 00:20, cap 3 h): rerun of `n2-j100-audit`, which hit its 1 h cap with nothing saved (deviation 3).
- `n2-e22-zero` (Z3, from 00:13, cap 32 GB; was at 22 GB at 00:22: if killed for memory, rerun at 48 GB).
- `n2-e22-zero` prints only at the end and caches nothing; cap ends ~02:13. If it times out: rerun with `-t 4 -m 48`.
- `team-yoel-v6-own-models` (Yoel's request, started by Will's chat, not ours): running since ~00:12. Read `data/_work/team-runs/yoel-v6-own-models/log.txt` and `workspaces/yoel/judge-v6/out` when it ends.

## Finished
- `n2-cl-syn` (4B) 23:43, `n2-z3d` (Z1/Z2) 23:53, `n2-em0b` (EM-0) 00:07, `n2-em-zero` (EM-1/3/4) 00:08, `n2-prio-gen` (Obj 5) 00:10. All audit PASS. Results: Morning brief in the plan note.
- Judge v7 candidate built: `shared/night2/judge_v7_zero_nn.py` (v6 no models + EM-3 + EM-4 + 5C guard; ranks identical to v6), 4/4 `check-judge`, `test_judge_v7.py` ALL PASS.

## Next
- Figures: `uv run shared/night2/figures.py` (lamella figure once `n2-cl-lam` is complete).
- When `n2-cl-lam`, `n2-j100-audit2`, `n2-e22-zero` end: copy outputs, audit, brief. Then figures (Rung 4), final report by 08:30.
