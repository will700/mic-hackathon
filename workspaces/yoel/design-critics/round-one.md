# Design critics, round one: the app before the polish

_2026-12-16, Yoel with Claude. Source: three adversarial agents on a frozen copy of the app (132 lamella dev images, judge version 5), their claims checked by the overseer. Status: complete; fixes are being built._

**The two worst findings, both only visible with the real judge:** honest answers can get the worst mask accepted, as a question names only what the top mask says. And one outline can hold several materials, so the
question has no right answer.

## The ruthless editor (what should not be there?)

| Finding | Checked | Decision |
|---|---|---|
| In `img_0034` place 1 joins the dark top, both side rims and the white band. One click recolours all of it | Yes, seen in the picture: 22,245 pixels | Agent B: one place, one question |
| The ranked list is not in score order in 55 of 132 images, as order (image fit) and score (agreement) are different checks | Yes, 55 | B: no number beside each mask, one score for the image |
| "The highest score is 0" above masks that score 4 | Yes, `img_0101` | B: cut the sentence |
| All 82 accepted images list places and open on a red error map | Yes, 3.3 places each on average | B: open on the plain mask |
| During a question, "Mask 1 says the same" and the ticks tell what the mask thinks | Yes, in the code | B: show only that it is answered |
| The judge's reason is written for colleagues | Yes | Agent A: plain sentences again |
| Cut score, ranking and places from the inbox rows | | **No.** Yoel wants the four things the challenge asks for to be visible (15 Dec). They must agree with each other, though |
| "Needs you (Review)", "Sent back (Rejected)": one name each | | **Keep.** Yoel asked for the second word (15 Dec) |
| Start page: show one image beside its mask, and start the tour from there | Page has no picture | Agent C |
| Tour from 12 steps to 6; run strip goes when finished; credits for icons to the docs; "Open another folder"; folder path folded away; one word for each thing | | C |
| "Where each model goes wrong" and "Connect your lab" as quiet links, not in the header | | Agents F and G already build it so |

## The senior product designer (the look)

Found the two worst points on their own as well: one outline over several materials, and a ranking that contradicts its scores. They tried most fixes on a throwaway copy. Pictures: `data/_work/shots/critics/designer/` on Yoel's laptop.

| Finding | Fix | Who |
|---|---|---|
| The correction lies under up to five equal outlines | Outline only what changed, keep the pins | B |
| Colours on the image do not match the key (vacuum: yellow in the key, nearly black on the image) | Fill 96 in place of 56, glow 180 in place of 120 | B |
| Without limits, the score scale looks like a broken slider | Show nothing | B |
| "Why mask 3 scores 4" opens to 75 and 96 | "What the tool checked", sentences, whole percentages, nothing that is the same on every image | B |
| "Retake the image" turns into "Next step: image again" | The button's words everywhere on the page | B |
| The answers jump 20 px after the first one | The line with ticks goes | B |
| The tour dims the image just as the corrected mask lights up, and says "re-ranked" when nothing moved | Light the image in that step, say it only when true | C |
| The next question looks already answered, as hover and chosen have the same blue | Grey for hover (`.answer:hover`, `var(--fill)`) | C |
| The export icon turns upside down into "upload" when opened | `#export[open] > summary .icon { transform: none }` | C |
| Red in the inbox pictures is drawn 3 px wide on 108 px, so every image looks equally bad | 1 px there, check that tiny places still show. "Places in doubt" in the Accepted list | C |
| Header: brand and image name sit 2 px too low | 20 px line height on all header text | C |
| Drawing screens: the heading starts 24 px lower than on the result | `.question:first-child { margin-top: 0 }`, balanced line breaks | C |
| Phone: no colour key, and Export drops onto its own line when a message shows | Key below the image at 12 px, message on its own row | C |

**Must not change:** the greys, the near-black stage, the one solid blue button, the three lists with large counts, the question screen (one question, two large answers, the rest dark), Undo in the header, the
focus ring, the "You are done" screen, the docs page.

## The human-factors specialist (where does the screen lead to a wrong decision?)

Worked through nine images like a tired expert. "Wrong" and "bad" are measured against the corrected masks, used only for checking. Pictures: `data/_work/shots/critics/safety/` on Yoel's laptop.

| Finding | Checked by the overseer | Decision |
|---|---|---|
| **A question names only the top mask's answer.** On `img_0003` three honest answers accept the worst of three masks (98.7% right, the best has 99.7%). In 163 of 219 places one material is named; in 160 of these another mask disagrees | Yes, in the code (`others` only when most of the other masks agree) | B, first job: offer every answer any mask gives, not saying whose |
| **The answer "Background" was lost.** Class 0 counted as no answer. It is the true answer at 19 places where this could happen, in 17 of 49 images | Yes, reproduced in a check | Fixed |
| "Not sure" disappears: two answers and two "Not sure" read as "agrees with both of your answers", with a blue Accept | Not rerun | B: say it, and no blue Accept |
| A held key decides images nobody saw: holding A for 1.5 s accepted seven | No `repeat` test in the code | B: one press, one action; the next image opens on its first question |
| "The best of 3" is false in 30 of 82 accepted images | Same cause as the editor's finding | B |
| A wrong correction gets a tick | Not rerun | B: marked as changed, can be put back |
| In 70 of 219 places no material fills 70% | Seen on `img_0034` | B: one place per disagreement, then measure again |
| Nobody is led to the accepted images, and 3 of 82 are bad | Not rerun | B: leaf through them, least certain first |
| Tint and dimming hide the comparison | Not rerun | B: plain image while asking |
| An older decision cannot be undone; the list loses its place | Not rerun | B; C |
| "The important part is done" and "no clear mistake was found" will be read as "safe" | Agreed: 13 of 26 bad masks stay bad after perfect answers to the sure places | B: say what is left, and never a blue Accept when nothing was answered |
