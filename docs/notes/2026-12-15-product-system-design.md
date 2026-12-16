# System design: everything around the judgement layer

_2026-12-15, Yoel with Claude. Sources: the agreed design (`2026-12-15-deliverable-hld-proposal.md`), the 15 Dec calls
(`2026-12-15-team-call-outcomes.md`), the overnight plan (`2026-12-15-overnight-plan.md`) and the files the explorer
already makes. Status: the interface is settled (Yoel, 15 Dec, `docs/decisions.md`). The rest is a proposal. Not built yet. A
clickable mock-up with a fake judge exists._

The product is a pipeline that writes a results folder, and a page that reads it. The judgement layer (the pillars) is one
replaceable step in the middle, so we can build everything else tonight against a fake one.

```
 folder of images + masks
        |
   1. LOAD      one reader per dataset -> the same "case" every time
        |
   2. JUDGE     the pillars. Fake for now, the overnight winner later
        |
   3. FLAG      error map -> a short list of regions, most important first
        |
   4. RESULTS   one folder on disk: scores, reasons, flags, pictures
        |                         \
   5. PAGE      a person works     command line, scripts, a lab's own software
        |       the Review queue
   6. DECIDE    tool's verdict + the person's answer -> decisions.csv
```

## Who it is for

Proposed 15 Dec (Yoel with Claude). The product in one line: **open a folder, watch it judge, answer the few questions it has,
leave with a decision for every image.**

| # | Person | Wants | Covered by |
|---|---|---|---|
| 1 | Microscopist with a folder of images and one model's masks | Which of these can I trust, without opening them all? | Open a folder, the queue |
| 2 | Person who builds the segmentation models. The challenge setters are this person | Which images does my model get wrong, so I know what to correct and retrain on? | The queue, plus one line that compares the models over the whole run |
| 3 | Expert asked for a second opinion | Show me only the doubtful spots and let me answer fast | The case screen |
| 4 | Automated lab | Accept, ask or send back, with no screen | The command line |
| 5 | Hackathon judge with two minutes and no data | What does it do, and does it work? | The public demo, starting with a replay of a run |

**Test for every idea:** does it help someone decide whether to trust a mask, faster? If not, it is not in.

## Where each of the brief's four outputs shows

The brief asks for four things. Someone who judges us must find each one without being told where it is.

| Output | In the inbox | In a case | In the files |
|---|---|---|---|
| Quality score per mask | Best score | Score of every mask, with the limits of the current mode on one line and three reasons | `scores.csv` |
| Ranking per image or volume | Ranking of masks | Masks, best first | `scores.csv` |
| Error map | Red on the picture | Its own view: red is likely wrong | One map per mask |
| Review queue | The three routes. Most to check first | Accept, retake the image or redo the masks | `decisions.csv` |

**So a case opens on its result, and checking is something you do from there.** Checking then changes the result: the person's answers
re-rank the masks. "Start checking" in the inbox skips straight to the questions, for someone working through the queue.

## The inbox is the home screen

Agreed with Yoel on 15 Dec. A run is the inbox filling up, not a screen of its own.

- **In a lab:** it stays open. New images arrive, the tool settles most of them, and the few it doubts wait here.
- **With one folder:** it fills once and stops. Everything else is the same.
- **While it runs,** a strip at the top shows the case being judged now. You can start answering before it finishes.

## The parts

| Part | Job | What exists already |
|---|---|---|
| 1. Load | Turn a folder into cases: image, masks, pixel size, object type | Reading code for all three datasets in `shared/explorer/prep/` |
| 2. Judge | Image and masks in; scores, reasons, error maps and a verdict out | Being built overnight |
| 3. Flag | Group the error map into regions and order them | New. Track 6 of the overnight plan tests the order |
| 4. Results | The only thing the page and the command line share | Picture formats from the explorer: a web image, plus a packed mask volume for 3D |
| 5. Page | Queue screen and case screen | Zoom, pan, slice and 3D code in `shared/explorer/web/` |
| 6. Decide | Final outcome per case, and the suggested next step | New, small |

## The interface

**Settled on 15 Dec, so build against it.** The judge can be built on one side, and the readers, inbox and command line on the
other, at the same time. If something here does not work for you, say so in `AGENTS.md` before you change it.

### 1. What goes in: a plain folder

```
my-images/
  images/  a.tif  b.tif
  masks/
    model_1/  a.tif  b.tif      one folder per mask source, same file names as the images
    model_2/  a.tif             a case may have fewer masks than the others
```

- 2D or 3D TIFF. A mask holds one class number per pixel and has the same shape as its image.
- One mask folder is enough. The folder names are shown to the person and never reach the judge.
- The three hackathon datasets keep their own layout and get their own small reader.

### 2. What Judge returns

The overnight plan fixes what one *technique* returns. The product needs what the whole *layer* returns:

