# judge100: a network that learns to pick the corrected lamella mask

_2026-12-16, 19:00, Will with Claude (a second session, beside the day run). Source: runs on Will's workstation, code in this folder, per-image scores in
`data/_work/judge100/` (not in git). Status: main result in with 2 networks, 4 more seeds running; a judge proposal exists, not in the app._

A small network, trained on the corrected masks of other milling sequences, puts the corrected lamella mask first in 82% of dev images (83% per
sequence), against 70% (60%) for judge v6 and 66% (56%) for v5. It finds the corrected mask; it is not a quality number.

## The question

The organisers give 4 masks per lamella image (3 models, 1 corrected by a person) and ask which is the corrected one. The shipped judge answers with
hand-made rules: lamella in one piece first, then image fit (`energy_l1`). Everything tried since to beat it failed or was within noise
(`docs/notes/2026-12-16-fred-lamella-failures.md`, day run E11, E21, E24). Here: let a network learn the answer directly.

## What was run

- `learned_pick.py MODE`: a small convolutional network gives each mask one number; the 4 numbers of an image are trained so the corrected mask's is
  highest. Trained and scored in the 5 grouped dev folds (`shared/splits/lamella_split.json`): a milling sequence is never in both. 100 epochs, nothing
  tuned on the results. Masks are scored one by one, so slot order cannot leak. The 37 holdout images are never read.
- `compare.py`: the same 132 images against the shipped order (day run E24 cache), per image and per sequence, with a paired interval over sequences.

## Results so far (132 dev images, 42 sequences, luck 25%)

| What the network sees | Corrected mask first, per image | Per sequence (95%) | Against judge v6, per sequence |
|---|---|---|---|
| Judge v5: one piece, then image fit | 65.9% | 55.8% (43 to 68) | |
| Judge v6 (`v6_picks.py`, unchanged) | 70.5% | 60.3% (47 to 73) | |
| The mask alone (1 network) | 34.8% | 33.3% | |
| The mask and the other masks, NO image (1 network) | 57.6% | 63.2% | |
| The mask and the image (2 networks averaged) | 63.6% | 63.8% (50 to 76) | |
| The mask, the image and the other masks (2 networks averaged) | **81.8%** | **82.6%** (73 to 91) | **+22.3** (+8.4 to +36.8) |
| The same, after the one-piece rule | **84.8%** | **84.1%** (75 to 92) | **+23.8** (+11.5 to +37.1) |

- **Paired with v6 on the same images (2 networks, no rule):** both right 83, only the network 25, only v6 10, neither 14.
- **16-bit images:** 84% of 19 (v6 68%, v5 26%). 8-bit: 81% of 113 (v6 71%).
- **Another detector:** trained on the 113 8-bit images only, 3 networks averaged, it is right on 12 of the 19 16-bit images (63%; 6 sequences, 21 to 88% per sequence).
- **One network alone is unsteady:** 68%, 74% and 66% for three seeds, and the same fold can score 56% with one seed and 96% with another. Averaging two gives 82%.
  So use several networks; four more seeds are running.
- **Adding its score to v5's or v6's does not help** (76% and 72%): use it alone for first place.
- No NaN and no ties in the scores (a tie would have counted as right).

## What it has learned, and what it is not

- **Not the drawing style of a person:** the mask alone is near luck. So there is no file or style leak.
- **Partly the pattern of disagreement, not the picture:** without the image it still gets 58% (one network; with the image one network gets 66 to 74%).
  It has learned how the corrected mask differs from the three model masks, and the image adds about 10 points. That is what the organisers' question
  rewards, with exactly this kind of pool (3 models and 1 corrected mask).
- **Not a quality number.** Among the 3 given model masks, the one-mask network's score goes the wrong way (spotting the worst quarter: 0.33, luck 0.5) and
  the set network's is weak (0.66; loose pieces 0.84, agreement 0.93). So Accept, Review and Reject must keep coming from agreement.
- **Not tested on pools without a corrected mask** (a lab's own models). Scores from the 4-mask run, read for the 3 model masks only: it picks the truly
  best in 51% (luck 33%) and loses 0.07% of pixels against the best (v5 image fit 0.13%, v6 0.10%, agreement 0.06%). To be run properly before a lab uses it.
- **Dev folds only.** The split is by milling sequence, but sequences from one session may be alike. The 37 holdout images would be the fair final
  check, if the team agrees to open them for this.

## Also tried: predict where each mask is wrong (`learned_errmap.py`)

A U-Net that learns, at every disputed pixel, whether this mask's label is the corrected one. First 4 of 5 folds, 1 network: its predicted number of wrong
pixels follows the true number for model masks (rank correlation 0.92 with the corrected mask in the pool, 0.74 without), but it does not find the
corrected mask (30% on the first fold). A version with both losses is running.

## For the judge

`judge_learned.py:judge_with_learned_pick` = judge v6 unchanged, except that for lamella with 3 or more masks first place goes to the network's pick
(after v6's one-piece rule). The other masks keep v6's order; quality, verdict limits, maps and reasons are v6's. A proposal: `placeholder = True`.

- Passes `maskcheck check-judge` (lamella). Run on three dev images: it works on 8-bit files and returns v6's format.
- Weights: `train_final.py` trains on all 132 dev images, one network per seed, saved as ONNX in `data/_work/judge100/weights/` (4 MB each; not in git).
  Without them the function returns v6.
- Slow on a laptop: about 16 s an image on 8 processor threads with 3 networks (v6 alone about 1 s). On a GPU it is quick.
- When the corrected mask comes first, the verdict can be Review or Reject, as the verdict is the first mask's agreement with the others and a corrected
  mask agrees least where it is right. That is v6's rule, more visible here.
