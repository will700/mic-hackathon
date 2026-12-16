# Does the overnight judge grade the masks we were given?

_2026-12-16, Yoel with Claude. Source: Will's overnight judge (`overnight-4-simple`), unchanged, run once on the 5 vesicle and 2 placenta volumes with a true answer. Code:
`judge_on_given_3d.py`, every mask in `judge_on_given_3d.csv`. Status: done, nothing tuned._

With all the given masks together it orders them well and picks one close to the best. With one mask alone it does not work on 3D, and its "quality" number and Reject are wrong on these masks.

**Why this test:** our tool grades masks that already exist. The overnight run set the 3D judge up and scored it only on masks from models we trained ourselves, as the plan told it to.

| | Vesicles (5 volumes, 8 masks each) | Placenta (2 volumes, 10 masks each) |
|---|---|---|
| Order against true quality, **all masks together** (1 is perfect, 0 is luck) | 0.72 (0.64 to 0.83) | 0.93 (0.89 and 0.96) |
| The same, plain agreement (median overlap, Will's 15 Dec sweeps) | **0.89** | 0.84 |
| Order, **one mask at a time** | 0.27 (0.10 to 0.50) | 0.10 (-0.09 and 0.28) |
| Dice lost by its pick against the best mask, all together | 0.005 (a random pick: 0.044) | 0.012 (0.054) |
| The same, one at a time | 0.038 | 0.093, worse than random |
| Balanced verdict with one mask | 32 review, 8 reject | 1 review, **19 reject** |

- **Reject with one 3D mask is wrong.** It rejects placenta masks with a true Dice of 0.91 and 0.89. The judge blocks Accept for one 3D mask, but not Reject.
- **Quality is not a chance of being fine here.** With all masks together, the best WL011 mask (Dice 0.912) gets quality 0. The normal values and limits come from our own masks, and these look different.
- **On vesicles the plain version orders better** than the judge's version of agreement (Dawid-Skene). The pick is as good either way.
- **Limits:** 7 volumes. The given 3D masks look like damaged copies of the true answer, which favours agreement (`docs/notes/2026-12-15-findings-audit.md`). The `median_dice` column in the CSV is on every
  second voxel, where near-ties in WL019 flip the order, so the table uses Will's full numbers.

## Lamella: the real setup is 4 masks

The organisers give 4 masks per image, three from models and one corrected by a person, and ask which is the corrected one. `judge_on_given_lamella.py`, 132 dev images, nothing tuned:

| Puts the corrected mask first (luck 25%) | Per image | Each of 42 sequences once (95%) |
|---|---|---|
| Overnight judge, unchanged | 32.0% | 31.1% (22 to 40%) |
| Plain agreement | 30.3% | 23.5% (12 to 37%) |
| Image fit + short border (`energy_l1`, Will's 15 Dec sweep) | **60.6%** | **50.0%** (37 to 63%) |

- **The overnight judge is close to luck at the organisers' lamella question,** and it accepts all 132 images. It was built to spot the worst quarter of masks in a pool of 11, which is a different job.
- **Agreement is the wrong choice here.** It finds a bad model mask among the three (`../pillar-combos/given_models_check.py`), but the corrected mask is the one that differs because it is right.
- **For this question use `energy_l1`.** Fred's "lamella in one piece first" may add to it (`docs/notes/2026-12-15-fred-smallest-set-and-standalone.md`). It was picked on these same images, so expect a bit less on new ones.
