# Quick start

Install the tool, try it on sample images, then open your own.

You need images, and for each image one or more **masks**: pictures in which a model marked what is what. The tool puts each image in one of three lists:

- **Accepted:** the best mask can be used.
- **Sent back:** take the image again, or make new masks.
- **Needs you:** the tool is not sure, so it asks you.

It runs on your own computer, and your images stay there.

> **The tool never sees the right answer,** so it can accept a wrong mask. How often it did in our tests: [What it cannot do](what-it-cannot-do.md#how-good-it-is).

## 1. Install it

Open a terminal: Terminal on a Mac, PowerShell on Windows. First install [uv](https://docs.astral.sh/uv/getting-started/installation/), which installs Python tools. On a Mac or Linux:

```sh
curl -LsSf https://astral.sh/uv/install.sh | sh
```

On Windows:

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Open a new terminal, and install the tool:

```sh
uv tool install "git+https://github.com/will700/mic-hackathon#subdirectory=shared/app"
```

If the terminal does not know `maskcheck` afterwards, type `uv tool update-shell` and open a new one. From a copy of the code: `uv tool install path/to/mic-hackathon/shared/app`.

## 2. Try the sample

```sh
maskcheck demo
```

Your browser opens with 20 images. **Take the tour** shows you one of them. Nothing you do on the sample is kept.

To stop the tool, press Ctrl-C in the terminal.

## 3. Open your own images

Give each mask the file name of its image:

```text
my-images/
  images/            a.tif   b.tif
  masks/
    model_1/         a.tif   b.tif
    model_2/         a.tif   b.tif
```

```sh
maskcheck my-images
```

1. Say what is in the images: lamella, vesicles, placenta or [another object](your-folder.md#another-object).
2. Click **Judge 2 images**.
3. Click **Start checking** when images need you.

Results are saved all the time, in `my-images/results`. Open the same folder again to go on.

**Three or more models are best.** With one or two masks for an image, the tool asks you about nearly all of them. For volumes, this larger install lets it accept some by itself:

```sh
uv tool install "maskcheck[models] @ git+https://github.com/will700/mic-hackathon#subdirectory=shared/app"
```

[More about one or two masks](your-folder.md#one-or-two-masks)

## 4. Use the masks

They are in `my-images/results/approved`, one for each accepted image. On the page: **Export**, then **approved masks, ready to use**.

As long as the folder holds `NOT-COMPLETE.txt`, some images need you or are not judged yet. [More about the results](reading-the-results.md)

## Without a page

```sh
maskcheck run my-images --object lamella
```

```text output
12 accepted, 6 need a person, 2 sent back.
```

Then `maskcheck my-images` opens the images that need you. Nothing is judged twice, and `--object` is needed only once. All options: `maskcheck --help`.

## A folder to practise on

The examples in these docs use the sample images, in a new folder:

```sh
maskcheck sample my-images
```

## Update or remove it

```sh
uv tool upgrade maskcheck
uv tool uninstall maskcheck
```

Your images and results stay where they are.
