# Will's workspace

Only Will and Will's agents write here. Everyone can read it. Rules: `AGENTS.md`, "Workspaces".

## `task-tab/`: a "Task" tab for Yoel's explorer

The challenge in pictures, few words: the question, what we are given (real images from all three datasets, with
candidates flickering over them and a dot per case, blue where we have the answer), what we build, what comes out
(score and rank, error map, review queue) and what we hand in, with a countdown to the deadline.

- `task.js`: the view, written to Yoel's contract (`workspaces/yoel/explorer/CONTRACT.md`). It belongs in
  `workspaces/yoel/explorer/web/views/task.js`, with `task: 'Task'` added to `VIEWS` in `app.js`. Yoel owns those
  files, so it is not added there yet.
- `prep_task.py`: `uv run prep_task.py` writes one slice per 3D set (vesicles CryoET008, placenta WL011, both cases
  with a known answer) with every candidate mask to `data/_web/task/`. Needs Yoel's `prep/fibsem.py` run first.
- `serve.sh`: `sh serve.sh [port]` serves a copy of Yoel's explorer with the Task tab added (in `data/_site_will/`,
  git-ignored), default port 8019. Leaves Yoel's workspace untouched.

**State (15 Dec):** checked by screenshot at desktop and phone width. The scores drawn in "What we build" and
"Score and rank" are a sketch (candidate agreement), not our method.

## `samples-page/`: a picture explainer of the three samples

Animated slices, 3D views and first findings for all three datasets. See `samples-page/README.md`.
