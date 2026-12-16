# Writing a judge

**You do not need this page to use the tool.** A judge comes with it and is used unless you choose another. It needs no setting up for your images. This page is for people who work on ways to score masks and want to try theirs here.

The judge is the part that looks at an image and its masks and gives the scores. It is one Python function. The tool does everything else: it reads the files, checks what your function returns, finds the places to ask about and saves the results.

## The smallest one

Save this as `my_judge.py`, in a folder of its own. Its rule is silly on purpose. It shows the format, and not how to judge.

```python my_judge.py
def my_judge(image, masks, object, spacing=None):
    """The mask that marks the most is the best."""
    results = []
    for mask in masks:
        marked = float((mask > 0).mean())
        results.append({
            "rank_score": marked,
            "quality": None,
            "pillars": {
                "image_fit": None,
                "physics": {"score": marked, "reason": f"{100 * marked:.0f}% is marked."},
                "disagreement": None,
            },
            "map": None,
        })
    return {
        "masks": results,
        "verdict": {"cautious": "review", "balanced": "review", "lenient": "review"},
        "why": "This judge cannot tell good masks from bad ones.",
    }
```

Check it. This calls your function on a small image that comes with the tool, with three masks and with one:

```sh
maskcheck check-judge my_judge.py:my_judge
```

```text output
With 3 masks: ok
With 1 mask: ok
my_judge fits. Its scores count as placeholders
```

Then use it on real files. These are the sample images again:

```sh
maskcheck sample my-images
maskcheck run my-images --object lamella --judge my_judge.py:my_judge
```

`--judge` also works with `maskcheck`, `maskcheck serve` and `maskcheck view`. Only `maskcheck demo` always uses the judge that comes with the tool.

## What it gets

