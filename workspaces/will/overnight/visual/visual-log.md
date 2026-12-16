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

## Round 2, 15 Dec ~23:30: Pt borders (given models)
- Pictures: `round2_1_0.png` (Pt against background), `round2_1_2.png` (Pt against lamella). Pt against vacuum is tiny (under 250 px).
- **What is wrong:** model_3 drops the Pt layer at both corners where it meets the bright trench walls, and breaks the rest of it into
  specks. Disagreement catches 86 to 100%.
- **Idea for one mask:** the Pt layer should run across the whole width of the lamella (share of lamella columns holding any Pt).
- **Test on folds 3-4 (52 images, 208 masks):** AUROC 0.88 for the worst quarter overall and 0.88 for the worst quarter of Pt errors,
  against 0.955 and 0.81 for small loose pieces. Together 0.961 overall (+0.006, noise) and 0.86 for Pt. **Kept** as technique
  `shape_layer`: it is a clear, checkable reason for a Pt mistake, which loose pieces are not.

## Round 3, 16 Dec ~01:00: vesicles, our own 3D models (folds 0-2)
- Picture: `round3_vesicles.png` (5 worst masks without the broken model; all from `u3d_few`, the 3D model trained on 2 volumes).
- **What is wrong:** whole vesicles missed in dense clusters (blue rings), rings drawn on larger round organelles and mitochondria (red),
  and a band of mask along the frame of the volume (CryoET029). Disagreement with the other masks lights up the missed vesicles.
- **Flaw found in our mistake kinds:** vesicle membranes are about 2 px thick, so a whole missed vesicle falls within 2 px of the true border
  and is counted as "too thin", not "missing". Mistake kinds on thin objects need objects, not distance to a border. This is part of why
  vesicle reasons (D7) are weak.
- **Ideas, tested on folds 3-4 (17 volumes, 170 masks, one mask each):** pieces outside the normal size range: AUROC 0.35 (fails: the normal
  range runs from single voxels). Share of the mask in the outer 10 px frame: 0.71 alone; **with loose pieces 0.85, against 0.78 for loose
  pieces alone. Kept** as `shape_frame` (3D only), to be added to the tables without a rebuild.

## Round 4, 16 Dec ~03:08: placenta with the real labels (diagnosis only, after the final look; nothing chosen from it)
- Picture: `round4_placenta_labelled.png` (WL011, WL019: image, real label, vote of the given candidates, our best and worst model).
- **The vote is a good stand-in:** 0.981 and 0.990 Dice with the real label. Our models: 0.88 to 0.95, except `u3d_few` (0.76, 0.83) and
  `u2d_lowres` (0.53, 0.58).
- **Why one mask fails here:** the worst mask paints big smooth blobs, including a whole bright cell (WL019). Smooth, large regions that follow
  image brightness look fine to every one-mask check (image fit, pieces, edges). Only comparison with other masks shows it. With 22 masks in
  2 volumes this is a warning, not a measurement: say "one placenta mask: review only".

## Follow-up to round 3, 16 Dec ~04:30: big pieces
- Idea: rings on organelles are bigger than vesicles, so flag the share of a mask in pieces above the 99th percentile of piece size (folds 0-2).
- Folds 3-4 (17 volumes): 0.60 alone; with loose pieces 0.77, against 0.78 alone. **Dropped.** The extra rings are vesicle-sized membranes
  on round organelles, not big blobs. Nothing tried tonight catches them with one mask.
