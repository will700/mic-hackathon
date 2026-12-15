# Image conditions that make the segmentations wrong, in all three datasets

2026-12-15, Will with Claude. Source: Fred's finding that the lamella models go wrong in shadows (told by Will, 15 Dec;
Fred's own write-up is not in the repo yet), widened to more conditions and to the 3D sets. Code and full tables:
`workspaces/will/conditions/`. Scored against the truth on the 132 lamella dev images and the 7 labelled 3D volumes;
nothing tuned. Status: first pass, checked by eye on example images.

One theme runs through all three datasets: **faint or dark structure gets dropped.** The lamella models also have
their own appearance weaknesses: bright glow (model_2), and bright smeared fronts and trench walls (model_1).

## How it was measured

Error = model label differs from the truth. Pixels are grouped by the true material first, so a hard material is not
read as a hard condition. Then they are binned by local brightness, contrast, curtaining (vertical milling stripes),
fine detail ("noise", which is really sharpness), and distance to the frame or a material border. Brightness and contrast
are deciles inside each image, so "darkest 10% of this image's lamella" means shadow whatever the exposure. For lamella,
only pixels more than 15 px from a proofread border count (most errors are border jitter: 59 to 89% of each model's
wrong pixels). "Pervasive" means the effect holds in most images and milling sequences, not in a few bad ones.

## Lamella (132 dev images)

**Between images (Spearman with each image's error, 95% intervals re-drawing milling sequences):**

| Image condition | model_1 | model_2 | model_3 |
|---|---|---|---|
| Lamella darker (grey after 1–99% stretch) | **-0.57** (-0.73 to -0.29) | **-0.46** (-0.62 to -0.15) | **-0.38** (-0.62 to -0.02) |
| Less fine detail (soft or blurred image) | **-0.49** (-0.72 to -0.15) | **-0.44** (-0.70 to -0.06) | -0.26 (-0.56 to +0.20) |
| More cracks/holes in the lamella | **+0.32** (+0.12 to +0.48) | **+0.45** (+0.27 to +0.56) | +0.15 (-0.11 to +0.37) |
| Weaker curtaining in the lamella, Pt error | **-0.47** | -0.17 | **-0.69** (-0.81 to -0.49) |

- **Shadow is not only model_3's problem.** A dim lamella raises every model's error. Fred's dim-lamella case is the
  extreme of it. Within images, model_3's error in the darkest tenth of the lamella is 6.3% against 0.4 to 0.8% in the
  brightest, and the same for Pt (7.4% against 0.7%). Most of it comes from a few images where model_3 loses whole regions.
- **Shadowed trench walls called vacuum (model_3):** background in the darkest decile is wrong 0.27% against 0.01%
  (47×), in 12 of 20 images with errors. The dark side wall next to the vacuum below the lamella becomes vacuum
  (`figs/background_model_3_bright1.jpg`).
- **Bright glow at the lamella's top edge (model_2):** brightest-decile background is wrong 0.38% against 0.03%,
  in 13 of 15 images with errors, called lamella. The bright charging band where the lamella meets the bulk is pulled
  into the lamella. A curled, bright flap over the vacuum is mislabelled too (`figs/background_model_2_bright10.jpg`).
- **Bright smeared front and trench walls (model_1):** high-contrast, curtained, noisy lamella is wrong 0.75% against
  0.11% (in 17 of 18 images with errors), called background or Pt. Pt in strong curtaining 1.26% against 0.26%.
  The errors sit on the bright smeared front where lamella meets Pt and in thin strips along the trench walls
  (`figs/lamella_model_1_contrast10.jpg`). Only 4 to 5 milling sequences, so less general than the shadow effect.

## Vesicles (5 labelled tomograms, 40 candidates)

- **Faint membrane is left out.** Truth voxels in the lowest-contrast tenth are missed by a single candidate 23% of
  the time against 16% in the highest. Voxels missed by at least half the candidates go from 6% to 14% (2.3×). Bright truth
  voxels (membranes are dark, so these are weak membrane) are missed more too (22% against 17%).
- No effect of slice position (the missing-wedge ends) or distance to the side. All additions sit within 1 to 3 px of
  the true membrane.

## Placenta (2 labelled volumes, 20 candidates)

- **Tissue near the surface is dropped:** misses are 50 to 70% within 3 px of the true tissue surface and 7 to 18%
  deeper than 30 px. Every candidate is thinner than the truth.
- **Dark tissue is dropped at every depth,** in both volumes. That rules out "dark only because it is near the surface".
  Darkest fifth against brightest fifth of tissue: 70/52%, 59/37%, 31/16%, 18/9% at depths 0–3, 3–10, 10–30 and over 30 px
  (WL011), and 71/53%, 53/42%, 30/16%, 19/7% (WL019). Misses shared by most candidates: 23% in the darkest tenth against
  3.5% in the brightest.
- A band of extra misses mid-stack in WL011 has no matching change in grey and is absent from WL019: damage placed there,
  not a condition.

## Can a condition map catch the errors no vote can fix? (lamella, added 15 Dec, 22:30)

Source: `workspaces/will/conditions/shared_errors.py`, 132 dev images, counted per milling sequence (38 sequences) so
near-identical frames count once. 0.091% of pixels are wrong in all three models. **94% of those are unanimous** (all
three give the same wrong label), so a disagreement map cannot see them (see `2026-12-15-findings-audit.md`, item 4).

| Flag (worst 20% of each material in each image) | Catches all-three-wrong pixels | Luck |
|---|---|---|
| Darkest 20% | **36%** [30, 42] | 20% |
| Lowest contrast 20% | 9% [7, 12] | 20% |

- **Darkness is a real but modest second channel** (1.8× luck). It finds some unanimous errors that disagreement misses.
- **Low contrast is worse than luck on lamella.** The shared errors sit on borders, where contrast is high, so "faint"
  does not carry over from 3D to the lamella's shared errors. Only darkness does.

## What it means for the tool

- **A condition map is a label-free warning light.** Darkness, low contrast or softness, glow at edges, cracks and
  curtaining can all be measured from the image alone. They mark where to send an expert, even when the masks agree.
  This answers the brief's "spatial maps identifying potentially incorrect regions".
- **Caveat for 3D:** the candidates look like damaged copies of the truth (`2026-12-15-vesicle-first-numbers.md`). That
  the damage still follows the image suggests it came from real models or was made image-aware `[?]` organisers.
- **Not yet tested:** whether a "dark or faint here" map adds to the existing pillars for picking the best mask, and
  whether the lamella effects hold on the holdout images.
