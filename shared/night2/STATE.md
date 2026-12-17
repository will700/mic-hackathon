# Night 2: state for whoever takes over

_16 Dec 23:50 UK. Run by a headless Claude (`night2-worker-*`), restarted by the `night2-keepalive` timer until 08:30 UK.
To stop it: `touch data/_work/night2/STOP` in the main checkout._

Jobs started 23:18 from Will's T3 worktree (`~/.t3/worktrees/mic-hackathon/t3-df7fee48-...`) write their `out_*.md` and `receipt_*.json`
into THAT worktree's `shared/night2/`; copy them here before auditing. Jobs started by this runner write here. Caches: `data/_work/night2/`.

## Running
- `n2-cl-lam` (GPU, cap 3 h from 23:18; ~12 min per fold×seed × 15 → may time out; rerun the same command to resume from `rows.jsonl`).
- `n2-j100-audit` (GPU/CPU), `n2-e22-zero` (CPU, 00:13, cap 32 GB: deviation).
- `n2-v6-own` = Yoel's request `yoel-v6-own-models`: Will said yes; his chat starts it with `team-run`. Not started at 23:50. Not ours.

## Finished
- `n2-prio-gen` (Obj 5), exit 0, 00:10, audit PASS: 5C guard passes; 5A mixed; 5B no gate.
- `n2-em-zero` (EM-1/3/4), exit 0, 00:08, audit PASS: EM-3 and EM-4 gates passed on `check`, EM-1 missed (R@10%).
- `n2-em0b` (EM-0 baseline), exit 0, 00:07: `out_em0_baseline.md`.
- `n2-z3d` (Z1/Z2), exit 0, 23:53, audit PASS: all gates missed on labelled volumes.
- `n2-cl-syn` (4B), exit 0, 23:43, audit PASS. Gate missed just (CI lower bound −0.014 / −0.000). See Morning brief in the plan note.

## Waiting (launcher allows 4 jobs)
- Nothing of the plan; next: Rung 3 (`judge_v7` candidate from green results), after `n2-cl-lam`, `n2-j100-audit`, `n2-e22-zero`.
