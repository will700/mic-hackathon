# What should an expert check first? Facts about the places judge version 5 marks

_2026-12-16, Yoel with Claude. Source: `places.py` and `facts.py` here: judge version 5, unchanged, through the app's own place-finding, checked against the true labels. 132 lamella dev images (42 milling
sequences), 5 vesicle and 2 placenta volumes. Status: facts only. **No order has been compared or chosen:** Yoel first says what "better" means. The app is unchanged._

How sure the judge is tells us whether a place is a real mistake. Its size does not on lamella, but size tells how many wrong pixels are at stake. The app sorts by size only.

**Words.** A *place* is one connected patch the app asks about. It is a *real mistake* when more than half of it is wrong in the true label. *Sure*: on average over the place, more than 75% (lamella) or 70% (3D) of the
other masks disagree with this one. 75% is the middle between the two levels that three masks allow (one of the two others disagrees, or both). 70% was picked after seeing the 3D numbers, so treat 3D as a description.

## Inside one image (the best mask, every place of 60 display pixels or more)

| Share of places that are real mistakes | Sure | Unsure | Bigger half | Smaller half |
|---|---|---|---|---|
| Lamella, 3 model masks, as the app sees them (506 places) | **77%** (145 places) | **14%** (361) | 36% | 29% |
| The same, each sequence counted once | 74% (63 to 85%) | 14% (9 to 20%) | 39% (29 to 49%) | 31% (21 to 41%) |
| Vesicles, 8 masks (282 places, 5 volumes) | 100% | 34% | 95% | 55% |
| Placenta, 10 masks (181 places, 2 volumes) | 98% | 23% | 66% | 66% |

- **Two thirds of the lamella places are false alarms** (32% are real). In 47 of 132 images, and 20 of the 49 that go to Review, no place on the best mask is a real mistake.
- **The place the app shows first is real in 42% of lamella images** (29% of those in Review).
- **But do not throw the unsure ones away:** on lamella they still hold 44% of the wrong pixels inside the places, as a few are very big. The bigger half of the places holds 93%.
- **The limit of 6 hardly matters on lamella** (median 4 places; 5 of 132 images have more; 3 of 163 real mistakes are left out). **On 3D it matters a lot:** about 30 places on a vesicle mask and 90 on
  a placenta mask, so most real mistakes are never shown (181 of 211, and 111 of 120).
- On the best placenta mask one joined-up patch holds 57% of all wrong voxels. On vesicles the biggest place holds 9%.

## Between images (lamella images that go to Review)

Not settled. Today's order (share of the image marked) follows the real share of wrong pixels weakly: 0.14 over 49 images, 0.36 counting each sequence once (0 is luck, 1 is perfect). "Lowest chance of being fine
first" gets 0.43 and 0.44, but with the corrected mask among the four it turns round (0.47 for today's order, 0.28), so this does not pick a winner. On 3D the judge gives no such chance.

## Limits

- The map is only a count of how many other masks disagree. It misses places where all masks share a mistake: 29% of the best lamella mask's wrong pixels lie outside every mark.
- The given 3D masks are true labels with planted damage, so 3D looks easier here than on real model output. Seven volumes.
- With one mask there are no others to count, and the map comes from another check. Not looked at here.

Run: `uv run workspaces/yoel/review-order/places.py` (under 3 minutes), then `facts.py`. Tables go to `data/_work/review_order/`.
