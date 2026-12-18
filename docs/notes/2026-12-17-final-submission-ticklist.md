# Final submission ticklist: everything we hand in, in one list

_2026-12-17, about 20:00, updated 21:15, Fred with Claude. Sources: the organisers' brief and submission form as recorded in `2026-11-30-event-rules-judging-past-winners.md` and `2026-12-15-challenge-1.8-brief-and-data.md`, our copy of the Miro board (`docs/reference/2026-12-14-challenge-board.txt`), `AGENTS.md` "Current state", `workspaces/yoel/public/README.md`, `shared/video/README.md` and the state of the repo. Not read live: Slack #b4 and the Miro board (no connector in this session), so anything said there after the last note was written is missing. Status: live list; tick a box, push. Added 21:15 by Will with Claude: what was checked before the repository goes public, at the end of the code repository part of section 1._

One list of what must exist by the deadline, who has it and what state it is in. The steps and commands stay in the files linked; this note does not repeat them.

**Deadline: 17 Dec, 11:59 PM US Eastern = 05:00 UK on 18 Dec.** One form for the team: https://tally.so/r/rD64k2. It has no file upload, so everything is a link.

## 1. The three links the form asks for

### Video (YouTube, public or unlisted; form says 2 to 3 minutes at most, the site says about 2)
State at 21:30 (Will): 2:10; Fred's, Will's and Yoel's own voices and faces are in. Giorgia's parts 1 and 5c still have the machine voice: her first file arrived broken, so she records again. Full list: "Before it is handed in" in `shared/video/README.md`.
- [ ] Fred, Giorgia and Will have read their changed lines (parts 1c, 2, 4) in `docs/notes/2026-12-17-video-script.md`
- [ ] Fred's voice and face recorded (`shared/video/recording.md`)
- [ ] Giorgia's voice and face recorded
- [ ] Will's voice and face recorded
- [ ] Webcams for the opening (1a) in; it is still a card
- [ ] Each of us has checked our name card (`shared/video/scenes/people.json`)
- [ ] Final length with real voices is under 3:00, as near 2:00 as we can
- [ ] The ranking, the error map and the review order can all be seen
- [ ] Every number is in "Get these right" in the script note; no holdout images shown except the counted result
- [ ] Somebody who has not seen it watches it once
- [ ] On YouTube (the new channel named after the tool), captions uploaded as a file, opened once logged out
- [x] The URL is written down here: https://www.youtube.com/watch?v=qPiZsD8Tyc8 (added to `workspaces/yoel/public/build.py` and rebuilt on `submission`)

