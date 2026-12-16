# The tool as a step in a pipeline

_2026-12-16, Yoel with Claude. Status: both examples ran from start to end on the sample images, on a Mac, with Snakemake 9.27 and Nextflow 26.10._

Two small pipelines that do the same: make masks with three models, let `maskcheck` judge them, and go on with the accepted ones only. What it did not accept waits for a person.

## Try one

You need [uv](https://docs.astral.sh/uv/), `maskcheck` ([how to install it](../mask_inbox/docs/quick-start.md)), and Snakemake or Nextflow (which needs Java 17).

```
cd snakemake                          or: cd nextflow
maskcheck sample sample               20 images, and the masks the first step takes
mkdir cases && cp -R sample/images cases/images

snakemake --cores 4                   or: nextflow run main.nf -resume
```

`table.csv` then holds one line for each accepted image. For the rest:

```
maskcheck view cases/results          decide about the images that wait. Stop it with Ctrl-C
snakemake --cores 4                   or: nextflow run main.nf -resume
```

The second run does only what is new. An image you accepted comes in, one you turned down goes out of the table, and for a corrected mask the corrected one is used.

## Make it yours

- **`segment` is where your model goes.** Here it copies the masks of the sample.
- **`measure` is the step after the check.** Here it measures how much of the image is lamella (`measure.py`).
- **`--object lamella`** says what is in the images: [Your folder](../mask_inbox/docs/your-folder.md#class-numbers).
- The examples look for `.tif` files. For other types, change the ending.

## What to know

How a pipeline talks to the tool (exit codes, files, when to run it again) is in the docs: [Pipelines](../mask_inbox/docs/pipelines.md).

- **One check for all images, not one for each.** The tool keeps one results folder for one folder of images.
- **The check does not run inside Nextflow's work folder,** as that is thrown away, and a person's answers must stay. It works in `cases`, so all steps must see that folder. Its step has `cache false`: a
  decision of a person changes nothing that Nextflow looks at.
- **Snakemake deletes the table before it runs the check again.** That is fine: the tool makes it again from its other files, which Snakemake does not know about.

Not tested: on a cluster, in containers, on Windows (Nextflow needs WSL there).
