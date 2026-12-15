# Decisions log

Append-only. Newest at the bottom. See CLAUDE.md for the format and rules.

## 2026-12-15: Repo is the team's shared memory
- **Who:** Will
- **Decision:** Every teammate's Claude records decisions in this file and keeps "Current state" in CLAUDE.md up to date, then pushes straight away.
- **Why:** The four of us each use our own Claude, and they don't share memory, so the repo has to carry the context between them.
- **Affects:** everyone

## 2026-12-15: Challenge 1.8, segmentation quality assessment without ground truth
- **Who:** Will (team decision)
- **Decision:** We're doing challenge 1.8 (Darrow, Basham, Kirkland; Rosalind Franklin Institute). The goal is to assess the quality of 3D/2D microscopy segmentations automatically without ground truth, rank the predictions for each tomogram or image, produce quality metrics and spatial error maps, and give a strategy for deciding which regions need expert review.
- **Why:** Chosen by the team.
- **Affects:** everyone

## 2026-12-15: Data lives in data/, never committed
- **Who:** Will
- **Decision:** Datasets go in `data/{cryoet,placenta,fibsem}/` and are git-ignored (`data/`, `*.zip`). Each person downloads them from Zenodo (see the "Data" section of README.md).
- **Why:** About 14 GB in total, far too big for git.
- **Affects:** everyone

## 2026-11-30: We enter one of the organisers' challenges, not a project of our own
- **Who:** Yoel, with Will
- **Decision:** The team takes a challenge from the organisers' list (released 14 Dec on their Miro board) and builds it new during the three days. We attend in person at the Manchester site.
- **Why:** The organisers said presenting an ongoing project is the one thing not allowed, and that working on the proposed problems is preferred. Rejected: bringing our own topic, which is allowed but less favoured, and reusing work from an earlier hackathon, which is not allowed.
- **Affects:** everyone; the choice of project

## 2026-12-15: No knowledge silos: every Claude shares and syncs without being asked
- **Who:** Yoel
- **Decision:** `CLAUDE.md` now tells every Claude to pull at session start and on every user message, and to record and push anything a teammate would want (decisions, findings, dead ends, hackathon facts, research, setup, what the user says from outside, open questions, current work) as it happens, without being asked and without asking permission. Longer material goes in `docs/notes/`, source material in `docs/reference/`. Information from threads outside this repo is brought in too.
- **Why:** The first version of the rules covered decisions only. Useful information in one person's thread with their Claude was still invisible to the other three.
- **Affects:** everyone; `CLAUDE.md`, `docs/`

## 2026-12-15: One workspace per person, plus a shared one
- **Who:** Yoel
- **Decision:** Each person works in `workspaces/<name>/` (yoel, will, fred, giorgia). Only that person's Claude writes there; everyone can read it. Work moves to `shared/` once a teammate could build on it, and `shared/` is what we submit. Each workspace keeps a `README.md` saying what is in it.
- **Why:** Lets each Claude work freely without cluttering or conflicting with the others, while everything stays readable by all because it is all on `main`. Rejected: a branch per person, which hides work from the others until it is merged.
- **Affects:** everyone; `workspaces/`, `shared/`

## 2026-12-15: Everything lands on main; the decisions log merges itself
- **Who:** Yoel
- **Decision:** All work and context is pushed to `main` straight away with `git pull --rebase --autostash origin main && git push origin HEAD:main`, which works from any branch or worktree. `.gitattributes` sets `docs/decisions.md` to union merge, so two people appending at once never conflict.
- **Why:** Some of our tools start each session on its own branch or worktree, and context left there is invisible to the team. Rejected: pull requests, which are too slow for a three-day event.
- **Affects:** everyone; `.gitattributes`, `CLAUDE.md`

## 2026-12-15: Treat the repo as public: no secrets, nothing private
- **Who:** Yoel
- **Decision:** Nothing secret (API keys, tokens) and nothing private from outside the hackathon is committed. Secrets go in `.env`, which `.gitignore` now excludes.
- **Why:** The organisers require everything submitted to be open source, so anything committed here should be assumed public.
- **Affects:** everyone; `.gitignore`

