# A judge that also works on things we never designed for

_2026-12-16, Yoel with Claude. Source: results already in this repository (links below), and the code of the judge. Status: points 1 and 2 are built (judge: Will, app: Yoel); a lab's own limits are not. No new experiment was run for this note._

Most of our judge already carries over to a new kind of object, but the judge and the app only accept our three, so we cannot show it or claim it. Yoel asks everyone to build with this in mind from now on.

## Why now

On the call we left this for after the hackathon. Yoel now thinks it is worth doing: our three datasets are very different from each other, judges value generality
(`2026-11-30-event-rules-judging-past-winners.md`), and a tool that needs new rules for every lab is much less useful. The order of work stays: the four expected outputs on the three given datasets come first.

## What we know already

| Part of the judge | On data we did not design it for | How far to trust it | Where |
|---|---|---|---|
| **Three or more masks: agreement** | Spots bad masks at 0.97 on SynapseNet (vesicles, another microscope). Mitochondria (MitoEM): 0.80 | SynapseNet: 37 volumes, real labels. Mitochondria: only 3 volumes in the clean split (0.62 to 0.94) | `2026-12-15-overnight-plan.md`; `workspaces/will/dayrun/e9/report_e9d_mito_clean.md` |
| **One mask: loose pieces + borders on real edges,** the same recipe for every object | 0.95 on SynapseNet (0.88 without one broken model), 0.79 on mitochondria | Real labels, 37 and 21 volumes | D8 in `2026-12-15-judge-design-decision.md` |
| **One mask: a reference model the lab trains itself** from volumes with 3 or more masks, no labels, about a minute on a GPU | 0.96 on SynapseNet from 18 volumes, 0.91 from 2. Mitochondria 0.75, no better than the recipe above | Good for vesicles. Not shown to help on a new structure | "New 3D data" in `2026-12-16-day-run-ml-checks.md` |
| **What belongs to one object only** | The Accept limits, the lamella order by image fit, our trained reference models, physics ranges | Do not carry over without new numbers | `workspaces/will/dayrun/reference/README.md` |

The number is "spot": 0.5 is luck, 1 is perfect. **So expect about 0.8 on a new structure, and better on one like ours.**

**Where it stood this morning:** the judge looked up settings by the names `lamella`, `vesicle` and `placenta` and failed on any other.

**Built (16 Dec, afternoon).** Will's general judge (`workspaces/will/dayrun/reference/judge_general.py`) does point 1 below, and the app offers "Another object" with it: the person types a name, and a person decides about every image, whatever a judge says.
Tested as one function: finds the worst quarter of masks at 0.91 from one mask and 0.97 from all on SynapseNet, 0.75 and 0.83 on mitochondria, 0.86 and 0.88 on cell nuclei (`workspaces/will/dayrun/e27/`, `e30/`). From one mask of the given 3D sets it is at luck.

## The proposal: one general way, with extras for objects we know

1. **Any object:** three or more masks are ordered by agreement. One or two use the shared one-mask recipe. Every image goes to Review, with a map of where to look, because no limit has been set for it.
2. **An object we know** adds its own checks and Accept limits on top. Lamella, vesicles and placenta are the first three, and nothing about them changes.
3. **A lab that wants Accept for its own object** sets limits on its own checked images. How many it needs is not known.

## What each of us can do with it

- **Will (judge):** a fourth setting for an object nobody has described, which does point 1. Not tested yet as one function: the numbers above come from analysis scripts. Test: `2-general-judge-unchanged-on-outside-data-does-one.md` in `shared/test-queue/`.
- **Fred (lamella failures):** with each fix, say if it would make sense on another object. "The lamella is in one piece" is about lamellae. "This object should be in one piece" is a setting anyone can switch on.
- **Giorgia (physics checks):** in the list, mark each check as **any object** (loose specks, rough borders, jumps between slices) or **needs a number for this object** (thickness, size, roundness).
- **Yoel (app):** done: "Another object" (`--object other:Nucleus`), with the lab's own class names and numbers. `object` in the interface has a fourth allowed name, `other`.
- **Write-up and video:** safe to say now: "The same one-mask recipe, unchanged, was tested on two outside datasets with real labels." Not safe: "works on any image".

Trying it on images that are nothing like ours (cell nuclei, lung CT, tissue): the table of datasets is in `2026-12-15-ambitious-ideas.md`.

## Which checks of judge v7 carry over to a new object (first draft, for Giorgia to correct)

_Added 17 Dec 2026, Yoel with Claude. Read from the code of `shared/app/mask_inbox/judge/v7/` (branch `yoel/judge-v7`). "Spot" = how well the check alone finds the worst quarter of masks (0.5 is luck), from `shared/night2/out_check_other_loose_pieces.md`. Also on the whiteboard, number 13, where it can be commented on._

**Of the eight image and shape checks in v7, three carry over, one may, and four are about lamellae only.** v7 no longer uses thickness, size, outline roughness, jumps between slices or roundness.

| Check (name in the code) | Used for | New object? | Evidence |
|---|---|---|---|
| Small loose pieces (`shape_frag`, `loose_pieces`) | one or two masks of a lamella or an unknown object | any object that should have no crumbs | spot 0.76 to 0.92 on lamella, nuclei, placenta, synapses, vesicles; 0.62 on mitochondria. A correct placenta label has 525 pieces |
| Borders on edges of the image (`fit_edge`, `on_edges`) | the same, and the one-mask map | any object | spot 0.70 to 0.91 on all six; 0.80 on mitochondria |
| Redrawing the mask from the image (`fit_self`) | weight of each placenta mask in the vote | any object that looks different from its surroundings | alone it orders placenta at 0.29 on real labels (0 is luck) |
| Image fit where the masks differ (`image_fit`) | which lamella mask comes first, 3 or more | maybe: only cracks are special, but never tried elsewhere | corrected mask first in 72% of images |
| Lamella in one piece (`loose`, limit 0.1%) | puts broken ones behind | lamella only | about +6 points per sequence |
| Platinum in one piece | one or two lamella masks, error map | lamella only | only tested with the other one-mask checks: 0.90 |
| No holes except cracks | the same | lamella only | the same |
| Specks under 25 pixels (`impossible`) | error map | needs a number: fits our image size | part of EM-3 and EM-4, not tested alone |

Overlap with the other masks is not a physics check. Its order carries over, its Accept limit does not.
