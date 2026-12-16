# Reading the results

The results folder is called `results`, inside the folder you opened. Two tables hold what most people need.

| File | Holds |
|---|---|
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

## decisions.csv

```csv my-images/results/decisions.csv
case,outcome,decided_by,mask,next_step,tool_said,mode,placeholder_scores,source,corrected
img_0022,review,,,,review,balanced,False,,
img_0159,accept,tool,1,,accept,balanced,False,model_1,
```

| Column | Meaning |
|---|---|
| `case` | The image's file name without `.tif` |
| `outcome` | `accept`, `review` (waits for a person) or `reject` (sent back) |
| `decided_by` | `tool` or `person`. Empty while it waits for a person |
| `mask` | The number of the accepted mask, as the page shows it |
| `next_step` | After `reject` by a person: `image again` or `segment again`. Empty if the tool sent it back, as it cannot tell which |
| `tool_said` | What the tool alone would do: `accept`, `review` or `reject` |
| `mode` | How often the tool asks: `cautious`, `balanced` or `lenient` |
| `placeholder_scores` | `True` only with a [judge of your own](writing-a-judge.md#mark-it-as-real) that is not marked as real. Do not use its scores |
| `source` | The folder name of the accepted mask, for example `model_3` |
| `corrected` | If a person corrected the mask: the file to use instead, inside the results folder. Otherwise empty |

An image that is not judged yet has no row.

## Which mask do I use now?

For each row with `accept`, it is the file `masks/<source>/<case>.tif`, or the one in the column `corrected`. This lists them all. Save it as `accepted.py` next to your folder:

```python accepted.py
import csv, pathlib

folder = pathlib.Path("my-images")  # the name of your folder
table = folder / "results" / "decisions.csv"
with open(table, newline="", encoding="utf-8-sig") as file:
    for row in csv.DictReader(file):
        if row["outcome"] == "accept":
            mask = folder / "masks" / row["source"] / f"{row['case']}.tif"
            if row["corrected"]:
                mask = folder / "results" / row["corrected"]
            print(mask, "" if mask.exists() else "(not found: is it a .tiff file?)")
```

Run it with `uv run accepted.py`, or with any Python 3:

```sh
uv run accepted.py
```

```text output
my-images/masks/model_1/img_0159.tif
```

If you changed files since the last run, run the tool again first. It then checks which decisions still hold.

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

- `maskcheck run` ends with one of these codes: 0 if every image was judged, also when some wait for a person. 1 if a file could not be read, or if the run could not start or stopped. 2 if an option is wrong. 130 if you stopped it.
- The tables are written again and again during a run. A program that reads them sees the old table or the new one, never half of one.
- A name that starts with `=`, `+`, `-` or `@` gets a `'` in front in the tables. Otherwise a spreadsheet would run it as a formula.
- On Windows, close the tables in Excel while the tool runs. It cannot update a file that Excel holds open, and the page says so.
