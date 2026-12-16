# One place, one answer: does cutting the places up still repair the masks?

_2026-12-16, Yoel with Claude. Sources: `gains.py` (the test of `../review-order` with the app's places before and after) and `walk.py` with `walk.js` (someone who knows the truth clicks through the app). Status: done for lamella and the labelled volumes._

**Yes, and better than before. Cut into places with one answer each, the sure places repair 38% of the wrong pixels instead of 33%, with about twice as many questions.**

A place was everything marked that touches. In `img_0034` the first one held a dark top, two bright rims and a white band, so "What is inside the outline?" had no answer. Now a place ends where this mask or any other changes its
answer, bridges thinner than 7 pixels on the page are cut, and crumbs are dropped (`apart()` in `shared/app/mask_inbox/judging.py`).

49 lamella dev images that judge version 5 sends to Review, best mask, someone who always names the main material. 26 of the 49 masks are bad.

| Sure places | Questions | No material covers 70% | Wrong pixels fixed | Bad masks made fine | Fine ones spoiled | Nobody asked, filled with what the others say |
|---|---|---|---|---|---|---|
| Before | 62 | 18 (29%) | 33% | 13 | 0 | 23%, 12 made fine |
| **Now, from 200 pixels (in the app)** | 119 | 14 (12%) | 38% | 14 | 0 | 16%, 11 made fine |
| Now, from 300 pixels | 78 | | 34% | 13 | 0 | 15%, 11 made fine |
| Now, from 60 pixels | 284 | | 42% | 15 | 0 | 18%, 12 made fine |

- Of **all** places, sure or not, 63 of 230 had no material covering 70%. Now 21 of 320.
- **The first place alone fixes the same** (30% before, 29% now).
- **With nobody asked, the sure places now fix less than before** (16% against 23%), as small pieces more often have no single answer among the others. So a person adds more than before: if they are right.
- **Vesicles (5 volumes):** the same, 48% before and 49% now, all sure places answered. **Placenta (2):** nothing there repairs much either way (1%). Volumes are only cut by what this mask says, and keep the old smallest size of 60.
- **Closing the small holes and gaps of a place** (`smooth()`, so that picture A or B does not show which one was filled in) changes nothing: 38%, 14 of 26, none spoiled.
- **Not tested:** the simulated experts of `../review-order` answered the old places, so how often a real person is right on the new ones is not known. The smallest size was chosen on these same 49 images.

## What does a person accept in the end?

`walk.js` clicks through the app like someone who knows the truth: the main material, or "A mix" where none covers 70%. Then it follows the blue button, and accepts what is on screen where there is none. `walk.py` scores the files.
132 dev images, our team's judge of 14:33 on 16 Dec: 83 accepted by the tool, 9 sent back, 40 for a person.

| The 40 images for a person | Fine masks (right in 99.56% of pixels or more) | The worst of the three masks |
|---|---|---|
| The tool's first mask, nobody asked | 26 | 8 |
| After 99 truthful answers | **36** | **0** |

**With "A or B" (16:20, the same 40 images, 100 answers): 35 fine, none the worst.** This person takes the picture that has more of the place right, and names the material if it is neither. `img_0124` is the one that was lost: two of its masks fit the
answers equally well, and the less good one now comes first (99.52% after corrections, the other has 99.75%). The gain is that 28 of the 40 now end on a blue button (18 before), as a place that holds two materials has an answer now. So for someone who is always right, A or B
is no better. Whether people are right more often with it is not known: simulated experts were (72% against 63%, `../review-order/EVAL-2.md`).

- A critic had reached the worst mask of `img_0003` with honest answers in the version before. Now: the best one, 99.74%. `img_0094` ends on the best (99.69%), `img_0010` on the best with corrections (99.52% to 99.68%).
- **Not fine in the end:** `img_0059` (99.11%), `img_0066` (99.48%, the best of its three), `img_0131` (99.53%, no sure place, so nothing was asked) and `img_0169` (99.42%).
- The list of what was not fine is the same with "A or B", plus `img_0124`.
- `img_0023` and `img_0052` are now sent back by the tool. With the judge of an hour before they were for a person: 99.42% (not fine) and 99.86%.
- **This is the ceiling, not a forecast.** Nobody answers like this. In 22 of the 40 there was no blue button at the end, and this person accepted anyway.

Run from the repo root: `uv run workspaces/yoel/one-answer/gains.py`
Then, with results of the app in RESULTS: `uv run workspaces/yoel/one-answer/walk.py answers RESULTS > answers.json`, open `#/case/ID/check` of each image, run `window.TRUTH = (answers.json)` and `walk.js` in it, and
`uv run workspaces/yoel/one-answer/walk.py score RESULTS`.
