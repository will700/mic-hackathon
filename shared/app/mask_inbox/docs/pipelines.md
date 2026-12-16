# Pipelines

Use this page if a workflow program such as Snakemake or Nextflow runs your analysis. The tool is then one step in it: masks go in, the accepted ones go on, and the rest waits for a person.

Two small pipelines that do this are in the folder [examples](https://github.com/will700/mic-hackathon/tree/main/shared/app/examples), one for Snakemake and one for Nextflow. They run on the sample images.

## The step

```sh
maskcheck run my-images --object lamella || [ $? -eq 3 ]
```

This judges the folder and ends. It opens no page. The line is for bash, which Snakemake and Nextflow use. The last part is explained by the numbers that the command ends with:

| Exit code | Means |
|---|---|
| 0 | Every image has a result. Some may wait for a person |
| 3 | The same, but some images could not be read or judged in full. They wait for a person too |
| 1 | The tool could not do its work. The message says why |
| 2 | The command is written wrong |
| 130 | It was stopped. The same command goes on from there |

Most workflow programs stop everything when a step does not end with 0. With `|| [ $? -eq 3 ]`, one damaged image does not stop the others.

## What goes on

The folder `my-images/results/approved` holds one mask for each accepted image, and nothing else goes on. The table `approved.csv` in it lists them: [The approved masks](reading-the-results.md#the-approved-masks). As long as an image waits for a person, the file `NOT-COMPLETE.txt` is there too.

If your next step needs every image, let it wait until that file is gone. Otherwise go on with what is there.

## When a person decides

```text
maskcheck view my-images/results
```

Each decision changes the folder `approved` a moment later. Then run the pipeline again. The tool does not judge an image twice, so its step takes seconds.

- **Take the list of accepted images from `approved.csv` each time,** and not from the files of an earlier run. A person can turn down what the tool accepted.
- **Let the step run again** even if no image changed. A decision is not a new input file, so some programs think there is nothing to do. The Nextflow example shows how.

## Rules that save trouble

- **One step for the whole folder,** and not one for each image. Only one run at a time can work in a results folder.
- **Keep the results folder.** It holds what people said. Do not put it in a place that the workflow program cleans up, and name only `approved/approved.csv` as the output of the step.
- **Images and masks stay where they are** between runs, as the results belong to that folder.
