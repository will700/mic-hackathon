# Results of the flows C and D

_2026-12-16 evening, for Yoel, by the agent for checking and taking the results. Source: the real tool in a real browser, the code behind it, and the files compared with the screen. Status: in progress. A flow without a result yet says "not done yet"._

The expected outcomes are in [EXPECTED.md](EXPECTED.md) and were not changed.

| | Result | What I did, and what was wrong |
|---|---|---|
| C4 | repaired | Undo at once was right. An answer from earlier could only be taken back if it had corrected something, and became "not sure" instead of no answer, so the list of places, the error map and the buttons were not as before. Now each answer has "Undo" or "Put back", also after a reload, and all is as before |
| C5 | repaired | Compared each saved file with the screen. (1) At full size the file changed up to 360 pixels around the corrected places that the page never showed. (2) A drawn outline was one pixel larger in the file. (3) Two drawings, the first one changed later: Accept refused for ever, "Your answers changed in another window". Now 0 pixels differ on all images tried, also with own class numbers, overlapping drawings, and corrections after an undone decision |
| C10 | repaired | Marked a mistake in an image the tool had accepted: the list moved it to "Needs you", its own page still said "Accepted" |
| C15 | repaired | Answers, or another mode, from one window never reached an image that was open in the other. Its button then accepted on an older state |
