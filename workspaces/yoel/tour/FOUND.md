# The tour and the web demo, seen by somebody who did not build them

_2026-12-16, for Yoel, by a fresh agent. Source: the tour of `c2c1ae72`, walked in headless Chrome at 1280 x 800, 1440 x 900 (retina) and 1920 x 1080, a picture of every step at full size, and about 30 frames a second between the steps. Status: what is marked "repaired" is in `shared/app` in the same commit as this file._

The story holds and the numbers were true in all walks. What was wrong was mostly at edges. Pictures are in `data/_work/shots/tour-fresh/`: `a`, `b`, `c` before, `d`, `e` after. `w` is the web demo, `x` its volumes after the repairs.

## Repaired

| Step | Size | What I saw | Picture before | After |
|---|---|---|---|---|
| 1, 2, 5, 6 | all, plain on a retina screen | White specks stuck out of the blue ring at its four corners, and a second, pale blue line ran inside each corner | `b1440-02-corner` | `d1440-02-corner` |
| 3 | 1920 | The ring framed a black strip left of the image, as the key of the colours hung out of the image | `c1920-03` | `e1920-03` |
| 3, 5, 6 | 1280, 1440 | The lower edge of the image ran through the key: through its numbers in step 3, through "Vacuum" in 5 and 6. The small map at the top right hung over the edge too | `b1440-03`, `b1440-06a` | `d1440-03`, `d1440-05` |
| 2 to 3 | 1280 | The dark page was fully bright for about 80 ms before the next picture came: a flash | `a1280-flash-2to3` | no frame of it |
| 6, series | all | The tip lay 8 pixels over the edge of the light panel | `b1440-06b` | `d1440-06b`, `e1280-06b` |
| 5 | 1920 | "Some places are still open" above a button "Check 1 more place". And "Look again" about a place that nobody had seen | `c1920-05` | `d1440-05one` |
| 5 | 1280 | A line of "Your answers" was cut through the middle of its letters, right above the ring. It now fades out | `a1280-05` | `e1280-05` |
| 1 | all | With the first result everything below the title jumped down by 14 to 22 pixels, also the Pause button | `a1280-01b` | `e1280-01` |
| 7 | all | "17 masks are approved" beside "17 Accepted" and "3 masks accepted": two words for one thing. Now "accepted" | `a1280-07` | `e1280-07` |
| 4, after a reload | 1280, 1440 | "These places are still open" lay on the list of those places (seen by the demo's builder; I had reloaded at 1920 only, where there is room) | `tour-demo/demo/1280-detours-08` | `e1280-04reload`, `d1440-04reload` |
| 4, 5 | 1280, 1440 | The tip stood 2 pixels above "What it checked", and the ring touched the edge of the button below it. The tip now keeps 6 pixels from a line that it does not cover, and all rings are 2 pixels tighter | `b1440-05` | `e1280-04reload` |
| 2 | all | In the list, "none" stood a pixel or two lower than the words beside it | `b1440-02` | `d1440-02` |

`test_tour.py` checks three of them from now on: the key lies inside the image, one open place is not called "some", and the tip does not lie on the list of places. The last one fails on the old page, as it should.

## Recommended

_17 Dec (C): 1 to 6 are built, and of the list for the demo below: 1, 7 and 9. `test_tour.py` checks 2, 3, 4 and 6._

1. **Step 1: say what a mask is.** The whole tour speaks of masks and no tip explains the word. The first page shows one with the label "Mask", but whoever presses "Tour" in the inbox never sees that. Suggested: "A mask marks what is what in an image" / "The tool judges each one, without the right answer."
2. **Step 3: show the mask before the red.** It says "where its mask is likely wrong" over an image without a mask: grey, with red. The coloured mask first appears in step 4. Suggested: the mask for about a second, then the error map, as step 5 does with before and after.
3. **Step 5: the moment of "before" is easy to miss.** The image zooms out, shows the old mask for one second without a word, and changes. With good answers only one small sliver changes. Suggested: hold it for two seconds, or let the changed place blink once.
4. **Step 5: the numbers on the image float for a quarter of a second** while it zooms out, away from their places (`a1280-05-pins-float`). Suggested: fade them in when the zoom ends.
5. **Step 1: "About 21 seconds left", and it was done in 3.** The guess comes from the first image, which also loads the tool. Suggested: say nothing before the fifth image.
6. **Series, by keyboard:** the focus is on nothing. The first Tab goes to "Open your own folder" in the dark part, and Enter there leaves the tour. Suggested: start at the first tick box. That no key accepts a series is right.

## Good as it is

- Step 2 is the best tip: two short lines, and the three numbers beside them prove it.
- Step 4 needs no knowledge at all: the bright crescent is inside the edge in A and cut in B. Draw, undo, "Not sure" and a reload all lead on.
- The series: one press, and it says which one is accepted already.
- Back and "The tour is still on" with "Go on" are clear. Presses on dark parts do nothing. Skip and Escape end it at once.
- The number never went back.

## The web demo, as a visitor who comes from a link

Walked at 1440 x 900 on the build of `c2c1ae72`: the first page, the tour, the three sets, Export with its download, and 20 images of my own. **What to do first is clear:** one blue card. **What it is, is not quite:** see 1. All of it works. My own 20 images were judged in the browser in 16 seconds, and the download held the 17 masks that the page promised.

**Repaired in the app, as the tool has them too:**

| Where | What I saw | Picture before | After |
|---|---|---|---|
| Question about a volume with one mask | "Your answer ranks the masks", and there is only one. Now "Your answer does not correct the mask." | `w-12-ves` | `x1280-vesicle-q` |
| Placenta, A or B | The white corners around the place stood outside the image, on black | `w-15-pla` | `x1440-placenta-ab` |
| Placenta, list of places | The small square of a colour stood at the end of one line and its word on the next | `w-16-pla` | `x1440-placenta` |
| Placenta, error map | The key lay half on the image and half beside it | `w-16-pla` | `x1440-placenta` |

**For the demo, not built, most important first:**

1. **First page: nothing says whose masks or of what.** "Accepts the good masks, sends back the bad ones" has no subject for somebody new. One line would do, such as "Models draw masks on microscope images. This finds the bad ones." The docs say it well: "pictures in which a model marked what is what". It is the first page of the tool too.
2. **Export shows one still line, "Getting the part that writes the files", for about 20 seconds** on this laptop, and longer over the internet (25 MB). It looks broken (`w-31-export` was the same picture after 14 seconds). It needs something that moves, best with the MB. "Starting the judge" at the top of "Open your own folder" is the same, but there the button can be used meanwhile.
3. **"Lamella", "Vesicles", "Placenta" at the top are words of the trade,** and nothing on that page says what they are. The questions do ("the thin slab", "a small round bubble"). A second, small line or a title on the tabs would help.
4. **"About" opens the first page** and not a page about the demo. "Start page" would be true.
5. **The line in the middle of the strip is not in the middle:** it stands 56 to 64 pixels to the right, and moves when the links beside it change.
6. **The credit of the vesicles** breaks inside "CC0 1.0" (`w-11-ves`). And "Some parts look wrong." is the only reason in a list that ends with a full stop.
7. **Own folder: "Judge 20 images" jumps down by 44 pixels** when the object is chosen. Also in the tool. The line that comes could have its place from the start.
8. **Own folder, after the run: "5 new images. Update the list"** above a list of one, as my pointer lay on it. For a run that has only just begun, the list could fill up all the same.
9. **Placenta, list of places: "all 9 others" beside "Disagree 0.8"** reads like a contradiction. The first is about the place, the second is the mean of its pixels.

## What I think it does, from the tips alone

The tool looks at the outlines that other software drew in microscope images, decides by itself which are good enough and which go back, and asks a person only about the few places where it cannot tell. It matters because nobody has to know the right answer or look at every image: here 14 of 24 were done before I pressed anything, and a few presses settled five more.

**Puzzled:** at "mask" (step 1), at "its mask" over a picture without one (step 3), and at what had changed (step 5). **Bored:** nowhere. The second image in step 6 is the slowest moment, as "Here is another image" does not say why it comes. The series after it does.
