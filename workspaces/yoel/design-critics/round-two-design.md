# Design critics, round two: does one careful person seem to have made it?

_2026-12-16, for Yoel, with Claude as designer and editor. How tested: the real app in a headless browser at 1280 x 800 and 1920 x 1080, every box measured with `getBoundingClientRect`, commit `c162741` (after the fix of the score block). Fixes marked "tried" were run on a throwaway copy. Status: complete, no code changed._

The app is calm and nearly of one hand, but the error map uses one red for two things, "Start checking" is the name of two different acts, and four places are still "chopped" in the way Yoel saw.

Pictures: `data/_work/shots/critics2/design/` on Yoel's laptop. The number in brackets is the start of the file name; 80 to 86 show the fixes.

**What was not seen for real.** The two forms of "Connect your lab" after a key is made open port 8400, which was outside the ports for this test. They were drawn by the real page from a made-up answer. No folder window was opened and no approved folder. Phone sizes were left out, as Yoel asked.

## Round one, checked against today

| Point of round one | Today |
|---|---|
| One place, one question; a place joined several materials | Done. `img_0034` has five separate places |
| List not in score order, "the highest score is 0", "the best of 3" | Done. One score for the image, no number beside a mask |
| Accepted images open on a red error map | Done. `img_0018` opens on "Mask" |
| The question gives away what the mask says | Done. A or B, and nothing says whose it is |
| The judge's reason is written for colleagues | **Half done.** "Needs you" reads well. "Sent back" and "Another object" do not: finding 11 |
| Start page with a picture | Done |
| Tour of 6 steps | Done, but step 4 is **now worse**: finding 6 |
| Run strip goes when finished | **Half done.** It stays, with a full black bar, until the person leaves the list: finding 12 |
| Credits for icons in the docs, "Open another folder", folder path folded away | Done |
| One word for each thing | **Not done:** finding 9 |
| Model page and lab page as quiet links | Done |
| Outline only what changed, keep the pins | Done |
| Colours on the image match the key | **Half done.** Good in "Mask". In A and B the fill is so thin that vacuum is nearly black, though its border is the right yellow. The border is enough, so leave it |
| No broken slider without limits | Done. No scale for "Another object" |
| "What the tool checked", sentences, whole percentages | Done for the checks. The sentence above them still says 99.2% |
| "Retake the image" everywhere the same | Done |
| The answers jump after the first one | Done. A and B stay at 250 px from the top |
| Tour lights the image, says "moved" only when true | Done |
| Grey for hover, chosen is blue | Done |
| Export icon does not turn over | Done |
| Thin red in the inbox pictures, "Places in doubt" | Done |
| Header words on one line | Done |
| Drawing screens start at the same height as the result | Done. Both headings at 104.5 px |
| "Background" as an answer | Done |
| "Not sure" stays visible, no blue Accept | Done. Two "Not sure" give "You were not sure" and a blue "Look again at the 2 open places" |
| A held key decides unseen images | Done. Y held for 1.5 seconds settled one image |
| A wrong correction gets a tick | Done. Pencil, "Was lamella, now crack", "Put back" |
| Lead people to the accepted images | Half done. Least certain first, but the line that asks for a look comes only for masks of other models |
| Plain image while asking | Done. Plain when naming, "Hold to see the plain image" in A and B |
| An older decision can be undone; the list keeps its place | Done. Undo seen, the place of the list read in the code |
| What is left is said at the end | Done |
| Phone: key below the image, message on its own row | Not checked |

## Findings with the ruler

**1. Three cards in one row, three heights of text.** "Connect your lab", `.picks button` (12 to 16). The boxes are equal, 202 x 86. Their first lines start 32.5, 22 and 13 px below the top, because a button centres its words. It looks like three designs.
Fix, tried (85): `.picks button { display: grid; align-content: start; }`. All three then start at the same height.

**2. The three quiet answers under A and B have no edge.** `.others.finer .btn` (20). The words start at 985, 1022 and 1040 px, the keys at 1155, 1117 and 1098. A, right above, starts at 923. This is the screen people see most.
Fix, tried (82): `.others.finer .btn { justify-content: space-between; padding-inline: 17px; }`. Words then start at 923 like A, and all keys end at 1238 like the key of B.

**3. The inbox list is off by one pixel, and its last line has no gap.** (01)
- The column heads start at 120, 244, 792, 912 and 1048 px, the values at 121, 245, 791, 911 and 1047. Fix, tried (80): `.heads { padding-inline: 17px; }`.
- On the sample the credits touch the list: 0 px. It is the first list a new user sees. Fix, tried: `.queue > .small.subtle { margin-top: var(--s-4); }`.

**4. Two menus, two rhythms.** `.sheet` (35, 36). Rows are 4 px apart under "Balanced mode" and 12 px apart under "Export". In both, the heading and the last line start 13 px left of the words in the rows.
Fix, tried (84): `.sheet { gap: var(--s-1); }` and `.sheet h2, .sheet > p { padding: var(--s-1) 13px; }`.

**5. Each page has its own frame.**

