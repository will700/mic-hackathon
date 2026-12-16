# Lamella: where the judge does not pick the proofread mask, and fixes that did and did not work

2026-12-16, Fred. Source: runs on Fred's laptop, code in `workspaces/fred/failures/` and `workspaces/fred/standalone/`. Status: ongoing; tagging the failures comes next.

None of today's new ideas clearly beats judge version 5. Checking that borders follow lines in the image does not work in any of 39 versions;
counting faint borders less is a candidate, not a result. Version 5 gets much of its skill from hairline strips along borders, and from a side effect that rejects masks with stray cracks.

## Read this first: these numbers use Fred's own split

Fred divided the 132 dev images again, by whole milling sequence (`workspaces/fred/failures/split.csv`). **Do not compare look or check numbers with
team numbers on all 132 dev images.** The 37 locked holdout images are not used anywhere here.

| Part | Images | Sequences | Use | Version 5: images right | Version 5: per sequence |
|---|---|---|---|---|---|
| look | 65 | 21 | open, tag, find ideas | 58% (38) | 48% |
| check | 67 | 21 | only scored, to test an idea | 60% (40) | 52% |

- The halves were drawn until they matched on images, 16 bit sequences and version 5's failures, so version 5 scoring alike on both proves nothing.
- "Per sequence" counts each milling sequence once. On one half, a single sequence can move it from 48% to 53%, so a smaller gain may be luck.
- The check half is a clean test only for ideas found after 16 December: version 5 and the one piece rule came from work on all 132 images, and both
  are already scored on it. None of the ideas below is.

## Results

| Idea | Base | Versions tried | Best result | Compare with | Verdict |
|---|---|---|---|---|---|
| One piece first, then image fit, over 20 random samplings | all 132 dev | 1 | better at every seed, +5.1 to +6.2 points per sequence | 50% per sequence | holds; agrees with Will's E24 |
| Physical rules only, no image (rank sum of six) | all 132 dev | 1 main, 243 settings for a second | 40% per image, 38% per sequence | image fit 61%, 50% | no |
| Borders follow image lines: strength, direction, Fourier, edges blurred by 1 to 8 px | look, n = 65 | 31 | 23 images; another version 33% per sequence | 38 images, 48% | no |
| Sides carry on in a straight line where the edge is faint | look, n = 65 | 8 | 22 images, 29% per sequence | 38 images, 48% | no |
| Faint Pt sides count less in version 5 | look, n = 65 | 4 | 37 images, 48% per sequence | 38 images, 48% | no |
| Every disputed place counts by how visible its edge is | look, n = 65 | 1 | 40 images, 48%; with the one piece rule 42 images, 51% | 38 images, 48%; with the rule 39 images, 49% | candidate, below the bar |
| No single pixel can cost more than 10, 5 or 3 points | look, n = 65 | 3 | 27 images, 26% per sequence | 38 images, 48% | no, much worse |
| Disputed strips thinner than 3 px do not count | look, n = 65 | 1 | 16 images, 17% per sequence | 38 images, 48% | no, much worse |

### Borders against lines in the image (`lines/lines_test.py`)
- Combining any of the 31 with version 5 (average of ranks, or choosing between its top two) stays below version 5 alone.
- Border strength at 1 px prefers model_1 (first on 32 of 65 images; the proofread mask on 17). Will's two edge checks do no better here (13 of 65).
- Chunkier (blurred) edges do not help: the masks' borders are often only a few pixels apart, so blurring hides the difference.
- A plain Fourier transform keeps the direction of lines but not their place, and two masks of one image look almost the same in it.

### Straight sides (`lines/sides_test.py`)
- The proofread mask is not reliably the straightest: its sides bend the most of the four masks on 23 of 65 images.
- img_0121, beside the Pt: the proofread border is 1 px from the line on the left (the judge's pick 7 px), but 10 px on the right (the pick 5 px). Where the
  edge cannot be seen, the label itself may be some pixels out.

### Faint borders count less (`lines/weights_test.py`)
- Weight = brightness change near the pixel against that at clear borders, at most 1, the same for all four masks. It uses no answer.
- With the one piece rule, the candidate fixes 5 images in 3 sequences (c05, c20, c23) and breaks 2 (c02). Two fixes are 16 bit, both from c20. Over 5 random
  samplings the gain shrinks: 50% against 49% per sequence. Not scored on the check half.
- Pt sides alone: leaving them out makes the wrong pick's lead bigger on img_0121. No line is visible there, but brightness still differs a little across it.
- Other objects: nothing in the weighting is specific to lamellae, but it is untested elsewhere. The straight sides idea is for lamellae only.

### What version 5 really uses (`lines/why_0121.py`, `lines/cap_test.py`)
- On img_0121 the pick (model_2) leads the proofread mask by 665 points of about 247,000. One strip of 28 pixels (half resolution) at the edge of the vacuum gives it 937.
- Such hairline strips are noise on that image but not in general: without them version 5 falls to luck or below (table above).
- **A side effect acts as a "no stray cracks" rule.** If fewer than 20 pixels are called cracks by all four masks, version 5 has no model of cracks and gives
  every crack pixel -1,000,000,000 points, so any mask with a few crack pixels loses. This hits 26 masks in 12 of the 65 look images (often about 12 pixels):
  model_1 12 times, model_3 10, model_2 2, the proofread mask 2 (img_0067, img_0140).
- Without that penalty version 5 gets about 32 of 65 images instead of 38, and 43% per sequence instead of 48%. So it helps, by accident. It should be a rule with a
  name, so that the judge can give it as a reason, and it would wrongly reject a mask that alone finds a real small crack.

## Tools
- A failure viewer, in Jupyter and as a private web page: look half only, with a place to tag causes. How to run it: `workspaces/fred/failures/README.md`.
- Version 5 fails on 27 of the 65 look images, and on 7 of the 8 that are 16 bit.
