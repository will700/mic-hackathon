# Request for Will: check the lamella masks one material at a time

2026-12-15, Fred. Source: Fred's idea. Status: done by Will the same evening, results in
`docs/notes/2026-12-15-lamella-per-material.md`. A light version also ran on Fred's laptop (last section).

Find out which materials each lamella model gets wrong, and whether a grade that sees only one mask can spot it.

## Scope

- Lamella (FIB SEM), the 132 `dev` images only. The 37 `holdout` images stay untouched.
- Quality checks only: nothing that recognises a human's drawing style.
- `key.csv` is used only to score the results, never inside a grade.
- It should not delay the overnight run. `docs/notes/2026-12-15-overnight-plan.md` already tests self-fit and edges on
  whole masks, so the new part is scoring them per material. Merge the two if that is easier.

## Part 1: where do the models fail?

For Pt (1), lamella (2), cracks/holes (3) and vacuum (4):

- Dice of `model_1`, `model_2` and `model_3` against the proofread mask. Count images where neither mask has the material separately.
- Which materials fail most, counting both small errors and rare large ones.
- Whether one model is consistently worse at a material, with intervals that re-draw whole milling sequences.

## Part 2: can a grade spot the bad material from one mask alone?

Grade each mask without looking at the other three, per material:

- **Image fit:** learn each material's look from that mask's own labels, then score the pixels given that label.
- **Edges:** strength of the picture's edges (|grad I|) along that material's borders.
- **Physics:** lamella in one piece; Pt along one edge of the lamella only; no vacuum inside the slab; cracks thin and inside the lamella.

Run image fit and edges with and without levelling: a low-order plane fitted to one material only (a plane fitted to the
whole image would follow real differences between materials), and a flat field from a heavy blur (sigma about 1/8 of the width).
Split by milling sequence wherever anything is fitted or chosen.

## Output

1. A table of failures per material and model.
2. A table per material and grade: how often the grade flags the worst mask for that material, against luck (1 in 3) and
   against "always blame the model that is usually worst".

## What the laptop version found

Scripts and CSVs are in `workspaces/fred/standalone/`.
Part 1 is at full resolution. Part 2 is at half resolution, with one setting per grade and no levelling. Levelling was tried on 20 images only,
with whole-mask grades. Brackets are 95% intervals by milling sequence.

- **Two kinds of failure.** `model_2` is most often the worst, by a little (vacuum: worst in 78% of images, mean Dice 0.995).
  `model_3` is usually fine but has rare large failures: its vacuum Dice is below 0.9 in 10 images, from 3 sequences.
  In the three we looked at closely with lamella lost (`img_0155`, `img_0097`, `img_0034`), it calls dim lamella vacuum.
- **Weakest materials:** cracks, then Pt. Only 18 images have real cracks in the proofread mask.
  (Corrected 2026-12-15: this said 20, but in `img_0084` and `img_0162` the crack label is a single pixel.)
- **Edges are the best one-mask grade.** They find the worst mask in about 60% of images for Pt, lamella and vacuum (luck 33%).
  But always blaming `model_2` scores 59%, 66% and 78%, so compare against that. Edges also rank `model_1` against `model_3`
  correctly in 66% (51 to 78) of images for lamella and 63% (53 to 74) for vacuum, where luck is 50%.
- **Self-learned image fit is close to luck** for every material, and worse than luck on cracks.
- **Levelling:** no clear gain. Strong slopes in the vacuum are rare (above 0.05 of the brightness range in 17 of 132 images).

**Most useful from a bigger run:** full resolution for part 2, levelling on all 132 images, several edge widths, and a
grade aimed at `model_3`'s dim-lamella mistake.
