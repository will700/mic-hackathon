# Checking images

Try this on the sample first: `maskcheck demo`. **Take the tour**, at the top, takes you through one image.

> The images and masks in these pictures are from [Zenodo 24786597](https://doi.org/10.5281/zenodo.24786597), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), made smaller.

## The inbox

![The inbox, with three lists and one row for each image](inbox.webp)

Every image is in one of three lists.

| List | Means | In the result files |
|---|---|---|
| **Needs you** | The tool is not sure, or a file could not be read | `review` |
| **Accepted** | The best mask is used | `accept` |
| **Sent back** | The image or its masks must be made again | `reject` |

You can start while the tool is still checking other images. The blue button opens the one to look at next.

### What comes next

**The worst image comes first,** out of all that wait at that moment. So a bad new image does not wait behind older good ones. A few words beside its name say why it is the next one:

| It says | Meaning |
|---|---|
| **Looks worst,** or **Lowest score** | With one mask for each image: its mask looks worse than all others that wait |
| **Biggest doubts** | With more masks: it has the largest places where the other masks disagree |
| **Waited longest** | Every fifth image is the one that has waited longest, so none waits for ever |
| **3 more like it** | Three other images that wait show the same scene |

If new images come in while you look at the list, nothing moves. A line says how many there are, and **Update the list** puts them in their places.

## The error map

![The result of one image: the error map, and what is wrong in words](result.webp)

**Error map** under the image shows where the best mask is likely wrong. Thin grey lines are the borders of the mask. Red is the only colour here. The materials are one click away, under **Mask**.

| You see | Means |
|---|---|
| Filled red with a white outline and a number | Likely wrong: most of the other masks say something else there |
| Red stripes | Less clear: only some of the others disagree |

The list beside the image says what is wrong: "It says Lamella, both others Background." Point at a line to light up its place, or click it to go there. With one or two masks there is too little to compare with, so the tool shows the largest doubts.

## Answering a question

![The same place twice, as A and as B, with the buttons beside them](question.webp)

**Which one fits the image better, A or B?** You see one place twice, with the same view. One is the mask under review, the other is what the other masks have there. The page does not say which is which, and the order is random. The two differ only between the white corners.

- Zoom or drag in one, and the other follows. Hold **Hold to see the plain image**, or the key `P`, to see the image without any colour.
- **Neither, name the material** lets you choose from all materials. **A mix** is for a place that holds more than one.
- **Draw it myself** is for when you want the edge somewhere else. Draw around the part, say what is inside, and the questions go on.
- If you cannot tell, choose **Not sure**. That is a good answer. The place then stays open, and the blue button of the result takes you back to it.
- You can undo each answer, and stop at any time with **Stop and see the result**.

**Sometimes it asks "What is inside the outline?" instead:** with one or two masks, and where the other masks do not agree on one answer. Then you see the plain image, and the buttons are the materials that the masks have there.

In a volume, both pictures show the same slice, and the bar under them moves through the slices.

**It asks about the clear places only,** the ones where most of the other masks disagree. The less clear ones wait behind a button. If no place is clear, the heading says **No clear mistake**, and the blue button takes you to the less clear ones. If there are none at all, look for yourself: all masks can share a mistake.

**One answer counts for every mask.** The tool knows what each mask has at that place. So after your answers the masks are put in a new order: the one that agrees with you most often comes first.

## The corrected mask

Where a mask does not match your answer, the tool fills that place with what you chose. You see the result at once, with the changed places brighter and marked with a pencil. **Put back** undoes one change. **Before** under the image shows the mask without the changes.

**Accept with my corrections** saves a copy with your corrections. The original file is never changed.

- **The whole place gets one material.** If it holds two, choose **A mix**. That changes nothing.
- **Not sure** changes nothing either.
- This works on flat images, and not on volumes yet.

## A mistake the tool missed

1. Choose **Mark a mistake it missed** beside the result, after the questions.
2. Draw around the mistake: press, hold and follow its edge. Zoom in first if it is small.
3. Say what is inside.

Everything inside your line gets that material. To change or remove it, click its mark in the image. What you draw counts for every mask, like an answer.

## Deciding

| Button | Use it when | Next step in the result files |
|---|---|---|
| **Accept with my corrections** | It is right with your corrections | |
| **Accept mask,** or **Accept without my corrections** | The mask is good enough without changes | |
| **Retake the image** | The image is bad | `image again` |
| **Redo the masks** | The image is fine, the masks are bad | `segment again` |

Your decision always counts more than the tool's. You can also open an image that the tool accepted or sent back, and decide otherwise. If you find a mistake in a mask that the tool accepted, the image moves to **Needs you**.

**After a decision your answers are locked,** so that what you accepted is what you see. **Undo my decision** stays on every such image, and opens them again. Everything is saved at once.

The lists **Accepted** and **Sent back** start with the images the tool was least sure about, and the arrows at the top take you through them.

### When the images get worse

While your lab sends images, the inbox can say **New images look worse**. Perhaps the microscope lost its focus. Once closed, it only comes back for a new drop.

It needs one mask for each image, and ten images before the drop. [How often it is right](what-it-cannot-do.md#when-it-says-that-images-get-worse).

## Images that look the same

Many images can show the same place, for example in a milling series. When you accept one, the others of the same scene open on one screen.

![Six images of one series side by side. Five of them have a tick](same.webp)

1. Look at each mask. Click an image to see it large, and hold `P` to see all of them without their masks.
2. Untick what looks wrong. It stays under **Needs you**, and you check it like any other image.
3. Press the blue button. It says how many masks you accept, and waits until all images are on the screen.

**Not now** (`N`) takes you on to the next image. The tool does not open this screen again for the same scene. Until your next decision, the inbox still has a link to it.

- **Nothing is accepted that was not on your screen.** At most five come at once, then the next ones.
- **Each one is your decision.** You can undo it like any other. The result files name the image that led to it.
- **A bad answer never spreads.** The screen only comes after you accept the mask the tool put first, without corrections. Images you have begun with are not in it.
- **Look properly.** In our test this halved the work, but only if a person sees most of the bad masks: [What we measured](what-it-cannot-do.md#when-you-accept-several-at-once).

Not for volumes, as one slice does not show the whole mask.

## How often it asks

One setting, at the top of the inbox. Each mode shows how many images it would ask you about.

| Mode | The tool |
|---|---|
| **Cautious** | Asks about anything it doubts |
| **Balanced** | Asks when it is not sure |
| **Lenient** | Asks only about the hardest. More mistakes can slip through |

**For lamellae and vesicles, the limits behind each mode were set on masks from the models we had.** For masks from your own models they are no promise. The list **Accepted** then says so: look through some of those images before you trust the rest. The numbers: [With your own models](what-it-cannot-do.md#with-your-own-models).

**For volumes with three or more masks, the three modes give the same result,** as the tool has only one limit there. If that is so for all images of your folder, the menu says it.

A change of mode never changes your own decisions. It can move images that only the tool decided about.

## Keys

| Where | Key | Does |
|---|---|---|
| Question | `A`, `B` | That one fits better |
| Question | `P` | Hold it to see the plain image |
| Question | `E`, `D`, `U` | Neither and name the material, draw it, not sure |
| "What is inside" | `0` to `4` | The class with that number. The number stands beside each answer |
| "What is inside" | `E`, `X`, `U` | Something else or back, a mix, not sure |
| Result | `C` | Check the places, or look at an open one again |
| Result | `Y` | Accept the mask, corrected if you changed something |
| Result | `D` | Draw around a mistake. `Esc` stops |
| Result | `I`, `M` | Retake the image, redo the masks |
| Image | `+`, `-` | Zoom |
| Image, zoomed in | `←`, `→`, `↑`, `↓` | Move it. Dragging does the same |
| Images that look the same | `P`, `N` | Hold it to see the plain images, not now. No key accepts them |
| Volume | `←`, `→` | One slice back or on. With `Shift`, the arrows move the image |

## Saving your results

They are on disk already, in your results folder. **Export** at the top of the inbox saves a copy to your downloads. See [Reading the results](reading-the-results.md).
