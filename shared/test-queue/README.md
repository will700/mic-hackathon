# Test queue: what still needs testing, most important first

_2026-12-16, Will with Claude. Status: working; seeded with nine tests from the notes. Anyone may add, take, re-rank or finish an item._

One file per test in `open/`. The number at the start of the file name is its importance, so the folder listing is the queue in order.

| Importance | Means | Example |
|---|---|---|
| **1** | The answer could change what we hand in: the CSVs, the judge, a verdict the app shows | "Does the judge with the Accept limits behave on all 67 volumes?" |
| **2** | The answer could change a number or a sentence in the write-up, the video or the Explain tab | "How far apart do two people draw the same border?" |
| **3** | Good to know. Run only when nothing above is free | "Does border roughness alone find fuzzy areas?" |

Inside a level the order means nothing.

## Use it

```bash
python3 shared/test-queue/tq.py                  # the queue, in order
python3 shared/test-queue/tq.py show ID          # one item in full
python3 shared/test-queue/tq.py add "The question the test answers?" -i 2 --who Fred \
    --why "what changes if the answer is yes, and if it is no" \
    --how "data, script, the number to report" --time "1 hour" --needs "GPU" --source "docs/notes/....md"
python3 shared/test-queue/tq.py take ID Fred     # you are on it
python3 shared/test-queue/tq.py release ID       # you are not
python3 shared/test-queue/tq.py rank ID 1        # change its importance
python3 shared/test-queue/tq.py done ID "the result in one line" --note docs/notes/....md
python3 shared/test-queue/tq.py drop ID "why it is not worth running"
python3 shared/test-queue/tq.py done-list        # what was finished or dropped
```

`ID` is the file name without the number, or any part of it that fits one item. Plain Python, nothing to install. You can also
write or edit the files by hand: copy an item in `open/` and keep its lines.

**Commit and push after every change** (`AGENTS.md`, "Committing and pushing"). The queue is shared only once it is on `main`.

## Rules

- **Search before you add** (`tq.py`, `tq.py done-list`, and `git grep` in `docs/notes/`). If the test has been run, do not add it. If it is
  already queued, improve that item.
- **Write the title as a question with an answer,** and say in "Why it matters" what we would do differently for each answer. If
  neither answer changes anything, it is importance 3 or not worth adding.
- **If the answer could change Accept, Review or Reject,** report how much is accepted together with how much of that is bad, and say which masks the limit was set on. Why:
  `docs/notes/2026-12-16-learnings-from-the-vesicle-accept.md`.
- **An item points to its sources. It does not repeat their numbers.**
- **`take` is the claim for a test.** Take one before you start, and push. Keep your "In progress" line in `AGENTS.md` for the work as a whole.
- **Anyone may re-rank,** with a line in the commit message saying why. If two people disagree, it goes to "Open questions".
- **The result lives in a note** (`docs/notes/`) or your workspace, as always. `done` keeps one line and the pointer here, so nobody queues
  the test again. Then put the result where results go: its note, the Results tab, "Current state" if it changes what a teammate does.
- **"Needs" is a stop sign.** If an item needs a person's yes, paid calls, the workstation or the lamella holdout, get that first.
  The usual hard lines hold: dev images only for lamella, no search loop on the labelled 3D volumes, teammates' jobs on Will's
  workstation go through `shared/compute/`.
- **Not for decisions or questions to people.** Those stay in `docs/decisions.md` and "Open questions" in `AGENTS.md`.