### Two-page write-up (Google Doc or PDF, 2 pages at most, "anyone with the link can view")
**Owners: Giorgia and Will. A full draft, exactly two pages, is in the repo since 21:15 (Fred with Claude): `workspaces/fred/writeup/summary.pdf`, source `summary.tex`, how to change it in the `README.md` there.** It is built only from numbers already checked in the public README and its evidence page, and it agrees with Will's 500-word text (`2026-12-17-submission-description.md`). If Giorgia or Will have their own draft elsewhere, merge the two into one: don't hand in both.
- [x] A draft exists and all four can open it
- [ ] Giorgia and Will have read the draft and changed what is wrong or unclear
- [ ] **Two drafts (Fred, 22:45):** Fred's (`workspaces/fred/writeup/summary.pdf`) and Giorgia's (`Grounded (1).pdf`). Giorgia's reads better and has the Valency section; suggested: hers is the final, with these from Fred's or fixed: (a) "37 held-back (deliberately for training) lamella images" says the opposite of what happened: they were set aside and never used for tuning; (b) "( 0.4% of pixels wrong)" has lost its ≤ sign; (c) nothing on outside data and models, AI agents, or the work before the opening session, which the form's integrity agreement asks for (section 7 of Fred's draft); (d) check "11–22% bad" (vesicle Accept on our own models) and the error-map figures 95% / 70% against their notes; `AGENTS.md` says 16–25% for three or more vesicle masks
- [ ] **The video link is in the write-up.** The draft shows a red `[VIDEO LINK: add before handing in]` at the top: replace `\videolink` in `summary.tex` (or the same line in the Google Doc) once the film is on YouTube
- [ ] Section 7 of the draft says what we did before the opening session (read the brief, downloaded the data, surveyed the literature, built a data viewer, all on 14 and 15 Dec; the first commit is 15 Dec, 12:33 UK). All four: is that the whole truth? The form's integrity agreement asks for it
- [ ] Where it lives is chosen: a Google Doc, or the PDF itself in the public repository (then its link works as soon as the repo is public, with no Google account; it needs one more line in `PLACES` of `workspaces/yoel/public/build.py`)
- [ ] It covers the brief's four expected outputs: assessment without ground truth, ranking of all masks, metrics or error maps, a strategy for what a person reviews first (numbers: `2026-12-16-best-results-by-deliverable.md`; what is safe to say: `2026-12-16-features-for-the-presentation.md` and "Say it right in the write-up" in `2026-12-16-team-call-roles-and-next-steps.md`)
- [ ] Given masks first, our own models' masks as test material only; the holdout result (`2026-12-17-lamella-holdout-locked.md`) and the known limit of Accept are stated
- [ ] WL006 and WL007 are called "picked by eye", never ground truth
- [ ] It says how Valency MCP was used (needed for the Valency prize) and cites the papers the judge rests on (section 7 of `2026-12-15-targeted-literature.md`)
  - **Valency's reminder in Slack, 17 Dec: the prize goes to teams that "highlight how Bond contributed to your workflow and the impact it had on your project". Checked by Fred with Claude, 17 Dec, 22:00: we name Valency but do not yet say what it did.** Where it is named: the film (Fred's line "Using Valency, we reviewed forty published methods" and the logo in part 2a), the draft write-up (two sentences) and `docs/methods-reviewed.md` (one sentence). Not named: the public README and the form's description. The `Valency MCP` tag on the form is still to tick (section 3).
  - [x] **Answered (Fred, 17 Dec, 22:45): Giorgia used Valency a lot.** Her own two-page version (`Grounded (1).pdf`, shared with Fred, not in git yet) has a section 6, "How the literature shaped the work": Valency was used to search, check and cite; the bibliography was exported from it; its most useful find was Zenk et al. 2025; it gave the primary sources for STAPLE and conformal risk control. The 0.89 to 0.98 vesicle figure in it checks out (`2026-12-16-judge-audit-and-v6.md`)
  - [ ] **Evidence from Giorgia, into the repo:** the BibTeX file exported from Valency, a list of what she asked it (screenshots or a chat export are best) and what each answer changed. Fred's Claude writes `docs/notes/2026-12-17-how-we-used-valency.md` from these, and the public README links it
  - [ ] Giorgia's source for her PDF goes into git, and one of the two drafts is picked as the final write-up (see "Two drafts" below)
