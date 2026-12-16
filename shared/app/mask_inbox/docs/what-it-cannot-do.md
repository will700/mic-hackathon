# What it cannot do

Read this before you trust an Accept.

## It does not know the right answer

The tool never sees a correct mask. It looks for signs that a mask is wrong. So a mask can look fine to the tool and still be wrong, above all when every model makes the same mistake.

**An Accept means:** this mask passed the limit of the chosen mode, and the tool found no reason to ask you.

**An Accept does not mean:**

- that the mask is correct in every pixel
- that a person has looked at it, unless `decided_by` says `person`
- that the image is good enough for your question
- that the model will do well on your next images

## How good it is

Measured on the images and masks of the hackathon, for which the right answer is known. The mode was **Balanced**.

| | Lamella, 3 masks each | Vesicles, 8 masks each | Placenta, 10 masks each |
|---|---|---|---|
| **Tested on** | 132 images | 5 volumes | 2 volumes |
| **Accepted without a person** | 63% of the images | All 5 | Both |
| **Bad masks among those** | About 4 in 100 | None | None |
| **Order of the masks,** 0 is luck and 1 is perfect | See below | 0.89 | 0.93 |

For lamellae, a mask counts as bad if it is worse than three quarters of the masks we had. That is strict: more than 0.4% of its pixels are wrong. For the order, we added a mask that a person had corrected to the three. The tool put that one first in 66% of the images. With luck it would be 25%.

**Expect it to do worse on your images,** for these reasons:

