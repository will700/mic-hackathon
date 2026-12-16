# Attack on "Learn from my answers"

_2026-12-16, 17:55, for Yoel, by a test agent (Claude). Tested on the running tool, through its web calls, its page and `maskcheck run`, on copies of 20 lamella `dev` images with one mask each (`model_3`), as `lamella` and as `other:Nucleus`. Commit `ea2d43d` of `yoel/learn-from-answers`. Status: done, nothing was fixed._

**A "bad" answer is forgotten as soon as its mask file changes, and the good answers stay. So the normal loop, where the lab redoes the masks a person sent back, removes the limit and the tool accepts masks that the person's answers had blocked.**

## What broke

Scores of the images used: 0007 0.513, 0127 0.508, 0004 0.503, 0133 0.498, 0054 0.495, 0159 0.468, 0096 0.455, 0112 0.445, 0022 0.438, 0044 0.421, 0018 0.416, 0084 0.218.

| # | How serious | Steps | What happened | What should happen | Where |
|---|---|---|---|---|---|
| 1 | **Serious. Lasting.** It is the loop our docs describe | `serve`, learning on. Accept 0054, 0159, 0096, 0022. **Redo the masks** for 0112, 0044, 0018, 0133. Nothing is accepted by learning, as it should be. Now send new masks for those four to `POST /cases` | 0004, 0007 and 0127 were accepted, copied to `approved/`, and the lab was told. Four bad answers of eight had vanished. The same with `maskcheck run` twice, with new files in between: 5 images accepted that the 3 bad answers had blocked | A bad answer keeps counting with the score that mask had. New files for that image do not make the old mask good | `results.py:272` `words()`: an answer about earlier files is dropped. `learn.py` then sees only what is left |
| 2 | **Serious. Short, but the lab acts on it** | `serve`, learning on. Accept 0054, 0159, 0096, 0022, send back 0112. Then `touch` the mask file of 0112, with the same content | For 2 seconds 0112 is "moving" and its bad answer does not count. 4 masks went into `approved/` and 4 messages with `accept`, `learned` went to the lab. Then 4 messages took them back | While an image with an answer is being looked at or judged again, learning accepts nothing new | `learn.py:29` `fits()` needs status `done`. `results.py:628` and `:690` set `moving` |
| 3 | **Serious. Same cause as 2, at every update of the tool** | Accept 0018, 0022, 0044, 0054, send back 0159 and 0169. Start the tool again with a changed judge (one comment line added in `judge/`), `--workers 1` | The good answers were judged again first. 0004, 0007 and 0127 were accepted and sent to the lab, and taken back up to 2.5 seconds later, when 0159 was done. With big volumes this gap is minutes | As 2: wait until every image with an answer has its score from the new judge | As 2 |
| 4 | **Serious. Your doubt 4: no, it is not wise** | Accept 0054, 0159, 0096. In 0084, the second worst image, mark 10 places as wrong. Then accept it without corrections | It counted as good. The limit fell to 0.218 and **13 images** nobody had looked at were accepted. The same on the page with 0022: 5 mistakes marked, one click on "Accept without my corrections", 3 more images accepted | An accepted mask in which the person marked a mistake never counts as good. Count it as bad, or as nothing | `learn.py:44` `verdict()` does not look at the marked places |
| 5 | **Serious. Your doubt 1** | Open a folder, let the run finish, keep the page open. Accept 0054, 0159, 0096, 0112: 4 others are accepted. Replace the mask file of 0112. Press Export, approved masks | The tool notices: it takes 0112 out and says "Its files changed, so it must be judged again". But the 4 images that rest on that answer stay accepted, in the folder and in the zip. With 3 good answers left there should be no limit. They leave only when somebody runs the tool again or undoes 0112 | If an answer's own file has changed, what rests on it goes too. The docs promise it: "It goes back by itself. If [...] a file changes" | `approved.py:257` `bring()` finds the change and drops only that image. `learned()` never hears of it |
| 6 | Medium | 13 good answers, and 0159 sent back. The limit lies below 0159, as the rule allows one bad in 14. Now the same image and mask come in under another name | The exact mask that the person turned down was accepted as `learned` and copied to `approved/` | A mask with the same content as one that a person turned down is never accepted | `learn.py:78`. `seen` knows the content, but is not asked here |
| 7 | Medium | **Retake the image** for 8 images, then accept the 4 with the lowest scores | With the fourth accept, all 8 images that still waited were accepted. Number 4 shows the same with 3 good masks and one low one, so a single mistaken accept is enough. The tool names a slip that blocks the limit (`odd`), and not one that opens it. The note after the click does say how many others were accepted | Ask once before one answer accepts many images, or name the accepted mask that scores far below the others | `learn.py:69` |
| 8 | Medium | `--wait --exit-code`, learning on. The last answer makes the limit | 8 images were accepted by that click, `NOT-COMPLETE.txt` went away, and 10 seconds later the command ended with exit code 0. The JSON lists them under `learned`, but the docs for programs do not name that field | No countdown after an answer that accepted other images, until the person has seen it. Describe `learned` in the docs | `server.py:35`, `cli.py:209`, `reading-the-results.md`, "For programs" |
| 9 | Small. Not true | `other:Nucleus`, learning on, 4 accepted by learning | The page says "You decide about every image" above "4 more were accepted from your answers". `your-folder.md` also says "The tool accepts nothing by itself here" | Say it only while learning is off | `results.py:595`, `web/kinds.js:36`, `your-folder.md:84` |
| 10 | Small | `other:Nucleus`: 13 of 20 masks have the same score, 1.0. Accept four of them | All the others with 1.0 are accepted at once. Send one of them back, and all are blocked. `odd` stays empty, as it only looks for lower scores, so the page does not say why | Say that many masks have the same score, so the limit cannot tell them apart | `learn.py:69` (`x < s`) |

