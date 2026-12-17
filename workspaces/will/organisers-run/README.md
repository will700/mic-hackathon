# Running judge v7 on lamella images we have never seen

_2026-12-17, Will with Claude. Source: `lamella_rank.py` run on the 132 dev images, scored afterwards against `key.csv`. Status: works, tested on dev only; the 37 held-back images were not opened._

The organisers test lamella solutions on a second set of 169 images that we do not have, so they must run our code. Until now nothing in the repository could do that: the app opens the lamella folder only with `key.csv` and our split file, keeps only our dev images and leaves the corrected mask out. This script reads the organisers' `data.csv` alone.

```bash
uv run workspaces/will/organisers-run/lamella_rank.py FOLDER --out lamella_ranking.csv
```

`FOLDER` is laid out as Zenodo 24786597 (`data.csv` with `image_id, image, label_A ... label_D`). `key.csv` is never opened. No model file, no network, about 0.16 s an image.

**It writes one row per image:** `pick` (the slot put first, our guess for the corrected mask), `order` (all slots, best first), `score_X` (the place as a number, only meaningful inside one image) and `quality_X` (the judge's estimate, 0 to 1, that the mask is good; comparable between images). An image that cannot be read gets a row with `problem` filled in and the run goes on.

## What was checked (17 Dec, dev images only)

| Check | Result |
|---|---|
| A copy of the folder with the 132 dev rows and no `key.csv` | 132 judged in 21 s, no problem rows |
| Corrected mask first | 95 of 132 (72.0%), the same as `shared/app/mask_inbox/judge/v7/card.json` |
| Order of all four masks inside an image (Spearman against wrong pixels) | 0.69, the same as `docs/notes/2026-12-16-judge-audit-and-v6.md` |
| Images with two equal scores | 0 |
| A row with a missing file, a row with three masks | The first gets a `problem`, the second is judged; the run finishes |

**Three things this showed that matter for what we ask and say:**

- **`quality` does not rate the corrected mask highest.** Over the 396 model masks it follows true error well (Spearman 0.78; it separates masks with 0.4% wrong pixels or more at AUROC 0.95, in-sample, as its steps were set on these images). Over all 528 masks, corrected ones included, Spearman falls to 0.46: `quality` comes from agreement, and the corrected mask is often the odd one out. If the organisers compare one score per mask with true accuracy across images, hand in the order, not `quality`.
- **The measure of truth hardly matters.** Among the 3 model masks, the judge's first is the truly best in 64% of images by wrong pixels and 66% by mean IoU over the classes (luck 33%), though the two measures name a different best mask in 22 of 132 images.
- **The corrected mask is put last in 13 of 132 images** (places 1 to 4: 95, 16, 8, 13). This counts only if they score the whole order.

## Status (updated 17 Dec)

- **Organisers confirmed (Michele Darrow email, 17 Dec):** the held-back lamella set will match the public `data.csv` layout so our command works directly, and they want **all 4 masks ranked** (`docs/notes/2026-12-15-challenge-1.8-brief-and-data.md`).
- **Submission command:** superseded for the public submission by `grounded run FOLDER --ranking` in `shared/app/` (documented in the submission README), which reads the same `data.csv` layout without `key.csv` and writes both `ranking.csv` (all 4 masks in order per image) and `picks.csv` (`pick` + full `order`). This standalone script remains in Will's workspace as a lightweight reference.
