# The app: open a folder, watch it judge, answer the few questions it has

_2026-12-16, Yoel with Claude. Status: works from raw files to saved decisions on all three datasets, and with a lab's own software. It runs our team's judge since 16 Dec, 14:15._

**To use it, read [the docs](mask_inbox/docs/README.md).** They come with the tool, in the folder `mask_inbox/docs`, and open from "Docs" at the top of its page. This file is for people
who work **on** the tool.

| You want to | Read |
|---|---|
| Install it, try the sample, open your own images | [Quick start](mask_inbox/docs/quick-start.md) |
| Know the folder, the class numbers, what is refused | [Your folder](mask_inbox/docs/your-folder.md) |
| Use the result files | [Reading the results](mask_inbox/docs/reading-the-results.md) |
| Use it in a pipeline | [Pipelines](mask_inbox/docs/pipelines.md), and two that run in [examples](examples/README.md) |
| Connect a lab's software | [Sending images](mask_inbox/docs/sending-images.md), [Receiving decisions](mask_inbox/docs/receiving-decisions.md) |
| Run it on a lab computer, in a container | [On a lab computer](mask_inbox/docs/on-a-lab-computer.md) |
| Let Claude Code, Cursor or another agent set it up | [Set it up with a coding agent](mask_inbox/docs/coding-agent.md): prompts to paste |
| Know what to retrain a model on | [Where your models go wrong](mask_inbox/docs/your-models.md) |
| Plug in a judge | [Writing a judge](mask_inbox/docs/writing-a-judge.md) |
| Know its limits, and what was never tested | [What it cannot do](mask_inbox/docs/what-it-cannot-do.md) |

## In this repository

```
uv run shared/app/run.py                                   the same as grounded, without installing
uv run shared/app/test_app.py                              all checks, a bit over a minute
uv run shared/app/test_app.py docs                         only the checks with "docs" in their name
uv run workspaces/yoel/monkey/monkey.py                    a monkey clicks at random, and checks the files after every step (needs agent-browser)
uv run shared/app/test_browser.py chrome shots             opens the sample in your Chrome (or msedge), answers a question, saves pictures in shots
uv run shared/app/test_flows_folder.py                      the first minutes and a folder of their own, as a person does it, in your Chrome. Says the number of the flow that fails (40 s)
uv run shared/app/test_flows_lab.py                         the command line, every link, every name in the docs, and a lab's own software, the same way (1 min)
uv run shared/app/test_flows_checking.py                    the same for checking images and taking the results: the page, the tables and the saved masks must agree after each step (80 s)
gh workflow run app.yml --ref BRANCH                       all of this on Windows and Linux, see below
uv run shared/app/run.py FOLDER --object lamella --wait    what a coding agent runs: it ends when the person is done
uv run --with torch shared/app/run.py run FOLDER ...       with more packages, for a judge that needs them
uvx --from path/to/mic-hackathon/shared/app grounded       installed from a copy on disk
```

- **Our data:** `GROUNDED_DEV=1 uv run shared/app/run.py data/fibsem --results data/_work/app/lamella` opens our own view of the lamella set: the 132 dev images (about 30 seconds) with the masks of the three models, by name.
  **Without `GROUNDED_DEV=1` it is what everybody gets:** all 169 images with all four masks, also the 37 that we kept for the final check, and `key.csv` is not opened. So set it for anything that you look at or measure. `data/cryoet` and
  `data/placenta` open too. Without `--results`, results go into the folder you open.
