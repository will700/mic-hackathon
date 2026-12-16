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

## Where `energy_l1` misses, and what to test next (16 Dec, proposal, not agreed)

`lamella_misses.py`, same 132 images. It misses 52.

- **It fails by sequence, not at random:** all right in 15 of 42 milling sequences, all wrong in 17, mixed in 10.
- **16-bit images are the weak spot:** 32% of 19, against 65% of 113 8-bit images. The 19 come from few sequences.
- **Its misses cost little:** a wrong pick has 0.3% of its pixels wrong (median). So "find the corrected mask" is hard partly because the masks are nearly the same.
- **A smooth border is right on 44% of its misses,** more than any other saved score. That is per image; 34% counting sequences once.

Every test below uses the 4 given masks, folds by sequence, each sequence counted once, against `energy_l1` (61% per image, 50% per sequence). With 42 sequences only a gain of several points can be told from luck.

1. **Look at the 17 sequences it always gets wrong** and write down why, before building anything.
2. **Fred's "one piece first",** repeated over random seeds, as `energy_l1` itself moves by about 4 points with the seed.
3. **A checker that learns from the corrected masks.** Will's overnight run trained lamella models on the corrected masks of four folds. Use their prediction on the fifth as a second opinion: which of the 4 masks does it match
   best, only where the 4 disagree? **Tried with a small network of our own, failed:** `../second-opinion/README.md`. Will's stronger predictions are untested.
4. **Image fit plus smooth border,** with the 16-bit images reported apart. Earlier mixes gained nothing reliable, so one try.

3D: keep comparing the masks. With 7 labelled volumes a better method could not be told from luck. Then reset quality and limits on the given masks.

## Two questions from the 16 Dec call

`call_questions.py`: is image fit weak on dark images or on 16-bit ones, and can agreement order the masks after first place? Results:
`docs/notes/2026-12-16-team-call-roles-and-next-steps.md`.
