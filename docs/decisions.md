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

## 2026-12-15: Shared agent rules live in AGENTS.md with high-agency operating principles
- **Who:** Yoel
- **Decision:** All shared team rules and "Current state" move to `AGENTS.md` as the single canonical home, with wording generalised to every AI agent (Claude, Gemini, Codex and others). `CLAUDE.md` (importing `@AGENTS.md`) and `GEMINI.md` (importing `@./AGENTS.md`) stay as thin wrappers so Claude Code, Gemini CLI, Antigravity, Codex and other tools all load the same rules without duplicating them. `AGENTS.md` also adds an "Operate with high agency" section (own the goal, act on reversible choices, solve blockers, verify against reality, push back with evidence, finish the whole loop, while respecting hard guardrails) and requires pulling `main` before starting each new piece of work in a long task.
- **Why:** The team uses multiple coding agents (Claude, Gemini, Codex), and Claude-only rules in `CLAUDE.md` weren't loaded by Codex or Gemini. One canonical `AGENTS.md` with thin `@`-import wrappers obeys "One home for each fact" and passes the exact-copy pre-push hook. A three-day hackathon also needs high-agency agents that solve blockers and verify against real data rather than stalling for permission on trivial steps. Rejected: duplicating full rules across `CLAUDE.md`, `GEMINI.md` and `AGENTS.md` (drifts and blocked by pre-push hook), or symlinks (two symlinks to `AGENTS.md` have identical git blobs, blocked by pre-push hook, and can cause cross-platform friction).
- **Affects:** everyone; `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `README.md`, `shared/README.md`, `workspaces/yoel/README.md`, `.claude/hooks/sync.sh`, `.githooks/pre-push`
- **Supersedes:** the filename part of "2026-12-15: Repo is the team's shared memory" and "2026-12-15: No knowledge silos: every Claude shares and syncs without being asked" where rules and "Current state" lived directly in `CLAUDE.md` (they now live in `AGENTS.md`, imported by `CLAUDE.md` and `GEMINI.md`).

## 2026-12-15: The explorer is the team's ramp-up tool, hosted at seg-explorer.vercel.app
- **Who:** Yoel
- **Decision:** The data explorer (`workspaces/yoel/explorer/`) is first of all a way for all four of us to get up to speed quickly: it assumes no prior knowledge, opens with a guided, question-first "Learn" path (problem, background, what each dataset really is, the decisions we have to make), and keeps the dataset tabs and the techniques list as the places to go deeper. It is published as a static site at https://seg-explorer.vercel.app so it opens on any laptop or phone with no setup. `workspaces/yoel/explorer/deploy.sh` republishes it. The prepared files under `data/_web/` must stay under 100 MB in total (the host's upload cap): about 15 MB lamella, 40 MB vesicles, 30 MB placenta.
- **Why:** The first version assumed too much background, and a local server could not be reached from a phone on the venue network. Rejected: a tunnel to a laptop, which dies when the laptop sleeps. The hosted copy includes which lamella candidate is the proofread one; that is already public in the organisers' `key.csv`.
- **Affects:** `workspaces/yoel/explorer/`, everyone (use the link)
## 2026-12-15: Every session works in its own worktree, never directly on main
- **Who:** Yoel
- **Decision:** Every session that changes files works in its own git worktree on its own branch. Nobody edits or commits in the main checkout, which stays clean on `main` and holds the real `data/`. Finished work is still pushed straight to `main` from the worktree, with no pull requests, so "Everything lands on main" still holds.
- **Why:** Several agent sessions on one machine share a checkout's files and index, so they can overwrite each other or commit each other's unfinished work. `data/` is now linked into every worktree automatically, so a worktree costs no extra download.
- **Affects:** everyone; `AGENTS.md`, `README.md`, `.githooks/post-checkout`

## 2026-12-15: The explorer lives in shared/explorer, not in a personal workspace
- **Who:** Yoel
- **Decision:** The explorer moved from `workspaces/yoel/explorer/` to `shared/explorer/`. Personal workspaces are for personal working material only. Everything else about it is unchanged: one prep script per dataset writes small browser files to `data/_web/<dataset>/`, `python3 serve.py` serves it locally, `./deploy.sh` republishes https://seg-explorer.vercel.app.
- **Why:** It is a tool for the whole team, and keeping team material in a personal workspace bloats that workspace and hides it from the others.
- **Affects:** `shared/explorer/`, `shared/README.md`, `workspaces/yoel/README.md`; anyone with a path to the old location
- **Supersedes:** 2026-12-15: Data explorer lives in workspaces/yoel/explorer, its cache in data/_web

## 2026-12-15: Locked holdout sets — no tuning, iteration or model selection on holdout cases
- **Who:** Yoel
- **Decision:** Every experiment and automated search loop must leave the locked holdout sets completely untouched until the team explicitly agrees to unlock a final evaluation checkpoint. Canonical manifest in `shared/splits/`: (1) Lamella (`shared/splits/lamella_split.json`): 117 `dev` images (41 clusters, 5 group-stratified CV folds) vs **52 locked `holdout` images** (16 clusters), grouped by visual similarity ($r \ge 0.85$ on 64×48 thumbnails, 57 milling-sequence clusters with 0 mixed bit depths or pixel sizes, built without reading `key.csv`); (2) CryoET: all 5 GT tomograms (`008`, `020`, `024`, `030`, `042`) are locked against tuning; (3) Placenta: both GT volumes (`WL011`, `WL019`) are locked against tuning. Evaluation harnesses must also shuffle candidate order per case and strip slot letters/filenames.
- **Why:** Lamella is evaluated on 169 hidden unseen images, and we plan to run many parallel experiments across techniques. Because the 169 public lamella images come from ~57 milling sequences (median nearest-neighbour correlation 0.996), random image splits or iterating on all 169 images would silently overfit; similarly, tuning on 5 CryoET or 2 Placenta GT volumes would memorize those few cases. Rejected: iterating on all 169 lamella images or doing a random image-level split (leaks near-identical frames across dev and holdout).
- **Affects:** everyone; `AGENTS.md`, `shared/splits/`, every future experiment and benchmark harness

## 2026-12-15: Lamella holdout cut to 37 images; no restriction on vesicle and placenta ground truth
- **Who:** Yoel, after Will's objection to the first split
- **Decision:** The lamella split is now 132 `dev` / 37 `holdout` (`shared/splits/lamella_split.json`): cluster `c03` (15 near-identical frames) moves from holdout to dev. The new holdout is a subset of the old one. The holdout is kept for a final check the team agrees on. Vesicle and placenta ground truth can be scored against freely; the only ask is not to run automated search loops against those 5 and 2 volumes. Slot-order shuffling in scoring scripts stays.
- **Why:** One cluster made up 15 of the 52 holdout images, so the holdout was less varied than its size suggested, and 31% of the data was a lot to set aside. With 5 and 2 labelled volumes there is no dev set for vesicles or placenta, so the earlier rule stopped any scoring on them. The earlier entry also read as if the holdout were untouched; three analyses had already run on all 169 images (listed in `shared/splits/README.md`). Rejected: a fresh random split, which would move images Will had already used as dev into the holdout.
- **Affects:** everyone; `AGENTS.md`, `shared/splits/`, any script that reads `dev` from the split file
- **Supersedes:** 2026-12-15: Locked holdout sets — no tuning, iteration or model selection on holdout cases

## 2026-12-15: The explorer's data is its own Vercel project; publishing stays manual
- **Who:** Yoel
- **Decision:** https://seg-explorer.vercel.app is published in two halves. `./deploy.sh` publishes the code (`shared/explorer/web/`, a few seconds). `./deploy.sh data` publishes the prepared files from `data/_web/` to a second Vercel project, `seg-explorer-data`, which the site reads through the `/data` rewrite in `shared/explorer/web/vercel.json`. Both are run by hand from Yoel's machine; nothing redeploys on push.
- **Why:** Yoel asked for a redeploy on every push. Vercel only links a project to a personal GitHub repo for the repo's owner, and the repo is on Will's account while the site is on Yoel's, so `vercel git connect` is refused. A GitHub Action could do it with a Vercel token stored on the repo; Yoel chose not to add one. Splitting the data out means a code change no longer re-uploads 66 MB, and would let an automatic deploy work from git alone if we add one later.
- **Affects:** `shared/explorer/deploy.sh`, `shared/explorer/web/vercel.json`, anyone changing the site

## 2026-12-15: Product direction for 1.8: one QC and triage system with three evidence pillars
- **Who:** Yoel, Will, Fred and Giorgia (team calls of 15 Dec)
- **Decision:** We build one label-free quality-control and triage system for all three datasets, as described in `docs/notes/2026-12-15-deliverable-hld-proposal.md` (choices D1 to D7). In short: three evidence pillars (image fit, domain physics, de-duplicated disagreement); the product centres on an expert review queue (accept, review or reject); scores stay readable, with no black box and no chatbot. All three datasets count equally. The tool must also work when given a single segmentation, and compares candidates when there are several. A 3D volume gets one score per candidate, using the 2D rules plus a small extra set. What goes inside each pillar and the triage thresholds are still open.
- **Why:** The brief asks for a score, a ranking, an error map and a review strategy, and judges value generality and readable domain knowledge. Most real users have one segmentation, not several. Rejected: three separate tools, only picking the proofread lamella label, focusing on lamella first, and choosing a different candidate per slice in 3D.
- **Affects:** everyone; `shared/`, every experiment

## 2026-12-15: The judged demo is a standalone page, not a tab in the explorer
- **Who:** Yoel, approved on the team call of 15 Dec
- **Decision:** The triage dashboard we show judges is a new standalone website. https://seg-explorer.vercel.app stays as our own ramp-up tool. The new page may reuse its slice rendering.
- **Why:** The explorer was built for us to learn the data. One focused page is clearer for judges and the video. Rejected: adding a triage tab to the explorer.
- **Affects:** Yoel (building it), `shared/explorer/`

## 2026-12-15: Who does what: Yoel on UI and CLI, the others on experiments
- **Who:** Yoel, Will, Fred and Giorgia (team calls of 15 Dec)
- **Decision:** Yoel builds the UI mock-up and later the UI and command-line tool. Will, Fred and Giorgia plan the experiments that decide what goes in the pillars; heavy jobs run through Will's workstation, and Giorgia analyses the results. Everyone contributes to every part. The write-up and video are assigned later.
- **Why:** A mock-up shows whether we all picture the same product, and the experiments can run overnight meanwhile. Rejected: one person per dataset.
- **Affects:** everyone

## 2026-12-15: Agents on Yoel's machine deploy the site when a teammate asks in the repo
- **Who:** Yoel
- **Decision:** A teammate asks for a deploy with a "Deploy request" line in `AGENTS.md`. The next agent turn on Yoel's machine sees it and runs `shared/explorer/deploy.sh` in the background, without asking Yoel. Steps: "Deploying the site" in `AGENTS.md`. Still no deploy on push; the two-project split from "The explorer's data is its own Vercel project" is unchanged.
- **Why:** Yoel asked for it, so teammates don't have to wait for Yoel to run the script by hand. It needs no Vercel token on the repo.
- **Affects:** `AGENTS.md`, `.claude/hooks/sync.sh`, `shared/explorer/deploy.sh`, anyone changing the site

## 2026-12-15: The interface between the judge and the product, and what the product leaves out
- **Who:** Yoel
- **Decision:** The formats in `docs/notes/2026-12-15-product-system-design.md`, "The interface", are fixed: the input folder, what the judge returns (checked by `shared/interface/judgement.py`), the results folder and the commands. The review inbox is the home screen. A person can open a folder and watch it run, and in a lab the same inbox stays open while new images arrive. One setting only, three modes named cautious, balanced and lenient, which differ in how often the tool asks a person. Left out: uploading to the public site, mask editing, a 3D viewer, charts, accounts and any other setting.
- **Why:** The judge is being built separately from the product, so both sides need a fixed format now. The test for every feature is whether it helps someone decide whether to trust a mask, faster. Rejected: a separate screen for watching a run, because it would show the same cases twice.
- **Affects:** everyone building the judge, Yoel (readers, inbox, command line), `shared/interface/`, the overnight run

## 2026-12-16: The review can correct a mask
- **Who:** Yoel
- **Decision:** After a person's answers, the app can accept a corrected copy of a mask: each place they found wrong is filled with the material they named. They can also draw around a mistake the tool did not ask about and name the material. They see the result before they accept it. The original file is never changed; the copy goes into the results folder, and the results and the message to a lab say that it was corrected. Flat images only for now, not volumes. No brush and no other editing tools.
- **Why:** Will asked for drawing in the review. Until now the app could only say "accept anyway" after a person had told it what was wrong. Answers alone fix about a third of the wrong pixels on lamella, and another 23% sit in spots big enough to draw around (`workspaces/yoel/draw-value/README.md`). Volumes are left out because a place can run through many slices and the person judged one.
- **Affects:** `shared/app/`, the results folder and the lab message (both get one more field)
- **Supersedes:** 2026-12-15: The interface between the judge and the product, and what the product leaves out (only the part that leaves out mask editing)

## 2026-12-16: Keep judge version 5 and improve it; roles until submission
- **Who:** Yoel, Will, Fred and Giorgia (team call of 16 Dec, 10:24)
- **Decision:** We do not restart. Judge version 5 is the base, and we improve it by looking at its failures and testing fixes. Yoel builds the app. Fred studies the failure cases and looks for fixes that raise how often the corrected lamella mask comes first. Will and Giorgia do the write-up and video, and explain every method, metric and result to the team, first as a page on the explorer. Will's workstation keeps running tests for anyone who pushes a script.
- **Why:** Version 5 fixed the overnight mistake of tuning on our own masks, and its lamella result is well above luck. Nobody could explain all of what had been built, so two people now do that. Rejected: restarting, and stopping tests to do research first.
- **Affects:** everyone
- **Supersedes:** 2026-12-15: Who does what: Yoel on UI and CLI, the others on experiments

## 2026-12-16: What an expert checks first: sure places, then stop
- **Who:** Yoel
- **Decision:** In Review, images with the largest area of sure places come first. Inside an image, sure places come first, biggest first among them. Then the app says that the important part is done; the other places stay behind a button. Sure means that over 75% of the other masks disagree with this one there, on average over the place. An image without a sure place does not open with questions: the app says that no clear mistake was found and shows the result. On 3D a person can ask for more places than six. While a question is open, the app does not say what any mask shows there.
- **Why:** Tested on 49 lamella images with a perfect and three simulated experts (`workspaces/yoel/review-order/EVAL.md`). Asking only the sure places makes about as many bad masks fine as asking all, and an expert who makes mistakes spoils fewer good ones. That sure-first beats biggest-first is promising, not proven, so we do not claim it. Rejected: biggest first (the app until now), sureness times size (hardly different), and a one-click suggestion of the other masks' answer (people tend to just agree).
- **Affects:** `shared/app/` (built by Yoel's app agents), the write-up's part on prioritising review
## 2026-12-16: The app gets a second setting: the lab's address
- **Who:** Yoel
- **Decision:** The app has one more setting besides the mode: the web address of a lab that is told each decision. It is set on a new page, "Connect your lab", which also shows where to send images, tests the connection and lists the last things in and out. An address given with the command (`--notify`) wins over it. Opening the tool to other computers (`--listen`) stays a deliberate command and is not on the page. The messages follow the Standard Webhooks spec and are signed with a secret that the tool makes for each address and shows once; the web calls are described in OpenAPI. The address and the secret are kept in a file only that user can read, never in the results folder, and only the start of the address is shown.
- **Why:** A lab could connect its software only with command options from the docs, and nobody could see whether both ends worked. Rejected: a general settings page, keeping the address in the results folder, which people share, and a way of signing messages of our own.
- **Affects:** `shared/app/` (`lab.py`, `server.py`, `web/connect.js`, the docs for labs)
- **Supersedes:** 2026-12-15: The interface between the judge and the product, and what the product leaves out (only the part that says there is one setting)

## 2026-12-16: At a sure place the app asks "A or B", and every finer option stays
- **Who:** Yoel
- **Decision:** Where the other masks agree on one answer, the app shows the place twice, once as the mask under review has it and once as the other masks have it, as "A" and "B" in random order, and asks which fits the image better. It does not say which is which. On the same screen, smaller: "Neither, name the material" (the question as it was, with all materials), "Draw it myself" (the drawing that exists) and "Not sure". Picking the mask under review keeps it, picking the other corrects the place, "Not sure" changes nothing. Where the other masks do not agree on one answer, the question stays as it was. Built after the app work under way has landed.
- **Why:** Simulated experts were right in 72% of 120 hard places with A or B, against 63% when asked for the material (`workspaces/yoel/review-order/EVAL-2.md`). Not shown with real people yet. Yoel agreed only if the expert keeps the finer control, as with drawing. Rejected: replacing today's question by A or B.
- **Affects:** `shared/app/` (the screen for one image), `workspaces/yoel/review-order/`
- **Supersedes:** 2026-12-16: What an expert checks first: sure places, then stop (only the sentence that the app does not say what any mask shows there while a question is open: it may now show it, without saying which mask it is)

## 2026-12-16: Where the app would ask about every image, the person's first answers shorten the list
- **Who:** Yoel
- **Decision:** Where the judge has no Accept to give (one or two masks for each image without a limit of their own, or "Another object"), the app first asks about a few images near the middle of the judge's order. From at least 4 good answers it sets a limit for this folder, and accepts what scores above it. In a series of near-identical images it asks about one, and a good answer covers the rest. A bad answer never spreads. What is left is asked in the order decided before. Images the judge already settles, and lists with three or more masks and limits, do not change.
- **Why:** Those are the folders where the app saves nobody time today. Tested with our own models as labs (`workspaces/yoel/lab-learns/README.md`, `workspaces/will/dayrun/e32/report_e32b.md`): it works on SynapseNet and vesicles, partly on mitochondria. Rejected: worst first from the start (its first five answers teach almost nothing), and letting bad answers spread (45% of what they would send back was good).
- **Affects:** `shared/app/` (built by Yoel's app agents), the write-up. The judge does not change.
## 2026-12-16: Other computers can be let in from the page, with a key
- **Who:** Yoel
- **Decision:** The page "Connect your lab" starts with a question: does the software that makes the masks run on this computer, on another one in the network, or somewhere else? For the last two, one button opens the second address and makes a key, which is shown once and kept as a hash. It is off until somebody at this computer turns it on, stays on after a restart, and reaches only cases and decisions, never the page. For "somewhere else" the address opens for this computer only, and Tailscale or the lab's own web server lets the calls in, encrypted. We build no tunnel or relay. Software can also ask for decisions (`GET /decisions`), next to being called. `--listen` with a password keeps working and wins.
- **Why:** Yoel: "what if the process is not running on the same machine as this web page, surely a local IP address won't work then. Doesn't it need to expose some sort of web accessible address and possibly provide an API key?" In a real lab the microscope, the machine that makes the masks and the desk are three computers, and a cluster job cannot be called from outside. Rejected: leaving it to a command option, as most people would never find it.
- **Affects:** `shared/app/` (`lab.py`, `server.py`, `web/connect.js`, the docs for labs, `openapi.json`)
- **Supersedes:** 2026-12-16: The app gets a second setting: the lab's address (only the part that keeps opening the tool to other computers off the page)

## 2026-12-16: What an expert sees next: the worst waiting image, and answers that settle others
- **Who:** Yoel
- **Decision:** Images stream in, so "next" is chosen each time the person is free: the worst waiting image. On top of that the app uses answers that settle others: after an accepted image it shows the waiting images of the same scene with their masks in one overview, and the person accepts them together or unticks some. It says in a few words why an image is next, warns when the newest images look worse than before, and asks once to look again at a single "bad" answer that holds back three or more images. No image is accepted because it looks like another one without a person having seen it. There is one order and no choice of orders.
- **Why:** Yoel wants more than a plain list in order of score, as the brief asks for a strategy. In simulated streams worst first shows a bad mask in about half the time of arrival order, and the first bad image after a drop in quality 6 to 9 times sooner (`workspaces/yoel/lab-learns/README.md`, section 4; `workspaces/yoel/adaptive-triage/README.md`). Rejected: starting near the middle and probing for a limit (slower to find bad masks, and more bad ones accepted on mitochondria), and accepting a scene unseen (12% bad among the accepted on the given lamella models, above our 10%). The overview itself is not measured yet.
- **Affects:** `shared/app/` (built by Yoel's app agents), the write-up's part on prioritising review
- **Supersedes:** 2026-12-16: Where the app would ask about every image, the person's first answers shorten the list (only the order "near the middle", and that a good answer covers a series unseen)


## 2026-12-16: Adopt Judge v6 for the app and 3D submission CSVs
- **Who:** Will (approving Yoel's Judge v6 proposal)
- **Decision:** Adopt Judge v6 (`workspaces/yoel/judge-audit/judge_v6.py:judge_v6`) as the team's judge for `shared/app/` and regenerate the 3D submission ranking CSVs (`workspaces/will/submission-3d/`) with it. Yoel's app agents bring `judge_v6` into `shared/app/mask_inbox/judge/` (keeping the `LARGE` downsampling guard in `_judge_general` and the small `shared/app/` bug fixes listed in `AGENTS.md`).
- **Why:** Judge v6 fixes the verified v5 bugs (RGB crash, wrap-around border, Monte Carlo seed noise, unanimous-crack `-1e9` cliff, 2-mask vesicle `max(overlaps)` Accept bug, sparse `fit_self` collapse, saturated `fit_edge`) with zero neural complexity added and zero tuning on 3D labels, while substantially improving every dataset (`docs/notes/2026-12-16-judge-audit-and-v6.md`): vesicles 8-mask Spearman `0.892 → 0.976` (and `0.736 → 0.857` on our 11 own models across all 47 vols via Active-Region LOO-STAPLE with zero exact ties), placenta `0.927 → 0.939` (`2/2` best picks, `0.000` Dice lost, `WL006`/`WL007` big-first), lamella `65.9% → 70.5%` (16-bit `24% → 70%` per sequence, verified on Fred's untouched `check` half), 1-mask lamella OOF AUROC `0.739 → 0.887`, and continuous soft-probability 1-mask error maps (`+10 to +37 pts` recall). Rejected: keeping v5 with band-aid tie/crack workarounds.
- **Affects:** `shared/app/mask_inbox/judge/` (Yoel's app agents), `workspaces/will/submission-3d/`, `docs/notes/2026-12-16-best-results-by-deliverable.md`, `shared/explorer/web/explain.json`
- **Supersedes:** 2026-12-16: Keep judge version 5 and improve it; roles until submission (only the part keeping judge version 5 as the base algorithm; team roles stay unchanged)

## 2026-12-16: MIT licence for our open-source submission
- **Who:** Will
- **Decision:** Release the project under the MIT License (`LICENSE` at repository root), meeting the hackathon open-source requirement for code, docs and submission artifacts.
- **Why:** Permissive, standard open-source licence compatible with our dependencies and microscopy labs adopting the tool. Rejected: leaving the repository unlicensed.
- **Affects:** `LICENSE`, `shared/app/` packaging, public submission repository

## 2026-12-16: "Learn from my answers" is not built, and the presentation names it as what the tool makes possible
- **Who:** Yoel
- **Decision:** The app does not set a limit from a person's first answers. In the video and the write-up we say that somebody who trains models or runs a closed loop could use the tool's decisions and corrected masks for that. The code stays on the branches `yoel/learn-again` and `yoel/learn-from-answers`, not on `main`.
- **Why:** Two attacks by a fresh agent found five and then four serious ways to get masks accepted that nobody saw (`workspaces/yoel/design-critics/attack-learn.md`), and on two of three lamella models the limit let 14% bad masks through. One look for a whole series does the same job on lamella with nothing accepted unseen. Rejected: a third round of repairs.
- **Affects:** `shared/app/`, the video, the write-up
- **Supersedes:** 2026-12-16: Where the app would ask about every image, the person's first answers shorten the list (what was left of it); 2026-12-16: What an expert sees next: the worst waiting image, and answers that settle others (only the question to look again at a "bad" answer that holds back others)


## 2026-12-17: No neural networks or ONNX reference weights in the shipped app
- **Who:** Yoel, confirmed with Will
- **Decision:** Drop the optional ONNX reference-model weights (`ves_loop_u2d_s0.onnx`, `pla_loop_u2d_s0.onnx`, `lam_l_s0.onnx`) and `onnxruntime` download path from `shared/app/`. The shipped submission runs 100% weightless (pure statistical consensus, image-coupled likelihoods, and microscopy physics — `numpy` and `scipy` only). Volumes with 1–2 masks go honestly to human Review. All prior neural-network experiments (`ves_loop`/`pla_loop`, `lam_l_s0`, `judge100`, SAM2/DINOv2/RCA) remain in the repo strictly as ablation/research evidence.
- **Why:** Every graded deliverable (3D CSVs: 0.98 vesicles / 0.96 placenta; lamella 4-mask 72.0% img / 61.7% seq; 1-mask lamella 0.90 AUROC; unseen modalities) already uses zero neural weights. `lam_l_s0.onnx` was trained on 132 GT proofread masks (conflicting with the "without ground truth" brief), Night 2 confirmed 1-mask own-model vesicle Accept with ONNX was 50% bad and ONNX 1-mask 3D error maps had lower AP than a 2-voxel border band, and removing weights eliminates `onnxruntime`/download fragility and aligns cleanly with the judging rubric and our "no black box" design. Rejected: keeping optional ONNX weights for 1–2 mask 3D ranking (0.66 / 0.96 vs weightless near luck), which breaks modality generality and creates demo-vs-local drift.
- **Affects:** `shared/app/`, `docs/notes/2026-12-16-best-results-by-deliverable.md`, `shared/explorer/web/explain.json`, the write-up and video


## 2026-12-17: Judge v7 (zero-NN) is the final shipped judge
- **Who:** Yoel (confirmed against the team whiteboard https://claude.ai/artifact/Vv6GvNT9epK5MjYXeFJvbL; Will already resolved items #11 and #12)
- **Decision:** Ship Judge v7 (`shared/app/mask_inbox/judge/v7/`, `DEFAULT = "v7"`, matching `shared/night2/judge_v7_zero_nn.py`) as the final judge in `shared/app/` with zero neural networks and zero weight downloads. Included (#1–#10): placenta image-fit-weighted `fit_self^4 >= 1/3` vote (`0.957`), EM-3 1-mask and EM-4 3-mask lamella error maps, `--object other` one-sided bite/skewness guard (`0.445 -> 0.957` on placenta), universal exact-copy deduplication (`0/255` copy-immune), 3–5 mask vesicle median overlap (STAPLE from `n >= 6`), content-ordered placenta tie-break (`27/27` torture), Fred's lamella one-piece rule, 1-mask 5-check lamella scoring (`0.90` AUROC), and 16-bit lamella erosion handling (`erode_r = 3`) while keeping 16-bit Accept (`17/19` accepted, `1` bad, documented as barely tested). Excluded (#11, #12, #14–#21): loose-pieces-only `other` 1-mask scoring (worse on mitochondria/placenta/synapses), forced 16-bit Review, 1–2 mask vesicle physics checks, online "learn from answers", ONNX reference weights (`1–2` mask 3D volumes route to human Review with no order), `judge100` in the app, `judge_with_kinds`, STAPLE-from-7 & 3–5 mask avg-rank (depended on dropped reference weights), and per-image TTT. Still open separately: Giorgia's verification of the physics-check portability table (#13), the single locked 37-image lamella holdout run (Question A), and whether to submit `judge100` alongside v7 for the organisers' lamella question (Question B).
- **Why:** Consolidates every pre-registered Night 2 and day-run winner that held up on real labels while passing `4/4 check-judge` and `27/27` torture tests (after adding the RGB-to-grayscale lamella guard in `v7/__init__.py`) with zero external weight downloads. Rejected: keeping `v6` (older placenta `0.938`, slot-order tie bug, ONNX path) or shipping `judge100` in the app (Track 0.4 showed it reverses on unseen models, `73.2%` vs `v6` `78.8%`).
- **Affects:** `shared/app/mask_inbox/judge/v7/`, `workspaces/will/submission-3d/` (needs regeneration from v7), `docs/notes/2026-12-16-best-results-by-deliverable.md`, the write-up and video
- **Supersedes:** 2026-12-16: Adopt Judge v6 for the app and 3D submission CSVs

## 2026-12-17: This repository becomes the public one we hand in
- **Who:** Yoel
- **Decision:** `will700/mic-hackathon` itself is made public, with its history, and is the code link of our submission. Before that, `main` gets a short README for judges and only what they need (the tool, the two 3D ranking files, the evidence for each number). Everything as it is today stays to read on a branch `hackathon-log`, named in the README. A script builds the clean version (`workspaces/yoel/public/`). It is applied only once Will, Fred and Giorgia have said yes to their folders leaving `main`.
- **Why:** It shows all the work of these days, and a judge with five minutes still finds the tool. Checked on 17 Dec: no keys or tokens in any version of any file on any pushed branch. Rejected: a new repository with one clean commit (no history, so the work does not show).
- **Affects:** all four, `README.md`, `workspaces/`, the links in the app, the demo and the explorer

## 2026-12-17: The clean version for the judges is a branch of its own, and main stays as it is
- **Who:** Yoel (public repository with its history), worked out by Yoel's Claude
- **Decision:** `main` keeps everything: workspaces, notes, decisions. The short version for judges (README, tool, the two 3D ranking files, evidence) is a branch `submission`, made from `main` by a script, and it becomes the repository's default branch when Will makes the repository public, so that a visitor sees it first. Its README links to `main` for all our work.
- **Why:** Nobody's folder moves, our agents, the links in the explorer and the ledger's push check keep working, and the history shows all the same. Rejected: emptying `main` and keeping the old state on a branch `hackathon-log`, which breaks all of these.
- **Affects:** `workspaces/yoel/public/`; Will (only the owner can change the default branch and the visibility)
- **Supersedes:** 2026-12-17: This repository becomes the public one we hand in (only where the clean version and the log live)
