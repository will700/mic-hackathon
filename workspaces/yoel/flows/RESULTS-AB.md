# Flows A and B: what happened

_2026-12-16, for Yoel, by the agent that checks groups A and B. Source: the real tool as a separate process, a headless browser, and the code behind it. Status: done. Expected outcomes: `EXPECTED.md`._

Of 19 flows, 9 were as expected and 10 are repaired. None is open. The check that finds it when one breaks again: `uv run shared/app/test_flows_folder.py`.

| | Result | What happened |
|---|---|---|
| A1 | repaired (1d3eca2) | A second start opened another page on another port and said nothing. Now it says that the tool is running, shows that page and ends. With a folder it opens a second one and says so |
| A2 | as expected | The tour runs to the end on real images. The samples stay usable after "Skip" and "Finish". Nothing reaches their own work |
| A3 | repaired (1d3eca2) | After Back in the middle, the tour was on and showed nothing. Now its tip points at the blue button again. After a reload it is off, and "Tour" starts it |
| A4 | repaired (1d3eca2) | "Open your own folder" led to the first page. Now to the folder, from every screen. "Back to your images" leads to the images, also if they came from the first page |
| A5 | repaired (1d3eca2) | The last folder was not on the first page, and only the browser knew it, for one port. Now the tool knows, and one click goes on |
| B1 | as expected | Choose, Cancel, and a computer without such a window. With a stand-in for the window |
| B2 | repaired (1d3eca2) | Curly quotes and the `\ ` of a terminal were refused. `~name` without such a user broke the call |
| B3 | as expected | Names the part that does not exist, and the nearest name |
| B4 | repaired (1d3eca2) | Opened one level too high, the results went to a second place, so the right folder later looked new. An empty folder, images without masks and images without folders all got the same words |
| B5 | repaired (1d3eca2) | With decisions made, another object was refused. Now it can be changed, the page says that the object is another one (before: that the files changed), and changed back the decisions hold again |
| B6 | as expected | Asked, image in colours, `approved` has their numbers. When the folder is opened again the answers are filled in |
| B7 | as expected | Progress at once, the time left after three images, checking during the run. Also with 1 and 500 images |
| B8 | as expected | Paused, killed and started again: nothing judged twice |
| B9 | repaired (1d3eca2) | Results in a place of their own choice were forgotten, so all was judged again without the decisions. The button said "Judge 20 images" when nothing was to judge; now "Open" |
| B10 | as expected | Only the new and changed images are judged. The page says why it asks again |
| B11 | as expected | Both keep their state |
| B12 | as expected | Read-only folder, full disk before the start, and a full disk at an Accept: not counted, said at once, and it works again when there is room |
| B13 | repaired (1d3eca2) | A copy was refused while the first folder was there. Now it opens with all decisions, and the two are apart |
| B14 | repaired (1d3eca2) | On the command line all paths worked. On the page, quotes were refused, and with `--results` every second folder failed |

**E1 to E5, between the screens** (1d3eca2): a reload at "what is in the images" forgot the folder, and Back left the tool. That step has its own address now. With `maskcheck FOLDER`, "Another folder" and the name at the top led back to the same folder for ever.

## The net

`shared/app/test_flows_folder.py`: 18 steps in about 40 seconds, limit 3 minutes. A1 to A5 and B1 to B14, with the tool killed and started again in the middle. On the code before the repairs it fails at A1, A3, A4, B2, B4, B5, B8 (with A5), B12, B13 and B14.
`test_app.py last_folder` and `copy` check the rules under it without a browser.

**The whole suite** ran behind the lock at `a16265a2`: 77 checks passed. One failed, `the page knows the lab`: it expected the old answer 404 where the tool says 503 now. `ce17e085` has corrected it, and it passes. The net also passes with judge v6.

## Not done, and good to know

- **The folder window of the computer was never pressed.** Neither on a Mac nor on Windows: a stand-in answered in its place.
- **Windows:** the code was read for it, and the net is in `app.yml`, but nothing was run there. Opening the browser was checked with a stand-in too.
- **B12, a full disk in the middle of a run** offers no other place, as that would tear the results in two. It stops at once, says why, and "Try again" goes on when there is room (5 of 20 images, then all 20).
- **On the command line, another `--object` is still refused when there are decisions,** so a wrong word in a script changes nothing. On the page the person sees what they choose.
- **Changed there and back with new decisions in between:** the last decision counts, so an image they decided again under the wrong object is asked again.
- **For G:** "Connect your lab" for a folder whose results are in another place still takes `results` in the folder (`connect()` in `server.py`). `place()` in `results.py` knows better. On the first page the lab is blue if it was the last thing open, else the last folder is.
