# Design critics, round one: the app before the polish

_2026-12-16, Yoel with Claude. Source: three adversarial agents on a frozen copy of the app (132 lamella dev images, judge version 5), their claims checked by the overseer. Status: editor in, designer and human factors to come._

**The worst finding: one outline can hold several materials, so the first question has no right answer.** It was only visible with the real judge.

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
