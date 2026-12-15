# Visual loop log (Fred's additions to the overnight plan)

One material per round. Look at the worst masks on folds 0-2 only, say what is physically wrong, then test the idea on folds 3-4.

## Round 1, 15 Dec ~23:20: lamella against background (given models)
- Picture: `round1_2_0.png` (6 worst masks, folds 0-2).
- **What is wrong:** the lamella label runs past the ragged top end of the lamella into the textured bulk above (img_0130, img_0096,
  img_0114, img_0147), into the dark hole at the top (img_0169), or sideways into a trench wall (img_0019). The bottom edge with Pt is fine.
- **Disagreement with the 2 other models catches 93 to 99% of these pixels.** So on lamella with several masks this kind is covered.
- **Idea for one mask:** the slab rule. The lamella's left and right edges should be straight lines, with no lamella outside them.
- **Test on folds 3-4 (52 images, 208 masks):** straight-edge rule AUROC 0.69, outside-the-walls 0.60, small loose pieces 0.955; loose pieces
  plus the straight-edge rule 0.915 (worse). **Dropped.** The top-end overreach is not a side-edge problem; loose pieces already catch most bad masks.
