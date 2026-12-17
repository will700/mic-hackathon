# The tool

To use it, read [the docs](mask_inbox/docs/README.md). This page is for people who work on it.

```sh
uv run shared/app/run.py demo              the same as maskcheck demo, from this copy of the code
uv run shared/app/test_app.py              all checks, about two minutes. Needs no data
uv run shared/app/test_app.py docs         only the checks with "docs" in their name
uv run shared/app/test_browser.py chrome shots     opens the sample in your Chrome and answers a question
uv run shared/app/loop/run.py              a lab's whole loop on one screen. The microscope and the models are replayed, the tool in the middle is real
```

## How it fits together

| File | Does |
|---|---|
| `run.py`, `mask_inbox/cli.py` | The commands |
| `mask_inbox/readers.py` | From a folder to images and masks (TIFF, MRC, PNG). The sets of the challenge have a small reader each |
| `mask_inbox/judge/v7/` | The judge. `lamella.py` for flat images, `volumes.py` for vesicles and placenta, `general.py` for any other object |
| `mask_inbox/judge/v5/` | The judge before it. v7 uses its limits and some of its checks |
| `../interface/judgement.py` | The format of a judge's answer, and the check that every answer goes through |
| `mask_inbox/judging.py` | One image: read, judge, check, find the places to ask about, save |
| `mask_inbox/results.py`, `approved.py`, `exports.py` | The results folder, and the ways out of it |
| `mask_inbox/upnext.py` | Which image comes next, and why |
| `mask_inbox/models.py` | Where each model goes wrong |
| `mask_inbox/correct.py` | A mask with a person's corrections |
| `mask_inbox/server.py`, `web/` | The page. It is plain JavaScript, with no build step |
| `mask_inbox/lab.py` | Images in from a lab's software, and decisions out |
| `mask_inbox/docs/` | The docs. The checks run the commands in them and compare what comes out |
| `judge_numbers.py` | Measures a judge on the data of the challenge, for the numbers in `card.json` |
| `demo/` | Makes the version that runs in a browser without the tool |
| `examples/`, `server/` | Two pipelines, and a container for a lab's computer |

## What it promises

Each of these has a check in `test_app.py`.

- **A failure is never an Accept.** A damaged file, a wrong shape, an empty mask or a crash goes to a person.
- **A person's decision wins,** and holds as long as the image and its masks are the same.
- **`approved/` never holds a mask that is not accepted,** and says so as long as something is missing.
- **The judge never sees** which model drew a mask.
- **Your files are never changed.**
- **Nothing leaves the computer** unless you connect a lab's address.

To use another judge: [Writing a judge](mask_inbox/docs/writing-a-judge.md).
