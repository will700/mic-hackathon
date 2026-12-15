# Yoel's workspace

Only Yoel and Yoel's Claude write here. Everyone can read it. Rules: `CLAUDE.md`, "Workspaces".

## What's here

Nothing yet.

## Coming (built outside this repo on 15 Dec, to be moved here once it runs)

- **A local web viewer for the three 1.8 datasets.** For each case it shows the image next to all its candidate
  segmentations, in sync, with the answer hidden until asked for. It also precomputes, per candidate, how much it
  agrees with the other candidates and, where the answer exists, its true score, to see whether agreement predicts
  quality. Lamella first, then vesicles and placenta.
- **A survey of how other fields judge quality with no ground truth,** and how each method would apply to our
  three datasets: medical image quality control, combining imperfect raters (STAPLE, Dawid-Skene), triple
  collocation, ensemble disagreement, shape and topology checks, Fourier shell correlation and others.
