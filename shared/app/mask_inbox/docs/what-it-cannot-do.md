# What it cannot do

Read this before you trust an Accept. The limits, what we measured, and who can see your data.

## It does not know the right answer

The tool looks for signs that a mask is wrong. A wrong mask can look fine to it, above all when every model makes the same mistake.

**An Accept means** the mask passed the limit of the chosen mode, and the tool found no reason to ask you.

**An Accept does not mean:**

- that the mask is correct in every pixel
- that a person has looked at it, unless `decided_by` says `person`
- that the image is good enough for your question
- that the model will do well on your next images

## How good it is

On the images and masks of the hackathon, for which the right answer is known, in **Balanced** mode:

[How good the judge is](https://github.com/will700/mic-hackathon/tree/main/shared/app/mask_inbox/judge): the tool shows the numbers here, from the file `card.json` of the judge.

**Expect it to do worse on your images:**

- **The tests are small,** above all for volumes. The limits for lamellae were set on these same images.
- **Masks from your own models are harder,** for lamellae and for vesicles. See [the next section](what-it-cannot-do.md#with-your-own-models).
- **If all models make the same mistake, the tool cannot see it.**
- **The size of a pixel matters.** It was tested on lamella images about 1,500 pixels wide. On smaller ones it can settle an image differently, or put another mask first.

Try it on images for which you know the answer before you rely on it.

## With your own models

We set the limits for an Accept on the masks we were given. Then we tried masks from models we trained ourselves.

[The judge with other models](https://github.com/will700/mic-hackathon/tree/main/shared/app/mask_inbox/judge): the tool shows the numbers here, from the same file.

- **Bad is meant strictly for lamellae.** A mask counts as bad when it is worse than three quarters of the given masks. For volumes, a mask counts as bad when it overlaps too little with what the given masks agree on.
- **Other limits did not help.** We set new ones for a simpler goal, at most 1% of the pixels wrong. They did not hold on masks from our own models either.

So with your own models, look through some accepted images before you trust the rest.

## When you accept several at once

The screen with [images that look the same](checking-images.md#images-that-look-the-same), tried with one mask for each lamella image:

| | Looking at each image by itself | With this screen |
|---|---|---|
| **Images you check one by one** | 100 in 100 | 54 to 58 in 100 |
| **Bad masks among all you accept** | 4 in 100 | 5 in 100. Up to 9 for some sets of images |

- **The person was simulated.** They saw 7 of 10 bad masks on this screen. If you spot fewer, more bad masks get through, reaching up to 11 in 100 when spotting 5 of 10.
- **This used one dataset.** The test covered 132 lamella images from 42 scenes across 11 models one at a time, showing all images of a scene together rather than five at a time.
- **Some cases remain unmeasured.** We did not test other objects, two or more masks per image, real users, or the current judge version. The scores came from an earlier version.

## When it says that images get worse

We tried [this message](checking-images.md#when-the-images-get-worse) on scores of real masks, in streams with and without a drop:

| | Lamella | Vesicles in nerve cells |
|---|---|---|
| **False alarm in a steady stream** | 8 in 100 | 2 in 100 |
| **Finds a drop that lasts** | 80 in 100 | 73 in 100 |
| **Finds eight bad images in a row** | 72 in 100 | 82 in 100 |

It never comes for `--object vesicle` or `placenta`, as a single mask of those has no score. It takes 5 to 14 images to notice. No message does not mean that all is well. No real lab has tried it, and the scores came from an earlier judge.

## One or two masks

The tool compares masks, so it needs three or more. With one or two it accepts nothing. For lamellae, vesicles and placenta it then shows no error map, and asks about no places.

- **Lamellae.** Single and paired masks still receive an order. On the 132 hackathon images scored one mask at a time, the judge separated the worst quarter of masks at 0.90 AUC, where 0.5 is chance and 1 is perfect. Across pairs of two masks, it ranked the better mask first in 80 of 100 pairs.
- **Vesicles and placenta.** One or two masks receive no order because every single-mask check we tested performed near chance.

We also tried small neural networks that draw a mask of their own to compare with. They helped for volumes. We left them out, so that the tool runs on any computer and fetches nothing.

## Another object

For an [object that is not a lamella, vesicle or placenta](your-folder.md#another-object), a person decides about every image. This is how well an earlier judge, v5, found the worst quarter of the masks there. 0.5 is luck and 1 is perfect:

| | One mask | All 8 or 10 masks |
|---|---|---|
| **Vesicles in nerve cells,** 55 volumes | 0.91 | 0.97 |
| **Mitochondria,** 21 volumes | 0.75 | 0.83 |
| **Cell nuclei,** 120 flat images | 0.86 | 0.88 |

- **With three or more masks,** the order says how well each mask agrees with the others.
- **With one or two masks,** it checks for disconnected fragments and for mask borders that lack an image edge. It misses a clean mask drawn in the wrong place, performing near chance on the hackathon volumes.

## What it leaves to other tools

- **Fine drawing on masks.** It can [fill a place with another material](checking-images.md#the-corrected-mask). There is no brush, and volumes cannot be corrected.
- **Making masks,** or choosing a model for you.
- **Saying why an image failed.** It cannot tell whether the image or the masks are to blame.
- **Other file types.** It reads [TIFF, MRC and PNG](your-folder.md#file-types). For OME-Zarr, save each image as one file first.

## One person at a time

There are no accounts, and the files say `person`, not who. Two windows on the same results work, but the tool is not made for a team.

## A judge that hangs

A judge has no time limit. After a minute without news, the page and the terminal name the image it is on. Stop the tool. It goes on from there next time.

## Who can see what

- **Your images and masks** stay on your computer. The tool sends them nowhere.
- **Nothing is downloaded.** After the install, the tool works without the internet.
- **The page** opens only on the same computer, or [through SSH](on-a-lab-computer.md#open-the-page-from-your-desk). Everyone who is logged in there while the tool runs can see it, decide, and change the lab's address.
- **Decisions leave the computer only if you ask for it,** [with `--notify` or on the page "Connect your lab"](receiving-decisions.md). A message holds the image's name and the decision, and no picture.
- **Other computers can send images only after you let them in,** on the page "Connect your lab" or with [`--listen`](sending-images.md#from-another-computer) and a password. They see no picture and no page.
- **The connection to that second address is not encrypted.** [Tailscale or an HTTPS server](sending-images.md#from-somewhere-else) solves that.
- **The address after `--notify`** is visible to other users of the same computer, in the list of running programs. To avoid this, set it on the page, or in `GROUNDED_NOTIFY`.

## What differs between computers

Everything else works the same on a Mac, Windows and Linux, with the same scores for the sample.

- **Windows and Excel.** An open CSV file in Excel does not update until you close it, though your answers are still saved.
- **Windows path limits.** Keep your folder path under about 200 characters so the tool can save files.
- **Linux without a desktop.** Without a graphical desktop or Tk support, **Choose a folder** cannot open a file dialog, so type the path directly.
- **Non-UTF-8 filenames on Linux.** The tool skips those files and lists them in the inbox.
- **Python 3.15.** A required dependency does not support Python 3.15 yet, so `uv` selects an older Python version automatically.

## Without a mouse or without seeing the image

- **Drawing needs a mouse, a pen or a finger.** Everything else works with the keyboard.
- **The questions are about pictures.** A screen reader says which material each picture has inside the corners, but nobody can judge the image from that. Never tried with a real screen reader.

## Never tested

- By a person, all day, on Windows or Linux. Automatic checks install it there, open it in a real browser, answer a question and stop it.
- The window of **Choose a folder** on a Linux desktop, Windows on an ARM processor, and Linux other than Ubuntu.
- Folders on a network drive.
- A judge that uses the graphics card.
- Running for days without a stop, or behind a real HTTPS server.
- On a phone, two fingers to zoom do not work.
