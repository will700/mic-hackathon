# System design: everything around the judgement layer

_2026-12-15, Yoel with Claude. Sources: the agreed design (`2026-12-15-deliverable-hld-proposal.md`), the 15 Dec calls
(`2026-12-15-team-call-outcomes.md`), the overnight plan (`2026-12-15-overnight-plan.md`) and the files the explorer
already makes. Status: proposal, not agreed. A clickable mock-up with a fake judge exists: `workspaces/yoel/mockup/`._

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

## The parts

| Part | Job | What exists already |
|---|---|---|
| 1. Load | Turn a folder into cases: image, masks, pixel size, object type | Reading code for all three datasets in `shared/explorer/prep/` |
| 2. Judge | Image and masks in; scores, reasons, error maps and a verdict out | Being built overnight |
| 3. Flag | Group the error map into regions and order them | New. Track 6 of the overnight plan tests the order |
| 4. Results | The only thing the page and the command line share | Picture formats from the explorer: a web image, plus a packed mask volume for 3D |
| 5. Page | Queue screen and case screen | Zoom, pan, slice and 3D code in `shared/explorer/web/` |
| 6. Decide | Final outcome per case, and the suggested next step | New, small |

## The one interface to agree: what Judge returns

The overnight plan fixes what one *technique* returns. The product needs what the whole *layer* returns:

```python
def judge(image, masks, object, spacing=None):
    # object: "lamella", "vesicle" or "villous tree". It picks the physics ranges and the class names.
    return {
        "masks": [{                      # one per mask, in the order given
            "rank_score": float,         # orders the masks of THIS case. Always there
            "quality": float or None,    # means the same across cases. None if we cannot claim that
            "pillars": {                 # None for a pillar that could not run, e.g. disagreement with one mask
                "image_fit":    {"score": float, "reason": str} or None,
                "physics":      {"score": float, "reason": str} or None,
                "disagreement": {"score": float, "reason": str} or None},
            "map": array or None}],      # how suspicious each pixel is, higher = worse
        "verdict": {"strict": str, "middle": str, "relaxed": str},   # each is accept, review or reject
        "why": str}                      # one sentence for the queue
```

- **Two scores, because they are two jobs.** Ranking the masks of one case works on all three datasets. A score that means
  the same across cases, which Accept and Reject need, exists for lamella only so far.
- **No `quality` means Review.** So the product still works if the night does not give us a 3D cut-off.
- **All three strictness settings are worked out up front,** so the page can switch between them at once, and the rule
  exists in one place only.
- **Gap in the technique interface:** a physics technique needs the normal range for its object, and
  `technique(image, mask, others, spacing)` has no way to receive it. Suggested: add `ranges=None`.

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

Login, database, uploading in the browser, mask editing, live updates, and a link to a microscope. Reject only suggests
"image again" or "segment again"; nothing we have tells those two apart, so the person picks.

## Order

1. Agree what Judge returns.
2. Fake judge and results folder, with the awkward cases in it: one mask, no flags, a pillar that could not run, a 3D case with no
   quality score, a failed case.
3. The two screens on top of it.
4. Real loaders and flags, then the command line.
5. Swap in the overnight judge and make the demo results from lamella `dev` images, not the holdout.
