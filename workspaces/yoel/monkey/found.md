# The monkey in the porcelain shop: what broke

_2026-12-16, Yoel with Claude (agent M). Source: `monkey.py` here (random clicks and keys with a seed, checked against the files after every step) and sessions by hand. Status: **running**, updated after each round._

Play a failure again: `uv run workspaces/yoel/monkey/monkey.py --replay workspaces/yoel/monkey/replays/FILE.json`. It says STILL BREAKS or "does not break any more".

| # | What | Steps | Seen on | For | Status |
|---|---|---|---|---|---|
| 1 | **One double click on Accept accepts two images.** The second was never on screen long enough to see. Same for "Retake the image" | `replays/double-click-accepts-two.json` | 36a86bf | B, `app.js` `settle` | open, sent |
| 2 | One double click on an answer also answers the next place | `replays/double-click-answers-two.json` | 36a86bf | B, `app.js` `answer` | open, sent |
| 3 | A held A decides image after image (known from critics round one, kept to see it gone) | `replays/held-key-decides.json` | 36a86bf | B | open |
