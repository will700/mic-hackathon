# Results of the flows C and D

_2026-12-16, for Yoel, by the agent for checking and taking the results. Source: the real tool in a real browser, the code behind it, and the files compared with the screen. Status: done. Expected outcomes: [EXPECTED.md](EXPECTED.md), not changed._

30 flows: 20 as expected, 9 repaired, 1 question, none open.

| | Result | What I did, and what was wrong |
|---|---|---|
| C1 | as expected | The first of the list, on its first question. An image with no clear place opens on its result |
| C2 | as expected | A and B at the same place: one leaves the mask, the other corrects it, the next place comes. The order comes from the place (code and `test_one_place_one_answer`) |
| C3 | as expected | Name the material, a mix, draw, not sure, also a drawing somewhere else. Each does what it says, the questions go on |
| C4 | repaired (`d86c9fbe`) | Undo at once was right. An answer from earlier could only be taken back if it had corrected something, and became "not sure" instead of no answer, so the places, the error map and the buttons were not as before. Now each answer has "Undo" or "Put back", also after a reload, and all is as before |
| C5 | repaired (`d86c9fbe`) | (a) At full size the file changed up to 360 pixels around the corrected places that the page never showed. (b) A drawn outline was one pixel larger in the file. (c) Two drawings, the first one changed later: Accept refused for ever, "Your answers changed in another window". Now 0 pixels differ, also with own class numbers, overlapping drawings, and corrections after an undone decision. On images over 1000 pixels the page shows a smaller copy, and the file agrees to one pixel of the screen |
| C6 | as expected | The third mask of a waiting image, and another one than the tool had accepted: that file, byte for byte, in `approved` |
| C7 | as expected | At once from the line at the top, and after a restart. Gone from `approved` and `corrected`. An image that the tool had accepted goes back to the tool's Accept, not to "Needs you". The message to a lab: by `test_app.py` and `test_flows_lab.py`, not by hand |
| C8 | as expected | Both kinds, also on an image that was accepted with corrections, and back again: list, tables and `approved` agree |
| C9 | repaired (`852a84e8`) | New files in the folder while the page was open: nothing happened, also not after a reload. Now a finished run sees them, waits until they are complete, and judges them. The same files once more were silent. Now the list and the image say "The same files came again" |
| C10 | repaired (`d86c9fbe`) | Marked a mistake in an image the tool had accepted: the list moved it to "Needs you", its own page still said "Accepted" |
| C11 | repaired (`852a84e8`) | All as expected, but "Not now" was only known to one tab, so a second window and the next day asked again. The tool keeps it now |
| C12 | as expected | Own decisions stay, `approved` follows, the menu says how many images each mode asks about |
| C13 | as expected | The words are "Nothing needs you" and "13 masks are approved", with the blue button to the folder. A new image brings the list back |
| C14 | as expected | Held keys, 30 fast ones, a double click on "Redo the masks": never more than the one image on the screen |
| C15 | repaired (`d86c9fbe`) | Answers, or another mode, from one window never reached an image that was open in the other. Its button then accepted on an older state |
| C16 | as expected | A damaged image file: why, which, what to do |
| C17 | as expected | With the model file: the largest doubts. Without: it says that it cannot tell, and shows no red |
| C18 | repaired (`4da7ae54`) | Slices, answers and Accept work. Nothing said that an answer does not correct a volume. The question says it now |
| C19 | as expected | Their name everywhere, on flat images and volumes. It never accepts, and says so |
| C20 | as expected | The list, its file and the image it opens agree. Not there with one mask or volumes. What it says about each model was not checked again against the truth (`model-page/README.md` did) |
| D1 | as expected | After each step of all flows the lists, `decisions.csv`, `approved.csv`, `NOT-COMPLETE.txt` and the masks in `approved` agree |
| D2 | as expected | On the new page Export, all six parts: masks, error maps and images equal the screen and the folder, pixel by pixel, also with own numbers and for a volume |
| D3 | as expected | The tables on disk follow. An old export says "1 decision changed since", and its README that nothing changes in it |
| D4 | question | The tables on disk have no mark for Excel that they are UTF-8, so a name like `é` is garbled when Excel opens them. With the mark, some programs read the first column wrongly. I left it. Not opened in Excel itself |
| D5 | repaired (`115239b1`) | A copy on a "computer" without the first folder, and only the results with `view`: the same cases, lists, answers and files. But the earlier exports, which lie in the folder, were gone from the list, also after renaming it. They are found by their place now |
| D6 | as expected | Three exports in a row, with an Accept undone, changed and made again in between: together they are the folder `approved`, nothing twice |
| D7 | as expected | "changed since" at the old one, "changed" and "taken back" in the next |
| D8 | as expected | Read the README and `export.json` as somebody who knows nothing: window, judge, mode, what was left out |
| D9 | repaired (`115239b1`) | One clean cut, also with two windows that export at the same moment: one gets it, the other is told. But that other window went on showing "1 image new". It hears of it now. With a stream of images: by `test_exports_while_it_goes_on`, not by hand |
| D10 | as expected | Opens as a folder of images with one mask each, and all are judged |

**E1 to E5** were looked at in each flow. What did not hold is in the line of that flow.