```python
def judge(image, masks, object, spacing=None):
    # object: "lamella", "vesicle" or "placenta". It picks the physics ranges and the class names.
    return {
        "masks": [{                      # one per mask, in the order given
            "rank_score": float,         # orders the masks of THIS case. Always there
            "quality": float or None,    # means the same across cases. None if we cannot claim that
            "pillars": {                 # None for a pillar that could not run, e.g. disagreement with one mask
                "image_fit":    {"score": float, "reason": str} or None,
                "physics":      {"score": float, "reason": str} or None,
                "disagreement": {"score": float, "reason": str} or None},
            "map": array or None}],      # how suspicious each pixel is, higher = worse
        "verdict": {"cautious": str, "balanced": str, "lenient": str},   # each is accept, review or reject
        "why": str}                      # one sentence for the queue
```

Check yours with `shared/interface/judgement.py`. It says in words what is wrong. All scores run from 0 to 1.

- **Two scores, because they are two jobs.** Ranking the masks of one case works on all three datasets. A score that means
  the same across cases, which Accept and Reject need, exists for lamella only so far.
- **No `quality` means Review.** So the product still works if the night does not give us a 3D cut-off.
- **Three modes, all worked out up front,** so the page can switch at once and the rule exists in one place only. They differ
  in how often the tool asks a person. Cautious asks most. Lenient settles the most on its own, so it also lets the most
  mistakes through. A more cautious mode never settles a case that a more lenient one would ask about.

- **A new kind of object** needs class names and a set of normal ranges, and no new code.

### 3. The results folder: what the page and the command line share

`run.json` holds which judge ran, whether its scores are placeholders, and one entry per case: object, size, class names, the
masks with their scores and reasons, the order, the three verdicts, and the **places to check**. Pictures and packed masks sit
next to it.

Each case is written as soon as it is judged, and `run.json` lists every case as waiting, running, done or failed. That is what lets
the page show a run while it happens, and lets a stopped run continue.

Flag makes each place from the error map. A place has a slice, an outline, its size, the class **this mask says** and the class
**most other masks say** (or none). The page needs both classes, because it asks the person "what is inside the line?" and
offers the two as answers, without saying which mask claims what. A place also lists the class **every** mask gives there. One answer
then scores all the masks, so a person's answers can show that a different mask is the better one.

`answers.jsonl` gets one line per answer or decision, and lines are never changed. `decisions.csv` is made from both:

`case, outcome, decided_by, mask, next_step, tool_said, mode, placeholder_scores`

`scores.csv` has one row per mask, best first in each case, so anyone can score our ranking without opening the app:

`case, rank, mask, source, score, comparable_between_cases, image_fit, physics, disagreement, places_to_check, placeholder_scores`

**As built (15 Dec, night, `shared/app/`):** reasons are a list, so in `scores.csv` their columns come last, one for each name the judge gives. Pictures, packed
masks and one file per case are in `cases/`. Details: `shared/app/README.md`.

### 4. The commands (`maskcheck` is a working name)

| Command | Does |
|---|---|
| `maskcheck` | Opens the inbox, where you choose a folder and the kind of object, and watch it fill |
| `maskcheck run my-images/ --object lamella` | The same without a page. Judges every case, writes `results/` and `decisions.csv`. Run it again and it continues where it stopped |
| `maskcheck run my-images/ --object lamella --watch` | Keeps going: judges each new image as it lands in the folder |
| `maskcheck serve my-images/ --object lamella --notify <address>` | For a lab: the inbox, the watched folder and `POST /cases` in one program. Each decision goes to the lab's address |
| `maskcheck view results/` | Opens the inbox on an existing run. Answers are saved into `results/` and `decisions.csv` is updated |
| `maskcheck demo` | The same on a few small images that come with the tool |

A run ends with a one-line count: accepted, needs a person, sent back, could not be read. It returns an error code only if it could not
run at all, or if a case could not be read.

### Who can build what

| Part | Needs only | Who (suggested) |
|---|---|---|
| Judge | Format 2 and its checker | Will, Fred, Giorgia |
| Readers, flags, results folder, commands | Formats 1 to 3, with the stand-in judge | Yoel |
| Inbox and case screens | Format 3 | Yoel |

## Plugging into an automated lab