- **The scores are real.** What they are worth: [What it cannot do](mask_inbox/docs/what-it-cannot-do.md#how-good-it-is).
- **The name can still change.** One command does all of it: `python3 shared/app/rename.py newname "New Name"`, first the command and then the name that people read. It changes the code, the docs, the container, the settings' names
  (`NEWNAME_DEV` and so on) and `uv.lock`. Then: the checks `package docs cli`, and one look at the pages. The folder of settings moves too (`~/.config/newname`): the old one stays and is not read.
  The logo is a drawing of the old name until it is drawn again: `word` and `RIGHT` (where the word ends) in `shared/app/logo.py`, whose first lines say how to run it. The docs' pictures `inbox`, `question` and `result` show it too.
- **Always install with our address.** On PyPI the name can be a package of somebody else, as it is now (17 Dec). So no text may say `uvx NAME`, `uv tool install NAME` or `pip install NAME` without it. `test_app.py settings` looks for that.

## The judge

- **Each judge that comes with the app is a folder** in `mask_inbox/judge/`, with a function `judge` (format: `shared/interface/judgement.py`) and a `card.json`: its date, how it decides, and what was
  measured with it. `DEFAULT` in `mask_inbox/judge/__init__.py` names the one in use. **To swap it, change that line and nothing else.** `--judge v5` uses another one for one run. The page shows the name in
  the menu of the mode, and the numbers in "What it cannot do" come from the card of the judge in use. A results folder that another judge made is judged again by itself, and decisions stay.
- **To bring in a new version** (about 10 minutes, with the data in `data/`):
  `uv run shared/app/judge_numbers.py take PATH.py:FUNCTION v8` copies it with the files it needs, checks it, measures it, and prints its numbers beside those of the default. Whoever runs it decides: the
  tool does not refuse a judge for being worse. Read the sentences that it prints, as people will see them: they must make sense to someone who does not know our notes.
  `measure v7` fills in a card again, and `compare v5 v7` prints the table from the cards. The push check of this repository stops exact copies of a file, so a copied judge needs the team's yes.
- **No neural network, and no file to fetch** (Yoel, 17 Dec, `docs/decisions.md`). We tried small networks that draw a mask of their own to compare with, and left them out. They are in `workspaces/yoel/judge-audit/reference_models.py`,
  with what they gave. A judge from outside may use a network and its own packages: `uv tool install --with torch ...`, see "Writing a judge".
- **v7, the default,** is `shared/night2/judge_v7_zero_nn.py`, and **v5** is Will's `judge_with_reference_accept` without its model files, with the numbers in `workspaces/will/overnight/judge/`. Both were
  written anew here with the same maths and plain sentences. Do not tune them here. `uv run shared/app/test_app.py team` runs the originals and ours on small cases, and fails when a number,
  a verdict or a map differs. The few places where ours differ on purpose are in `same_as_original` there. v6 was the default for a night, and v7 holds all that was left of it.
- **v7 builds on v5:** it uses its checks, limits and numbers, so v5 stays. A judge from outside can do the same: `from mask_inbox.judge import checks, N`.
- **With one or two masks the tool compares nothing,** so a person decides. For a volume there is no order either: all masks get the same score, as our checks were no better than luck there. For one mask of a lamella the
  judge has an error map, and the page does not show it (`blind` in `judging.py`): too thin to see in most images, and its biggest red place can be right. Pictures of ten: ask Yoel for `data/_work/shots/em3`.
- **Not measured:** v7 on masks from our own models. v6, which works almost the same way there, was level with v5 (`workspaces/yoel/judge-v6/README.md`). The docs show the numbers of v5 and say so.
- **Vesicles keep their Accept** (Yoel, 16 Dec). To turn it off: `NEVER_ACCEPT` in `judge/v5/__init__.py`.
- **Where the limits are drawn:** only lamella images with three or more masks have limits on the score. For volumes the limit is on the overlap, so the page shows none (`cuts` of each judge).

## Windows and Linux

- **`.github/workflows/app.yml`** installs the app as a user does, and runs both check files on Windows and Ubuntu, with the oldest and the newest Python we allow. **It runs only when somebody starts it:** it takes about 8 minutes, and about 45
  of the free minutes of this private repository, as Windows counts double. Start it before a release, and after a change of how files are written, processes are started, or what is installed.
- **Python stops at 3.14** (`requires-python`). `uv` gives a computer without Python the newest one it may, and scikit-image has nothing ready for 3.15: people would have to build it. Raise the limit when it has.
- **On Windows an open file cannot be replaced or deleted.** Use `swap_in` and `insist` in `judging.py`, which try again for a moment. Two programs that add to one file can overwrite each other there, so lines go through `add_lines`.
- **Always name the encoding,** and never ask the system what kind of file something is. `test_every_system` holds what we found.

## The docs

- **Markdown in `mask_inbox/docs`.** `README.md` there is the list of pages: what is in it is in the menu, in that order. `docs.js` draws a page in the browser.
- **The checks run the code blocks.** `test_app.py` follows each page in an empty folder of its own, types every block as printed, and compares the tables, messages and output with
  what is in the page. So a change of a format, or a real judge, fails the checks until the page is right. Not run: the install commands.
- **The label after the language says what a block is:** `python receiver.py` is saved under that name, `csv PATH` is compared with that file, `text output` must be printed, and
  `json message`, `answer` and `error` must be what the tool sends. A `text` block without a label is only shown.
- **Only simple markdown:** headings, paragraphs, lists of one level, tables, quotes, code blocks, pictures, links, bold and code. Anything else fails the checks.
- **As a website without the tool:** put the files of `mask_inbox/web` in a folder, and `mask_inbox/docs` inside it as `docs`. The docs use only `style.css` from there. They need a
  web server, as a browser does not let a page opened from disk read other files.
- **The four pictures** show the page at 1280 x 800. After a change of the page, `workspaces/yoel/words/docs_pictures.py` takes them again.

## Words in the app

Yoel, 16 Dec: "Is this text needed? Does it provide real value? If not, cut it." Ask of each text, on the page and in the terminal, in this order:

1. Does the person need it to decide or act at this moment? If not, cut it.
2. Can the screen show it without words: by its place, a number, a picture, or a disabled button that says why? Then cut the words.
3. Does the same screen say it already? Keep one.
4. Is it needed once, by few, or only when something goes wrong? Then it goes in the docs, behind a fold, or into the error.
5. What is left is as short as it can be, and still true.

**Never cut:** what a press does if it cannot be undone or sends something out, that a place is only *likely* wrong, why an image is held back or an Accept was taken away, that answers on the sample are not kept, the credits that CC BY 4.0 asks for,
and the limits in [What it cannot do](mask_inbox/docs/what-it-cannot-do.md). How good the judge is belongs in the docs, not on the first page.

**How:** simple English, short sentences, sentence case, no em dashes. One name for each thing: the tool judges, the person checks. An image needs you, is accepted or is sent back. An image is an "image" on the page and a "case" in files.
Every text as it was, with the verdict and the number of words for each screen: `workspaces/yoel/words/README.md`.

## The sample and the tour

- **20 small lamella images,** each with the masks of three models, in `mask_inbox/sample` (7 MB). All are from our dev set. The masks a person corrected are not in there.
- **The sample page has four images more,** from `mask_inbox/scene` (1.3 MB): one place seen four times, with the mask of one model, so that the overview of images that look the same comes once. With one mask
  the tool always asks, whatever the judge. They are not in what `grounded sample` copies. So the page shows 24 images, and 10 need a person.
- **Judge v7 accepts 12, asks about 6 and sends 2 back,** in balanced mode. That is close to the whole set: `judge_numbers.py compare v7`.
- **Half the size is not what the judge was measured on.** Against the full size, 9 of the 132 images go to another list, and in 99 another mask comes first, as the fit to the image is measured in
  pixels. So do not quote numbers from the sample.
- **Credit and licence:** `mask_inbox/sample/CREDITS.txt`. We made them half as wide and half as high. `uv run shared/app/make_sample.py` makes both folders again from `data/fibsem`.
- **The tour starts only when someone asks:** with "Tour" at the top of the inbox, or "Try it on sample images" on the first page. `grounded demo` does not start it. It has eight steps (`TOUR` in `app.js`):
  the tool judges, what it settled, why this image needs you, the questions, what the answers did, a whole series at once, and the way out. Each must be true whatever the judge said and the person answered. The number only goes
  up. Who leaves the page gets "Go on", and a reload goes on where it was.
- **Whoever changes a step, or a screen that it points at,** runs `uv run shared/app/test_tour.py` (10 minutes; `--size 1440 --way first` takes half a minute). It walks the tour in Chrome in six ways at three sizes, measures
  the ring, the tip and the words at every step (no line of text is covered in part, and a button that a tip names is inside the ring), and puts the pictures into `data/_work/shots/tour`. `--judge v5` walks it with another judge.
- **The tour never touches your own data.** The sample is a page of its own, `/sample/`, with its own run in a temporary folder. Your run carries on, and you come back to where you were.
- The sample always uses our own judge, also with `--judge`, so it looks the same on every computer.

## The public demo

`demo/` makes the app into plain files for any web host, with images that were judged beforehand: [demo/README.md](demo/README.md). It is the same page, so when you add a call to the server in `mask_inbox/web`,
add it to `CALLS` in `demo/demo.js` too. `test_app.py demo` says when one is missing. Not published.

## The judge's format

`shared/interface/judgement.py` is the truth, and the docs describe it. The app runs that check on every case, and `grounded check-judge` runs it on something small.

**If the team changes the reasons:** today the check accepts only `image_fit`, `physics` and `disagreement`. Everything after it, on the page and in `scores.csv`, takes a list of any length
with any names. Change the checker, `reasons()` in `mask_inbox/judging.py`, and the page [Writing a judge](mask_inbox/docs/writing-a-judge.md).

## What it promises

Do not break these. Each has a check in `test_app.py`.

- **A failure is never an Accept.** An unreadable file, a wrong shape, an empty mask or a crash goes to a person. If one of several masks is bad, the rest are still judged, but
  a person decides.
- **This holds for every file type.** A file that is cut short, longer than it says, or has a wrong checksum is refused. Nothing is turned upside down: rows stay as they are in the file, and if only one of image and mask
  is MRC, the person is told to look.
- **Stopping loses nothing.** A case counts once its own file is written. A run continues where it stopped, and tries failed cases again.
- **The person wins.** Their lines in `answers.jsonl` are only added to. A decision holds while the content of the image and masks is the same (for files over 64 MB: size and
  date). An answer stays with its place in the image: it holds when the list gets another order, and with another judge that marks the same place. It never moves to another place.
- **One folder, one place for its results.** `place()` in `results.py` is the only answer to where they are, for the page and the command line: the place of the command, of the last time, or in the folder. The last ones are in `~/.config/grounded/folders.json`, and not in the browser, which forgets them with another port.
- **A changed file never undoes a decision in silence.** The case goes back to the person and says why. The exception is a change they asked for.
- **One place, one answer.** A place ends where this mask or another one changes its answer (flat images, up to four masks). At a clear place where the others agree, the page shows it twice, as A and B. The order comes from the place (`mineIsA()` in `app.js`), and nothing on the page says whose is whose. Else the question offers every answer any mask gives there, in a fixed order.
- **"Not sure" and "A mix" count as open.** Accept is the blue button only after the person's own answers, and not while a clear place is open.
- **A corrected file is the screen, pixel by pixel.** `fixes()`, `corrected()` and `within()` in `app.js` do the same sums as `fixes()`, `write()` and `inside()` in `correct.py`: change both or none. On images over 1000 pixels the page has a smaller copy.
- **What is on the screen is what holds now,** also when another window answered: `stale` in `app.js`. And whoever made new files elsewhere and comes back finds them judged: `news()` in `server.py`.
- **What was accepted is what is on the screen.** After a decision the answers are locked, until the decision is undone. Its file in `corrected/` goes at that moment.
- **Nothing is accepted that nobody looked at, also when several are accepted at once.** The overview of images that look the same (`web/series.js`) only comes after a plain accept, shows every image large enough to judge, and its button waits until
  all of them are on the screen. `say()` in `results.py` takes one only together with the image that led to it, and only if it is still the same files, still free and still looks the same. Each is a decision of its own, with `like` in `answers.jsonl`.
- **No image waits for ever, and none moves while somebody looks at it.** The order and its reason come from `upnext.py` alone. Every fifth image is the one that has waited longest.
- **No key that answers a question decides about an image.** `ANSWERS` and `DECIDES` in `app.js`.
- **A press counts only on a screen that has been there for 400 ms.** So a double click or a held key settles nothing that nobody has seen (`meant()` in `app.js`).
- **The tool never touches a file it did not make.** It refuses a results folder that holds someone else's `scores.csv`. Only an upload to `serve` moves files, to `replaced/`. A file in `approved/` that somebody changed or put there under
  a name we need is moved to `not-approved/`, never overwritten.
- **`approved/` never holds a mask that is not accepted.** It is a plain copy, compared with what was judged before it gets its name. What will not be accepted any more is taken away first, and only then is the decision written down. If it
  cannot be taken away (Windows, open in another program), the decision is not saved and the person is told why. Checked by stopping it at every single step, and with two windows at once.
- **An export is whole or not there, and the next one knows what it held.** Each image has one state in it, all of the same moment. `exports.jsonl` notes what each export gave for each image, and "new" is what differs from that, so no clock
  decides. Checked with images and decisions arriving all the time, killed at any moment, and with a full disk at every step.
- **`--wait` ends with what is saved, and nothing else.** From the moment it decides to end, the page refuses decisions and says why. Until ten seconds after the last one, every decision can be undone, and each new one starts the ten seconds again.
- **With `--json` or `--wait`, stdout is one JSON object.** What a judge prints goes to stderr.
- **`approved/` never looks complete when it is not.** `NOT-COMPLETE.txt` is there before anything changes, and goes last.
- **The lab's numbers are changed while a mask is read, never in the file.** A number that nobody explained sends the image to a person. Other names or numbers count as other masks: judged again, decided again.
- **"Another object" is never accepted or sent back by the tool,** only by the person.
- **The judge never sees** the names of the mask sources. The human-corrected lamella mask, the true masks and the 37 holdout images are never opened.
- **Only this computer** can reach the page, and other websites in the same browser are refused. In the container it listens for Docker
  (`GROUNDED_HOST`), and `compose.yaml` passes it on to `127.0.0.1` only.
- **Other computers get in only after a person at this computer lets them,** on the page "Connect your lab" or with `--listen`. They need a key, and reach a second address that takes cases and tells decisions: never the page, a picture or an answer.
  The key is random, shown once and kept as a hash. It stays on after a restart, and the inbox says so.
- **A lab can be disconnected, or moved to another folder or kind of object, on the page.** What came in stays, a decision about another kind goes back to the person, and the version numbers go on, or the lab's software would take new decisions for old ones.
- **"Connected" means the lab's own software:** it sent an image and got a decision. A sample that the page sent itself does not count, and is called a sample.
- **After a restart nothing opens by itself when no folder is given.** The first page offers to go on with the lab of before, and that click, or the command `serve`, is what lets other computers in again. `last.json` in `~/.config/grounded` remembers which lab, without any secret.
- **The prompt for a coding agent never holds the key,** only how it begins.
- **Decisions that waited go out in the order they were made,** once the lab's address answers again.
- **Software that asks misses nothing:** `GET /decisions?after=` gives every newest decision once or more, and none that is out of date.
- **The page about the models says nothing it cannot know.** Too few images, two models without answers, or masks that only have numbers: it says so, and nothing else.
- **A message to the lab can come twice, and never not at all.** It is in `messages.jsonl` before it is sent.
- **Another address changes only where messages go.** What waits goes to the new one. What the old one confirmed is not sent again. Without an address, messages wait.
- **Messages to the lab follow [Standard Webhooks](https://github.com/standard-webhooks/standard-webhooks/blob/main/spec/standard-webhooks.md),** signed with a secret that is shown once. `docs/openapi.json` describes every web call, and a check compares it with what the tool answers.
- **The lab's address and the signing secret stay secret.** Only the start of the address is shown. Both are kept in `~/.config/grounded` (Windows: `%APPDATA%`), readable by this user only, and never in the results, a log or an error.
- **A test message is never a decision:** it has no case and no outcome.

## How it fits together

| File | Does |
|---|---|
| `run.py`, `mask_inbox/cli.py` | Start here: the commands. `run.py` runs them from the repository |
| `pyproject.toml`, `hatch_build.py` | The package. While it is built, it gets a copy of `shared/interface/judgement.py`, which stays the only one in the repository |
| `mask_inbox/readers.py` | Folder to cases, files (TIFF, MRC, PNG) to arrays. Our three datasets have a small reader each |
| `mask_inbox/kinds.py` | What is in the images: the object, its name and classes, and what the lab's numbers mean. The question on the page is `web/kinds.js` |
| `mask_inbox/judging.py` | One case: read, judge, check, find the places, write |
| `mask_inbox/results.py` | The results folder, what the person said, and the run |
| `mask_inbox/upnext.py` | Which image comes next and why, which ones show the same scene, and whether the last ones look worse than before. The page only shows what it says. The screen for a series is `web/series.js` |
| `mask_inbox/exports.py`, `web/exports.js` | An export: a copy that never changes, of a window that is written on it. Its first lines say how the window is cut. The page is `#/export` |
| `mask_inbox/errormaps.py`, `pictures.py` | Two parts of an export, also made by a run: error maps for software, and pictures to look at. Made from what the page shows |
| `mask_inbox/approved.py` | The way out: `results/approved`, with one mask for each accepted image. Its first lines say why copies and no links |
| `mask_inbox/models.py`, `web/models.js` | Where each model goes wrong, from what is in the results folder. Method from Will. Checked against the truth: `workspaces/yoel/model-page/` |
| `mask_inbox/server.py` | The page's server, and the web address for cases |
| `mask_inbox/lab.py` | A lab's two ends: uploads into the folder, decisions out to its address. The page for both is `web/connect.js` |
| `mask_inbox/judge/` | The judge that comes with the tool |
| `judge_numbers.py` | Brings in a new version of it |
| `mask_inbox/__init__.py` | The working name (one constant) and the kinds of object. Classes of a run come from the run, as the person may have named them |
| `mask_inbox/web/` | The page. It started as a copy of `workspaces/yoel/mockup/app`. Its rules: `design-system.html` there. The font Inter 4.1 is in it as `inter.woff2`: weights 400 to 600, sizes 14 to 32 (large letters are narrower) and the Latin, Greek and arrow characters, made with `fonttools`. Licence beside it |
| `mask_inbox/docs/` | The docs, and the page that shows them. Also as plain text: `grounded docs`, and `/llms.txt` for coding agents, both made from the list of pages. `coding-agent.md` is also the source of the skill that `grounded skill` writes |
| `mask_inbox/look.py` | `grounded check-folder`: did every image find its masks, and a picture of what the class numbers mean |
| `server/` | The container, its compose file, the service for a computer without Docker, and `try.sh`, which follows the docs page on a throw-away Linux computer |

**Size and speed** (8-core laptop with 16 GB, 16 Dec): a lamella image takes half a second and four run at once, so the 132 dev images take 20 s. A vesicle volume of 103 x 512 x 512 with 8 masks takes 6 s and
2.9 GB. A placenta volume of 512 cubed with 10 masks takes 58 s and 5.1 GB. Copying the approved masks of 1,000 small images takes 0.9 s, and one of 134 MB 0.7 s or less. Error maps (a busy laptop, made-up results): 2.5 s for 1,000 small images, and 0.2 s and 3 MB for a volume of 512 cubed, or 1.4 s and 38 MB for all ten masks of it.
Big volumes run one at a time.

## The loop, for a talk or a video

`uv run shared/app/loop/run.py` opens a canvas with the whole loop: microscope, segmentation, this tool, and the ways out of it. "Watch the loop" on the page "Connect your lab" opens the same (only from the repository). The tool in the
middle is the real one, running: click it to go in, decide about an image, and "Back to the loop" shows your decision travel on. 24 images, all `dev`, about two minutes. `--check` runs it fast without a page and checks where each image ends.

**Show a check** plays a person, with a large pointer: the error map, an Accept, the images that look the same, A or B, and back to the loop. Touch a key or the mouse to take over. The address `/loop/#show` starts it as soon as enough images wait.

To film that: `node shared/app/loop/record.mjs OUT.mp4`. 1920 x 1080, about 1 minute 45 seconds, and it ends by itself. It plays the page slowly (`run.py --slow 8`) and speeds the film up, so nothing stutters: allow 15 minutes, and nothing else heavy beside
it. If the story does not play to its end, the command says so and fails.

The captions stand in the loop's own line at the top and nowhere else. While it plays, the page measures that each one lies on no word and no button, fits, and leaves with what it speaks about. If not, the recording fails and says which. Only that, without a film, in two minutes:
`node shared/app/loop/record.mjs FOLDER --check [--short]`, with a picture of each caption in FOLDER. For somebody who speaks over it: `--quiet`, without captions, and `--big`, at 3840 x 2160 (6 and 12 minutes).

With `--short` behind it, the same loop in about 40 seconds, for a video: one image is sent back and gets better, the images that look the same, one A or B, and back. Seen from outside, the tool is covered by a card that says in large letters what it does now, as its own screen is
too small to read there. The card goes away as the camera goes in.

- **Real:** the tool, its judge, each decision, and the web calls between the tool and the rest (`POST /cases`, and the messages of `--notify`). `loop/run.py` is also an example of a lab's side of them.
- **Replayed:** the microscope and the segmentation hand out the sample's files. Nothing is connected to an instrument and no model is trained, so do not say so in a talk. The dashed line to training is a next step, not built.
- **Planted:** in the first try of 4 images we cut a piece out of each mask, so that a second try can be accepted. The canvas says so at that moment.
- **The lab's rule, not the tool's:** sent back once, try again. Sent back twice, set it aside for training. This is for a reason: on the two really bad sample images (0034, 0084), removing loose pieces
  did not help, and all 7 other dev frames that look like them were sent back too (16 Dec, half size, three masks). So trying again for ever is of no use there; the model has to learn them.

## Moving to another repository

The address of the repository is `REPOSITORY` in `mask_inbox/__init__.py`, and as plain text in the docs, so that they can be read and copied anywhere. The checks fail if the two differ. To change it everywhere:

```
git grep -l will700/mic-hackathon -- shared/app | xargs sed -i '' 's#will700/mic-hackathon#OWNER/NAME#g'
git grep -l mic-hackathon/shared/app -- shared/app | xargs sed -i '' 's#mic-hackathon/shared/app#NAME/shared/app#g'
```

The docs are written for a public repository. Until then, installing needs a GitHub account that may read this one (`gh auth setup-git` once).

## Publishing the container

Not done. Today each lab builds it, which needs the code and a minute or two. With an image in GitHub's registry, a lab needs only `compose.yaml` and `example.env`, and no code. What it takes, once:

1. `docker login ghcr.io`, with a token that may write packages.
2. `docker buildx build --platform linux/amd64,linux/arm64 -f shared/app/server/Dockerfile -t ghcr.io/OWNER/grounded:0.1.0 --push shared`. One version number for each release, the same as in `pyproject.toml`.
3. Make the package public on GitHub, and choose a licence first, as the image holds our code and our model's address.
4. In `server/compose.yaml`: `image: ghcr.io/OWNER/grounded:0.1.0`, and take out the four lines of `build`. In the docs page: download the two files in place of `git clone`, and `docker compose pull` for a new version.

## Files or a database

Results are plain files, and that is enough up to about 10,000 images in one folder. Measured with copies of the sample's results, half of them decided, on an 8-core Mac:

| Images in the folder | 100 | 1,000 | 10,000 |
|---|---|---|---|
| Open the folder again | 9 ms | 91 ms | 1.0 s |
| Save one decision | 1 ms | 11 ms | 113 ms |
| Look for news, every two seconds | under 1 ms | 4 ms | 46 ms |
| Write `run.json` and the tables again | 6 ms | 131 ms | 619 ms |
| Size of `run.json`, which the page loads once | 0.6 MB | 5.8 MB | 58 MB |

- **What gets slow is not `answers.jsonl`.** It is that `run.json` and `decisions.csv` are written whole after each change, once a second at most. The first thing to do is to write `run.json` less often when it is big.
- **SQLite** would save a decision in under 1 ms at any size, write only what changed, and let two programs write at once. It would cost files that a person can read and repair, a backup that is only a copy, a way to
  bring old folders over, and all places in `results.py` and `lab.py` that read lines. It is no better on a network drive. Not worth it for one person. Look again at more than 10,000 images in a folder, or when a team uses it.

## Not built yet

- **Pinch zoom** on a phone.
- **OME-Zarr** (looked at on 16 Dec, left out). An image there is a folder of many small files. `scan()`, `identity()` and the uploads all expect one file for each image, and a decision must stop holding when one of
  the small files changes. It also brings the package `zarr` with its own dependencies. What it would take: a fourth reader that opens the largest level, a fingerprint over all files of the folder, and a rule for uploads
  (a zip). About a day with checks. Until then: save each image as one file.
- **Several channels or time points** in one file.