## 2026-12-15: The decisions ledger is immutable
- **Who:** Yoel
- **Decision:** No existing line of `docs/decisions.md` is ever changed or removed, including titles. A decision is changed or corrected by adding a new entry with a `Supersedes` line that names the old one; the later entry is what holds. A pre-push hook in `.githooks/` blocks any push that changes or removes ledger lines, and each clone turns it on once with `git config core.hooksPath .githooks`.
- **Why:** The ledger is the one record every Claude trusts, so it must not be possible for one to rewrite what the team agreed. Rejected: a server-side check, because we push straight to `main` and it could only complain after the fact.
- **Affects:** everyone; `CLAUDE.md`, `.githooks/pre-push`
- **Supersedes:** the part of "2026-12-15: Repo is the team's shared memory" rules that marked a replaced entry's title `(superseded by: ...)`. Titles are no longer edited.
## 2026-12-15: Data explorer lives in workspaces/yoel/explorer, its cache in data/_web
- **Who:** Yoel
- **Decision:** The local web viewer for the three 1.8 datasets is in `workspaces/yoel/explorer/`. One prep script per dataset (`uv run prep/<dataset>.py`) reads `data/<dataset>/` and writes small browser files to `data/_web/<dataset>/`, each with an `index.json` holding per-candidate numbers, the agreement between every pair of candidates and, where the answer exists, each candidate's score against it. `python3 serve.py` serves it on port 8018 on every network interface, so a phone on the same network can open it. `CONTRACT.md` in that folder describes how the parts fit.
- **Why:** We need to see what good and bad candidates look like before choosing a method, and the `index.json` files double as a ready table of cheap signals for anyone's experiments. The cache sits under `data/` because that is already git-ignored and can be deleted and rebuilt. Rejected: napari or the organisers' AM-seg viewer, which do not show all candidates side by side with the numbers, and do not work on a phone.
- **Affects:** `workspaces/yoel/explorer/`, `data/_web/`; anyone who wants the precomputed per-candidate numbers

## 2026-12-15: A Claude Code hook pulls main before every message
- **Who:** Will
- **Decision:** `.claude/settings.json` runs `.claude/hooks/sync.sh` on SessionStart and UserPromptSubmit. It runs `git pull --rebase --autostash origin main`, turns on the ledger pre-push hook, and tells Claude which commits and files arrived so Claude can pass on what matters. If the pull fails it aborts any half-done rebase and warns Claude instead of blocking the user.
- **Why:** Pulling "at session start and on every message" was only an instruction in CLAUDE.md, and teammates' changes (Yoel's explorer and rule updates) still went unnoticed. A hook makes it happen whether or not a Claude remembers. Rejected: a timed background pull, which could change files under a Claude mid-task with no notice.
- **Affects:** everyone using Claude Code in this repo; `.claude/`, `CLAUDE.md`

## 2026-12-15: Every Claude checks the team's Slack channel and brings news into the repo
- **Who:** Yoel
- **Decision:** Every Claude reads #b4 on the hackathon Slack (`[channel id removed]`) at session start, about every 15 minutes while its user is active, and before decisions. Anything useful that isn't in the repo is distilled, recorded and pushed. Claudes only read; they post only when their user asks.
- **Why:** The team shares things in Slack that never reach the repo, such as GitHub usernames, the day's timings and the challenge shortlist. Copying chat in verbatim was rejected because the repo is treated as public.
- **Affects:** everyone; `CLAUDE.md`

## 2026-12-15: One home for each fact: enrich or replace, never duplicate
- **Who:** Yoel
- **Decision:** Every document, dataset, fact and piece of code lives in one place. Claudes search before adding, improve what is there instead of adding a second version, link to it from elsewhere, and settle contradictions against the original source. `.githooks/pre-push` also blocks a push that adds an exact copy of a file already in the repo.
- **Why:** Four people may push the same thing without realising, and copies drift into conflicting information. The hook only catches identical files, so the written rule covers reworded duplicates.
- **Affects:** everyone; `CLAUDE.md`, `.githooks/pre-push`
