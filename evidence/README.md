# Where our numbers come from

| Claim | Number, with its range | Script | Output |
|---|---|---|---|
| **Lamella:** the judge puts the mask first that a person corrected | 25 of 37 images, 68%. Each of the 15 milling series counted once: 65% (43 to 85%). Luck is 25% | [lamella_37.py](lamella_37.py) | [lamella_37.json](lamella_37.json) |
| **Lamella:** accepted without a person, and bad ones among them | Cautious 19 of 37 and 0, balanced 26 and 1, lenient 28 and 2 | The same | The same |
| **Vesicles:** order of the 8 masks of a volume | 0.98 on 5 volumes (0.95 to 1.00). The best mask is first in 4 of 5 | [volumes.py](volumes.py) | [volumes.md](volumes.md) |
| **Placenta:** order of the 10 masks | 0.96 on 2 volumes (0.95 and 0.96). The best mask is first in both | The same | The same |
| **Retraining:** 10 images that our checks helped to choose, against 10 by chance | Error from 5.5% to 3.1%, against 3.8%. The gain over chance is 0.7 points (0.4 to 1.0) | [retrain.py](retrain.py), [its parts](retrain_parts.py) | [retrain.md](retrain.md), [with 3 and 5 images](retrain_3_and_5.md) |
| **Other models:** bad masks among the accepted ones, with three masks | Lamella 50% (25 to 78%), vesicles 22% (10 to 35%) | Not here: it needs the masks of models that we trained. Measured with the version before v7, which has the same limits | [lamella](other_models_lamella.md), [vesicles](other_models_vesicles.md) |

For the order of volumes, the range is the lowest and the highest of them. All others are 95% ranges, from drawing the milling series or the images again by chance.

## Run it again

You need [uv](https://docs.astral.sh/uv/getting-started/installation/), a copy of this repository, and the data in a folder `data` inside it:

```sh
mkdir -p data/fibsem data/cryoet data/placenta
for f in data.zip data.csv key.csv; do curl -L -o data/fibsem/$f "https://zenodo.org/records/24786597/files/$f?download=1"; done
curl -L -o data/cryoet.zip "https://zenodo.org/records/24830753/files/CryoET_Synaptic_Vesicle.zip?download=1"
curl -L -o data/placenta.zip "https://zenodo.org/records/24831145/files/dataset.zip?download=1"
unzip -q data/fibsem/data.zip -d data/fibsem
unzip -q data/cryoet.zip -d data/cryoet
unzip -q data/placenta.zip -d data/placenta
```

| Command | Data | Time |
|---|---|---|
| `uv run evidence/lamella_37.py` | Lamella, 1 GB | 30 seconds |
| `uv run evidence/volumes.py` | Vesicles and placenta, 13 GB | 10 seconds |
| `uv run evidence/retrain.py` | Lamella | Several hours on a large graphics card |

`lamella_37.json` is the one run that counts, made on 17 December after the judge was fixed. `lamella_37.py` does the same again and says whether all numbers are the same.

## Read the numbers with this in mind

**The 37 lamella images**

- **They were not untouched.** On the first day, before we set them apart, three first analyses counted on all 169 images. Nothing was set with them.
- **They show that the judge is well above luck, and not that our later versions got better.** Our first simple check of how well a mask fits the image was right in 64.5% of all 169 images and 58.3% of the other 132. So it must have been right in about 32 of these 37.
- **They are few,** from 15 series, and nine of them are one series of 16-bit images.
- **"Bad" is strict:** more than 0.4% of the pixels are wrong. None of the accepted masks had 1% wrong.
- **Sent back was mostly not needed there:** of the 6 images, 1 had a bad first mask.

**The volumes**

- **The masks of the challenge were made worse on purpose,** partly by a program. Their mistakes differ, so masks that agree are mostly right. Masks of real models can share mistakes.
- **We looked at the 7 answers several times** while we worked. One setting, how many votes are enough for placenta, was chosen with one of them in view.
- **Another measure could give another order.** Ours follows the overlap (Dice). For the distance between borders, it fits vesicles and not placenta.

**Retraining**

- **This is an experiment beside the tool.** The tool itself trains nothing. The images were chosen with the judge's checks for a single mask.
- **What was chosen:** bad masks from different scenes, `mc_diverse_1m` in [retrain.md](retrain.md). `mc_worst_1m` is the same without looking at the scene, `random` is chance, `arrival` the first ones that came, and `oracle` the truly worst ones.
- **Also with 5, 15 and 20 images** it was better than chance, by 0.5 to 0.7 points. With 3 it is not clear.
- **The truly worst images did no better than chance** with 10 images. So finding bad masks is not enough: they should also come from different scenes.
- **A smaller run before it** gave 3.4% against 4.3%, and failed one of its own checks. [Its output](https://github.com/will700/mic-hackathon/blob/dab96517f2a3a8cee67d86e7e697ed3dbd04dec8/shared/night2/out_closed_loop_lamella.md).
- **The same test on 3D data** pointed the same way and is not proven: [vesicles](https://github.com/will700/mic-hackathon/blob/dab96517f2a3a8cee67d86e7e697ed3dbd04dec8/shared/night2/out_closed_loop_synapsenet.md), [mitochondria](https://github.com/will700/mic-hackathon/blob/dab96517f2a3a8cee67d86e7e697ed3dbd04dec8/shared/night2/out_closed_loop_mitoem.md).

**What the limits were set with**

- **Lamella:** the given masks of the [other 132 images](../shared/splits/lamella_split.json), and their corrected masks.
- **Volumes:** how far the given masks agree with each other, without the published answers.
- We did not use the public record from which the lamella images come (Zenodo 21804785), which holds the answers.

## What we tried and left out

| Idea | What came out |
|---|---|
| **A small neural network** that learns which lamella mask was corrected | Clearly better on the given masks (83% against 60%), and not on masks of eight other models (73% against 79%; difference -13 to +2). [More](https://github.com/will700/mic-hackathon/blob/dab96517f2a3a8cee67d86e7e697ed3dbd04dec8/workspaces/will/judge100/README.md) |
| **Ready-made models as a second opinion** (SAM 2, micro-sam, DINOv2) | No better than simple checks on the given masks. [More](https://github.com/will700/mic-hackathon/blob/dab96517f2a3a8cee67d86e7e697ed3dbd04dec8/docs/notes/2026-12-16-day-run-ml-checks.md) |
| **A trained mix of 32 checks** | 64% on average, and 8 to 15% on a group of images it had not seen. [More](https://github.com/will700/mic-hackathon/blob/dab96517f2a3a8cee67d86e7e697ed3dbd04dec8/docs/notes/2026-12-15-lamella-signal-sweep.md) |
| **Limits for other models** | New limits for a simpler goal, at most 1% wrong pixels, did not hold on their masks either. [More](https://github.com/will700/mic-hackathon/blob/dab96517f2a3a8cee67d86e7e697ed3dbd04dec8/docs/notes/2026-12-16-day-run-ml-checks.md) |
| **Learning from a person's answers** | Masks got accepted that nobody had seen. [More](https://github.com/will700/mic-hackathon/blob/dab96517f2a3a8cee67d86e7e697ed3dbd04dec8/workspaces/yoel/design-critics/attack-learn.md) |

All experiments, 219 by the last day: [the list](https://github.com/will700/mic-hackathon/blob/dab96517f2a3a8cee67d86e7e697ed3dbd04dec8/shared/explorer/web/results/experiments.json), and the same [to read](https://seg-explorer.vercel.app).
