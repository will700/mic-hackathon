# Attack on "Learn from my answers"

_2026-12-16, for Yoel, by a test agent (Claude). **Round two:** 18:55, commit `c5642de` of `yoel/learn-again`. Round one: 17:55, commit `ea2d43d` of `yoel/learn-from-answers`, below. Both on the running tool, through its web calls, its page and `maskcheck run`. Status: done, nothing was fixed by the tester._

**Round two: the repair holds for the breaks of round one, but it went one step too far. Good answers now also count after their mask is gone. So one image can count four times, and answers about an old model accept the masks of a new one that nobody has looked at.**

# Round two

Tested on the same 20 lamella `dev` images as `other:Nucleus`, as lamella has no learning now. The mask of each is its lamella class, with more and more loose specks, so that the scores differ: 0004 1.0, 0018 0.80, 0007 0.80, 0059 0.69, 0044 0.68, 0054 0.66, 0034 0.65, 0022 0.65, 0060 0.63, and so on down to 0159 0.40.

## What broke

| # | How serious | Steps | What happened | What should happen | Where |
|---|---|---|---|---|---|
| 1 | **Serious. New, from the repair** | `serve`, learning on. Accept 0159, the worst image. Send its mask again with one pixel changed, and accept it. Do this until you have accepted it 4 times | Four good answers, all about one image. **All 19 other images were accepted**, copied to `approved/` and sent to the lab, each "scores like 4 that a person accepted" | One image counts as good once, however often it comes back | `learn.py:102`: `seen` is kept by image **and mask**. `standing()` keeps each version of a case |
| 2 | **Serious. New, from the repair** | Accept 0044, 0054, 0034, 0060. Replace all masks under the same model name, as after a new training: here each image got the clean mask of another image, upside down. `maskcheck run` | **8 masks of the new model were accepted, and nobody had looked at a single one.** Their overlap (Dice) with the given masks of `model_3` is 0.0 to 0.6. The 4 masks they "score like" do not exist any more | Good answers stop counting when their mask is gone. Bad ones go on | `learn.py:88` to `:102`. Our docs say "It still counts when that mask is made again or deleted". That is right for a bad answer only |
| 3 | **Serious. Same cause: old answers outvote new ones** | Accept all 20. Replace all masks as in 2, and add 6 new images with masks of the new model | All 6 were accepted. Sending back the first one, so the first look ever at the new model, changed nothing: the other 5 stayed. Only the second "bad" took them back | As 2 | As 2 |
| 4 | **Serious for every folder that exists today** | Send back the four best images with a tool that writes no score with the decision, as `main` does now. Open the folder with the new one, learning on, and accept 4 others | The page still shows the four as sent back, but they do not count. 0034, 0044 and 0054 were accepted. With the four bad ones there is no limit | A decision without the note that still holds takes the score of now | `learn.py:88`, `good` is `None` without a note. I took the notes out of `answers.jsonl` to make such a folder |
| 5 | Medium. Number 8 of round one, half repaired | `--wait`, learning on. Accept 4: four others are accepted unseen. Then settle the 12 that are left with **Retake the image** | The command ended 11 seconds after the last answer, and nobody had to see the four. It only waits if the **very last** answer is the one that accepts others | Wait for the person whenever there are accepted images that nobody has seen | `cli.py:232` and `:240` set `stay` back |
| 6 | Medium. Can it stay stuck? Yes | Send back 4 images, the lab makes those masks again, then the tool is updated | The scores of the four bad masks are unknown, so they count against every limit, for ever. With all 20 images accepted after that, the new masks included, there was still no limit. Four such answers need 40 good ones. The page only says "Your first answers show the tool what is good enough". The docs say "for a while" | Say on the page that the update did it. Or let such an answer end after some time, or let the person drop it | `learn.py:97` |
| 7 | Medium | Accept 4, send back 0059 by mistake, and the lab makes that mask again | The answer cannot be taken back: "This image or its masks changed since you opened it". The tool does not ask about it any more either. It costs 13 good answers. Accepting the new mask does not help | A way to take back an answer about a mask that is gone | `results.py:420`, `learn.py:102` (no case to ask about) |
| 8 | Small. Not true | Accept 0018 **with corrections** | The double-check says "Look at img_0018 again? You did not accept it" | "You corrected it" | `app.js:255` |
| 9 | Small | `--learn on` with `--object lamella` | Nothing is learned, which is right. But the menu shows **Learn from my answers: On**, and the command says nothing | Say that it does nothing for lamellae, and hide the switch | `app.js:212` |
| 10 | Small | The same lamella folder as `--object other:Lamella`, with `--numbers` | Learning is offered, and after 5 accepts 8 images were accepted. 8 images or more share the score 1.0 | Perhaps only a line in the docs: name a lamella as lamella | `judge/__init__.py:163` |
| 11 | Small | Answer "not sure" at 5 places of 0159, then accept it | Counts as good. One such answer opens little now, two open 14 images | Count it as nothing, like a marked mistake | `results.py`, `mistaken()` |

