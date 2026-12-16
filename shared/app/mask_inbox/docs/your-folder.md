# Your folder

The tool reads a folder with images and masks. It never changes those files.

## The layout

```text
my-images/
  images/
    grid1.tif
    grid2.tif
  masks/
    model_1/
      grid1.tif
      grid2.tif
    model_2/
      grid1.tif
```

- **`images`** holds the microscope images.
- **`masks`** holds one folder for each model. Three or more models are best: [with one or two](your-folder.md#one-or-two-masks), a person has to decide about nearly every image. The folder names are yours, and the page shows them.
- **A mask has the same file name as its image.** `grid1.tif` and `grid1.tiff` also match.
- **An image may have fewer masks than the others,** like `grid2` here.

The file name without `.tif` is the name of the image. The result files call it the **case**: one image together with its masks.

## The files

| | Image | Mask |
|---|---|---|
| File type | TIFF (`.tif` or `.tiff`) | TIFF |
| Size | One flat image, or one volume | The same as its image |
| Content | One grey value for each pixel. Whole or decimal numbers | One class number for each pixel |

Compressed TIFF files are fine.

## Class numbers

You say once for the whole folder what is in the images. That sets what the numbers in the masks mean.

| Object | What the numbers mean |
|---|---|
| Lamella, `--object lamella` | 0 background, 1 platinum, 2 lamella, 3 crack, 4 vacuum |
| Vesicles, `--object vesicle` | 0 background, 1 vesicle |
| Placenta, `--object placenta` | 0 background, 1 tissue |

> **If your numbers mean something else, change them first.** The tool cannot notice that two numbers are swapped. [Look at them](your-folder.md#check-it-before-you-start) before you start.

For vesicles and placenta, every number above 0 counts as 1. So a mask with 0 and 255 works, and so does one that gives each vesicle its own number.

The tool knows only these three kinds of object.

## One or two masks

The tool finds mistakes by comparing the masks of an image with each other. With one or two masks it cannot say how good they are, so it asks you.

**Volumes:** the tool can draw a mask of its own to compare with. Then it accepts some images with one or two masks by itself. This needs a larger install:

```text
uv tool install "maskcheck[models] @ git+https://github.com/will700/mic-hackathon#subdirectory=shared/app"
```

The first time it is needed, the tool fetches a file of 30 MB from GitHub and keeps it. If that does not work, it goes on without it, and asks you as before.

For a computer without internet, get the files yourself from [the release](https://github.com/will700/mic-hackathon/releases/tag/judge-weights), and put the name of their folder in the environment variable `MASKCHECK_MODELS`.

On Windows, the second line is `$env:MASKCHECK_MODELS = "$PWD\maskcheck-models"`.

**Lamellae:** the same file gives better places to check. The decision stays with you.

## If your masks look different

This changes one mask into what the tool needs: another file type, other numbers, or probabilities. Adapt the names and the numbers, and run it with `uv run --with numpy --with pillow --with tifffile convert.py`.

```python convert.py
import numpy as np, tifffile
from PIL import Image

mask = np.array(Image.open("from-my-program.png"))  # a PNG. For a TIFF: tifffile.imread("...")
numbers = {0: 0, 10: 2, 20: 1}                      # yours: ours. Here 10 was the lamella and 20 the platinum

new = np.zeros(mask.shape, np.uint8)
for yours, ours in numbers.items():
    new[mask == yours] = ours
# For probabilities, use this instead of the loop: new = (mask >= 0.5).astype(np.uint8)
tifffile.imwrite("my-images/masks/model_1/grid1.tif", new)  # the same name as the image
```

## Check it before you start

This says whether every image found its masks and whether the tool can read them all. It judges nothing:

```sh
maskcheck check-folder my-images --object lamella --picture check.png
```

Then open `check.png`. It shows some of your images with each class in its own colour. **If a colour lies on the wrong thing, your numbers mean something else.** No program can find that out for you.

## What goes wrong, and what happens

An image that cannot be judged is never accepted. It waits under **Needs you** with the reason. Correct the file and run the tool again.

| What is wrong | What the tool says |
|---|---|
| No mask has the image's name | There is no mask for this image. |
| The file is damaged, or not a TIFF | The image could not be read. It may be damaged, or not a TIFF file. |
| A colour image, or several channels | The image is in colour or has several channels. The tool needs one grey image. |
| Every pixel is the same | The image is blank. Every pixel has the same value. |
| The mask has another size | The mask from model_1 is 80 x 50 and the image is 80 x 60. |
| The mask holds probabilities such as 0.3 | The mask from model_1 does not hold whole class numbers. |
| A number the object does not have | The mask from model_1 uses class number 8. This kind of object has classes 0 to 4. |
| Nothing is marked | The mask from model_1 is empty. Nothing is marked in it. |

If one of several masks is bad, the others are still judged. But a person decides about that image.

Files that are not TIFF, and masks without an image, are left out. The inbox says how many, and names some of them.

## Where results go

Into `results` inside your folder. To choose another place, open "Results are saved in the folder itself" on the start page, or use `--results`:

```sh
maskcheck run my-images --object lamella --results elsewhere
```

One results folder belongs to one folder of images.

## New and changed files

- **Run again:** the tool judges only what is new or changed.
- **You changed a file after you decided about its image:** the image comes back to you, with the reason. After "Retake the image" or "Redo the masks", the new files are judged like a new image.
- **A mask you turned down is never accepted by the tool,** also when you add others beside it.
- **A new image needs new masks.** If you replace an image and not its masks, the image goes to a person.
- **Judge images as they arrive:** add `--watch` to `maskcheck run`. The tool waits until a new image's files have stopped changing. If the image has fewer masks than there are models, it waits half a minute for the rest.

## Big volumes

A volume of 512 × 512 × 512 pixels with 10 masks needs about 5 GB of memory, and takes about a minute. If a volume is too big for the computer, the tool says so and does not start on it. Big volumes are judged one at a time.

The page shows a small copy: flat images up to 768 pixels wide, volumes up to 64 slices of 256 pixels. The judge gets the full size.

## The three data sets of the hackathon

You can open these as they were downloaded. The tool knows their layout.

| Data | Folder to open holds | Works |
|---|---|---|
| Lamella | `data.csv` and `key.csv` | Only inside our repository, as some images are kept for a final check. The masks that a person corrected are left out |
| Vesicles | `image` and `segmentations` | Anywhere |
| Placenta | `image` and `segmentations` | Anywhere |