Numbers 1, 2 and 3 need one idea: **keep the score with the answer.** Then a bad answer counts for as long as nobody undoes it, whatever happens to the files. After a new judge, learning waits until the images with answers are judged again.

## What held

- **Corrected masks (your doubt 2).** A real corrected mask counts as bad, and the images that rested on it left at once. `approved/` held the corrected file, byte for byte. Undo, correct again, and a plain accept on top each gave the right file and the right count.
- **Two windows (your doubt 3).** Two processes on one results folder, 40 rounds of answers at the same moment, then 10 rounds of the switch against an answer. No answer lost, and no learned mask was in the folder after an undo had returned.
- **`kill -9` right after an answer,** 8 times, after accepts, undos and a send back. Nothing wrong lay in the folder while the tool was down, `NOT-COMPLETE.txt` was there, and after the restart all was right.
- **10 uploads during 143 answers,** with the switch going on and off. Table, folder and page agreed at the end.
- **The lab hears it when an accept is taken back.** Each time a newer version with `needs_person` came by web call. `GET /decisions` held no learned accept after the switch went off.
- **Always marked.** Every image accepted this way said `learned` in `decisions.csv`, `approved.csv`, the messages, the JSON and the list on the page.
- **Ways back.** Undo, send back and the switch took the masks out before the call returned. A mistake marked in a learned image took it out too (looked at 1.5 seconds later).
- **Plainly wrong masks were not accepted.** Empty: failed. All filled, a small square, or the mask of another image: scores below the limit.
- **Other names and places.** Another object name is refused. A copied folder is refused while the original exists, and keeps its state once that is gone.
- **The numbers in the docs** for lamella, vesicles and placenta are those in `workspaces/yoel/lab-learns/README.md`.
- `test_app.py learn` passes (9 checks, without the comparison that needs pandas). No check has a bad answer whose files change later. That is why 1, 2 and 3 were not seen.

**Not tested:** Windows, a power cut, big volumes, two tabs of one browser, missing scores (our judge always gave one). I saw that messages carry a signature and did not check it.

**Also:** the branch conflicts with `main` of 17:45.

## Verdict

**Yes, but only after 1 to 5 are fixed, each with a check. As it is now: no.** 1 and 4 matter most, as they happen in normal use and the wrong masks stay. 9 is a few words and should go in with them. 6, 7, 8 and 10 can wait if the docs say so.

With the switch off nothing from this list happens. If there is no time for the fixes, ship without the switch.