_Added 15 Dec (Yoel's idea, worked out with Claude). **Built on 16 Dec** as `maskcheck serve` (`shared/app/`), with the placeholder judge. It adds
to the interface above and changes nothing in it. How to use it, with examples: `shared/app/README.md`, "Plug it into a lab"._

The lab runs our tool on its own server. It is one program: the inbox page, the judge and a small web address that other software can
call. We never control a microscope. The lab's own software does that, and we tell it what we decided.

```
 microscope -> lab's segmentation -> [ our tool: judge -> inbox ] -> lab's own software
      ^                                                                     |
      +------------------ "image again" or "segment again" -----------------+
```

**Cases come in, two ways**

| Way | For |
|---|---|
| The watched folder, in the layout of format 1 | Big volumes, and software that can only save files |
| `POST /cases` with the image and its masks | Software that can make a web call. The answer is the case's name, at once. The files are saved into the watched folder, so there is one way in. The kind of object is set once, when the tool starts |

**Decisions go out, one way.** The lab gives us one web address (`--notify <address>`), and we call it each time something is settled:

```json
{"event": "decided", "case": "grid3_lamella7", "version": 1, "outcome": "accept", "mask": "model_2",
 "decided_by": "tool", "next_step": null, "mode": "balanced", "why": "Nothing stands out.", "placeholder_scores": true}
```

- **`event`** is `needs_person` when a case joins the inbox, so the lab can send a chat message, and `decided` when it is settled.
- **Why a call and not a reply:** most cases settle in seconds, but some wait hours for a person. The lab's software must not sit and wait.
- **`version` goes up** when the outcome changes, or when new files of the case are judged. The highest version counts.
- **What to send is worked out from the results folder,** so undo, another window and a restart all come out right. Each message is kept in `messages.jsonl`.
- **If the lab's address does not answer,** we keep trying, and the page says so. A message can arrive twice, never not at all.
- **The answer to "image again" or "segment again"** is the same case name with new files. What they replace is kept in `replaced/`.

**Safe by default:** it only listens on the machine itself. `--listen` opens a second address for `POST /cases` only, with a password and behind the
lab's own HTTPS. The page never leaves the machine, because anyone who can open the page can decide.

**It must be trustworthy on day one** (Yoel, 15 Dec). We do not ask a lab to test it for weeks first. So we ship the evidence: how often an
Accept is wrong, measured on images the tool never saw, for each kind of object. Where we cannot show that yet, the tool asks a person.

**The formats are the product's contract.** We document the folder, the web call and the message we send, each with an example, so a lab
can write its own receiver and use our results inside its own app without ever opening our page.

**For the video:** a short script plays the lab. It sends a case, listens, and on "segment again" sends another model's mask. Then the
loop closes on screen with real images and no microscope. The script must be labelled as a simulation.

## Rules that keep it simple and safe

1. **The page never calculates a score.** It only shows what is in the results folder. The command line and the page can then never
   disagree.
2. **A failure is never an Accept.** A crash, a missing file or an empty mask sends the case to Review, with the reason.
3. **The person's answer is kept apart from the tool's verdict,** in its own file that is only added to. The person wins, and we can
   always see where they disagreed with the tool.
4. **Every results folder says which judge made it.** The fake one marks its output as made up, and the page shows a
   banner until a real one replaces it.
5. **The answers never reach Judge.** Where we have the true mask, it is stored apart and used only to measure ourselves.
6. **One case at a time.** Cases do not depend on each other, so a run can stop, resume and use all the cores, and a lab
   can send one new image. If the chosen judge needs to know what is normal across images, that is worked out beforehand
   and saved with it.

## Where it runs

| | Judge runs on | Page runs | Person's answers go to |
|---|---|---|---|
| A lab | its own machine, next to the data | the same machine | a file in the results folder |
| Judges of the hackathon | nowhere: results are made beforehand | a public website | their own browser |

Microscope volumes are gigabytes, so the data stays put and only small pictures reach the browser. This also means the public
demo needs no server, no login and no database.

### Open source and local, with a public demo (suggested, not agreed)

- **The product is the repository.** The rules ask for open-source code, a GitHub link, a video and a summary. Nobody asks for
  a hosted service. One command should install and run it.
- **The public demo is a shop window.** It shows finished results, so it cannot crash or cost money while judges look, from
  18 Dec into January. Several 2025 winners had a live demo or a mode that runs without hardware (event note).
- **Not a hosted service where people upload data.** Volumes are gigabytes, unpublished data should stay in the lab, and we
  would have to pay for and look after a server.
- **Same page in both places,** so there is one thing to build.
- **Blockers found on 15 Dec:** the GitHub repository is private and has no licence file. Both must change before we submit.

## Not building

| Not building | Why |
|---|---|
| Uploading to the public site | It needs a server, and unpublished data should stay in the lab. The local version opens a folder |
| Mask editing, and running the segmentation | Other tools do this well. We say what to fix and hand over |
| A 3D model you can spin | It looks good but does not answer a question. Experts judge a place slice by slice. One shot for the video can come from the explorer |
| Charts and a score dashboard | A chart does not settle a case. The three counts and one line per model are enough |
| Settings for weights and thresholds | One choice only: how often should it ask you? |
| Login, projects, history, sharing | The results are a folder. People already know how to copy a folder |
| Chatbot | Decided on 15 Dec (D7) |
| Link to a microscope | Reject suggests "image again" or "segment again". Nothing we have tells those apart, so the person picks |

**Changed on 15 Dec:** live updates were on this list. They are now in, because watching it judge explains the product better than
any text, and cases are judged one at a time anyway. Stand-in checks took about 1 second a case on a laptop, on reduced
copies. The real judge on full-size 3D volumes is not timed yet.

## Order

1. Done: the interface above, and a mock-up with a fake judge.
2. The inbox with a live run, then the real screens.
3. Real loaders and flags, then the command line.
4. Swap in the overnight judge and make the demo results from lamella `dev` images, not the holdout.
