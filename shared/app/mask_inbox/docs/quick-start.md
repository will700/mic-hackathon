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
uv tool install "git+ssh://git@github.com/will700/mic-hackathon#subdirectory=shared/app"
```

The code is not public yet, so this last command needs a GitHub account that may read it. If you have the code in a folder, use that instead: `uv tool install path/to/mic-hackathon/shared/app`.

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

Then start the tool:

```sh
maskcheck
```

1. Click **Choose a folder** and pick `my-images`.
2. Say what is in the images: lamella, vesicles or placenta.
3. Click **Start checking**.

The results are saved while you work, in a new folder called `results` inside `my-images`. If you stop half-way, open the same folder again and the tool continues.

## 4. Use the masks

The approved masks are in `my-images/results/approved`: one for each accepted image, with the same name as the image. To open that folder, click **Export** and then **approved masks, ready to use**.

While the folder still holds a file called `NOT-COMPLETE.txt`, some images need you or are not judged yet. [More about the results](reading-the-results.md)

## Without a page

This judges a folder in the terminal and shows no page:

```sh
maskcheck run my-images --object lamella
```

Open the page on the results later with `maskcheck view my-images/results`. All commands and options are listed by `maskcheck --help`, and by `maskcheck run --help` for one command.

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
