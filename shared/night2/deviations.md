# Night 2 Deviations Log

_Every crash-fix, OOM adjustment, or time-box park during Night 2 MUST be logged below with exact timestamp, commit hash, traceback, and reason. Do NOT modify pre-registered hyperparameters silently._

- **Status:** 1 deviation so far (below). Initialized 2026-12-16, 21:55 UTC.

- **2026-12-16 23:54 UK, `n2-em0` (runner):** the plan's verbatim command passes `--3d-split sealed` to `workspaces/yoel/judge-audit/eval_errormaps.py`, whose argparse accepts only `labelled` or `unlabelled` (its own docstring calls the unlabelled given volumes "sealed"). It exited 2 at once: `eval_errormaps.py: error: argument --3d-split: invalid choice: 'sealed' (choose from labelled, unlabelled)`. Relaunched unchanged except `--3d-split unlabelled`, as `n2-em0b`. No script edited (it is Yoel's workspace).
