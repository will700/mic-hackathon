# Results of the flows C and D

_2026-12-16, for Yoel, by the agent for checking and taking the results. Source: the real tool in a real browser, the code behind it, and the files compared with the screen. Status: done. Expected outcomes: [EXPECTED.md](EXPECTED.md), not changed._

30 flows: 18 as expected, 11 repaired, 1 question, none open. Commits: **1** "two windows show the same answers", **2** "new files for a sent back image are judged by themselves", **3** "a check that walks the checking of images in a browser", **4** "exports come along with a copied folder".

| | Result | What I did, and what was wrong |
|---|---|---|
| C1 | as expected | The first of the list, on its first question. An image with no clear place opens on its result |
| C2 | as expected | A and B at the same place: one leaves the mask, the other corrects it, the next place comes. The order comes from the place (code and `test_one_place_one_answer`) |
| C3 | as expected | Name the material, a mix, draw, not sure, also a drawing somewhere else. Each does what it says, the questions go on |
| C4 | repaired (1) | Undo at once was right. An answer from earlier could only be taken back if it had corrected something, and became "not sure" instead of no answer, so the places, the error map and the buttons were not as before. Now each answer has "Undo" or "Put back", also after a reload, and all is as before |
| C5 | repaired (1) | (a) At full size the file changed up to 360 pixels around the corrected places that the page never showed. (b) A drawn outline was one pixel larger in the file. (c) Two drawings, the first one changed later: Accept refused for ever, "Your answers changed in another window". Now 0 pixels differ, also with own class numbers, overlapping drawings, and corrections after an undone decision. On images over 1000 pixels the page shows a smaller copy, and the file agrees to one pixel of the screen |
| C6 | as expected | The third mask of a waiting image, and another one than the tool had accepted: that file, byte for byte, in `approved` |
| C7 | as expected | At once from the line at the top, and after a restart. Gone from `approved` and `corrected`. An image that the tool had accepted goes back to the tool's Accept, not to "Needs you". The message to a lab: by `test_app.py` and `test_flows_lab.py`, not by hand |
| C8 | as expected | Both kinds, also on an image that was accepted with corrections, and back again: list, tables and `approved` agree |
| C9 | repaired (2) | New files in the folder while the page was open: nothing happened, also not after a reload. Now a finished run sees them, waits until they are complete, and judges them. The same files once more were silent. Now the list and the image say "The same files came again" |
| C10 | repaired (1) | Marked a mistake in an image the tool had accepted: the list moved it to "Needs you", its own page still said "Accepted" |
| C11 | repaired (2) | All as expected, but "Not now" was only known to one tab, so a second window and the next day asked again. The tool keeps it now |
| C12 | as expected | Own decisions stay, `approved` follows, the menu says how many images each mode asks about |
| C13 | as expected | The words are "Nothing needs you" and "13 masks are approved", with the blue button to the folder. A new image brings the list back |
| C14 | as expected | Held keys, 30 fast ones, a double click on "Redo the masks": never more than the one image on the screen |
| C15 | repaired (1) | Answers, or another mode, from one window never reached an image that was open in the other. Its button then accepted on an older state |
| C16 | as expected | A damaged image file: why, which, what to do |
| C17 | as expected | With the model file: the largest doubts. Without: it says that it cannot tell, and shows no red |
| C18 | repaired (3) | Slices, answers and Accept work. Nothing said that an answer does not correct a volume. The question says it now |
| C19 | as expected | Their name everywhere, on flat images and volumes. It never accepts, and says so |
| C20 | as expected | The list, its file and the image it opens agree. Not there with one mask or volumes. What it says about each model was not checked again against the truth (`model-page/README.md` did) |
| D1 | as expected | After each step of all flows the lists, `decisions.csv`, `approved.csv`, `NOT-COMPLETE.txt` and the masks in `approved` agree |
| D2 | as expected | On the new page Export, all six parts: masks, error maps and images equal the screen and the folder, pixel by pixel, also with own numbers and for a volume |
| D3 | as expected | The tables on disk follow. An old export says "1 decision changed since", and its README that nothing changes in it |
| D4 | question | The tables on disk have no mark for Excel that they are UTF-8, so a name like `é` is garbled when Excel opens them. With the mark, some programs read the first column wrongly. I left it. Not opened in Excel itself |
| D5 | repaired (4) | A copy on a "computer" without the first folder, and only the results with `view`: the same cases, lists, answers and files. But the earlier exports, which lie in the folder, were gone from the list, also after renaming it. They are found by their place now |
| D6 | as expected | Three exports in a row, with an Accept undone, changed and made again in between: together they are the folder `approved`, nothing twice |
| D7 | as expected | "changed since" at the old one, "changed" and "taken back" in the next |
| D8 | as expected | Read the README and `export.json` as somebody who knows nothing: window, judge, mode, what was left out |
| D9 | repaired (4) | One clean cut, also with two windows that export at the same moment: one gets it, the other is told. But that other window went on showing "1 image new". It hears of it now. With a stream of images: by `test_exports_while_it_goes_on`, not by hand |
| D10 | as expected | Opens as a folder of images with one mask each, and all are judged |

**E1 to E5** were looked at in each flow. What did not hold is in the line of that flow.

**The net:** `uv run shared/app/test_flows_checking.py` (70 to 90 s, ends by itself after 180) walks C1, C2, C4 to C15, D1 to D3, D6 and D7 in a browser with the real tool. It has a small judge of its own, so no number of ours is in it. After each step it compares the page with the tables and the folder, and a corrected mask with the screen. I took out eight repairs one by one, and it failed each time at the right flow. More in `test_app.py`: `files made elsewhere`, `corrected`, `exports`.

**Not done**
- Windows and Linux. The net is in `app.yml`, which nobody has started since.
- A real placenta volume, and ten masks for one image. The volumes were three cut-outs of vesicles (24 x 256 x 256) with three and four masks.
- "Open" of an approved folder or an export in a window of this computer: only the download, so that no window opened on Yoel's laptop.
- C9 in a lab, where the tool always watched the folder: by `test_watch` and `test_cases_come_in`.
- **Known and left:** a place answered on one mask stays red on the error map of another mask, on the page and in the file alike.
