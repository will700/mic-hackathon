<h1>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="shared/app/mask_inbox/web/logo-dark.svg">
    <img src="shared/app/mask_inbox/web/logo.svg" alt="Grounded" width="280">
  </picture>
</h1>

You have images, and masks that models drew on them. Nobody has drawn the right answer. This tool puts the masks of each image in order, shows where they are probably wrong, and sorts the images: accepted, sent back, or needs a person.

![One image in the tool. Red areas mark where the best mask is probably wrong. Beside it: its score, the order of the three masks, and the three places to check](shared/app/mask_inbox/docs/result.webp)

*A thin slice of frozen cell, called a lamella, being cut for cryo-electron tomography. Red: the other two masks disagree with this one.*

Our entry for challenge 1.8 of the Machine Learning for Microscopy Hackathon 3, "Segmentation quality assessment without ground truth". Video: [VIDEO LINK]. Two-page summary: [SUMMARY LINK].

## Try it

In your browser, with nothing to install: https://try-grounded.vercel.app

On your computer: [install uv](https://docs.astral.sh/uv/getting-started/installation/), open a new terminal, and paste this. It opens 24 sample images, and **Tour** shows you around.

```sh
uvx --from "https://github.com/will700/mic-hackathon/archive/refs/heads/submission.zip#subdirectory=shared/app" grounded demo
```

Press Ctrl-C to stop it. Your images stay on your computer.

## Run it on the challenge's data

```sh
uv tool install "https://github.com/will700/mic-hackathon/archive/refs/heads/submission.zip#subdirectory=shared/app"
grounded run FOLDER --ranking
```

If the terminal does not know `grounded`, type `uv tool update-shell` and open a new one.

| Images | `FOLDER` holds | Time for one, on a laptop |
|---|---|---|
| **Lamella** | `data.csv` with the columns `image_id`, `image` and `label_A` to `label_D`, and the files it names | Half a second |
| **Vesicles** | `image` and `segmentations`, as in `CryoET_Synaptic_Vesicle` | 6 seconds |
| **Placenta** | The same, as in `Hackathon` | 1 minute, and 5 GB of memory |

**What comes out,** in `FOLDER/results`:

- **`ranking.csv`** has one column, `file`. The masks of each image stand together, the best one first. For a lamella image, the first of its four rows is our pick for the mask that a person corrected.
- **`picks.csv`** has one row for each image: the first mask, the order of all, and what was wrong with a file, if anything. `pred_C` is the mask from the column `label_C`.

**Good to know:**

- **No answers are needed.** `key.csv` can be missing. If it is there, it is not opened.
- **A damaged or missing file stops nothing.** It is named at the end.
- **Use the order, not the score.** The numbers in `scores.csv` say how far masks agree, so a corrected mask can score lower than a model's.
- **New volumes:** if they are not called `CryoET001` or `WL001`, add `--object vesicle` or `--object placenta`.

Then `grounded FOLDER` shows the same results in your browser.

## The four things the challenge asks for

| Asked for | Where it is |
|---|---|
| Quality without the right answer | A score, a decision and the reasons for each image: on the page, and in `results/decisions.csv` and `scores.csv` |
| A ranking of all masks | 3D: [vesicles](submission/vesicle_ranking.csv) and [placenta](submission/placenta_ranking.csv), [how to read them](submission/README.md). Lamella: the command above |
| Maps of wrong regions | The red areas on the page. As files: add `--error-maps best` |
| What an expert should check first | The worst image first, and in it the places where most masks disagree. [How checking works](shared/app/mask_inbox/docs/checking-images.md) |

## How good it is

| Test | Result |
|---|---|
| **Lamella:** finds the mask that a person corrected, among four | **25 of 37 images (68%)**. Luck is 25%. If each series of similar images counts once: 65%, 95% range 43 to 85% |
| **Lamella:** accepts without a person, with the three masks of models and the setting Balanced | 26 of those 37 images, and 1 was bad (more than 0.4% of its pixels wrong) |
| **Vesicles:** order of 8 masks, where 1 is perfect and 0 is luck | **0.98** on 5 volumes (0.95 to 1.00) |
| **Placenta:** order of 10 masks | **0.96** on 2 volumes (0.95 and 0.96) |
| **Retraining:** a person corrects 10 images, and a model learns from them | Error from 5.5% to **3.1%** if our checks help to choose them, to 3.8% if chance does |

**Know the limits:**

- **Do not trust an Accept on masks from models it has not seen.** There, about half of the accepted lamella masks were bad, and a fifth of the vesicle masks. We measured this with the version before this one, which has the same limits.
- **These are small tests.** We kept the 37 images back while we set the limits. Only 7 volumes have a published answer.
- **It needs three masks or more.** With one or two, a person decides. Lamella masks still get an order, masks of volumes do not.
- **If all masks share a mistake, it cannot see it.**

[Every number with its script, its output and its weak points](evidence/README.md). You can run the first four again.

## How it works

It asks three questions about each mask. It compares the masks, and never gives out a merged one.

1. **Does it fit the image?** It learns from the image how each material looks where all masks agree, and checks the places where they differ. It decides the first place for lamellae, and how much a placenta mask counts.
2. **Is it physically possible?** A lamella is one slab, so a mask that shows it in pieces goes behind. Volumes have no such check.
3. **Do the other masks back it up?** This orders vesicles and placenta, and decides what is accepted.

There is no neural network and nothing to train. We set the limits for lamellae with the corrected masks of 132 other images, and those for volumes by how far the given masks agree.

## What is in here

| Folder | Holds |
|---|---|
| [`submission`](submission/README.md) | The two ranking files for the 3D data |
| [`evidence`](evidence/README.md) | Each number above, with its script and output |
| [`shared/app`](shared/app/README.md) | The tool and its checks. The part that judges: [`judge/v7`](shared/app/mask_inbox/judge/v7) |
| [`docs`](shared/app/mask_inbox/docs/README.md) | How to use it, connect a lab's software, or add another judge. [What it cannot do](shared/app/mask_inbox/docs/what-it-cannot-do.md) |

**All our work of these three days,** with every experiment, note and decision, is on the branch [`main`](https://github.com/will700/mic-hackathon/tree/main). [The explorer](https://seg-explorer.vercel.app) shows the data and what we tried.

## Credits

- **Images and masks:** lamella by Casper Berger and Michele Darrow ([Zenodo 24786597](https://doi.org/10.5281/zenodo.24786597), CC BY 4.0; the sample is made smaller). Vesicles by Calina Glynn and others ([24830753](https://doi.org/10.5281/zenodo.24830753), CC0). Placenta by Dolapo Adebo and others ([24831145](https://doi.org/10.5281/zenodo.24831145), CC0).
- **From others:** NumPy, SciPy, scikit-image, Pillow, tifffile, imagecodecs and mrcfile, the font [Inter](https://rsms.me/inter/) (SIL Open Font License) and [Rune Icons](https://runeicons.com) (Apache 2.0). The vote for vesicles is STAPLE ([Warfield and others, 2004](https://doi.org/10.1109/TMI.2004.828354)).
- **We used AI coding agents** for most of the code and many of the experiments.
- **Team:** Yoel Gal, Fred Levy, Giorgia Riley, Will Talbott. Logo by Fred Levy.
- **Licence:** [MIT](LICENSE).
