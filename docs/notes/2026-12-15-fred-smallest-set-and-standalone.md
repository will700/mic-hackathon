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

## How much was tried, and what was cut down

- Set search: 9,177 sets of 1 to 3 from 38 checks could be scored, with 100 other groupings as a check. Filters: 20 versions. Shape rules: 745 settings,
  mostly combinations. Brightness: 4 versions of the edge grade, 2 of image fit. One-mask grades: one setting each.
- Cut down: first levelling test (20 images, half resolution), first per-material grades (half resolution).
- Half against full resolution for `energy_l1`, 20 images: same pick in 18. Only 6 of the 20 have cracks, so it says little about cracks.
