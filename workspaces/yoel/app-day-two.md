# The app, day two: the real judge, a better error map, a public demo

_2026-12-16, from 13:55, Yoel with Claude. Status: **in progress**. Yoel handed this list to one overseeing Claude (the thread "Product UI from calls"), which runs the agents below in parallel.
Background: `shared/app/README.md` (how the app works and what it promises) and `workspaces/yoel/overnight-app.md` (last night's log)._

**The aim:** by tonight the app shows real scores from our teammates' judge, its error map explains itself, and someone with two minutes can try it in a browser.

## Decided by Yoel, 16 Dec

- **Use the judge our teammates make, as it is.** We trust it and build the page around it. We do not tune it, question its limits or wait for a vote. It changes in their workspaces; we pick up new versions.
- The tool's name, the licence and the public repository come later. `maskcheck` stays the working name.
- Nothing is published without a yes from Yoel. Build the demo, do not deploy it.

## Who does what

| # | Job | Owns (others: touch only the lines you need) |
|---|---|---|
| A | The real judge in the app, and new sample images | `mask_inbox/judge/` (new), `placeholder.py`, `cli.py`, `judging.py` except `places()`, `sample/`, `make_sample.py`, `pyproject.toml`, the docs about scores and judges |
| B | The case screen: error map, sure places first, more places | `case` half of `web/app.js` and its styles, `places()` and `MOST` in `judging.py`, `checking-images.md` |
| C | Design polish (starts when B has landed) | `web/style.css`, the inbox half of `web/app.js`, the font |
| D | The public demo, as plain files | `shared/app/demo/` (new) |
| E | Windows and Linux | `.github/workflows/`, and small portability fixes anywhere in `mask_inbox/*.py` |
| F | A page on where each model goes wrong | `mask_inbox/models.py`, `web/models.js` (new), one link in the page |
| G | The "Connect your lab" page | `web/connect.js` (new), `lab.py`, the web addresses for it in `server.py`, `sending-images.md`, `receiving-decisions.md` |
| H | Running it on a lab's own computer, for one person, and ready prompts for a developer's coding agent | `shared/app/server/` (new: container, compose file, its docs page), the few lines in `server.py` and `cli.py` it needs |
| K | The command line and the way out, as a stranger meets them (found by the overseer, list in the log). **Starts when B has landed** | `cli.py`, `quick-start.md`, `reading-the-results.md`, the Export menu |
| N | "A or B" at a sure place, with every finer option kept (decided by Yoel, last entry of `docs/decisions.md`). **Starts when B has landed** and the monkey's replays pass | the question part of `web/app.js` |
| L | The person's first answers shorten the list (decided by Yoel, `docs/decisions.md`). Agent A, steps 1 to 3 only, **on a branch until a fresh agent has failed to get a wrong Accept out of it** | `results.py`, a new file for the limit, the list's order |
| M | The monkey in the porcelain shop: misuses the app all afternoon, by script and as a person, and reports what breaks | `workspaces/yoel/monkey/` (new) |
| I | Fitting into the tools a lab already has (starts when there is room) | `readers.py`, `your-folder.md`, an examples folder |

**Yoel, 16 Dec: do not invent anything here. Follow what already exists.** So: messages to the lab follow the [Standard Webhooks](https://github.com/standard-webhooks/standard-webhooks/blob/main/spec/standard-webhooks.md) spec,
the web calls are described in OpenAPI, the server is a normal container with one folder to keep, and settings come from environment variables. **For one person, no sign-in** (Yoel, 14:20: "we are not making a full on SaaS").

## Rules for every agent

1. **Your own worktree, then `main`.** First: `git pull --rebase origin main`, `git config core.hooksPath .githooks`, and check that `data/` links to the real data. Commit small. When your part works:
   pull with rebase, run all checks, `git push origin HEAD:main`. Never force. In a conflict keep both sides' intent: someone else is editing the next line on purpose.
2. **One heavy job at a time on this laptop (16 GB).** Put `lockf -k ~/Developer/mic-hackathon/data/_work/heavy.lock` in front of the whole test suite, any 3D volume, any run over more than 20 images. Not around servers.
   Wait for the lock, do not go round it. It may take several minutes, so give the command a long limit. Run the test suite in the foreground (a job started with `&` ignores Ctrl-C, which fails `test_watch`).
   While working, run only the checks you need: `uv run shared/app/test_app.py NAME`.
3. **Add a check for what you build** in `shared/app/test_app.py`, at the end of the file, and keep "What it promises" in `shared/app/README.md` true. A failure is never an Accept, and the person always wins.
4. **Look at it.** For anything on the page: open it with `agent-browser` (headless, never `--session`, never `close --all`, never Yoel's own Chrome), click through it at 1280 x 800 and 390 x 844, read your own
   screenshots, fix what is ugly or unclear. Save before and after pictures in `data/_work/shots/<your letter>/` (git ignores it). Use your own port: A 8341, B 8342, and so on. Stop your servers and close your browser when done.
5. **The look stays.** Grey page, one blue button which is always the next step, red only for "likely wrong", class colours only on the image. Few words, plain ones, short sentences. The page says "image", files say
   "case". No pillars, no jargon, no em dashes. If a screen needs explaining, make it simpler. Rules: `workspaces/yoel/mockup/app/design-system.html`.
6. **Data.** Lamella: only the 132 `dev` images (`shared/splits/lamella_split.json`), never the 37 holdout. The human-corrected mask is never shown or used by the app. Nothing from Zenodo record 21804785. Credit what you show.
7. **Keep out of** teammates' workspaces, `shared/interface/`, existing lines of `docs/decisions.md`, `workspaces/yoel/mockup/`. No Slack. The repository counts as public: no secrets, no email addresses.
8. **Small and boring code.** Reuse what is there, no new framework, no build step, as few new packages as possible. Match the style of the file you are in.
9. **Never `pkill`, `killall`, or `kill` by a pattern.** At 14:08 one `pkill` with an option in the wrong place ended many of Yoel's own programs. Stop only a process whose number you started yourself and have just checked with
   `ps -p NUMBER -o command`. Do not start, quit or restart Yoel's programs, Docker Desktop included.
10. **Report** at the end, in your last message: what works and how you checked it, what does not, the paths of your pictures, and what Yoel has to decide. Say plainly what you did not test. Add a few lines to the log below.

## Log

- 13:51: plan written, agents started: A, B, D, E, F, G. C follows B.
- 13:56: Yoel asked for adversarial design critics from different angles. Round one, on a frozen copy of the app as it was when the work started, with the real judge: a senior product designer, a human-factors specialist (where does the screen
  lead to a wrong decision?) and a ruthless editor (what should go?). Their findings brief agent C. Round two, with fresh critics on the finished app, follows when all parts are in.
- 13:56: images with no sure place do not open with questions (correction from the review-order test). Will released the judge's model files as `judge-weights`.
- 13:59: Yoel asked for easy self-hosting and a good fit with a lab's own workflow, by existing standards only. Added H and I; G's messages follow Standard Webhooks.
- 14:04: for agent A: Yoel wants `writing-a-judge.md` to open by saying that a judge comes with the tool and is the default, and that the page is for people who bring their own. Added. When the real judge lands, remove the quote about the placeholder under it, and keep the opening.
- 14:08: agent G ended its own test run with a wrong `pkill`, which also ended Docker Desktop, pages in Yoel's Chrome and other programs. Rule 9 added. No work in the repository was lost.
- 14:10: the human-factors critic is in: honest answers could get the worst mask accepted, as a question names only the top mask's answer. Agent B has it as its first job. The answer "Background" was dropped
  (`results.py`, class 0 counted as no answer): fixed by the overseer, with a check.
- 14:10: Yoel wants the judge to work on any object, not only our three (`docs/notes/2026-12-16-judge-for-any-object.md`). For every agent: do not add new places that assume exactly `lamella`, `vesicle` and `placenta`; read names and classes from `OBJECTS`. Do not build "Something else" yet: the judge has to take it first.
- 14:15 (A): the real judge is in the app and on `main`; `placeholder.py` is gone, the default judge is `built-in`. New: limits come per case (`cuts` in each case, none for volumes), `scores.csv` has `rank_score` and `quality` in place of `score`.
- 14:24: scope cut to one person, sign-in stays on a branch. New: setup prompts for coding agents, Yoel's idea (H). The real judge and 20 sample images are on `main` (A).
- 14:25: Yoel's idea: a monkey in the porcelain shop. Agent M started; finds are in `workspaces/yoel/monkey/found.md`.
- 14:30 (G): the page "Connect your lab" and messages by the Standard Webhooks spec, checked against its official example and library. `docs/openapi.json` describes the web calls. **For H:** set `MASKCHECK_WEBHOOK_SECRET`, or keep the
  folder `$XDG_CONFIG_HOME/maskcheck` between starts. Otherwise a new container makes a new signing secret, and the lab's software refuses its messages. The page shows `http://127.0.0.1:PORT/cases` as the address to send to.
  **Also for H:** when your docs page is there, add the quiet line to `web/connect.js`, right after the last `</details>` in `labOn`: `<p class="small"><a href="docs/#NAME" target="_blank" title="Opens in a new tab">Let a coding agent set this up</a></p>`.
  It is not in yet, as the link would lead nowhere.
- 14:37: Yoel on the lab page: the software that makes the masks usually runs on another machine, so a 127.0.0.1 address is of no use. G goes on: "Let other computers send images" with an API key on the page, and asking for decisions as an equal way to being called.
- 15:00 (another thread, Yoel's idea): a canvas that shows the whole loop around the running tool, `shared/app/loop/` (README, "The loop, for a talk or a video"). It changes nothing in `mask_inbox/`, but uses `server.App`, `server.Handler` and `server.Server`: after a change there, run `uv run shared/app/loop/run.py --check`.
- 15:00: Yoel said yes to "A or B" in the review-order thread, if naming the material, drawing and "Not sure" stay. Added as job N, after B.
- 15:00: Will's day run (E22, E31, E35): no Accept limit set on the given masks holds for masks from other models, except for placenta. So for a lab's own models an Accept is not a promise. The app says so where accepted
  images are listed (A). (Vesicles: decided later, see below.)
- 15:03: Yoel asked whether anybody had looked at the command line as a user. The overseer walked through it from nothing. It installs in seconds and its answers are clear, but:
  1. **The way out is missing.** To use the accepted masks, a person must run a Python script from the docs (`accepted.py`). Wanted: the accepted masks, corrected ones included, as files in one folder, kept up to date, and the same in the Export menu.
  2. **`maskcheck run` ends with "6 need a person" and does not say what to do.** Print the command that opens them.
  3. **`maskcheck my-images` should open that folder.** Today it prints two other commands to type.
  4. No `--version`. "lamela" gets no "did you mean". `--object` should not be needed again for a folder that has results.
  5. A pipeline cannot see from the exit code that images wait for a person, and there is no output for programs (agent I looks at this for its examples: one answer for both).
  6. **Strangers cannot install it:** the repository is private and the name is not on PyPI. With a public repository it is one command. Waits for the team's decisions on name, licence and repository.
- 15:06 (B): the screen for one image is on `main`. One place, one answer; clear places first, then it stops; the error map keeps the materials and says what is wrong in words; questions name no mask; a double click settles nothing unseen.
  Someone who always answers truthfully ends on a good mask in 36 of 40 Review images (26 with nobody asked), and never on the worst one (8 with nobody asked): `workspaces/yoel/one-answer/README.md`.
  For C: `style.css` ends with my block "The result of one image". For all: the pixel file has two bytes a pixel now (`judge_arrays()` in `judging.py`), `FORMAT` is 4, and replays of the monkey need a port of their own (`--port`).
- 14:50 (H): one person, one container, one folder: `shared/app/server/`, docs page "On a lab computer" (container, SSH tunnel, backup, systemd). `server/try.sh` follows that page word by word; it passed on GitHub runners with amd64 and arm64
  (branch `yoel/app-container`, which holds the workflow). Options come from the environment (`MASKCHECK_OBJECT`), `/healthz`, `maskcheck docs` and `/llms.txt` for agents, and three prompts on the page "Set it up with a coding agent".
  Time with 10,000 images, and why not SQLite now: `shared/app/README.md`, "Files or a database". **For G:** when asking for decisions and the API key are in the docs, check that prompt b still says the right thing.
- 14:50 (H): **many people with a sign-in exists and works, on the branch `yoel/app-sign-in`** (Caddy with HTTPS and passwords, names with each decision, "Sam is on this one"), for the day a team wants it. Its checks passed on a runner; a lab's own sign-in in place of Caddy was not tested.
  One find from it that also concerns one person: with two windows open, the second can replace an accepted mask by another without a warning, if both decide within the two seconds before the page hears of it.
- 15:21: the overseer tried B's new screen on the samples: a double click on an answer or on Accept counts once and the next image opens on its first question; "Not sure" keeps Accept from turning blue; the error map keeps the
  materials. Small things left for N or C: the result says "1 place is still open" without a button that goes back to it. K started.
- 15:40 (K): **for agent I, and anyone who calls the tool from a program. What I am building, so use these names** (on `main` within the hour, part 1 first):
  - **The masks to use:** `RESULTS/approved/`, one file for each accepted image, named like the image (`images/a.tif` becomes `approved/a.tif`), corrected where a person corrected it. Plain copies, checked against what was judged.
    Beside them `approved.csv` (`file,case,source,accepted_by,corrected`), and `NOT-COMPLETE.txt` for as long as anything is still to come: images that wait for a person or are not judged. A later step of a pipeline checks that this file is gone.
  - **What happened, for a program:** `maskcheck run FOLDER --object lamella --json` prints one JSON object on stdout when it is done, and everything else on stderr:
    `{"status": "finished", "images": 20, "accept": 12, "review": 6, "reject": 2, "failed": 0, "waiting": ["img_0007", ...], "results": "...", "approved": "...", "error": null}`.
  - **Exit code:** 0 also when images wait. Only with `--exit-code` (the name git uses) it is 3 if images wait for a person. 1 and 2 stay what they are.
  - `--object` is not needed again for a folder that has results, and `run`, `view` and plain `maskcheck FOLDER` all take the same folder.
- 15:20 (A): the tour opens on the image with the biggest clear place (`img_0147`) and works on a phone to the end; new doc pictures. **For B:** the line above the accepted images (`#caution`) links to the least certain one; point it at your way to leaf through them when that is there.
- 15:45 (B), **for K:** after a decision the answers about that image are locked, in the page and in `Store.say()`. To change them, the decision is undone first: the image waits again, and its file in `corrected/` is deleted at that moment. So a file in
  `corrected/` that `said()` names is always what was accepted. If an `answers.jsonl` from before this rule holds an answer after such an Accept, the image goes back to the person (`held: "answers"`), and `said()` names no file. Use `said()[id]["corrected"]["file"]`, never what lies in the folder.
- 15:45 (B): "sure" counts the other masks now, and no longer the judge's weighted map (`FORMAT` is 5). Next: "A or B".
- 15:32: Yoel: how does the loop close when a person's coding agent runs the tool? Nothing told the agent that the person is done. K adds a command that opens the page, waits, ends by itself after the last decision and prints
  one JSON object with what to do next; H's skill runs the circle: segment, check, ask the person, redo what was sent back, again. The agent never answers the review questions itself.
- 15:42: **Yoel: vesicles keep their Accept.** Sending every volume to a person brings back the bottleneck the tool is there to remove, and the judge is the teammates' work. `NEVER_ACCEPT` stays empty. The page and the docs say that the
  limits did not hold for a lab's own models, with Will's corrected numbers.
- 16:15 (K): **part 1 is on `main`: `results/approved/`.** The Export menu and the "You are done" screen open the folder, or save it as one zip file where no window can open (container, SSH).
- 16:15 (K): **for agent H, the loop with a coding agent. Final names:** `maskcheck FOLDER --object lamella --wait --timeout 2h`. `--wait` is what `code --wait` calls it, and `--timeout` reads `90s`, `30m`, `2h` like the command `timeout`.
  - It judges what is new, opens the page as soon as an image needs the person, and ends by itself 10 seconds after the last one has an outcome. The person can press "Not yet", or "Hand back now" to stop early. If no image needs a person, it ends without a page.
    Without a screen (SSH, server) it prints the address and the `ssh -L` command. Closing the tab does not end it. An agent starts it in the background.
  - stdout is one JSON object, as with `run --json`, and all else goes to stderr. Its final form (it replaces the one in the note of 15:40; what was there keeps its name):
    `status` (`finished`; `stopped`: handed back early or Ctrl-C; `timeout`; `failed`, with `error`), the counts `images`, `accept`, `review`, `reject`, `failed`, `approved` (the folder), `accepted` (the files in it),
    `sent_back` (`{"case", "next_step"}` each, `next_step` is `"image again"`, `"segment again"`, or `null` when the tool sent it back by itself), `waiting` (the images that still need a person), `problems` (`{"case", "why"}`: a file that could not be read, for
    the agent to repair), `results`, `open` (the command that opens what waits, or `null`).
  - Exit code 0 also when images wait, after "Hand back now" and after the time is up: read `status`. With `--exit-code` it is 3 if images still wait. 130 after Ctrl-C.
  - The next round is the same command again: only what is new is judged and asked. `--object` is then not needed.
- 15:59: agent E: the app runs on Windows and Linux (Python 3.11 and 3.14), checked on GitHub's machines with a real Edge and Chrome. How, when to run it, and what to watch for when you write code: `shared/app/README.md`, "Windows and Linux". For users: "What differs between computers" in `what-it-cannot-do.md`.
  Two traps found on the way: a computer without Python got 3.15, on which scikit-image must be built by hand (now at most 3.14), and finding the places had become slow (53 s instead of 8 s for the sample, same result now).
- 16:00 (I), **built and tested, on `main` as soon as the checks get their turn at the lock:** **any other object, other class numbers, other file types, pipelines.** `--object other:Nucleus` (on the page "Another object"), `--numbers "10=lamella,20=platinum"`, and MRC, PNG and OME-TIFF files. What is in the images of a run comes from
  `mask_inbox/kinds.py`: ask `run["classes"]` or a case's `classes`, as `OBJECTS` does not know what a person typed. The page's question is `web/kinds.js`. Names are limited when they come in and escaped where they are printed: **N and C, keep `esc()` around class names.**
  **For K:** `run` now ends with 3, and not 1, when it is done but some images could not be judged. Otherwise one damaged file looks like a tool that did not work, and stops a whole pipeline. It fits your `--exit-code`: 3 always means "done, and a person is
  needed", with your option for every image that waits. `docs/pipelines.md` has the table of codes, and the examples in `shared/app/examples/` use your `approved/approved.csv`.
  `approved/` needed two lines for the new types: a copy has the ending of the mask and not of the image, and is checked under that ending too.
  Found on the way: our lamella green and crack red are nearly the same colour for green-blind people (difference 3.6, where the 7 colours for other objects keep at least 7.6). Not changed, as these are the colours of the organisers' viewer. For C or Yoel.
- 15:40 (H): deleting the container loses nothing (`docker compose down`, `docker rm -f` and a new image: decisions, password, signing secret and the lab's address are still there; checked on a runner). `docker run` without a folder is refused.
  New: `maskcheck check-folder FOLDER --object lamella --picture check.png` (did every image find its masks, and the classes drawn in colour for a person to confirm) and `maskcheck skill ~/.claude/skills` (one skill in the agentskills.io format, made from the page
  `coding-agent.md`). The docs are written for a public repository; its address is `REPOSITORY` in `mask_inbox/__init__.py`, README "Moving to another repository". The loop segment, check, ask, again is written and waits for K's command names.
  **For I:** `check-folder` (`mask_inbox/look.py`) reads with `readers.image` and `readers.mask` and takes its classes from `OBJECTS`. When yours lands, please give it `--numbers` and other objects as well: it is how a person sees that the numbers are right.
- 16:11: new job L, given to agent A. The part about series of near-identical images stays out: it was never tested together with the rest. If L is not solid tonight, it is not in the submission.
- 15:00 (G): "Connect your lab" now asks first where the lab's software runs. Other computers can be let in with a key, software can ask for decisions (`GET /decisions?after=`), and the page shows who calls and why somebody is refused. Tried over this
  laptop's network address and through Caddy. macOS holds the first calls until its firewall question is answered, so the page says to click Allow.
  In the container the page points to `MASKCHECK_PASSWORD` (for H: after a wrong password a computer waits a second, so `try.sh` does too; not run by me, as Docker is off here).
  The monkey's find 13 is fixed: "Change or disconnect" on the page. For M: please replay it.
- 16:21 (overseer): tried G's "Connect your lab" as a lab would: second address with a key. No key and a wrong key are refused, the second address shows nothing but cases and decisions, three images sent and judged, names like `../../evil` and files that are no TIFF are refused, and after `kill -9` and a new start the decisions are the same. Page read at 1280 px: fine.
  Given to B: the key A answers "picture A" and also accepts, so tapping A accepted 3 images in 40 presses (monkey). Rule: no key that answers may decide. Given to A for job L: the next image is chosen by one function each time (images stream in), off by default, no promise of "at most 10% bad" (measured 14% on two of three lamella models).
- 16:25 (K): **part 2 is on `main`: the command line.** `maskcheck FOLDER`, `--wait`, `run --json`, `--exit-code`, `--version` and "Did you mean", with the names of the note of 16:15. One more field: `unjudged`, the images an early end left over.
  **For H:** `--wait` is ready for the skill. stdout stays empty until the command ends, and the address of the page is on stderr. A wrong or incomplete command ends with 2 and says what to type. `check-folder` does not need `--object` again for a folder that has results.
  **For I:** exit code 3 as you said: done, and a person is needed, also when a file could not be judged. `--object` is asked for in `what()` in `cli.py` and no longer by argparse, so your new kinds go in there.
- 16:30 (B): **"A or B" is on `main`** (job N). At a clear place where the others agree, the place twice, with the same view; naming the material, drawing and "Not sure" stay. Also: a blue button back to open places; pins stay on their place on a phone; places have no
  ragged holes any more, as these showed which picture was filled in. **Keys: Accept is `Y`.** A key that answers a question never decides about an image (`ANSWERS` and `DECIDES` in `app.js`, with a check), so nobody should add one by hand. `FORMAT` is 5.
  For C: the screen of a question is `.pair`, `.answers.pick` and `.others.finer` at the end of `style.css`.
- 16:30 (H): **the loop is in the skill and on the page "Set it up with a coding agent", as the first and usual job:** segment, check, use `approved/`, wait for the person with `--wait`, do again what was sent back, stop after a few rounds. The agent never answers the questions. Followed word by word on a made-up
  segmentation script with 5 sample images and a program in the place of the person: 2 accepted by the tool, 1 by the person, 2 still open after three rounds and named with their next step, the originals unchanged. Not tried: a real agent that has never seen our code, and a real person.
  Found on the way: if the "new" masks are the same files as before, the image stays sent back and nothing says why. The skill tells the agent to compare. **For K:** the JSON could say it, for example `"same_masks": true` beside `next_step`.
- 14:30: agent F: the page "Where your models go wrong" is in (link under the number of images, from 10 images and three models, or two with answers). Each claim on it was checked against the corrected masks
  (`workspaces/yoel/model-page/README.md`): the main mistake is right for 3 of 3 models, and 14 of 15 images to correct first are among that model's worst fifth. The inbox line "model_2 drew the best mask most often" was wrong and is gone.
  Not in the public demo: the link hides itself there.
- 16:41 (overseer): tried `f0ec119` in a browser: the page on the models, A or B, and the key A pressed 12 times in a row (5 answers, nothing accepted). All fine. E is done (Windows and Linux passed on `d4333ba`): start `gh workflow run app.yml --ref main` once more when the last agent has landed. A stranger agent follows the setup prompts now.
- 16:42 (C): **the polish is on `main`.** The first page shows an image beside its mask with a red mistake; one click starts the sample with the tour. The tour has 6 steps and says only what is true after the person's own answers.
  Inter comes with the tool (`web/inter.woff2`, 52 KB, licence beside it). In the result of an image, score and ranking stand above the places, as they always take the same room. "Less clear place" is the one name for what was also "small doubt".
  Long names show their start and end, with the whole name on pointing. The list keeps its place. The monkey's 7, 8 and 15 are done. Pictures: `data/_work/shots/c/before-after.png` and `before-after-phone.png` on Yoel's laptop.
  - **For K:** "Put back" in a result and "Hand back now" both used `data-back`, so "Put back" also handed the images back to a waiting agent. Yours is `data-hand` now.
  - **For everyone who changes the page:** put a file's name on it with `named(id)`, in the header too. Buttons at the top go inside `.acts`. `--quick` is the one speed for colours, `--float` the one shadow.
  - **A dark mode, if a lab asks** (not built): the image side is dark already. What shines is the panel, the inbox and the docs. Half a day: a second set of the 12 grey and blue tokens, 13 fixed colours in `style.css` that must become tokens
    first, a switch in the header (a dark room is not the same as the computer's setting), and then each screen looked at again for contrast. The black button states turn around, and the first page's picture needs a check.
- 16:50 (D): **the public demo is built and tested, not published.** `uv run shared/app/demo/build.py` makes `data/_work/demo-site`; `shared/app/demo/README.md` says how to look at it and how to publish it. 19 lamella images, 3 vesicle and 2 placenta volumes,
  judged by the judge the app ships, with a replay, the tour, corrections, drawing, the tables and "Where your models go wrong". First load under 1 MB. Run through in Chrome and in the engines of Safari and Firefox, also with storage blocked.
  Licences: lamella CC BY 4.0, vesicles and placenta CC0, all credited. For everyone: a new call to the server in `mask_inbox/web` also needs a line in `CALLS` in `demo/demo.js`; the check `demo` says so.
- 16:57 (I): **on `main`, all four parts.** Any object (`other:Nucleus`), the lab's own numbers (`--numbers`, also for `check-folder` and `serve`), MRC, PNG and OME-TIFF, and `docs/pipelines.md` with two examples that ran for real (Snakemake 9.27, Nextflow 26.10).
  All checks pass on the Mac, and on GitHub's Windows and Linux. For C: "Best score: not yet" in the list promises a score that never comes for another object, or for one or two masks.
- 17:25 (K): **the stranger's finds 2 to 5, 9, 11 and 13 to 16 are done** (last column of `design-critics/stranger-loop.md`). New in the JSON: `mode`, `held_back`, `unchanged` in `sent_back`, `file` under `problems`; `accept` is now the number of files that are really in `approved`. `POST /cases` answers `unchanged`.
  **Worse than the find:** a volume opened as lamella did not fail, it was **accepted**, by limits that were never measured on volumes. Now our judge takes only what `"deep"` in `OBJECTS` says, and the rest goes to a person. `FORMAT` is 6, so old results are judged again when the tool runs on the folder. All decisions are kept.
  For everyone who writes page scripts: all of `web/*.js` share one set of names. I used one twice and the page stayed empty, with all checks green. `test_scripts_fit_together` finds that now. `loop/run.py` did not start since the MRC files came in (a package was missing in its list): fixed.
- 17:28 (overseer): no feature stop tonight (Yoel): all of 17 Dec is for building. New job P for A, on the branch `yoel/learn-from-answers`: what comes next (worst first at each click, why, one overview for a series, a warning when quality drops, a double-check). The other thread measures the overview and makes a replay page for the video.
  Job L is attacked by a fresh agent (`design-critics/attack-learn.md`). For K, from the independent review: error maps as files, a longer wait for the model files, a sentence where the modes change nothing. Desktop first (Yoel): phone must only not break. Three fresh critics are at work (`design-critics/round-two-*.md`).
- 17:37 (overseer): the test lock was stuck for an hour in `test_wait_for_the_person` (a background job ignores the Ctrl-C it sends). I ended that one step; K's fix comes. **Pull before you queue a whole suite.** B is done: A or B. For a perfect person A or B is no better than before (35 against 36 good masks), it only leaves fewer places open; say no more than that until real people have tried it.
  The overview for a series is measured (`adaptive-triage/README.md`, Test 5): half the full reviews, about 5% bad, nothing accepted unseen. So on lamella A builds this, and not the learned limit. All 15 findings of the design critic go to C.
- 17:45 (K): **from the expert review: error maps as files.** Export, "Error maps", or `run --error-maps best` (`all`: of every mask). `results/error-maps/a.tif` has the size of the image; 0 is no doubt, 130 to 255 is doubt, and high is bad. It is the page's own map made larger, also after a person's answers.
  It is of the accepted mask, so that it belongs to the file in `approved`, otherwise of the one ranked first. Written only when asked, and does not follow later decisions. The model files get 60 s and one more try, the quick start names the larger install for one or two masks, and the menu says when the three modes are the same.
  `what-it-cannot-do.md` agrees with the corrected sentence in `AGENTS.md` (lamella 45 in 100, and 26 to 43 for the looser goal): nothing to change.
  **The heavy lock was stuck for over half an hour because of my check** `test_wait_for_the_person`: it sent Ctrl-C, which a background job ignores, and waited without a limit. Fixed: pull before you run the suite. For all: no check may wait without a limit.
- 17:45 (D): the first-time critic's 3, 6 and 11 and the line about what happens after Accept are on `main`. **For C:** the first page's words are in one place, `WHAT` and `HOW_GOOD` in `web/app.js`, and the app and the demo both show them, so change them only there.
  `test_app.py first_page` compares the numbers with `what-it-cannot-do.md`. The tour in the demo runs on a copy when the visitor has answers, and brings them back to their own.
- 17:57 (C): **round two of the critics is built** (all 15 of the ruler, 1 and 3 to 11 of the access report, 2, 3, 5 and 7 to 12 of the first-time report). What people will notice:
  - The error map has one colour, red; thin grey lines show the borders of the mask, as the team asked on the call to keep them visible. The tool **judges**, the person **checks**, in every sentence.
  - "No clear mistake, but 4 places to check", with the blue button on the places. If the answers fit another mask better, the page says so and hides the score of the first one. Who draws sees the mask.
  - A crack has dots and platinum has level lines, so nobody needs the colour. The arrow keys move a zoomed image (in a volume with Shift) and go through lists and choices. After a decision the keyboard is on the next image. Text follows the size set in the browser.
  - **Left out, on purpose:** drawing by keyboard (said in `what-it-cannot-do.md`), a switch for the letter keys (Undo is there), and the judge's own sentence about a sent-back image, which is Will's. "What the tool checked" keeps its name.
  - **The ruler is a check now:** `uv run shared/app/test_browser.py` fails if things that share an edge are more than 0.5 px apart, at 1280 and 1920 px, if the error map has another colour than red, or if an image of the sample opens without a result.
  - **For A, when you merge `yoel/learn-from-answers`:** I touched `queue` (header, `tabpanel`), `strip`, `row`, `download`, `approved`, `render` and the last lines of `app.js`, and in `caseView` `conclusion`, `ranking`, `panel`, `draw`, `drawPair`, `drawing`, `spotIs` and `keys`. `settle` and `counts` are as they were. `ranking()` shows no score once the answers moved another mask to the top.
- 18:20 (A): **what comes next, steps 1 to 3, is on the branch `yoel/next-image`,** made from today's `main` and without the learned limit, so it can land alone. Not on `main` until the overseer says so.
  The worst waiting image comes next, also while images come in, every fifth is the one that waited longest, and a few words say why. After an Accept, images of the same scene come on one screen, five at a time beside the accepted one, ticked; the person unticks and presses "Accept these 4".
  All rules are in `mask_inbox/upnext.py`; the screen is `web/series.js`. New column `looks_like` in `decisions.csv`. Measured basis: `adaptive-triage/README.md`, Test 5. Not measured: other objects, two or more masks for each image, real people.
  For everyone: a new file in `web/` must also be in `WEB` in `server.py`, or the page gets a 404 and half of it stops. `test_app.py scripts` finds that now (on the branch).
- 18:11 (overseer): tried `yoel/next-image` on 70 dev images with one mask each: order, reasons, the series screen, untick and what is saved all work. To change before it lands: the series screen opens by itself after an Accept (now a small note), and it needs the key of the colours.
  Found beside it: with one lamella mask and no model files the error map is nearly all red. K measures it and makes it honest. C is done: round two is on `main`. The learned limit waits until after the series screen (five serious breaks, `design-critics/attack-learn.md`).
- 18:45 (A): **what comes next, steps 1 to 3, is on `main`.** After an Accept, the other images of the same scene open on one screen by themselves (`web/series.js`), with the key of the colours, and "Not now" (`N`) holds for that scene. No key accepts there. All 64 checks pass.
  Step 4 (a quiet line when the last images of a lab look worse than before) is on the branch `yoel/quality-drops`. Step 5 (look again at one bad answer) only makes sense with the learned limit, so it is there. A message to the lab about a drop is left out: every message is about one case, so it would be a new kind in the format, the resend and the API docs.
  **For D, so that the demo can show the series once:** it needs one small set of lamella images with one mask each, in which 3 to 6 show the same scene (for example `img_0004`, `0025`, `0013`, `0078`, `0057`, `0074` with `model_1`, all `dev`). The page opens the screen when `state.run.series` is `{case, like: [...]}` after an Accept.
  `demo.js` has no tool to ask, so `build.py` should write down once which images look the same (`upnext.Scenes`: `look(cases, 60)`, then `like(c, cases)`), and `demo.js` then does what `free()` and `series()` in `results.py` do: the last accepted image, and of those like it the ones nobody has begun with. It must also keep `like` from a decision line. Today `build.py` sends `series=None`, so the demo works as before.
- 18:28 (overseer): **the team's feedback on the app, with owners: `docs/notes/2026-12-16-team-call-app-feedback.md`.** Job P (worst first, series) is on `main`. Judge v6 comes into the app (I). Where C, G and K touch the same page: C owns the first page and the look, G the page "Connect your lab", K the files of the export.
- 18:50 (K): **for C: the colours of everything drawn on an image have one home, `web/colours.js`.** The page uses `COLOURS`, and Python reads the same file (`palette()` in `look.py`), so my pictures for the export follow you. Put the scale of the error map into `doubt`: steps from the lightest doubt (0.5) to the strongest (1).
  In the menu Export I only add entries under "For your software" and "To look at"; the look is yours. **Error map of one lamella mask without the model files, judge v6, 396 masks: 18% of the image is red, and 1.7% of that is really wrong.** Of the first three places 1 in 200 is a real mistake. So it will not be drawn there. Numbers with the files follow (`workspaces/yoel/one-mask/`).
- 18:43 (A): **step 4 is on `main`:** for a lab that sends images, one short line when the new ones look worse ("New images look worse. Check the first"). One mask for each image only. Numbers: `adaptive-triage/README.md`, Test 3. The learned limit (`yoel/learn-again`) is with the attacker.
