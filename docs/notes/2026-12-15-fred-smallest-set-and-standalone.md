# Lamella: the smallest set of checks, and grading one mask alone

2026-12-15, Fred. Source: runs on Fred's laptop (`workspaces/fred/smallest-set/`, `workspaces/fred/standalone/`) and Will's
per-material run. Status: done, first pass; 132 dev images unless stated, holdout images not scored.

One check, `energy_l1`, picks the proofread mask as well as any tested set of 2 or 3; throwing out masks whose lamella is not in one piece
first is a promising extra step, not a proven one; levelling and matching brightness did not help.

"Fair test" = settings chosen on 4 groups of milling sequences and scored on the 5th. Square brackets = 95% intervals re-drawing whole sequences.

## Picking the proofread mask out of four (chance 25%)

| Method | Hit rate | Against `energy_l1` |
|---|---|---|
| `energy_l1` alone | 60.6% [44 to 75] (50.0% counting each sequence once) | |
| Best set of 1 to 3 checks, fair test | 54.2% | -6.4 points [-13.5 to 0.0] |
| Throw out the worst 1 or 2 by one physics or disagreement check, fair test | 61.4% / 58.3% | no clear difference |
| **Lamella in one piece, then `energy_l1`**, fair test | **67.4%** | **+6.8 points [+0.7 to +17.3]**; fixes 9, breaks 0 |
| Same, plus "no vacuum inside" and "cracks touch the lamella" | 68.2% | +7.6 points [+0.9 to +18.3]; fixes 10, breaks 0 |

- **The one-piece rule must ignore specks.** It allows 0.1% of the lamella outside its biggest piece. "Exactly one piece" fails 23% of
  proofread masks and gains nothing (61.4%). Counting cracks as part of the lamella gives the same result.
- **Treat the gain as 4 independent cases, not 9:** 6 of the 9 fixed images are from sequence c08. The rule was also tried because an
  earlier search on the same images pointed to it, so the interval flatters it. Counting each sequence once: 50.0% to 55.7%, with 4 of 42
  sequences better and none worse. `energy_l1` itself moves between 57.6% and 61.4% with the random seed
  (`docs/notes/2026-12-15-findings-audit.md`), so repeat this over seeds before relying on it.
- **Crack and vacuum rules do almost nothing alone.** Few images have cracks, and proofread masks break the crack rules about as often as
  the models do. In `img_0084` the proofread mask itself labels a hole inside the lamella as vacuum.

## Grading one mask alone

- **Edges are the best lead.** Will's full-resolution run is the one to quote (lamella 78%, vacuum 90% for finding the worst mask):
  `docs/notes/2026-12-15-lamella-per-material.md`. The half-resolution laptop version gave about 60%. Edge grades recomputed on the
  laptop match Will's exactly. **Caveat from Will's audit:** finding the worst of three masks needs several masks to compare, so those two
  numbers are not proof that one mask alone is enough (`docs/notes/2026-12-15-findings-audit.md`).
- **Self-learned image fit** is close to luck, as Yoel and Will also found.
- **Levelling:** no clear gain on 20 images (4 methods), and Will's 132-image run agrees. In the most shaded images the fading is in the
  lamella itself, so a slope across the whole picture cannot remove it; `model_3` labels that dim part vacuum.
- **Matching brightness (vacuum = 0, lamella = 1):** no gain. Inside one image it scales every mask's edge grade equally, so it cannot change
  which is worst. Across images it was slightly worse at telling bad masks from good (AUC: Pt 0.90 to 0.87, vacuum 0.93 to 0.79, few bad masks).

## Which materials the models get wrong

Mean Dice over the three models, where the proofread mask has the material: cracks 0.73 (20 images), Pt 0.95, lamella 0.986, vacuum 0.992.
**Crack count corrected:** 20 proofread masks contain the crack label, but in `img_0084` and `img_0162` it is a single pixel, so 18 have real
cracks. Will's crack numbers differ because he also counts images where only a model has cracks, and scores "neither has any" as 1.
Pictures of 12 large mistakes: `failure_gallery_*.png` in `workspaces/fred/standalone/`.

## Where the models go wrong (added 15 Dec, 22:20)

Source: `workspaces/fred/standalone/priorities.py`, all 132 dev images, full resolution. The three models get 0.47% of pixels wrong. 44% of those
are "deep": over 5 px from any proofread border, so not just a wobbly line.

| Deep mistake (proofread, then model) | Share | Sequences over 500 px | Biggest sequence | Mostly made by |
|---|---|---|---|---|
| lamella called vacuum | 24% | 6 | 84% (c18) | `model_3`, 97% |
| background called lamella | 23% | 24 | 20% | `model_2`, 69% |
| lamella called background | 15% | 13 | 36% | `model_3`, 70% |
| Pt called background | 13% | 9 | 34% | `model_3`, 76% |
| lamella called Pt | 8% | 4 | 52% | `model_3`, 58% |
| background called vacuum | 7% | 10 | 56% | `model_3`, 86% |

- Lamella is on one side of 75% of deep mistakes, Pt 27%, cracks 1%. Cracks have the worst Dice only because they are small.
- Five of 42 sequences (c18, c02, c31, c17, c24) hold 68% of the deep wrong pixels.
- Only 3% of deep wrong pixels are wrong in all three models.

**How often each check is wrong.** Picking the proofread mask of 4 (luck: 75%), per image, then each sequence counted once: one piece then
`energy_l1` 33%, 44%; `energy_l1` 39%, 50%; vacuum area 53%, 58%; specks 69%, 70%; agreement 70%, 77%; whole-mask edge 84%, 86%.
Naming the worst of the 3 models per material (luck: 67%), per image:

| Check | Pt | Lamella | Cracks | Vacuum |
|---|---|---|---|---|
| Agreement with the other 2 models | 16% | 9% | 12% | 3% |
| Edges (thin border) | 43% | 23% | 37% | 10% |
| Always blame `model_2` | 41% | 34% | 30% | 28% |
| `energy_l1`, whole mask | 62% | 58% | 65% | 54% |

## Error maps from one mask (added 15 Dec, 22:20)

Source: `workspaces/fred/standalone/error_maps.py`; pictures `error_map_step_*.png` there. Each border is cut into short stretches, and a stretch is
marked when the brightness step across it is well below the usual step for that mask. "Misplaced" means over half the stretch is more than 5 px from the
proofread border.

- **Works as a "look here" guide.** Fair test (settings chosen on 4 folds of sequences, always 40 px and 0.3 of the median): marks 12% of the
  border, finds 60% of misplaced stretches, and 39% of marks are right against 8% at random. Vacuum 60% right, lamella 42%, Pt 30%, cracks 25%.
- **Does not say whether a mask is good:** it marks 11% of the border on proofread masks too, because some true borders are faint.
- **Outlines a big mistake, does not fill it in.**
- **Measure the step averaged along the border, not the gradient at each pixel.** Image grain counts as gradient: on `img_0155` that version found 4 of 129
  misplaced stretches, and the step version 81.
- 42 versions were tried, and the step version was added after the first missed `img_0155`, so expect the numbers to be slightly high.

## How much was tried, and what was cut down

- Set search: 9,177 sets of 1 to 3 from 38 checks could be scored, with 100 other groupings as a check. Filters: 20 versions. Shape rules: 745 settings,
  mostly combinations. Brightness: 4 versions of the edge grade, 2 of image fit. One-mask grades: one setting each.
- Cut down: first levelling test (20 images, half resolution), first per-material grades (half resolution).
- Half against full resolution for `energy_l1`, 20 images: same pick in 18. Only 6 of the 20 have cracks, so it says little about cracks.
