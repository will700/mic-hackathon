# Vesicle set: what the files are and first numbers

_2026-12-15, Yoel with Claude. Source: `shared/explorer/prep/cryoet.py` run on all 47 tomograms in `data/cryoet/`,
numbers at full resolution, results in `data/_web/cryoet/index.json`. Status: computed; overlay alignment checked by
eye against the raw files on one tomogram; only 5 tomograms have the answer, so every correlation here is weak evidence._

The eight candidates per tomogram look like copies of the true answer with one kind of damage each, and unlike on
the lamella set, agreement between candidates does track the true score.

## What the files are

- **Tomograms:** 47 stacks, float32, shape (Z, 512, 512) with Z from 25 to 135. Membranes are dark.
- **Masks:** all 376 candidates and the 5 true answers are binary (0 or 1), on the same grid as their image. None
  empty, none byte-identical.
- **The masks mark the vesicle membrane, not the vesicle.** In a slice a vesicle is a thin ring, 2 to 3 pixels
  thick and about 26 pixels across; in 3D a hollow shell. Even in the true answer only 60 to 74% of ring pieces
  are closed loops.
- **Every tomogram has exactly 8 candidates.** File numbers 001 to 376 are each used once, so `pred_003` is not
  "the same model" across tomograms. Methods that need to know which model made which mask cannot use the file name.
- **No voxel size in the files,** so sizes are in pixels. A vesicle spans about 26 pixels in plane but only about
  13 slices, so slices are probably about twice as far apart as pixels. `[?]` Will.

## The candidates look deliberately damaged, not like eight separate models

- **True scores are close:** all 40 candidates with an answer have a Dice between 0.79 and 0.90. (Dice is the
  overlap of two masks, twice the shared volume divided by the sum of both volumes; 1 is identical.)
- **One kind of damage each.** In all 5 tomograms with the answer: 4 candidates only leave parts out (everything
  they mark is right, precision exactly 1.000), 2 only add (they contain the whole answer, recall exactly 1.000),
  and 2 have specks sprinkled in.
- **This shows without the answer.** In 46 of 47 tomograms one candidate exactly contains 5 others and a second
  contains 4, and in all 47 exactly 2 candidates have more than 100 lone voxels. In the 5 with the answer, the two
  containing candidates are exactly the two with recall 1.000.
- **What it may mean:** the true answer lies between the "only removes" and the "only adds" candidates, which
  could be used directly. It may also be an artefact of how the organisers made the candidates, in which case a
  method built on it would not carry over to real model outputs. **Open question for the organisers:** are the
  candidates real model outputs or damaged copies of the answer?

## Which no-answer signals track the true score (5 tomograms, 40 candidates)

| Signal | Rank correlation with true Dice, inside a tomogram |
|---|---|
| Mean Dice with the other candidates | +0.82 (range 0.62 to 0.95); +0.89 over all 40 |
| Share of rings that are closed | +0.42 |
| Vesicle count | +0.37 |
| Spread of diameters | -0.37 |
| Roundness | +0.34 |
| Specks | -0.30 |
| Volume, median diameter, membrane contrast, slice-to-slice consistency | within ±0.15, no use |

- Agreement picks the truly best candidate in only 2 of 5, because the top candidates are close. Roundness picks
  it in 3 of 5.
- Every tomogram has 2 to 4 candidate pairs with Dice 0.9 or more. Near-copies inflate each other's agreement.
- Contrast with the lamella set (`2026-12-15-lamella-first-numbers.md`): there, agreement barely beats chance at
  finding the person-corrected label. Here it ranks candidates well. The likely reason is how the candidates were
  made, not the method.

## Where to look

The Vesicles tab of https://seg-explorer.vercel.app: slice scrubber, a 3D view, and "Across all tomograms" with
these signals. Per-candidate numbers are in `data/_web/cryoet/index.json`.