**The net:** `uv run shared/app/test_flows_checking.py` (70 to 90 s, ends by itself after 180) walks C1, C2, C4 to C15, D1 to D3, D6 and D7 in a browser with the real tool. It has a small judge of its own, so no number of ours is in it. After each step it compares the page with the tables and the folder, and a corrected mask with the screen. I took out eight repairs one by one, and it failed each time at the right flow. More in `test_app.py`: `files made elsewhere`, `corrected`, `exports`.

**Not done**
- Windows and Linux. The net is in `app.yml`, which nobody has started since.
- "Open" of an approved folder or an export in a window of this computer: only the download, so that no window opened on Yoel's laptop.
- C9 in a lab, where the tool always watched the folder: by `test_watch` and `test_cases_come_in`.
- **Known and left:** a place answered on one mask stays red on the error map of another mask, on the page and in the file alike.

## Real volumes (17 Dec, 00:15 to 01:10)

CryoET010 with its 8 masks (65 x 512 x 512) and WL009 with its 10 (512 x 512 x 512), copied into a folder of my own, with judge v6 and the model files, on the 8-core laptop with 16 GB. Judged behind the lock.
Walked: B7, C1 to C8, C18, D1, D2, D6, by script in the browser, and I looked at the screens.

| | Vesicles, 8 masks | Placenta, 10 masks |
|---|---|---|
| From the start until it can be opened | 7 s | 55 and 58 s |
| Most memory while judging | 1.5 GB | 6.2 and 6.5 GB |
| Most memory while checking | 0.13 GB | 0.24 GB |
| Open the image | under 1 s | 0.2 s |
| One slice further | 16 ms | 16 ms |
| Accept, and lists, tables and `approved` agree | 0.2 s | 0.3 s |
| Export with every part, and the download | 0.6 s, 69 MB, 0.3 GB of memory | 2.9 s, 546 MB, 0.7 GB of memory |
| Start the tool again | 1.4 s, nothing judged again | 1.3 to 3.3 s, nothing judged again |

**As expected:** progress at once (B7; with a single image there is no time left to tell), another mask accepted than the first, undo, sent back, accepted again. `approved`, the masks and the images in the export are the lab's files, byte for byte. `ranking.csv` has all 8 and 10 masks,
under the names of their files and in the order of the page. The error map and the mask on the screen differ from the files in 0 pixels.

**Repaired:**
1. **The first question about the placenta pointed at nothing.** Its largest mistake is one thing in space that runs through all slices, so the corners went around 93% of the slice, and A and B differed in fifty spots, also outside the corners. Now a question is about the window (at most 96 of the 256 pixels of the page) where the mistake is densest,
   and A and B differ only between the corners (`densest()` in `judging.py`). The answer still counts for the whole place. Results judged before keep their old questions until they are judged again.
2. "Back to place 1" lay half under the small map.
3. "Your answers" said "You said tissue" five times. Each now names its slice.
4. The stated size of the pictures was 0.13 MB and is 0.49 MB. Now it comes from the number of pixels, and says 0.43.

**D6** was one export of each with every part; exports in a row were done on the small volume cut-outs above, not on these.

**Good to know:** the page shows every 2nd slice of the vesicle volume and every 8th of the placenta, and the numbers of the slices say so. A question about tissue stays hard where the picture itself does not show a border: "Not sure, or both are wrong" is there for it.

### Which question comes first (17 Dec, 03:40)

The first placenta question was still hard inside its window: A and B were both a tangle of lines. Tried on 10 volumes (4 placenta, 6 vesicle), looking at the first question of 8 of them: **a place with more than 30 separate pieces between the corners, A and B together, is asked last** (`tangled()` in `judging.py`; since 17 Dec, morning, it also stands last in the list, so the questions begin with 1).

| | First question before | Now |
|---|---|---|
| WL009 | Place 1, 68 pieces | Place 2, slice 9. Asked: 2, 4, 5, 6, 1, 3 |
| WL003 | Place 1, 66 pieces | Place 2, slice 217. Asked: 2, 3, 4, 5, 6, 1 |
| WL001, WL006 and the 6 vesicle volumes | Place 1, 2 to 14 pieces | The same |

WL009, WL003, CryoET010 and CryoET045 were judged again in the real tool; the pictures are in `data/_work/shots/flows-2/` on Yoel's laptop. "Likely wrong", its numbers, the error map, the scores and flat images are as before, so the questions can begin with place 2.

**Tried and dropped:** "fewest pieces first" begins CryoET045 with a worse place, and "largest piece for the length of the outlines" does so on CryoET010. The limit of 30 was chosen by eye on these volumes, not tested with people.

### C4 once more: Undo pressed twice quickly (17 Dec, morning)

C4 failed once on GitHub's Linux (run 49977785228). It was a fault of the page, and not only of the check. In the list "Your answers":
- **The wrong answer was taken back:** after a press the list moves up, so a second click on the same spot, 150 ms later, took back the next answer.
- **A press was lost without a word:** on a slow computer, pressing "Undo" in a second row while the first was still being saved did nothing.

Now a press there counts only on a list that has stood still for 400 ms, as everywhere else, and one that comes while another is being saved waits for its turn; its button is grey meanwhile. Check: "C4, pressed twice quickly" in `test_flows_checking.py`; each half fails without its half of the repair.
Left as it is: a press within 400 ms after the list has moved up does nothing, and the answer stays visible in the list.
