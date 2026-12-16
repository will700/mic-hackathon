# Reading the results

The results folder is called `results`, inside the folder you opened. **The masks to use are in `results/approved`.** Everything else there says how the tool and you got to them.

| File | Holds |
|---|---|
| `approved/` | One mask for each accepted image, [ready to use](reading-the-results.md#the-approved-masks) |
| `error-maps/` | Where each mask may be wrong, as files and tables. [Only if you ask for them](reading-the-results.md#error-maps) |
| `pictures/` | Each image with its mask in colour. [Only if you ask for them](reading-the-results.md#pictures-to-look-at) |
| `decisions.csv` | One row for each image: what was decided, and which mask to use |
| `scores.csv` | One row for each mask: rank, score and reasons |
| `answers.jsonl` | Everything a person answered and decided, with the time. Never delete it: it is the only copy |
| `run.json` | Everything the page shows, for programs |
| `seen.jsonl` | Which image each mask came with. Do not delete it: the tool needs it to notice old masks on a new image |
| `corrected/` | Copies of accepted masks [with a person's corrections](checking-images.md#the-corrected-mask) |
| `cases/` | Small pictures and one file for each image, for the page |
| `messages.jsonl` | Only in a lab: every [message](receiving-decisions.md) for it, and which ones arrived |

The result files call an image a **case**: one image together with its masks.

The examples on this page come from the sample. To follow along:

```sh
maskcheck sample my-images
maskcheck run my-images --object lamella
```

## The approved masks

`results/approved` holds exactly one mask for each accepted image. It has the name of the image, so `images/img_0159.tif` becomes `approved/img_0159.tif`. An MRC or PNG mask keeps its own ending. If a person corrected the mask, it is the corrected one. Give this folder to your next program.

- **It follows every decision.** Accept a mask, and it is there a moment later. Take that back, and it is gone.
- **`NOT-COMPLETE.txt`** is there for as long as an image waits for a person, is not judged yet, or a mask could not be copied. It says which. When it is gone, every image has an outcome. Images that were sent back are never in this folder.
- **`approved.csv`** says where each mask comes from.

```csv my-images/results/approved/approved.csv
file,case,source,accepted_by,corrected
img_0159.tif,img_0159,model_1,tool,False
```

| Column | Meaning |
|---|---|
| `file` | The mask in this folder |
| `case` | The image's file name without its ending |
| `source` | The folder name of the model that drew it |
| `accepted_by` | `tool` or `person` |
| `corrected` | `True` if a person corrected it |

The files are copies, so your own masks stay as they are, whatever a program does here. If a file in this folder was changed, the tool moves the changed one to `results/not-approved` and puts the accepted mask back. It looks when it starts, when you open or save the folder, and about every half minute while the page is open.

If you changed your own files since the last run, run the tool again first. It then checks which decisions still hold.

## Error maps

The error map that the page shows can be saved as files, to measure with or to open in another program. On the page, click **Export** and then **Error maps**. In the terminal:

```sh
maskcheck run my-images --error-maps best
```

It does not judge anything again. In `results/error-maps` you find the same doubt in three forms:

| Form | Use it to | File |
|---|---|---|
| **Places** | Read what may be wrong, in a spreadsheet | `places.csv`, for all images together |
| **Pixels** | Work with positions and values | `img_0022.csv.gz`, one for each image |
| **TIFF** | Open it in Fiji or napari, or compare it with a mask | `img_0022.tif`, with the size of the image |

`error-maps.csv` says which file is about which image and mask.

**The doubt goes from 0 to 1, and high is bad.** 1 is most likely wrong. The tool marks a pixel only from 0.5 on, so nothing lies between 0 and 0.5. The number puts pixels in order. It is not a chance in percent.

### Places

One line for each place, with the number it has on the page:

```csv my-images/results/error-maps/places.csv
case,mask,source,place,slice,x0,y0,x1,y1,size,value,mask_says,others_say
img_0022,2,model_2,1,1,352,346,441,372,1022,0.98,Lamella,Platinum
```

`x0` to `y1` is the box around the place, in pixels of the original image. `size` is its area in pixels, and `value` the mean doubt in it. `others_say` is empty if the other masks do not agree. A place you have already looked at is left out: your answers are under [What a person answered](reading-the-results.md#what-a-person-answered).

### Pixels

One line for each pixel in doubt, and none for the others. The files are compressed. Python, R and many other programs read them as they are:

```text
case,source,slice,y,x,value
img_0022,model_2,1,0,498,1.00
```

`x` and `y` count from 0, and slices from 1, as on the page. For a volume there is one line for each small block of the map, with the first pixel of that block, as the map holds nothing finer.

### TIFF

0 is no doubt, and 130 to 255 is doubt: the value from 0 to 1, times 255. This opens one. Run it with `uv run --with tifffile --with imagecodecs map.py`:

```python map.py
import tifffile

doubt = tifffile.imread("my-images/results/error-maps/img_0022.tif") / 255  # from 0 to 1, and high is bad
print(doubt.shape, f"{(doubt > 0).mean():.1%} of the pixels are in doubt")
```

### Good to know

- **Which mask?** The accepted one, so that the map belongs to the file in `approved`. If none is accepted, the one ranked first.
- **All masks:** `--error-maps all` also saves one for every mask, in a folder for each model.
- **After your answers:** a place you have looked at, or corrected, is not in doubt any more and becomes 0, as on the page.
- **The map is as fine as the page.** For images over 768 pixels wide, and for volumes, it consists of small blocks.
- **It is made when you ask for it,** and does not follow later decisions. Ask again to make it anew.

## Pictures to look at

The masks in `approved` look black in most programs, as their pixels hold the numbers 1 to 4 and not colours. That is right for software. To look at them, click **Export** and then **Pictures**, or type:

```sh
maskcheck run my-images --pictures best
```

This makes one PNG for each image in `results/pictures`: on the left the image with the mask in colour, on the right the image with its error map, and below them what the colours mean. Of a volume it shows three slices, among them the one with the most doubt. Corrected masks are drawn as corrected. `--pictures all` makes one for every mask.

## decisions.csv

```csv my-images/results/decisions.csv
case,outcome,decided_by,mask,next_step,tool_said,mode,placeholder_scores,source,corrected,looks_like
img_0022,review,,,,review,balanced,False,,,
img_0159,accept,tool,1,,accept,balanced,False,model_1,,
```

| Column | Meaning |
|---|---|
| `case` | The image's file name without its ending |
| `outcome` | `accept`, `review` (waits for a person) or `reject` (sent back) |
| `decided_by` | `tool` or `person`. Empty while it waits for a person |
| `mask` | The number of the accepted mask, as the page shows it |
| `next_step` | After `reject` by a person: `image again` or `segment again`. Empty if the tool sent it back, as it cannot tell which |
| `tool_said` | What the tool alone would do: `accept`, `review` or `reject` |
| `mode` | How often the tool asks: `cautious`, `balanced` or `lenient` |
| `placeholder_scores` | `True` only with a [judge of your own](writing-a-judge.md#mark-it-as-real) that is not marked as real. Do not use its scores |
| `source` | The folder name of the accepted mask, for example `model_3` |
| `corrected` | If a person corrected the mask: the corrected copy, inside the results folder. Otherwise empty |
| `looks_like` | If a person accepted it beside [an image that looks the same](checking-images.md#images-that-look-the-same): the name of that image. Otherwise empty |

An image that is not judged yet has no row.

## scores.csv

The best mask of each image comes first.

```csv my-images/results/scores.csv
case,rank,mask,source,rank_score,quality,places_to_check,placeholder_scores,image_fit,physics,disagreement
img_0127,1,2,model_2,75.0,89.1,2,False,75.0,98.6,99.7
img_0127,2,1,model_1,50.0,98.8,2,False,50.0,100.0,99.8
img_0127,3,3,model_3,25.0,96.5,2,False,25.0,100.0,99.7
```

| Column | Meaning |
|---|---|
| `case` | The image |
| `rank` | 1 is the best mask of this image, by the tool alone. Your answers do not change it |
| `mask`, `source` | The mask's number on the page, and its folder name |
| `rank_score` | 0 to 100. It only puts the masks of **one** image in order |
| `quality` | 0 to 100. It means the same for every image. Empty if the tool cannot tell. The page calls it the score |
| `places_to_check` | How many places in this mask the tool doubts, at most 24. It asks about the clear ones |
| `placeholder_scores` | As in `decisions.csv` |
| All columns after that | One for each reason, 0 to 100, higher is better. Empty if it could not be worked out |

**`rank_score` and `quality` are two different numbers, so take care which one you sort by.**

- **Which mask of this image is the best?** Use `rank`. Do not sort the masks of one image by `quality`: the best mask can have a lower one than the second, as in this example.
- **Which images are the worst?** Sort the rows with rank 1 by `quality`, lowest first.

For lamellae with three or more masks, the two come from different checks. Masks whose lamella is in one piece come first, and then the one that fits the image best where the masks differ. The quality says how much the mask agrees with the others: 80 means that of the masks we tested with that much agreement, 80 in 100 were good.

The names of the reasons come from the judge and can change. A column is there only if the judge used that reason. Let your software read the columns by name, and expect others. Today they are `image_fit` (fits the image), `physics` (right shape) and `disagreement`. Take care with the last one: a **high** number means that the mask agrees with the others.

## What a person answered

In the inbox, **Export** and then **Your answers** saves a table with one row for each place: the slice, the box around it in pixels of the original image, what the mask says there and what the person says. It is made from `answers.jsonl`.

## For programs

- **What happened, as JSON:** `maskcheck run my-images --json` prints one JSON object at the end, and everything else on stderr. Read `status` first: `finished`, `stopped` or `failed`. `accept` is the number of files that are really in the folder `approved`, and `accepted` lists them. `held_back` counts images that were accepted, but whose mask is not there, for example as its file changed afterwards. `sent_back` gives each image with its `next_step`: `image again`, `segment again`, or `null` if the tool sent it back by itself. It says `"unchanged": true` if the image had been sent back before and its files are still the same. `waiting` lists the images that need a person, and `open` is the command that opens them. `problems` says why for each file that could not be judged, each mask that is held back, and each `file` in `approved` that did not come from this tool. `mode` is how often the tool asks: it stays as you last set it. `error_maps` and `pictures` are the folders with those files, if you asked for them.
- **Wait for the person:** `maskcheck my-images --object lamella --wait` judges the folder, opens the page if an image needs a person, and ends by itself ten seconds after the last decision. It then prints the same object. With `--timeout 2h` it waits two hours at most, and `status` is `timeout`. Closing the browser tab does not end it. The person can end it early with "Hand back now": then `status` is `stopped`.
- **Then do the next round:** make new masks or images for what was sent back, under the same names, and run the same command again. It asks only about what is new.
- **Is everything there?** The folder `approved` is complete when `NOT-COMPLETE.txt` is not in it.
- **Exit codes:** 0 if every image was judged, also when some wait for a person. 3 if it is done, but a file could not be read or judged, or an accepted mask is held back. With `--exit-code` also if any other image waits for a person. 1 if the run could not start or failed. 2 if the command is wrong. 130 if you stopped it.
- The tables are written again and again during a run. A program that reads them sees the old table or the new one, never half of one.
- A name that starts with `=`, `+`, `-` or `@` gets a `'` in front in the tables. Otherwise a spreadsheet would run it as a formula.
- On Windows, close the tables in Excel while the tool runs. It cannot update a file that Excel holds open, and the page says so.
