# Lamella set: first numbers from all 169 images

_2026-12-15, Yoel with Claude. Source: `shared/explorer/prep/fibsem.py` run on `data/fibsem/`, results in
`data/_web/fibsem/index.json`. Status: computed and spot-checked in the explorer; the picture-based signals are
simple first tries, not tuned._

Voting between the four candidates barely beats chance at finding the person-corrected ("proofread") label, because
the models are each almost as close to the proofread label as to each other, so its small lead in agreement is lost
picture by picture; signals read from the picture and from the
tidiness of the label do better.

## How often simple rules find the proofread label without the key

Chance is 25%. With 169 images, about 32% is two standard errors above chance.

| Rule | Hit rate |
|---|---|
| Agrees most with the other three (mean IoU over classes) | 29.0% |
| Agrees most with the other three (share of matching pixels) | 33.7% |
| Agrees least with the other three | 13.6% |
| Class boundaries sit on the strongest edges of the picture | 30.8% |
| Grey level is most even inside each class | 42.6% |
| Fewest specks (regions under 64 pixels). Chosen after looking at the key | 31.3% |
| Labels the smallest area as vacuum. Chosen after looking at the key | 46.7% |
| Always answer slot A. Read off the key, do not use | 34.9% |

_Added 2026-12-15 (Yoel):_ on the 132 dev images, "agrees most (share of matching pixels)" scores 33.3%, but
24.3% when each milling-sequence cluster counts once, which is chance. Its small lead comes from a few large groups
of near-identical frames (`workspaces/yoel/bench/`).

Mean IoU ("intersection over union") is the overlap of two label maps for one class, area in both divided by area in
either, averaged over the classes present.

## What this says

- **The proofread label is neither the consensus nor the outlier.** Ranked by agreement with the other three it
  comes 1st in 49 images, 2nd in 49, 3rd in 48 and last in 23. It is rarely last, so low agreement can rule a
  candidate out, but high agreement cannot pick it.
- **Agreement does rank the models.** Across all candidates, agreement with the other three against true score has
  correlation 0.90, and the model that agrees most is the best model in 145 of 169 images. Part of this is built
  in, because the proofread label is one of "the other three".
- **The models are all close to the proofread label**, so the differences are small and local:

  | | Model 1 | Model 2 | Model 3 |
  |---|---|---|---|
  | Mean IoU against proofread | 0.940 | 0.957 | 0.923 |
  | Pixels that match | 99.67% | 99.56% | 99.13% |
  | IoU on the cracks and holes class | 0.40 | 0.60 | 0.50 |

- **Which model is "best" depends on the score.** Model 2 wins on mean IoU only because of the tiny cracks class.
  Per image, model 1 is closest to proofread in 104 of 169 on matching pixels.
- **Mean IoU is fragile.** A class that appears in only one of two maps drops it a lot. The worst scores are all
  model 3 (0.48 on img_0085).
- **No model output is ever identical to the proofread label.** Models 1 and 3 are the closest pair in 73 images.
- **Proofread labels are tidier.** Mean specks per label: 0.65 for proofread against 1.2, 2.0 and 2.8 for models
  1 to 3. Mean separate lamella pieces: 1.33 against 1.65, 2.3 and 2.6.
- **Bit depth splits the set.** 28 images are 16 bit and 141 are 8 bit. "Least vacuum" hits 75% on the 16-bit
  ones and 41% on the 8-bit ones; "agrees most (pixels)" hits 0% and 40%. Small sample, but the two groups may
  need separate handling. `[?]` Will: do the 16-bit images come from a different detector or session?
- **The slot shuffle is uneven:** proofread is in A 59 times, B 35, C 34, D 41. Do not rely on it for the hidden
  test set.
- **Milling-sequence clusters (added 2026-12-15, Yoel):** pairwise Pearson correlation on 64×48 thumbnails shows the
  169 images come from ~57 distinct milling sequences (median nearest-neighbour correlation 0.996; at $r \ge 0.85$,
  connected components have 0 mixed bit depths and 0 mixed pixel sizes, and the 28 16-bit images come from just 7
  clusters of sizes `[9, 9, 6, 1, 1, 1, 1]`). Random image-level splits therefore leak near-identical frames across
  train/val/test. Use the grouped dev/holdout split in `shared/splits/` (sizes in its `README.md`).
- **Proofread labels are model-first, then human-edited (added 2026-12-15, Yoel):** the organisers' tool AM-seg
  (`Casper-rfi/AM_segmentation_manager`) runs an iterative predict → proofread → retrain loop rather than drawing
  from scratch. Checking exact single-pixel boundary overlap on the 117 `dev` images confirms this: in **13 of 117
  dev images**, `proofread` shares **86% to 99.4%** of its exact boundary pixel coordinates with `model_3` (e.g.
  `img_0092`: 99.4% exact boundary overlap, 0.44% pixels changed). Across all 117 `dev` images, median exact
  boundary overlap with `proofread` is 53.7% (`model_1`), 51.0% (`model_3`), and 37.1% (`model_2`). Keep this in
  mind so we score genuine image/physics quality rather than overfitting to proofreading-tool artifacts.

## Correction, 15 Dec (Yoel with Claude)

An earlier version of this note said the three models "agree with each other more than with the person". The pair
numbers in `data/_web/fibsem/index.json` say the opposite on average, so the sentence above was changed.

| Pair, mean IoU over 169 images | |
|---|---|
| Model 1 and proofread | 0.940 |
| Model 2 and proofread | 0.957 |
| Model 3 and proofread | 0.923 |
| Model 1 and model 2 | 0.933 |
| Model 1 and model 3 | 0.928 |
| Model 2 and model 3 | 0.911 |

Model pairs agree slightly less (0.924 on average) than a model and the proofread label (0.940). The models are
closer to each other than to the proofread label in only 50 of 169 images. Voting still fails, because the
proofread label's lead is small and is lost image by image. The models' mistakes do overlap more than unrelated
mistakes would.

## Where to look

Open the explorer's Lamella tab (https://seg-explorer.vercel.app, or `shared/README.md` to run it locally). "Guess" mode lets you test your own eye;
"Across all images" has the table above and a scatter of every candidate. Every number per candidate is in
`data/_web/fibsem/index.json` under `cases[].slots`.
