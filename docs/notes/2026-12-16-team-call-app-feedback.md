# What the team said about the app on the evening call

_2026-12-16, 17:27 to 18:20, for Yoel. Source: the recording of the call (microphones were shared, so who said what is not certain). Status: every point has an owner among Yoel's agents, see the last column._

The team liked the tool and the question screen, and asked for a much simpler first page, a larger key of the colours, a graded error map, better exports and a version on the web that examiners can try with their own images.

Two things to keep in mind, both said on the call: **we build this to win the competition first, and somebody may look at it for two minutes.** So a feature must be seen at once and not found after some use.

| | Said on the call | What we do | Who |
|---|---|---|---|
| 1 | **Opening a folder did not work at all,** neither with the folder window nor by pasting | Found: the page was started with a short path for the results, refused that only when "Judge" was pressed, and the message sounded as if the folder was wrong. Fixed and checked (c264187). A pasted path may now miss its first slash | done |
| 2 | First page: far too many words, not clear where to look, buttons too small and stuck to the text, margins too narrow. The two buttons (samples, own folder) belong next to each other | One sentence, two large buttons side by side, wide margins, the rest goes | C |
| 3 | Help people find their folder, for example with a list | Folders to choose from while typing, and the last ones used | C |
| 4 | "Connect your lab" is buried in text, and setting it up must be easier | On the first page as clearly as the two buttons; fewer steps on its page; a picture of the loop | C, G |
| 5 | A home button: a click on the name at the top left goes to the first page | As said | C |
| 6 | Too many words in "Needs you" and in the docs | Cut | C |
| 7 | The tour does not say what you are doing and why. "It seems as if you show it what data you like" | Say first: your answer corrects the mask | C |
| 8 | The key of the colours is too small and too easy to miss; double it. One voice wanted it elsewhere, one liked the place | Three pictures to choose from, the best one built | C |
| 9 | "Neither, name the material" and "Draw it myself" are good, but why they are there is not clear | Clearer words | C |
| 10 | The error map has values from 0 to 1 and should show them: a scale beside it, and a version with numbers | One colour from light to dark, a scale bar, the value under the pointer and at each place | C |
| 11 | The table of the error maps holds only file names. People expect positions and values, and only where there is doubt | A CSV with one line for each doubtful pixel (x, y, slice, value) and one for each place. The brief asks for "quality metrics and/or spatial maps" and gives no format | K |
| 12 | The exported masks look black when opened, as their values are 1 to 4 | Two exports: for software (as now) and for looking (in colour) | K |
| 13 | The first page of the code must lead to a tool on the web, with a link in the paper and a QR code in the video. Examiners should be able to open their own folder there | The demo, and a test whether the judge can run inside the browser, so that nothing is uploaded | D |
| 14 | The loop with a lab would sell well in the talk, but nobody sees it | It exists: `uv run shared/app/loop/run.py`. It becomes easy to find and is ready to film | G |

**What worked and stays:** A or B, drawing a mistake yourself, the levels of detail, the three lists, the overall use ("the usage is really good").

**Not about the app:** from tomorrow all four work on the video and the two pages. Everybody reads Giorgia's document and comments on it. Yoel and Giorgia write to the organisers first thing in the morning: ask for a call to show the tool, and ask about the data.
