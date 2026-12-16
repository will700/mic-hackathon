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
- **Not tested:** the simulated experts of `../review-order` answered the old places, so how often a real person is right on the new ones is not known. The smallest size was chosen on these same 49 images.

Run from the repo root: `uv run workspaces/yoel/one-answer/gains.py`
