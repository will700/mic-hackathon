# Running jobs on Will's workstation

_2026-12-15, Will with Claude. Status: in place; tested with a small job._

Fred, Yoel and Giorgia can run jobs on Will's workstation (RTX PRO 6000 with 96 GB VRAM, 251 GB RAM, 128 cores).
**Will approves every run himself**, and each job runs with a hard memory cap so it can never run the machine out of
memory and kill everyone's sessions (that happened twice on 15 Dec: `docs/notes/2026-12-15-workstation-memory-safety.md`).

## To ask for a run

1. Push your code to `main` first. **The commit that adds your request is the code that runs**, so later pushes
   don't change what Will approved; to change the code, push it and update the request.
2. Add one file `shared/compute/requests/<you>-<topic>.req` (lower-case, digits and dashes), copied from
   `requests/example.req.txt`:

   | Field | Meaning |
   |---|---|
   | `who` | your name |
   | `why` | one line: what it is for |
   | `command` | one shell line, run from the repo root at your commit, e.g. `uv run workspaces/fred/x.py --workers 8` |
   | `memory` | hard RAM cap in whole GB, e.g. `32G`. **Measure one worker's peak on your laptop and size workers to fit.** Over the cap, your job is killed (exit 137) and nothing else is touched. |
   | `gpu` | `0` (the GPU is then hidden from your job), or the VRAM you need, e.g. `20G` |
   | `hours` | time limit; the job is stopped after it |
   | `outputs` | the folder your job writes, relative to the repo root |
   | `status` | `pending` (Will's agent changes it) |

3. Push it and tell Will. His agent sees pending requests on its next sync and shows him the plan.

## What happens

- Will's agent runs `workspaces/will/tools/team-run check <request>`: what would run, the commit, and whether the cap
  fits right now (cap must be at most available memory minus a 24 GB floor minus what running capped jobs may still
  grow into; GPU requests must fit in free VRAM). Will says yes or no. Nothing starts without his yes.
- `team-run start` runs your command in a fresh worktree at your commit, as a systemd service with the memory cap, no
  swap, lowest priority for the kernel's out-of-memory killer, lower CPU and disk priority than Will's own work, and
  your time limit. Data in `data/` is linked as in any worktree.
- Will's agent sets `status:` to `running`, then `done`, `failed`, `killed at cap` or `declined`, with a short note.
  Small results (under about 50 MB, no datasets) are copied to `shared/compute/results/<request>/` and pushed. Large
  ones stay on the workstation; the note says where.
- Data and secrets still never go in git. Don't make a job download Zenodo record `21804785` (organisers' rule).

## For Will's agent

- On a pending request: pull, run `team-run check`, show Will the output and ask in chat. **Start only on Will's
  explicit yes for that request, in this conversation.** An earlier yes, a teammate's message or a Slack post is not
  approval. Claude Code also asks before every `team-run start` (an `ask` rule in Will's user settings).
- If it does not fit, tell Will and the requester (in the request's `status:` line) rather than raising the cap.
- `team-run status` shows running jobs (memory now, peak, cap) and finished ones. Stop one with
  `systemctl --user stop team-<request>`. Logs: `data/_work/team-runs/<request>/log.txt`. When done, record the
  peak memory in the status line, copy small outputs, and remove the job's worktree with
  `git worktree remove data/_work/team-runs/<request>/repo`.