| Argument | Is |
|---|---|
| `image` | A NumPy array of grey values, in the type the file has. Two dimensions (height, width), or three for a volume (slices, height, width) |
| `masks` | A list with at least one NumPy array of class numbers, type `uint8`, each with the shape of the image |
| `object` | `"lamella"`, `"vesicle"`, `"placenta"` or `"other"`. It says what the [class numbers](your-folder.md#class-numbers) mean. If the person explained their own numbers, you get ours. For `"other"` the numbers are 1, 2 and so on, in the order the person named them |
| `spacing` | The size of a pixel in nanometres, as (height, width), or (slices, height, width) for a volume. `None` for most files, as they do not say. MRC files do |

The function never learns the file name or which model drew a mask. So it cannot prefer a model by its name.

## What it returns

A dictionary with exactly these three keys:

| Key | Is |
|---|---|
| `masks` | A list with one dictionary for each mask, in the order you got them |
| `verdict` | `accept`, `review` or `reject`, for each of the modes `cautious`, `balanced` and `lenient` |
| `why` | One sentence that says why the tool asks a person, or why it sends the image back |

Each mask has exactly these four keys:

| Key | Is |
|---|---|
| `rank_score` | A number from 0 to 1. It puts the masks of this one image in order. The highest is the best, also when another mask has a higher `quality` |
| `quality` | A number from 0 to 1 that means the same for every image, or `None` if you cannot promise that |
| `pillars` | The reasons behind the score, see below |
| `map` | An array with the shape of the mask. A pixel with 0.5 or more is likely wrong. Or `None` |

**The reasons** have fixed names for now: `image_fit`, `physics` and `disagreement`. All three must be there. Each one is `None`, or a dictionary with a `score` from 0 to 1 and a `reason`, a sentence that a person can check in the image. High is always good, so a high `disagreement` score means that the mask agrees with the others. This list may change. The page and the tables already show any reasons, with any names.

**The map** decides what a person is asked. The tool joins pixels of 0.5 or more into places, and drops the very small ones. One place holds one disagreement: where a mask or another one changes its answer, a new place starts.

With three masks or more, a place is clear when over 75% of the other masks say something else there, on average. The tool counts them itself, so here your map only says where to look. The tool asks about the clear ones first, six at a time, and the rest waits behind a button. With one or two masks it asks about the largest. Without a map, it asks about no places.

## Rules that are easy to miss

- **Without `quality`, every verdict must be `review`.** This is about the mask with the highest `rank_score`.
- **With one mask, `disagreement` must be `None`.** There is nothing to compare it with.
- **The modes must fit together.** If `cautious` settles an image, `balanced` and `lenient` must settle it in the same way. If `balanced` does, so must `lenient`.
- **No missing values (NaN),** and no score outside 0 to 1.

The check that the tool uses is one file, [`judgement.py`](https://github.com/will700/mic-hackathon/blob/main/shared/interface/judgement.py). You do not need it: `check-judge` runs the same code, and so does the tool on every image. `check-judge` tries only one image, so run your judge on the sample folder too.

## One that decides

This judge gives a `quality`, marks pixels, and accepts or sends back by itself. Its rule and its limits are invented.

```python deciding_judge.py
import numpy as np

# For each mode: accept from this quality, send back below that one
LIMITS = {"cautious": (0.95, 0.10), "balanced": (0.80, 0.20), "lenient": (0.60, 0.30)}

def deciding_judge(image, masks, object, spacing=None):
    """A pixel is doubtful if the first mask says something else there."""
    results = []
    for mask in masks:
        doubtful = mask != masks[0]
        quality = float(1 - doubtful.mean())
        agree = {"score": quality, "reason": f"{100 * doubtful.mean():.1f}% differs from the first mask."}
        results.append({
            "rank_score": quality,
            "quality": quality,
            "pillars": {
                "image_fit": None,
                "physics": None,
                "disagreement": agree if len(masks) > 1 else None,
            },
            "map": doubtful.astype(np.float32),
        })
    best = max(result["quality"] for result in results)
    verdict = {}
    for mode, (accept, back) in LIMITS.items():
        verdict[mode] = "accept" if best >= accept else "reject" if best < back else "review"
    return {"masks": results, "verdict": verdict, "why": "Compared with the first mask."}

deciding_judge.cuts = LIMITS
```

```sh
maskcheck check-judge deciding_judge.py:deciding_judge
```

**`cuts`** is optional. With it, the page draws the limits of each mode next to the score. It must hold the same numbers that your function uses, as the tool does not compare them. A more cautious mode must accept later and send back later. If your limits are not the same for every image, `cuts` can be a function: it gets the object and the number of masks, and returns the limits, or `None` if there are none to show.

## Mark it as real

Until the file of your judge says otherwise, its scores count as placeholders. The page, the tables and the messages all show it. When your judge is tested and its scores can be used, add the line below at the end of its file. From then on, give `--judge` every time: the tool does not mix the results of your judge with its own.

```python at the end of my_judge.py
my_judge.placeholder = False
```

## When it goes wrong

- **It raises an error, or returns something that does not fit:** that image goes to a person with the reason, and the run goes on. The terminal shows the error in one line. `check-judge` shows all of it.
- **It crashes Python, or runs out of memory:** the same. Other images are not lost.
- **It hangs:** see [What it cannot do](what-it-cannot-do.md#a-judge-that-hangs).

What your function prints is shown in the terminal.

## Bigger judges

- **Other packages:** install them together with the tool, all of them each time: `uv tool install --with torch "git+https://github.com/will700/mic-hackathon#subdirectory=shared/app"`. NumPy, SciPy, scikit-image, Pillow and tifffile are always there.
- **Other files:** your file can import Python files that lie beside it.
- **Loading a model:** the tool starts up to 4 processes, and each of them loads your file once. Load the weights the first time your function is called, and keep them in a global variable. If they do not fit in memory 4 times, use `--workers 1`.
- **A changed judge judges every image again.** The tool notices a change in any `.py` or `.json` file in the folder of your judge, and not in other folders. It does not notice new weights. So write a version number in your file and change it together with the weights.
- **Volumes:** try your judge on a small made-up one: `maskcheck check-judge my_judge.py:my_judge --object vesicle`.