- [ ] It names outside code, data and any work from before the hackathon (the form's integrity agreement asks for this)
- [ ] Two pages or fewer, written for a reader who does not know cryo or segmentation
- [ ] Sharing set to anyone with the link, opened once logged out
- [ ] The URL is written down here: ______

### Code repository (public, no login, with a README)
State: branch `submission` exists with README, `LICENSE` (MIT), the app and both CSVs, but its README still says `[VIDEO LINK]` and `[SUMMARY LINK]`, it is older than today's evening commits on `main`, and the repo is still private. Steps: `workspaces/yoel/public/README.md`.
**The build was broken and is mended (Fred with Claude, 17 Dec, 21:00).** (1) Since the page of the 40 methods joined the public version, `build.py` stopped with "NOT READY" on every computer: one DOI has brackets in it and was read as a dead link. Mended in `shared/explorer/web/techniques.json` and `docs/methods-reviewed.md` (brackets written as `%28` and `%29`; the label "Y" is now "Zhang 1996"). (2) On Windows `build.py` also stops with git exit status 128 (backslashes in paths). Without changing Yoel's file: `py workspaces/fred/submission/build_on_windows.py OUT`. A trial build from `main` at 21:05 passes every check: 240 files, 13 MB, and only the two link placeholders are left. **Do the real `--branch` build on Mac or Linux (Will's workstation):** from Windows the file modes and line endings of the branch are not checked.
- [x] The public README names the page of the 40 methods (`docs/methods-reviewed.md`), which the film sends people to ("check out our GitHub"); added to its layout table, 21:10
- [ ] Will, Fred and Giorgia have each said yes to the repo going public with its history (commit e-mail addresses and everything in `workspaces/` and `docs/` become readable). Yoel: yes
- [ ] `VIDEO` and `SUMMARY` filled in `workspaces/yoel/public/build.py` and pushed to `main`
- [ ] `submission` rebuilt and pushed; the build prints no "DO NOT SUBMIT YET"
- [x] A copy of the release `video-media` zips kept on a laptop, then the release deleted (Will, 17 Dec, 22:15: backed up with verified SHA256 on Will's workstation, then `video-media` release and tag deleted)
- [ ] Will: default branch set to `submission`
- [ ] Will: repository made public
- [ ] Logged out: the README shows working demo, video and summary links, and both CSV links open
- [ ] Logged out: the `uvx ... grounded demo` line from the README starts the tool (it can only work once the repo is public)
- [ ] https://try-grounded.vercel.app still loads

**Checked before going public (Will with Claude, 17 Dec, 21:15):**
- No key or token in any commit on any branch (pattern search over all 1,522 commits, the 12 `yoel/*` branches included). No `.env` was ever committed. The repository has no Actions secrets, deploy keys, webhooks, issues or pull requests.
- A fresh build from `main` at `160399e` passes every check of `build.py`; only the two link placeholders are open. Against the pushed `submission` it adds `docs/methods-reviewed.md` and changes `evidence/README.md`, so a rebuild is needed even apart from the links.
- From that build, `uvx --from .../shared/app grounded --help` installs and starts with nothing downloaded, and `grounded run data/fibsem --ranking` writes a `ranking.csv` of 677 lines (header and 169 x 4) in 33 s. It ranks all 169 images: `GROUNDED_DEV=1` has no effect on the public build. Nothing was scored against the labels, and the results were deleted.
- [x] 100 e-mail addresses of organisers and other participants removed from `docs/reference/2026-12-14-challenge-board.txt` and from the brief note. Older commits still hold them.
- [ ] Fred and Yoel: the uncut takes `workspaces/fred/recording/fred-long.mp4` (53 MB) and `workspaces/yoel/recording/yoel-raw.mp4` (25 MB) become public too. Yes, or delete them from `main` first? **Fred's two: taken out of `main`, 22:29.**
- [ ] Will: the repository's "About" still says "MIC hackathon project", with no website and no topics
- [ ] The caution block at the top of `README.md` on `main` and the STOP block in `AGENTS.md` taken out once the links are in
**Links, checked 21:40 (Will with Claude):** `submission` rebuilt and pushed (`760a441`, from `main` at `b64d4eb`); it still shows `[VIDEO LINK]` and `[SUMMARY LINK]`, as nobody has either address yet. Every web address in any file of the public version was tried (128): all answer, the five Zenodo downloads and the demo's Pyodide included, except the 18 that lead to this repository, which open once it is public; each of their paths exists on `main` or `submission`. https://try-grounded.vercel.app serves the same files as `main`. https://seg-explorer.vercel.app is one commit behind (Fred's mend of one paper's label; deploy request for Yoel in `AGENTS.md`). The film and the two-page draft show the right addresses. No broken link between pages on `main`.
**When the two addresses exist, they go in these places:** `VIDEO` and `SUMMARY` in `workspaces/yoel/public/build.py`, then rebuild and push; `\videolink` in `workspaces/fred/writeup/summary.tex`, then the PDF again; the two "URL is written down here" lines above; the form. Then take out the caution block of `README.md` and the STOP block of `AGENTS.md`.
- [ ] After the release `video-media` is deleted, its link in `workspaces/fred/video/README.md` leads nowhere (Fred: say there where the clips are kept)
- [ ] **Four videos carry the place where they were filmed** as a GPS tag written by the phone (Will with Claude, 22:20): `workspaces/fred/recording/fred-long.mp4` and `fred-short.mp4`, `workspaces/will/recording/s2a-face.mp4` and `s2b-face.mp4`, nine versions in the history in all. All four give the same spot in central Manchester, to about 10 m. Will and Fred: if that is the university, leave it; if it is where somebody lives, say so before the repository is public, as taking the tag out of the files now leaves it in the older commits. No other video (122 versions looked at), none of the 271 pictures and not the PDF carries a place, camera, author or folder. To keep it out of new cuts: `-map_metadata -1` in the ffmpeg line.
- Second search, 22:20, after tonight's commits: still no key or token in any commit, no e-mail address in any file, no telephone number, login, chat log or agent transcript.
- **Third check (Fred with Gemini, 22:25 — filepaths, `submission` tree, metadata & history):**
  - **`origin/submission` tree (241 files) is clean:** zero secrets, zero real e-mails, zero personal local paths, zero Slack/Claude links, and zero raw/GPS videos (note: its git parent history still links back to `main`, so commit e-mails, pre-`5637948` participant e-mails, and the 9 GPS-tagged video blobs remain reachable in history). Also note commit `1df6747` on `submission` sets the summary link directly to a Google Drive folder (verify only the intended PDF is in it, and mirror `SUMMARY` in `workspaces/yoel/public/build.py` before any rebuild).
  - **Local machine paths on `main` (not in `submission`):** 6 files in `workspaces/fred/` contain `C:/Users/Fred/...` or `C:\Users\Fred\...` (`fewer-masks/subsets_lamella.py`, `visual-puzzles/{README.md,build_puzzles.py,pilot_clues.py,ws_fullres_clues.py,ws_gpu_ttt_lamella.py}`); 16 files in `workspaces/will/` (including `.log`/`.err` files such as `overnight/design/out/track6.err` and `sweep-placenta/pla-eval.log`) and `docs/notes/2026-12-16-day-run-ml-checks.md` contain `/home/will/...`; `shared/night2/STATE.md` contains `~/.t3/worktrees/mic-hackathon/t3-df7fee48-...`; `workspaces/yoel/` has `~/Developer/mic-hackathon/...`. None leak secrets, only OS usernames and folder names.
  - **Other non-secret items on `main`:** Slack channel URL/ID (`AGENTS.md`, `CLAUDE.md`), 7 `claude.ai/artifact/...` links (`AGENTS.md`, `docs/`, `workspaces/`), and CSF3 university cluster hostname (`docs/notes/2026-12-15-csf3-for-the-team.md`, placeholder username only). Confirmed GPS metadata in the 4 MP4s (`©xyz` in `fred-long.mp4`/`fred-short.mp4`, 3GPP `loci` in `s2a-face.mp4`/`s2b-face.mp4`); no GPS/EXIF/author/path metadata in PNG/JPG/WebP/PDF.
- [ ] Yoel's 12 branches `yoel/*` become public as well (11 are not merged into `main`). Harmless; delete only if Yoel wants
**Third search, a read of the prose (Fred with Claude, 17 Dec, 22:30).** Every note, README, script comment, log and screenshot on `main` was read or sampled by four readers, and the history searched again (1,513 commits, all branches). Confirmed: no key or token in any commit, no e-mail address or telephone number in any file, no home address, health, money or family detail, no chat log or agent transcript, no browser or desktop in any screenshot, no author in the PDF, and no release tag left on GitHub. File and folder names hold nothing beyond our four first names. Paths of our own computers appear (`/home/<Will's login>/code/...` in about 30 places under `workspaces/will/` and two notes, `C:/Users/Fred/...` in six files under `workspaces/fred/`): a login name only, left as they are. Done in this pass: an invite link and a share link of other challenges taken out of `docs/reference/2026-12-14-challenge-board.txt`, and two lines of the explorer's Learn tab from day one that said nothing was recorded for Fred and Giorgia brought up to date (`shared/explorer/web/learn.json`; live once Yoel deploys). Open, each for its owner:
- [x] **Taken out of `main` (Fred with Claude, 17 Dec, 22:29, on Fred's word: when in doubt, out):** Fred's two uncut takes (kept outside git: `workspaces/fred/recording/README.md`); the folder paths of Fred's laptop in six files of his workspace; the link to his Claude page; the details of single cluster accounts in `2026-12-15-csf3-for-the-team.md`, and the lines that repeated them in `AGENTS.md` and `2026-12-16-current-state-archive.md`; the list of possible outside contacts in `2026-12-15-ambitious-ideas.md`; the words on how the opening session was noted in `2026-11-30-event-rules-judging-past-winners.md`; Fred's name beside one remark in the call note of 16 Dec; and the two bullets on how the form's text was reworded, now one. The draft write-up says the papers were "checked with Valency MCP" (`workspaces/fred/writeup/summary.tex`; PDF built again, still two pages). Fred's commits carry his GitHub no-reply address from this one on.
- [ ] **Will, for the clean history:** these are gone from today's files only. The older commits, which `clean-history` copies, still hold every one of them, and the two outside links taken out of the board copy in `1b2cac4` as well. If the new repository should not show them, the sure way is to start its `main` from one commit of today's files; if its history is kept, `C:/Users/Fred` can join the workstation's user name in the rules, and the rest stays readable in old commits
- [ ] **Will:** the dead-end paragraph on the rewording tool in `workspaces/will/video/README.md` (your folder, so left alone)
- [ ] **Yoel:** `workspaces/yoel/recording/yoel-raw.mp4` is still on `main` (your folder, so left alone; `clean-history` takes it out of the copy)
- [ ] **Fred, Giorgia: the same wording for Valency in what is still open.** `docs/methods-reviewed.md` has it right: the survey of 40 was built with web search on 15 Dec, and the papers the judge rests on were then checked with Valency. The film's line cannot change now; the YouTube description and Giorgia's draft should say "checked with"
- [ ] **Whoever hands in the write-up:** it carries the three things the notes already admit, so that nobody finds them here first: what was done between 14 Dec and the opening session, that the 37 held-back images were not unseen for image fit, and that the vote of the masks was a yardstick for our tests and no combined mask is handed in. Fred's draft has them (`summary.tex`, lines 42, 86 and 96, though line 63 could say outright that earlier checks had seen those images before the split); Giorgia's draft, by the line on it in section "Two drafts", not yet
- [ ] **Owners of the Claude pages linked from the repo** (Will 3, Yoel 2): check each is shared only with the team, or accept that the link opens for anybody
- Left as it is, on purpose: the notes that find fault with our own numbers (`2026-12-15-findings-audit.md`, `2026-12-16-expert-review.md`, `2026-12-16-overfitting-audit-recent-models.md`). They read as care, as long as the write-up claims no more than they allow. The organisers' answers by e-mail and Slack are given by name and hold only format rulings.

### The clean history (Will with Claude, 17 Dec, 22:40; done)

**The repository was public at 22:25, with `main` still the default branch**, so the history can be read by anyone now. Will asked for these to be taken out of every commit: the e-mail address each of us commits with (replaced by our GitHub no-reply address, so a commit still shows whose it is), the uncut takes `fred-long.mp4`, `fred-short.mp4` and `yoel-raw.mp4`, the user name of his workstation in folder paths, the Slack link and channel id, and with them every other e-mail address in old versions of files (49). The place in the four videos is the university and stays.

- **The tool:** `workspaces/will/tools/clean-history OUT` writes a cleaned copy of `main` and `submission` (25 s), checks it and builds `submission` again. Tried at `4d2bb56`: all checks pass, 1,255 commits before and after, `shared/app` is the same to the byte, and 21 files of `main` change (the three takes gone; `AGENTS.md`, `CLAUDE.md`, `docs/decisions.md` and two notes lose the Slack link or the user name; 14 of Will's logs and scripts the user name). The ledger's lines with the Slack link change too, which the push check would refuse on this repository.
- **The uncut takes are kept** on Will's workstation in `data/_work/video-takes/` (not in git), since `shared/video/scenes/names.py`, `talk.py` and `workspaces/will/recording/yoel_soft.py` read them. After the clean-up these scripts need the takes copied back beside them.
- **Will's commits from the workstation carry his no-reply address since 22:35.** Fred, Giorgia: `git config user.email` should be your own no-reply address (GitHub, Settings, Emails, "Keep my email addresses private" shows it), or your next commit puts your address back.
- **Published on 17 Dec, 22:35, on Will's word, by overwriting `main` and `submission` here** (he weighed it against a new repository and chose this). Checked afterwards on GitHub: only no-reply addresses in all 1,261 commits, none of the words or files above in any version of any file, the README's links and the install zip open without a login. Two things it does not do: GitHub may still show an old commit to somebody who has its number, until GitHub clears it; and a commit made with a private address puts that address back, so `workspaces/will/tools/clean-history` is run once more after the last push (commits that are clean already keep their numbers). The old history is kept on Will's workstation only (`refs/backup/pre-clean/`).

## 2. What the challenge organisers (RFI) score

Format, delivery and scoring were all confirmed by Michele Darrow on 17 Dec; nothing here needs new code.
- [x] `submission/vesicle_ranking.csv` and `submission/placenta_ranking.csv`: one column `file`, best mask first per volume, made with judge v7 (`workspaces/will/submission-3d/`)
- [x] Checked again on 17 Dec, 20:45, on the files a trial build puts in the public version: 376 and 200 rows, each row once, 8 and 10 per volume, grouped by volume, Unix line endings, and the names are exactly the `_pred_` files in the organisers' two zip files (none missing, none extra). The files on `submission` are the same as the judge v7 ones on `main`
- [ ] Both CSVs are linked from the public README and open without a login (after the rebuild)
- [x] Lamella: `grounded run FOLDER --ranking` ranks all 4 masks on a folder with `data.csv` and no `key.csv`, which is how the held-back set will be run
- [ ] That command tried once from the public repo on a clean computer (test "a stranger's run from a fresh clone" in `shared/test-queue/`)
- [x] We never used Zenodo `21804785`, the published model weights, or the BioImage Archive masks

## 3. The form itself (only the description is drafted)

- [ ] Who fills it in, and who is team lead (listed first): ______
- [ ] Project title; problem number `1.8`
- [ ] Brief description, 2 to 3 sentences on problem, approach and result, **500 characters at most**. **Draft, 498 characters, with a 500-word version (Will, 17 Dec, 21:40):** `2026-12-17-submission-description.md`; Fred and Giorgia to agree the wording
- [ ] Tags to tick. Suggested: `SEM/TEM/STEM`, `Valency MCP`, `Student team` (all four are students), `Claude API credits` only if we used the hackathon's own credits, `Other` for X-ray CT. `AI agents` is for agent projects, so probably not
- [ ] Keywords (optional)
- [ ] The three links from section 1
- [ ] For each of the four: full name, e-mail, affiliation, role (undergrad or grad), site (`Manchester` or `Online`)
- [ ] Integrity agreement and public showcase consent ticked
- [ ] Submitted before 05:00 UK, and the confirmation saved

### A second, small prize for UK teams: one e-mail after submitting (Will with Claude, 18 Dec, 02:25)

Source: an e-mail of 17 Dec from Alexander Eggeman to the participants, "Hackathon information", which Will showed as a screenshot. He is arranging a panel for a small prize for a team based at one of the UK institutions, and **it judges the team effort**. He asks every team that completes a submission to e-mail him the team members' details and a link to the submission documents. This is apart from the form above. All four of us are at UK universities (three Manchester, one Oxford), so we qualify.
- [ ] Will sends it, with Fred, Giorgia and Yoel in copy: our four names with course and university (as in `shared/video/scenes/people.json`), the video, the two pages, the repository, the demo, and a few lines on who did what. Drafted 02:25, not sent yet.

## For Will to check himself (Fred, 17 Dec, 21:20)

Fred's Claude did or checked each of these on Fred's laptop this evening. Will: please check each one again yourself, on the workstation, so that two of us have seen it. Tick the box when it holds, or write what is wrong.
- [x] **The link mend is right.** `git show 3eee190`: in `shared/explorer/web/techniques.json` and `docs/methods-reviewed.md` the DOI of Zhang 1996 now has `%28` and `%29` for its brackets and the label is "Zhang 1996, Pattern Recognition 29(8)", not "Y". The page was changed by hand, not by running `workspaces/will/video/methods_doc.py`: run it and see that `git diff` stays empty **Holds (Will's Claude on the workstation, 21:35):** the DOI opens, and `methods_doc.py` writes the same page, `git diff` empty.
- [x] **The public build passes on your computer:** `uv run workspaces/yoel/public/build.py /tmp/public-check-1` (no `--branch`) ends with the file count and only the warning about `[SUMMARY LINK]` and `[VIDEO LINK]`, no "NOT READY". On Fred's laptop: 240 files, 13.0 MB **Holds (Will's Claude on the workstation, 21:35, at `5637948`):** 240 files, 13.0 MB, only the two link placeholders.
- [ ] **The new row in the public README** (`workspaces/yoel/public/files/README.md`, the layout table) names `docs/methods-reviewed.md` and you are happy with its words
- [x] **The two 3D CSVs** in that trial build (`submission/`) are the ones you made with judge v7: `workspaces/will/submission-3d/test_csv.py` passes, and they are the same files as on `origin/submission`. Fred's side found 376 and 200 rows, each once, and exactly the `_pred_` names in the two zip files **Holds (Will's Claude on the workstation, 21:35):** the files in the trial build, on `origin/submission` and Will's judge v7 drafts are the same bytes, 376 and 200 rows; `test_csv.py`: all format checks pass.
- [x] **The lamella ranking:** not run again by Fred's side. It rests on Yoel's run of today (`shared/test-queue/done/does-a-stranger-get-our-two-3d-csvs.md`: 132 dev images without the key, 132 rows, no problems). Is that enough for you, or do you run `grounded run FOLDER --ranking` once more yourself? **Holds (Will's Claude on the workstation, 21:35):** run once more from the public trial build, see "Checked before going public" in section 1.
- [ ] **The two-page draft** (`workspaces/fred/writeup/summary.pdf`): every number against its home, above all section 4 (results), section 6 (limits) and the three lines in section 7 on data, pretrained models tried in experiments, and what we did before the opening session
- [ ] **Section 4 below, the jobs for Giorgia:** right, and nothing of yours given away by mistake?

## 4. What Giorgia could take (Fred's suggestion, 17 Dec, 21:15; hers to accept)

Will is editing the film and Fred is on the video with him, so these are the jobs that need neither the edit nor the workstation.
1. **Record parts 1 and 5c again.** Only she can, and the film waits for it (`shared/video/recording.md`; the first file was cut off, so check that it plays before sending).
2. **Own the two pages from here:** read `workspaces/fred/writeup/summary.pdf`, correct the science and the wording, and make the sentence on Valency exact, since she ran that review and the Valency prize is judged on it. Then choose where it lives and make the link.
3. **Fill in the form** (section 3): agree Will's description, collect the four sets of team details, tick the tags, and submit once the three links exist. She is the one person not tied to the film in the last hours.
4. **Be the fresh pair of eyes:** watch the film once without having seen the latest cut and say what the tool does; then, once Will has made the repo public, do the logged-out test of the README, the three links and the install line.
5. Her own yes or no to the repo going public, and a look at her name card ("PhD Intelligent Earth, University of Oxford").

## 5. Would be good, does not block

- [ ] The first-day brightness check beside judge v7 on the 37 held-back images (`shared/test-queue/open/2-on-the-37-held-back-lamella-images-does.md`): needs all four's yes. Until it is run, neither the video nor the write-up says v7 beats plain image fit on new images
- [ ] Placenta WL006 and WL007 looked at by eye by two of us (`shared/test-queue/open/1-placenta-wl006-wl007-by-eye.md`)
- [ ] The web palette on the app and the demo (asked of Yoel, who has left; only his machine deploys)
- [ ] After submitting: the popular-vote poster prize, if the organisers announce how to enter
