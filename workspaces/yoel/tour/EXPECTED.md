# The tour: what is wrong today, and what it should be

_2026-12-16, for Yoel, by the overseer. Source: walked the tour of `a940dbd6` in Chrome at 1440 x 900 with a picture at each step. Status: expected outcome fixed; agent C builds it, a fresh agent checks every step by picture._

In about a minute somebody who knows nothing sees what the tool does, does the one thing that only a person can do, and sees what it was good for. They may be an examiner with two minutes.

## Seen today
1. Step 1 says "The tool is not sure about these" and points at "0 Needs you", above "Nothing here yet". The run has only begun.
2. Step 2 is "The tool is still judging the images", so one of five steps is waiting.
3. The counter runs 3, 4, 3, 4, 3, 4: whoever changes which mask is best is sent back each time. With some answers it takes ten clicks.
4. "Look, then click your answer. It goes into the mask." comes each time in the same words.
5. Nothing shows the error map, the ranking, why this image comes first, one look for a series, or a lab. The last tip, "Take the results with you", says what the button says.
6. It was written before the series screen, the page Export and judge v6.

## What should happen
The steps tell one story; the words are C's, short, by "Words in the app" (`shared/app/README.md`):
1. **It judges by itself.** The run is on screen and moves. The tip waits with it, and goes on by itself when there is something to see.
2. **Three outcomes.** Accepted, sent back, and the few that need a person, with numbers that are really there at that moment.
3. **Why this one.** The worst image is open, the error map shows where it is likely wrong.
4. **The one thing only you can do.** A or B. The tip stays for the first question and then leaves; the places answer themselves one by one, with the progress on the page. The counter never goes back.
5. **What your answers did.** The corrected mask, before and after in a glance, then Accept.
6. **One look for a whole series,** if the sample has one (it should: four images of one scene, `dev` only). One press.
7. **What you get.** The approved masks, and that a lab's software can do all this by itself: one sentence, "Connect your lab".

- The counter only goes up and ends at its own number. Any answer, also "Not sure", "Neither", drawing, a mistake, or an undo, leads on.
- Skip, Back, reload, Escape and the keyboard work at each step. Nothing of it reaches the person's own work.
- It does not depend on one image or on what the judge of today says: with judge v5, v6 and the next one it is still true.

## What each step must pass (by measuring and by eye, at 1280 x 800, 1440 x 900 and 1920 x 1080)
- T1. The blue ring is whole: no side cut by the window, by a scroll area or by another element, the same distance on all four sides of what it frames, and round corners that fit it.
- T2. It frames exactly the thing the tip speaks about, and nothing half.
- T3. The tip lies completely in the window, does not cover what it speaks about, nor the place in the image that is asked about, nor the key of the colours.
- T4. Nothing moves under the pointer. Ring and tip arrive together, and follow when the page scrolls or the window changes.
- T5. The words are true at this moment: numbers, names of buttons and lists as they stand on the screen.
- T6. Read one after the other without the pictures, the tips make sense to somebody new.
- T7. What is dark can be seen to be dark, what is lit can be read and pressed.
