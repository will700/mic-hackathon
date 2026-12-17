# Flows, group G: the demo on the web

_2026-12-17, 00:20, for Yoel, by agent D. How: a script in a real Chrome at 1280 x 800 on the full build of `c2c1ae72` (judge v6, the page Export, the new tour), served from this laptop. Status: all pass._

| | Result | Seen |
|---|---|---|
| G1 | Pass | The first page says "Demo in your browser. Nothing is uploaded.", what the tool does, and three ways in |
| G2 | Pass, two repaired | Tour, A or B, undo, accept with corrections, send back, modes, one scene at once with one image unticked, the page about the models, vesicles, placenta. Repaired: Back in the middle of the tour left the site. The strip pushed names off the screen of a scene |
| G3 | Pass, three repaired | The organisers' lamella folder as it comes (all 169 images), our layout with three models, with one model and masks missing, one level too deep, no masks, nonsense, and dropped on the page. Pause and continue, another folder and back. The page sent nothing anywhere. Repaired: the Export menu named a folder inside the browser, the name at the top led nowhere, and an empty list said "1 mask is approved" while two images waited (in the app too) |
| G4 | Pass | The samples' answers are there after a reload. With an own folder the browser asks before leaving, until the approved masks or a table are saved |
| G5 | Pass, two repaired | The page Export writes its zip in the browser, with the samples and with an own folder: for 20 lamella images, the tables and masks are byte for byte those of the tool, the error maps pixel for pixel, and the pictures but for the edges of some letters. Also in the engines of Safari and Firefox. Repaired: with an own folder, Export failed, as one file was missing in the browser. Before: `decisions.csv`, `scores.csv`, `approved.csv` and the masks are byte for byte those of the tool for the same decisions. Repaired: `NOT-COMPLETE.txt` named a command that does not work there |

**Not checked:** a real web host, a real phone, the real Safari app (its engine, yes), a person instead of a script, "Draw it myself" and "Neither" once more on this build, volumes larger than 512 x 512 x 135 other than that they are refused.
**Judge v6:** 20 of 20 lamella images have the same numbers, sentences and places in the browser as in the tool.
**Settled:** "Install the tool" says "The code will be public with our submission" until `PUBLIC = True` is set in `shared/app/demo/build.py`.

**The tour on the demo:** `test_tour.py --url` passes in all six ways at all three sizes, and Skip and Escape at every step. All 255 pictures are in `data/_work/shots/tour-demo/demo/`. 140 of them differ, and agent D looked at each against T1 to T7. Repaired for the demo: on the screen of a series the tip lay 2 pixels over the ring at 1280, and Back to the first page did not end the tour.
Two small things of the tour itself, also in the app: "Some places are still open" when only one is, and after a reload in step 4 "These places are still open" covers the list of those places (all of it at 1280, half at 1440).
