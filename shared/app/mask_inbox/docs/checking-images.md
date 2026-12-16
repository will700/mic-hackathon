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

You can start while the tool is still checking other images. The blue button opens the image with the biggest doubts.

## Answering a question

![One question about an outlined place in the image](question.webp)

The tool outlines a place where a mask may be wrong, and asks what is inside the outline. The place itself has no colour, so you see the image and not the mask's answer. The page never tells you which mask says what before you answer.

- **Something else** shows the other materials.
- If you cannot tell, choose **Not sure**. That is a good answer.
- You can undo each answer, and stop at any time with **Stop and see the result**.

**One answer counts for every mask.** The tool knows what each mask has at that place. So after your answers the masks are put in a new order: the one that agrees with you most often comes first.

## The corrected mask

Where a mask does not match your answer, the tool fills that place with the material you named. You see the result at once, with the changed places brighter. **Before** under the image shows the mask without the changes.

**Accept corrected mask** saves a copy with your corrections. The original file is never changed.

- **The whole place gets one material.** If a place holds two, part of it can come out wrong. Look at the result before you accept it.
- **Not sure** changes nothing.
- This works on flat images, and not on volumes yet.

## A mistake the tool missed

1. Choose **Mark a mistake it missed** beside the result.
2. Draw around the mistake: press, hold and follow its edge. Zoom in first if it is small.
3. Say what is inside.

Everything inside your line gets that material. To change or remove it, click its mark in the image. What you draw counts for every mask, like an answer.

## Deciding

![The result, with the masks in order and the ways out](result.webp)

| Button | Use it when | Next step in the result files |
|---|---|---|
| **Accept corrected mask** | It is right with your corrections | |
| **Accept mask,** or **Accept it as it came in** | The mask is good enough without changes | |
| **Retake the image** | The image is bad | `image again` |
| **Redo the masks** | The image is fine, the masks are bad | `segment again` |

Your decision always counts more than the tool's. You can also open an image that the tool accepted or sent back, and decide otherwise. If you find a mistake in a mask that the tool accepted, the image moves to **Needs you**.

A decision can be changed at any time. Everything is saved at once.

## How often it asks

One setting, at the top of the inbox. Each mode shows how many images it would ask you about.

| Mode | The tool |
|---|---|
| **Cautious** | Asks about anything it doubts |
| **Balanced** | Asks when it is not sure |
| **Lenient** | Asks only about the hardest. More mistakes can slip through |

**For lamellae, the limits behind each mode were set on masks from the models we had.** For masks from your own models they are no promise. The list **Accepted** then says so: look through some of those images before you trust the rest. The numbers: [With your own models](what-it-cannot-do.md#with-your-own-models).

A change of mode never changes your own decisions. It can move images that only the tool decided about.

## Keys

| Where | Key | Does |
|---|---|---|
| Question | `0` to `4` | The class with that number. The number stands beside each answer |
| Question | `E`, `U` | Something else, not sure |
| Result | `C` | Check the places |
| Result | `A` | Accept the mask, corrected if you changed something |
| Result | `D` | Draw around a mistake. `Esc` stops |
| Result | `I`, `M` | Retake the image, redo the masks |
| Image | `+`, `-` | Zoom. Drag to move |
| Volume | `←`, `→` | One slice back or on |

## Saving your results

They are on disk already, in your results folder. **Export** at the top of the inbox saves a copy to your downloads. See [Reading the results](reading-the-results.md).
