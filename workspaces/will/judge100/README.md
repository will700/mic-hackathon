# judge100: a network that learns to pick the corrected lamella mask

_2026-12-16, Will with Claude (a second session, beside the day run). Source: runs on Will's workstation, code in this folder, per-image scores in
`data/_work/judge100/` (not in git). Status: first results in, more seeds and controls running; not in the judge._

A small network, trained on the corrected masks of other milling sequences, puts the corrected lamella mask first in 82% of dev images (83% per
sequence), against 66% (56%) for the judge the app ships. It finds the corrected mask; it is not a quality number.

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

| What the network sees | Corrected mask first, per image | Per sequence (95%) | Against shipped, per sequence |
|---|---|---|---|
| Shipped judge: one piece, then image fit | 65.9% | 55.8% (43 to 68) | |
| The mask alone (1 network) | 34.8% | 33.3% | |
| The mask and the image (2 networks averaged) | 63.6% | 63.8% (50 to 76) | +8.0 (-7.1 to +22.6) |
| The mask, the image and the other masks (2 networks averaged) | **81.8%** | **82.6%** (73 to 91) | **+26.9** (+10.9 to +43.1) |
| The same, after the one-piece rule | 84.8% | 84.1% (75 to 92) | +28.4 (+14.1 to +42.9) |

- **16-bit images:** 84% of 19 (shipped 26%; nothing worked there before, day run E21). 8-bit: 81% of 113 (shipped 73%).
- **Averaging networks matters:** one network alone gets 68% and 74%; the two averaged 82%. More seeds are running.
- **A person's mask cannot be told by its drawing style:** the mask alone is near luck. So there is no file or style leak, and the gain needs the image and the other masks.
- No NaN and no ties in the scores (a tie would have counted as right).

## What it is not

- **Not a quality number.** Among the 3 given model masks, the one-mask network's score goes the wrong way (spotting the worst quarter: 0.33, luck 0.5) and
  the set network's is weak (0.66; loose pieces 0.84, agreement 0.93). It has learned what the corrected mask looks like against the image and the other
  masks, not how many pixels a mask has wrong. So Accept, Review and Reject must keep coming from agreement.
- **Not tested on pools without a corrected mask** (a lab's own models). Scores from the 4-mask run, read for the 3 model masks only: it picks the truly
  best in 51% (luck 33%) and loses 0.07% of pixels against the best (shipped image fit 0.13%, agreement 0.06%, day run E34). To be run properly.
- **Dev folds only.** The split is by milling sequence, but sequences from one session may be alike. The holdout would be the fair final check, if the team agrees.

## Also tried: predict where each mask is wrong (`learned_errmap.py`)

A U-Net that learns, at every disputed pixel, whether this mask's label is the corrected one. First 4 of 5 folds, 1 network: its predicted number of wrong
pixels follows the true number for model masks (rank correlation 0.92 with the corrected mask in the pool, 0.74 without), but it does not find the
corrected mask (30% on the first fold). A version with both losses is running.

## For the judge

`judge_learned.py:judge_with_learned_pick` = the shipped `judge_with_reference_accept`, with lamella of 3 or more masks ordered by the network after the
one-piece rule; quality and verdict limits unchanged. Weights from `train_final.py` (all 132 dev images). A proposal: not checked end to end yet.
