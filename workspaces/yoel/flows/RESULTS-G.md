# Flows, group G: the demo on the web

_2026-12-17, 12:50, for Yoel, by agent D. How: a script in a real Chrome on the build that is online, commit `18617c93` (name Grounded, judge v7), served from this laptop; Export of the lamella samples and one own folder also on https://try-grounded.vercel.app. Status: all pass. The tour was walked one way at each size on this build; all ways, and the organisers' whole folder of 169 images, on that of `f1250591` (judge v6)._

| | Result | Seen |
|---|---|---|
| G1 | Pass | The first page says "Demo in your browser. Nothing is uploaded.", what the tool does, and three ways in |
| G2 | Pass, two repaired | Tour, A or B, undo, accept with corrections, send back, modes, one scene at once with one image unticked, the page about the models, vesicles, placenta. Repaired: Back in the middle of the tour left the site. The strip pushed names off the screen of a scene |
| G3 | Pass, three repaired | The organisers' lamella folder as it comes (all 169 images), our layout with three models, with one model and masks missing, one level too deep, no masks, nonsense, and dropped on the page. Pause and continue, another folder and back. The page sent nothing anywhere. Repaired: the Export menu named a folder inside the browser, the name at the top led nowhere, and an empty list said "1 mask is approved" while two images waited (in the app too) |
| G4 | Pass | The samples' answers are there after a reload. With an own folder the browser asks before leaving, until the approved masks or a table are saved |
| G5 | Pass, two repaired | The page Export writes its zip in the browser, with the samples and with an own folder: for 20 lamella images, the tables and masks are byte for byte those of the tool, the error maps pixel for pixel, and the pictures but for the edges of some letters. Also in the engines of Safari and Firefox. Repaired: with an own folder, Export failed, as one file was missing in the browser. Before: `decisions.csv`, `scores.csv`, `approved.csv` and the masks are byte for byte those of the tool for the same decisions. Repaired: `NOT-COMPLETE.txt` named a command that does not work there |

**Not checked:** a real phone, the real Safari app (its engine, yes), a person instead of a script, "Draw it myself" and "Neither" once more on this build, volumes larger than 512 x 512 x 135 other than that they are refused.
**Judge v7:** 11 lamella images with 1 to 4 masks (four of them in the organisers' layout, without `key.csv`) and 3 vesicle volumes have the same numbers, sentences, places and maps in the browser as in the tool. No placenta: too large for the browser.
**Online:** all 274 files on the site are byte for byte those that were checked.
**Settled:** "Install the tool" says "The code will be public with our submission" until `PUBLIC = True` is set in `shared/app/demo/build.py`.

**The tour on the demo:** `test_tour.py --url` passes in all six ways at all three sizes, and Skip and Escape at every step. 274 pictures are in `data/_work/shots/tour-demo/demo/`; agent D looked at every step that has a tip, at the three sizes, against T1 to T7.

**The organisers' whole lamella folder** (169 images, as it comes): judged in the browser in 4.5 minutes, no error.

**Repaired since:** the first placenta question was a tangle of lines; now a clear place comes first.
