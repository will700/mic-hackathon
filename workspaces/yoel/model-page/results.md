# Is the page about the models right? Checked against the corrected masks

_Made by `check.py` on the 132 lamella dev images. What it means: `README.md`._

## What the page says

- **model_3:** Marks Vacuum where the others say Lamella. In 10 of 132 images, which show only 3 different scenes. It also marks Vacuum where the others say Background, mostly in dark parts of the image.
- **model_2:** Marks Lamella where the others say Background. In 63 of 132 images.
- **model_1:** Marks Background where the others say Lamella. In 32 of 132 images.

## The main mistake of each model

"Vacuum on Lamella": it marks Vacuum where Lamella is right. Share of that model's wrong pixels, thin slivers along borders left out. The last two columns draw the milling sequences again, 1000 times.

| Model | Page, biggest | Truth, biggest | Share of it on the page | In truth | Page names the truth's biggest | Truth's biggest stays the same |
|---|---|---|---|---|---|---|
| model_1 | Background on Lamella | Background on Lamella 29%, Lamella on Background 19%, Background on Platinum 19% | 56% | 29% | 85% | 72% |
| model_2 | Lamella on Background | Lamella on Background 63%, Background on Vacuum 10%, Platinum on Background 9% | 58% | 63% | 100% | 100% |
| model_3 | Vacuum on Lamella | Vacuum on Lamella 29%, Background on Platinum 20%, Background on Lamella 18% | 40% | 29% | 65% | 58% |

## Which model has the most mistakes

Page: model_3, model_2, model_1. Truth: model_3 (0.66% of pixels), model_2 (0.45% of pixels), model_1 (0.31% of pixels). In 86% of the draws model_3 is truly the worst, in 94% model_1 is truly the best.

## The images to correct first

| Model | Named | Their rank in true error, of 132 | In its worst fifth (26) | Error of these against its average image | The best possible list | Five scenes by luck | The five scenes the inbox doubts most |
|---|---|---|---|---|---|---|---|
| model_3 | 0034, 0052, 0097, 0019, 0061 | 1, 6, 13, 12, 7 | 5 of 5 | 3.8 x | 3.9 x | 1.0 x | 3.1 x |
| model_2 | 0059, 0169, 0053, 0131, 0130 | 1, 2, 4, 3, 9 | 5 of 5 | 4.4 x | 4.4 x | 1.0 x | 3.2 x |
| model_1 | 0023, 0114, 0169, 0010, 0022 | 1, 30, 16, 12, 6 | 4 of 5 | 3.2 x | 3.4 x | 1.0 x | 2.7 x |

14 of 15 are in that model's true worst fifth. By luck it would be 3.

## The reason it gives for each image

| Model | Image | Page | The truth's biggest there | Place of the page's reason in the truth |
|---|---|---|---|---|
| model_3 | 0034 | Vacuum on Lamella | Vacuum on Lamella | 1 |
| model_3 | 0052 | Vacuum on Background | Vacuum on Background | 1 |
| model_3 | 0097 | Vacuum on Lamella | Vacuum on Lamella | 1 |
| model_3 | 0019 | Background on Lamella | Background on Lamella | 1 |
| model_3 | 0061 | Background on Platinum | Background on Platinum | 1 |
| model_2 | 0059 | Lamella on Background | Lamella on Background | 1 |
| model_2 | 0169 | Lamella on Background | Lamella on Background | 1 |
| model_2 | 0053 | Lamella on Background | Lamella on Background | 1 |
| model_2 | 0131 | Lamella on Background | Lamella on Background | 1 |
| model_2 | 0130 | Lamella on Background | Lamella on Background | 1 |
| model_1 | 0023 | Lamella on Background | Lamella on Background | 1 |
| model_1 | 0114 | Background on Lamella | Lamella on Background | 2 |
| model_1 | 0169 | Background on Lamella | Background on Lamella | 1 |
| model_1 | 0010 | Background on Lamella | Background on Lamella | 1 |
| model_1 | 0022 | Background on Lamella | Background on Lamella | 1 |

14 of 15 name the truth's biggest mistake in that image.

## "Mostly in dark parts"

Where model_3 truly marks Vacuum on Background: the share of it in the darkest fifth of the true Background of that image. By luck 20%.

100% of all pixels, 95% if each of the 11 milling sequences counts the same (20 images).

## Left out: how often each model had the best mask

The judge puts first: {'model_1': 52, 'model_2': 47, 'model_3': 33}. Truly best of the three: {'model_1': 87, 'model_3': 29, 'model_2': 16}. The same one in 60 of 132 images, and luck gives 44. Taking the model with the fewest mistakes on this page instead: 70 of 132.

### Which mask to put first, with only the three model masks

| Rule | Truly best of the three first | Truly worst first | Wrong pixels in the mask put first |
|---|---|---|---|
| The judge | 60 of 132 | 39 | 0.32% |
| The one that differs least from the other two | 70 of 132 | 5 | 0.34% |
| Always model_1 | 87 of 132 | 1 | 0.31% |

By luck: 44, 44 and 0.47%. The judge against the second rule, milling sequences drawn again: -0.02% wrong pixels (-0.15% to +0.10%).

## What comparing cannot see

Pixels the page finds wrong against pixels that are wrong: model_1 42%, model_2 95%, model_3 73%. Some of what it finds is not really wrong, so it sees less than this.

## With answers

A perfect expert answers every place of the best mask, in the images the inbox puts first.

| Images answered | Places | Main mistake named as before | Listed images in the true worst fifth |
|---|---|---|---|
| 10 | 49 | 3 of 3 | 14 of 15 |
| 30 | 129 | 3 of 3 | 15 of 15 |
| 60 | 270 | 3 of 3 | 15 of 15 |