| What | Values now | One value |
|---|---|---|
| End of the word "Docs", alone at the right | 1243 px on the model and lab pages, 1255 on the start page | 1255: `.top > .btn.quiet:last-child, .top > .hide-small:last-child { margin-right: -12px; }` (tried) |
| Title to first sentence | 12 px start, 8 px lab, 4 px inbox and models | 8 px for the two with large text: `.start .lead { margin-top: var(--s-2); }` (tried) |
| Left edge of the text column | 320 px start, 304 px lab | `.connect { max-width: 688px; }` |
| "Save them here" to its field, start page | 1 px above, 2.5 px below | 8 px and 4 px: `.where label { display: block; margin: var(--s-2) 0 var(--s-1); }` |
| Text to the picture of the class numbers | 20 px, all else there 12 px | 12 px: `.meaning { margin-top: 0; }` |
| "Change or disconnect" pushes its line 3 px down | line steps of 20 and 23 px | `.kept .link { min-height: 0; padding: 0; }` (tried) |

The 2 px inside a segmented button, and between a title and its small line in the three lists, are the same everywhere and can stay.

**6. The blue ring of the tour is cut off by the screen.** Step 4 (53). The ring runs from 875 to 1280 px and down to 800, so its right and lower sides are gone. It also rings five choices while the tip says "Accept it to finish".
Fix, tried (86): in `TOUR`, step 4, `$('.foot .main') ? '.foot .main'` before the two others. The ring is then whole, 899 to 1262, around the one blue button.

**7. A command is cut so that it reads as another command.** "Somewhere else", the Caddy line (16). It ends at `127.0.0.1:837` beside "Copy"; the real port has one more digit. Nothing shows that it goes on. Who types it over gets a wrong port.
Fix, tried (85): `.copy > code { white-space: pre-wrap; overflow-wrap: anywhere; }`. Examples of several lines are `pre` and keep their shape.

## Other findings

**8. One red for "likely wrong" and for "crack". The worst of all.** Error map (71). The key shows "Likely wrong" (`#e82127`) and "Crack" (`#e5383b`) side by side, and nobody can tell them apart. A crack that is marked correctly looks like a mistake, on the screen that says where the mistakes are. `style.css` itself says that the error map shows no material colours. It does now.
Fix, tried (81): in `draw()`, `if (!k || error) continue;`, and in the key `view === 'error' ? []` in place of the materials. The map is the grey image with red on it, as in the inbox. The materials are one click away under "Mask".

**9. "Start checking" means two things.** On the start page it lets the tool run. In the inbox it lets the person begin. The quick start has to say: click Start checking, then "click **Start checking** again". The strip says "Checking image 2 of 6" while the line above says "1 of 6 images judged", and after an unreadable file "Finished. 6 images checked. 1 could not be judged. They are under Needs you."
Fix: the tool judges, the person checks. Button on the start page: "Judge 20 images" (tried). Strip: "Judging image 2 of 6" (tried), "Finished. 6 images judged", "Paused. 3 of 6 images judged". For one bad file: "1 could not be read. It is under Needs you." Same words in `docs/quick-start.md`.

**10. The same question in two orders, and six blue boxes.** "What is inside the outline?" lists Background last after A and B (21), and first after drawing (30). Who answers from habit hits the wrong one. All answers have a 2 px blue border, so six things want to be first. The tour button is a second blue on the sample and stays so after the last image (60).
Fix, tried (83): in the naming step `all_().sort((a, b) => !a[1] - !b[1])`; `.answer { border: 1px solid var(--edge); }`, and the blue 2 px only for `.answers.pick .answer`. A and B stay as they are. Not tried: drop `!SAMPLE &&` at `#tour-again`, so it turns quiet after the first decision.

**11. Rows that talk like a paper.**
- Sent back (38): "The best mask is the same as the others in 98.0% of its pixels. Of the masks we tested with that much agreement, 4 in 100 were good." It sounds like praise for a mask that was refused. Fix in `row()`, tried: "No mask is good enough." The long sentence stays under "What the tool checked".
- Another object (72): "The masks are only compared with each other. The tool knows no limits for this kind of object, so a person always decides." The note above the list says it already. Fix: "Nothing stands out, so look for yourself.", as in the other rows.
- Score "not yet" there, for every image. It never comes. Fix: "none".
- A sent-back image lists 5 places and its button says "Check 6 places" (26). Fix: count only the clear ones, and the less clear ones when those are done.

## Cut

**12. The run told many times.** While the tool waits for a lab, one screen says: "Nothing needs you yet", "No images have come in so far", "Waiting for new images", "0 images checked so far", three zeros, "Nothing here yet", "Images appear here as the tool judges them" (17). Cut the line under the title while the strip is there, the second line of the strip when it is "0 images" or "Every image has a result", and the bar when nothing runs. When finished, that black bar sits right above the black bar of the list (09).

**13. "Lamella" in every row.** A folder holds one kind of object, so the word is the same 20 times, and again in the header of each image. Cut it in `row()` and keep it in the header. Volumes keep "200 slices".

**14. The second undo.** A decided image offers "Undo decision" in the header and "Undo my decision to change my answers" in the panel, under "You can still change this." (33). Cut that sentence, and call the link "Undo decision" too.

**15. "Correct and retrain on these first", once for each model** (40). Say it once, in the line under the title: "Correct the images shown first, then retrain." Cut the three headings and the full stop in "model_2 marks Lamella where the others say Background." No other title has one.

## Must not change

The list of round one still holds: the greys, the near-black stage, the one solid blue button, the three lists with large counts, the question screen (one question, two large answers, the rest dark), Undo in the header, the focus ring, the "You are done" screen, the docs page.

Also keep what got better today: A and B with the white corners, the score block on one left edge, "Was lamella, now crack. Put back", one sentence for each place with the colour beside the word, and the empty-folder message that says what is missing.
