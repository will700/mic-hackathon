# Final submission ticklist: everything we hand in, in one list

_2026-12-17, about 20:00, Fred with Claude. Sources: the organisers' brief and submission form as recorded in `2026-11-30-event-rules-judging-past-winners.md` and `2026-12-15-challenge-1.8-brief-and-data.md`, our copy of the Miro board (`docs/reference/2026-12-14-challenge-board.txt`), `AGENTS.md` "Current state", `workspaces/yoel/public/README.md`, `shared/video/README.md` and the state of the repo. Not read live: Slack #b4 and the Miro board (no connector in this session), so anything said there after the last note was written is missing. Status: live list; tick a box, push._

One list of what must exist by the deadline, who has it and what state it is in. The steps and commands stay in the files linked; this note does not repeat them.

**Deadline: 17 Dec, 11:59 PM US Eastern = 05:00 UK on 18 Dec.** One form for the team: https://tally.so/r/rD64k2. It has no file upload, so everything is a link.

## 1. The three links the form asks for

### Video (YouTube, public or unlisted; form says 2 to 3 minutes at most, the site says about 2)
State at 19:00: whole film, 2:12, machine voice for Giorgia, Fred and Will; Yoel's parts recorded. Full list: "Before it is handed in" in `shared/video/README.md`.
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
- [ ] The URL is written down here: ______

### Two-page write-up (Google Doc or PDF, 2 pages at most, "anyone with the link can view")
**Owners: Giorgia and Will. No draft is in the repo, and this session could not see one elsewhere: the biggest open item.**
- [ ] A draft exists and all four can open it
- [ ] It covers the brief's four expected outputs: assessment without ground truth, ranking of all masks, metrics or error maps, a strategy for what a person reviews first (numbers: `2026-12-16-best-results-by-deliverable.md`; what is safe to say: `2026-12-16-features-for-the-presentation.md` and "Say it right in the write-up" in `2026-12-16-team-call-roles-and-next-steps.md`)
- [ ] Given masks first, our own models' masks as test material only; the holdout result (`2026-12-17-lamella-holdout-locked.md`) and the known limit of Accept are stated
- [ ] WL006 and WL007 are called "picked by eye", never ground truth
- [ ] It says how Valency MCP was used (needed for the Valency prize) and cites the papers the judge rests on (section 7 of `2026-12-15-targeted-literature.md`)
- [ ] It names outside code, data and any work from before the hackathon (the form's integrity agreement asks for this)
- [ ] Two pages or fewer, written for a reader who does not know cryo or segmentation
- [ ] Sharing set to anyone with the link, opened once logged out
- [ ] The URL is written down here: ______

### Code repository (public, no login, with a README)
State: branch `submission` exists with README, `LICENSE` (MIT), the app and both CSVs, but its README still says `[VIDEO LINK]` and `[SUMMARY LINK]`, it is older than today's evening commits on `main`, and the repo is still private. Steps: `workspaces/yoel/public/README.md`.
- [ ] Will, Fred and Giorgia have each said yes to the repo going public with its history (commit e-mail addresses and everything in `workspaces/` and `docs/` become readable). Yoel: yes
- [ ] `VIDEO` and `SUMMARY` filled in `workspaces/yoel/public/build.py` and pushed to `main`
- [ ] `submission` rebuilt and pushed; the build prints no "DO NOT SUBMIT YET"
- [ ] A copy of the release `video-media` zips kept on a laptop, then the release deleted
- [ ] Will: default branch set to `submission`
- [ ] Will: repository made public
- [ ] Logged out: the README shows working demo, video and summary links, and both CSV links open
- [ ] Logged out: the `uvx ... grounded demo` line from the README starts the tool (it can only work once the repo is public)
- [ ] https://try-grounded.vercel.app still loads

## 2. What the challenge organisers (RFI) score

Format, delivery and scoring were all confirmed by Michele Darrow on 17 Dec; nothing here needs new code.
- [x] `submission/vesicle_ranking.csv` and `submission/placenta_ranking.csv`: one column `file`, best mask first per volume, made with judge v7 (`workspaces/will/submission-3d/`)
- [ ] Both CSVs are linked from the public README and open without a login (after the rebuild)
- [x] Lamella: `grounded run FOLDER --ranking` ranks all 4 masks on a folder with `data.csv` and no `key.csv`, which is how the held-back set will be run
- [ ] That command tried once from the public repo on a clean computer (test "a stranger's run from a fresh clone" in `shared/test-queue/`)
- [x] We never used Zenodo `21804785`, the published model weights, or the BioImage Archive masks

## 3. The form itself (only the description is drafted)

- [ ] Who fills it in, and who is team lead (listed first): ______
- [ ] Project title; problem number `1.8`
- [ ] Brief description, 2 to 3 sentences on problem, approach and result, **500 characters at most**. **Draft, 496 characters, with a 500-word version (Will, 17 Dec, 21:40):** `2026-12-17-submission-description.md`; Fred and Giorgia to agree the wording
- [ ] Tags to tick. Suggested: `SEM/TEM/STEM`, `Valency MCP`, `Student team` (all four are students), `Claude API credits` only if we used the hackathon's own credits, `Other` for X-ray CT. `AI agents` is for agent projects, so probably not
- [ ] Keywords (optional)
- [ ] The three links from section 1
- [ ] For each of the four: full name, e-mail, affiliation, role (undergrad or grad), site (`Manchester` or `Online`)
- [ ] Integrity agreement and public showcase consent ticked
- [ ] Submitted before 05:00 UK, and the confirmation saved

## 4. Would be good, does not block

- [ ] The first-day brightness check beside judge v7 on the 37 held-back images (`shared/test-queue/open/2-on-the-37-held-back-lamella-images-does.md`): needs all four's yes. Until it is run, neither the video nor the write-up says v7 beats plain image fit on new images
- [ ] Placenta WL006 and WL007 looked at by eye by two of us (`shared/test-queue/open/1-placenta-wl006-wl007-by-eye.md`)
- [ ] The web palette on the app and the demo (asked of Yoel, who has left; only his machine deploys)
- [ ] After submitting: the popular-vote poster prize, if the organisers announce how to enter
