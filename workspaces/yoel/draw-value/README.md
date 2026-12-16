# Should the expert be able to draw? What answering alone can fix

_2026-12-15, Yoel with Claude, for Will's request. Source: `answers_vs_drawing.py` on the 396 model masks of the 132 lamella dev images, at
half resolution. Status: one quick check. Drawing is not decided._

Answering questions fixes about a third of the wrong pixels. About a quarter sit in spots big enough to see that the app never asks about.

We pretend a perfect expert answers every place the app marks, and that the mask is then corrected inside those places.

| Wrong pixels | Share | What would fix it |
|---|---|---|
| In places the app asks about | 34% (20% counting each milling sequence once) | The person's answer, no drawing |
| In other spots of 60 pixels or more | 23% | A way to mark a spot that the app missed |
| Thin slivers along borders | about 43% | Nothing sensible. Drawing them by hand is slow, and many are within what two people would disagree on `[?]` Will |

- More than half of the masks (58% by sequence) keep at least one such missed spot. 60 pixels is small, about 8 by 8 here.
- Asking about every place, however small, only moves 34% to 36%. So more questions do not help. The misses are places where the masks agree and
  are all wrong, or where no majority exists.
- 17 of 396 masks got slightly worse, because a marked place can hold two materials.
- **Limits:** the marks come from the mock-up's simple rule (one mask against the other two), not from a real judge. A better error map would ask about
  more of the missed spots. The corrected label stands in for the truth.

Run: `uv run workspaces/yoel/draw-value/answers_vs_drawing.py` from the repository root.

## The app's own correction (16 Dec, 08:40)

Built, and measured with the app's own code at full size (`app_corrections.py`): 132 dev images, a perfect expert, the places the placeholder judge marks, the corrected label as the truth.

| Mask corrected in each image | Corrected | Better / worse | Wrong pixels |
|---|---|---|---|
| The one ranked best | 13 of 44 with places | 12 / 1 | 15% fewer |
| The one ranked worst | 60 of 98 with places | 60 / 0 | 50% fewer |

- **It matters where masks are poor.** The best mask is usually right where the masks disagree, so there is little to correct.
- **The one that got worse** (img_0094, 1,303 of 1.6 million pixels) has a place with two materials. Changing only the pixels of the wrong material did not help overall, so the simple rule stayed.
- **Limits:** a real person makes mistakes, and another judge marks other places. The share is of all wrong pixels together, so a few bad masks weigh most.

