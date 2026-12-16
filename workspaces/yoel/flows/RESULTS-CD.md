# Results of the flows C and D

_2026-12-16 evening, for Yoel, by the agent for checking and taking the results. Source: the real tool in a real browser, the code behind it, and the files compared with the screen. Status: in progress. A flow without a result yet says "not done yet"._

The expected outcomes are in [EXPECTED.md](EXPECTED.md) and were not changed.

| | Result | What I did, and what was wrong |
|---|---|---|
| C4 | repaired | Undo at once was right. An answer from earlier could only be taken back if it had corrected something, and became "not sure" instead of no answer, so the list of places, the error map and the buttons were not as before. Now each answer has "Undo" or "Put back", also after a reload, and all is as before |
| C5 | repaired | Compared each saved file with the screen. (1) At full size the file changed up to 360 pixels around the corrected places that the page never showed. (2) A drawn outline was one pixel larger in the file. (3) Two drawings, the first one changed later: Accept refused for ever, "Your answers changed in another window". Now 0 pixels differ on all images tried, also with own class numbers, overlapping drawings, and corrections after an undone decision |
| C10 | repaired | Marked a mistake in an image the tool had accepted: the list moved it to "Needs you", its own page still said "Accepted" |
| C15 | repaired | Answers, or another mode, from one window never reached an image that was open in the other. Its button then accepted on an older state |
| C1 | as expected | The first of the list, on its first question. An image with no clear place opens on its result |
| C6 | as expected | The third mask of a waiting image, and another one than the tool had accepted: that file, byte for byte, in `approved` |
| C7 | as expected | At once from the line at the top, and the next day after a restart. Gone from `approved`. An image that the tool had accepted goes back to the tool's Accept, not to "Needs you". The message to a lab: covered by `test_app.py`, not done by hand |
| C8 | as expected | Both kinds, also on an image that was accepted: list, table and `approved` agree |
| C9 | repaired | New files in the folder while the page was open: nothing happened, also not after a reload. Now a finished run sees them, waits until they are complete, and judges them. The same files once more were silent. Now the list and the image say "The same files came again" |
| C11 | repaired | All as expected, but "Not now" was only known to one tab, so a second window and the next day asked again. The tool keeps it now |
| C12 | as expected | Own decisions stay, `approved` follows, the menu says how many images each mode asks about |
| C13 | as expected | The words are "Nothing needs you" and "13 masks are approved", with the blue button to the folder. A new image brings the list back |
| C14 | as expected | Held keys, 30 fast ones, a double click on "Redo the masks": never more than the one image on the screen |
| C16 | as expected | A damaged image file: why, which, what to do |
| C17 | as expected | With the model file: the largest doubts. Without: it says that it cannot tell, and shows no red |