- **The tests are small,** above all for volumes. The limits for lamellae were set on these same images.
- **Masks from your own models are harder,** for lamellae and for vesicles. See [With your own models](what-it-cannot-do.md#with-your-own-models).
- **If all models make the same mistake, the tool cannot see it.** With three or more masks, it trusts what they agree on.
- **The size of a pixel matters.** It was tested on lamella images about 1,500 pixels wide. On the same images at half the size it settled 9 of 132 differently, and often put another mask first.
- **16-bit lamella images:** of four masks, it found the best one in 1 of 3 images. With luck it would be 1 of 4.

Try it on some images for which you know the answer before you rely on it.

## With your own models

The limits for an Accept were set on the masks we were given. We then tried the tool on masks from other models, which we trained ourselves. For lamellae and vesicles, **the limits did not hold.**

For lamellae, in Balanced mode, with three masks for each image:

| Lamella | On the masks we were given | On masks from our own models |
|---|---|---|
| **Accepted without a person** | 63 in 100 images | 11 in 100 |
| **Bad masks among those** | 4 in 100 | 45 in 100 |

- **Bad is meant strictly here:** a mask worse than three quarters of the ones we were given. None of the accepted masks had more than 1% of its pixels wrong.
- **Other limits did not help.** We set new ones for a simpler goal: at most 1% of the pixels wrong. On the given masks, 3 in 100 of the accepted ones missed that goal. On masks from our own models it was 26 to 43 in 100.

For vesicles, in Balanced mode, on masks from eleven models of our own:

| Vesicles | Accepted without a person | Bad masks among those |
|---|---|---|
| **One or two masks** | 83 to 94 in 100 | 36 to 39 in 100 |
| **Three or more masks,** all from our own models | 80 to 100 in 100 | 21 to 25 in 100 |

Bad means here that a mask overlaps with what the given masks agree on by less than 0.80. On the 47 volumes we were given, the tool accepted all. We know the answer for 5 of them, and there every accepted mask was good.

So with your own models, look through some accepted images before you trust the rest. The list **Accepted** reminds you. For placenta volumes the limits did hold: of the accepted masks, at most 7 in 100 were bad.

## When you accept several at once

After you accept an image, you can accept [others that look the same](checking-images.md#images-that-look-the-same) on one screen. We tried that with one mask for each lamella image:

| | Looking at each image by itself | With this screen |
|---|---|---|
| **Images you check one by one** | 100 in 100 | 54 to 58 in 100 |
| **Bad masks among all you accept** | 4 in 100 | 5 in 100. Up to 9 for some sets of images |

- **The person was simulated.** They saw 7 of 10 bad masks on this screen. If you see fewer, more bad ones get through: at 5 of 10 it was up to 11 in 100.
- **It was one set of images:** 132 lamella images of 42 scenes, with the masks of three models we were given and eight of our own, one model at a time. All images of a scene came at once, and not five at a time.
- **Not measured:** other objects, two or more masks for each image, and real people.

## When it says that images get worse

We tried [this message](checking-images.md#when-the-images-get-worse) on scores of real masks, in streams with and without a drop:

| | Lamella | Vesicles | Vesicles in nerve cells |
|---|---|---|---|
| **False alarm in a steady stream** | 8 in 100 | 2 in 100 | 2 in 100 |
| **Finds a drop that lasts** | 80 in 100 | 50 in 100 | 73 in 100 |
| **Finds eight bad images in a row** | 72 in 100 | 67 in 100 | 82 in 100 |

It takes 5 to 14 images to notice. No message does not mean that all is well. No real lab has tried it.

## One or two masks

The tool works by comparing masks, so it needs three or more. With one or two it asks you about the image, and marks places that look odd. For volumes, an extra file lets it accept some by itself: [One or two masks](your-folder.md#one-or-two-masks).

## Another object

For an [object that is not a lamella, vesicle or placenta](your-folder.md#another-object), a person decides about every image. The tool only puts the masks in order and marks places.

This is how well it finds the worst quarter of the masks, on objects it was not made for. 0.5 is luck and 1 is perfect:

| | One mask | All 8 or 10 masks |
|---|---|---|
| **Vesicles in nerve cells,** 55 volumes | 0.91 | 0.97 |
| **Mitochondria,** 21 volumes | 0.75 | 0.83 |
| **Cell nuclei,** 120 flat images | 0.86 | 0.88 |

- **With three or more masks,** the order says how well each mask agrees with the others. If most of them make the same mistake, the tool cannot see it.
- **With one or two masks,** it looks for loose pieces, and for borders where the image has no edge. It misses a mask that is wrong but clean: on the volumes of the hackathon it was no better than luck there.

## What it leaves to other tools

- **Fine drawing on masks.** It can [fill a place with another material](checking-images.md#the-corrected-mask). There is no brush, and volumes cannot be corrected.
- **Making masks,** or choosing a model for you.
- **Saying why an image failed.** When the tool sends an image back, it cannot tell whether the image or the masks are to blame.
- **Other file types.** It reads [TIFF, MRC and PNG](your-folder.md#file-types). For OME-Zarr, save each image as one file first.

## One person at a time

There are no accounts. The files say `person`, and not who. Two windows on the same results work, and the second one to decide about an image is told so. But it is not made for a team.

## A judge that hangs

There is no time limit for a judge. After a minute without news, or longer if your images are slow, the page and the terminal name the image it is on. Stop the tool. It continues from there next time.

## Who can see what

- **Your images and masks** stay on your computer. The tool sends them nowhere.
- **One download:** with the extra `models` installed, the tool fetches a model file from GitHub, once. Nothing about your images is sent.
- **The page** can only be opened on the same computer, or [through SSH](on-a-lab-computer.md#open-the-page-from-your-desk) by someone who can sign in there. Everyone who is logged in to that computer while the tool runs can see it, decide, and change the lab's address.
- **Decisions leave the computer only if you ask for it,** with [`--notify` or on the page "Connect your lab"](receiving-decisions.md). The message holds the image's name and the decision, and no picture.
- **Other computers can send images only after you let them in,** on the page "Connect your lab" or with [`--listen`](sending-images.md#from-another-computer) and a password. They can send images and hear decisions, and see no picture and no page.
- **The connection to that second address is not encrypted.** [Tailscale or an HTTPS server](sending-images.md#from-somewhere-else) solves that.
- **The address you give to `--notify`** is visible to other users of the same computer, in the list of running programs. The page and the files show only its start. To avoid this, set it on the page "Connect your lab", or in the environment variable `MASKCHECK_NOTIFY`.

## What differs between computers

Everything else works the same on a Mac, Windows and Linux. The scores of the sample in these pages came out the same on all three.

- **Windows, a table open in Excel:** it is not updated until you close it there. Your answers are saved all the same, and the page says so.
- **Windows, long paths:** keep the path of your folder under about 200 characters. Beyond that, Windows does not let the tool save files.
- **Linux without a desktop,** or with a Python that has no Tk: **Choose a folder** cannot open a window. Paste the path of the folder.
- **Linux, names that are not UTF-8 text,** for example from an old disk: such files are left out, and the inbox names them.
- **Python 3.15** is too new for a package the tool needs. `uv` takes another version by itself.

## Without a mouse or without seeing the image

- **Drawing needs a mouse, a pen or a finger.** Everything else works with the keyboard. If a mistake has to be drawn, send the image back, or let someone else draw it.
- **The questions are about pictures.** A screen reader says which material each picture has inside the corners, but nobody can judge the image from that. It was never tried with a real screen reader.

## Never tested

- By a person, all day, on Windows or Linux. It was built on a Mac. On Windows (Server 2025) and Ubuntu, automatic checks install it, open it in a real browser, answer a question and stop it.
- The window of **Choose a folder** on a Linux desktop, Windows on an ARM processor, and Linux other than Ubuntu.
- Folders on a network drive.
- A judge that uses the graphics card.
- Running for days without a stop, or behind a real HTTPS server.
- Two fingers to zoom, on a phone. It does not work there.
