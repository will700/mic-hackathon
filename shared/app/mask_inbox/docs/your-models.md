# Where your models go wrong

For the person who builds the models. This page says what each model gets wrong, and which images to correct and retrain on first.

Open it from the inbox: click **Where your models go wrong**, under the number of images. For each model you see:

- **Its main mistake,** for example "model_3 marks Vacuum where the others say Lamella", and in how many images. If many of them show the same few scenes, it says so: that is a problem with those samples more than with the model.
- **Dark or bright parts,** but only if most of a mistake is there.
- **Up to five images to correct first,** with that model's mistakes in red. Click one to open it with this model's mask.

There is only one image of each scene in the list, as images that look alike teach a model the same. "and 4 like it" says how many more there are. Point at it to see their names.

## Save the list

**Save this list** gives you `correct-first.csv`, one row for each image and model:

| Column | Meaning |
|---|---|
| `model` | The folder name of the model |
| `order` | 1 is the image to correct first for this model |
| `case` | The image |
| `why` | The biggest mistake of this model in this image |
| `compared_with` | `the other masks` or `your answers` |
| `images_like_it` | Other images of the same scene where this model also has mistakes |

## When you can use it

- **The images are flat,** there are 10 or more, and the masks are in [one folder for each model](your-folder.md).
- **With three models or more,** a model counts as wrong where all the others agree and it differs.
- **With two models,** nobody can tell which one is wrong. Answer questions in five images or more, and the page goes by your answers.

Your answers and the spots you draw always count more than the other masks.

## How far to trust it

We compared the page with masks that a person had corrected: 132 lamella images, three models. The page did not see those masks.

- **The main mistake** was the right one for all three models.
- **The images to correct first** were good picks: 14 of the 15 were among the fifth where that model is truly worst.
- **Which model has the most mistakes** was right too.
- **It sees only part of the mistakes.** Where all models are wrong in the same way, there is nothing to compare. For the best model, it found less than half of what was wrong.
- **It does not say which model had the best mask most often.** We tried, and it named the right one in fewer than half of the images.

These are the images we built the page on, so expect it to do a little worse on yours. It was not tested on other objects, or on whether a model gets better after retraining on the list.