**One rule repairs 1, 2 and 3:** a good answer counts only while its own mask is still there. A bad answer counts always, as now. One warning stays for the docs: if the new model only brings new images and the old files stay, the tool cannot know that the model changed. So a new model needs a new folder name.

## Your questions

- **Can old answers outvote new ones?** Yes: 1, 2 and 3.
- **The limit from the second lowest good answer:** holds. One slip far below opened nothing. Two slips opened 14 images. With exactly 4 answers it did what the docs say.
- **Equal scores:** four of eight masks with the same score let in the other four, and one bad one blocks them all (the builder's check, not repeated by me).
- **Can "learn nothing new" stay stuck?** Not while an image is judged again: at every step of my restart it was as strict as at the end, or stricter. It does after an update, if the bad masks are gone: 6.
- **Does the double-check nag?** No. It asked once, and after "no, it is right" it did not come back, also after loading the page again.
- **Does it push?** A little. It only ever asks about a "bad", and it names the gain ("it holds back 3 images"), not the risk. Better: "Was this right? If you accept it, 3 images are accepted that nobody has looked at."
- **Series screen with learning:** holds. One press for 5 images taught nothing, and only the one opened by itself counted. Taking the press back changed nothing in the limit.
- **Not for lamellae:** holds, apart from 9 and 10.

## The breaks of round one, again

| Round one | Now |
|---|---|
| 1 Bad answer forgotten after the redo | **Repaired.** 4 good and 4 bad, all four made again: nothing accepted, no message |
| 2 File touched | **Repaired.** Nothing accepted, no message |
| 3 Update of the judge | **Repaired.** Nothing accepted at any step, no message. See 6 for the price |
| 4 Accepted in spite of marked mistakes | **Repaired.** Counts as nothing |
| 5 File changed with no run | **Changed on purpose.** The others stay accepted, as the answer was about the old mask. The docs say so. With the rule above they would go at the next run |
| 6 Copy under another name | **Repaired.** 13 good and one bad: the copy of the bad one waits |
| 7 One low slip | **Repaired** |
| 8 `--wait` | **Half.** See 5 |
| 9 "You decide about every image" | **Repaired** |
| 10 Equal scores | **Repaired,** by the builder's check |

Also held: two windows at once (25 rounds, then 10 with the switch), `kill -9` after an answer (4 times), no answer lost. `test_app.py learn` passes (11 checks, without the comparison that needs pandas). One calculation takes 0.2 seconds with 1,000 answers and 1.2 with 3,000.

**Not tested:** Windows, volumes, the message "The last images look worse than before", which is on the same branch. **Also:** the branch conflicts with `main` of 18:50 in `app.js`, `style.css` and `test_app.py`.

## Verdict of round two

**Yes, after 1 to 4 are repaired, each with a check. As it is now: no.** 1, 2 and 3 need the one rule above, 4 needs the score of now where the note is missing. Put 5 and 8 in with them, they are small. 6, 7, 9, 10 and 11 can wait if the docs name them.

With the switch off nothing from this list happens.

# Round one

_Commit `ea2d43d`. Tested on copies of 20 lamella `dev` images with one mask each (`model_3`), as `lamella` and as `other:Nucleus`._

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
