# Quick start

You have microscope images. For each image, one or more models drew a **mask**: a picture that says which pixels are what. This tool looks at every mask and puts each image in one of three lists.

- **Accepted:** the best mask can be used.
- **Sent back:** take the image again, or make new masks.
- **Needs you:** the tool is not sure. It asks you a few questions, and you decide.

It runs on your own computer. Your images stay there.

> **The tool never sees the right answer.** It can accept a mask that is wrong. How often that happened in our tests: [What it cannot do](what-it-cannot-do.md#how-good-it-is).

## 1. Install it

You type three commands in a terminal. On a Mac, open the app called Terminal. On Windows, open PowerShell.

First install [uv](https://docs.astral.sh/uv/getting-started/installation/), a free program that installs Python tools. On a Mac or Linux:

```sh
curl -LsSf https://astral.sh/uv/install.sh | sh
```

On Windows:

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Close the terminal and open a new one. Then install the tool:

```sh
uv tool install "git+https://github.com/will700/mic-hackathon#subdirectory=shared/app"
```

If you have the code in a folder, use that instead: `uv tool install path/to/mic-hackathon/shared/app`.

If the terminal does not know `maskcheck` afterwards, type `uv tool update-shell` and open a new terminal.

## 2. Try the sample

```sh
maskcheck demo
```

Your browser opens with 20 small images. For a short tour, click **Take the tour** at the top. The first start takes some seconds longer. Nothing you do on the sample is kept.

To stop the tool, click on the terminal and press Ctrl-C.

## 3. Open your own images

Put your files in a folder like this. Each mask has the same file name as its image.

```text
my-images/
  images/            a.tif   b.tif
  masks/
    model_1/         a.tif   b.tif
    model_2/         a.tif   b.tif
```

Then open that folder with the tool:

```sh
maskcheck my-images
```

1. Say what is in the images: lamella, vesicles, placenta or [another object](your-folder.md#another-object).
2. Click **Judge 2 images**. The number is how many images are in the folder.
3. When the tool needs you, click **Start checking** and answer its questions.

You can also type only `maskcheck`, and choose the folder on the page.

**Three or more models are best.** With only one or two masks for each image, the tool asks you about nearly all of them. For volumes of vesicles or placenta it can accept some by itself, with model files that need a larger install:

```sh
uv tool install "maskcheck[models] @ git+https://github.com/will700/mic-hackathon#subdirectory=shared/app"
```

It then fetches the file it needs, 30 MB, the first time. [More about one or two masks](your-folder.md#one-or-two-masks)

The results are saved while you work, in a new folder called `results` inside `my-images`. If you stop half-way, open the same folder again and the tool continues.

## 4. Use the masks

The approved masks are in `my-images/results/approved`: one for each accepted image, with the same name as the image. To open that folder, click **Export** and then **approved masks, ready to use**.

While the folder still holds a file called `NOT-COMPLETE.txt`, some images need you or are not judged yet. [More about the results](reading-the-results.md)

## Without a page

This judges a folder in the terminal and shows no page:

```sh
maskcheck run my-images --object lamella
```

```text output
12 accepted, 6 need a person, 2 sent back.
```

At the end it prints the command that opens the images which need you. That is `maskcheck my-images` again. It does not judge anything twice, and `--object` is needed only the first time.

All commands and options are listed by `maskcheck --help`, and by `maskcheck run --help` for one command.

## A folder to practise on

This copies the 20 sample images to a new folder. Every example in these pages works on it.

```sh
maskcheck sample my-images
```

## Update or remove it

```sh
uv tool upgrade maskcheck
uv tool uninstall maskcheck
```

Your images and results stay where they are.
