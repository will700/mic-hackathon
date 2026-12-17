# The description of our project for the submission: the form's 500 characters and a 500-word version

_2026-12-17, 22:30, Will with Claude. Source: the numbers and wordings already checked in the notes named at the end; nothing new was measured. Status: draft for Fred, Giorgia and Will to change; not yet in the form._

Two texts that describe Grounded for the submission: the short one for the form (it allows 500 characters, not 500 words) and a 500-word one for wherever a longer description is wanted.

## For the form: "Brief Project Description" (498 characters; the limit is 500)

> Automated segmentation of microscopy data outpaces expert verification, and ground truth is rare. Grounded, an open-source tool, ranks candidate masks per image or volume, marks where the top mask is likely wrong, and triages each as Accept, Review or Reject with no neural network. On 37 held-out lamella images it ranked the expert-corrected mask first of four in 68% of cases (chance 25%). On labelled 3D volumes its ranking correlated with the true order at 0.98 (vesicles) and 0.96 (placenta).

## The 500-word description (496 words)

Not asked for by the form. The two-page write-up now has its own draft (`workspaces/fred/writeup/`), so this is for the text under the video on YouTube, or wherever a longer description is wanted.

Automated segmentation now generates masks for microscopy data faster than experts can check them. A laboratory is typically left with several candidate masks for each image or volume, and no ground truth for comparison. Which mask is best? Where is it incorrect? And which images still need expert attention? Challenge 1.8, set by the Rosalind Franklin Institute, asks these questions for three datasets: 2D FIB-SEM images of lamellae, 3D cryo-electron tomograms of synaptic vesicles and 3D X-ray volumes of placental tissue.

We introduce Grounded, an open-source tool that runs in a web browser or from a single command. For each image it ranks all candidate masks, highlights the most likely errors in the highest-ranked mask, and classifies the image as Accept, Review or Reject. The lowest-confidence image is shown first, at the regions where the masks disagree most. For lamella images, the reviewer can choose between two alternatives or trace an error, and the ranking is updated.

The underlying judge uses a single rule for each type of object. For lamellae, the mask that best fits the image where the masks differ is ranked highest, provided it forms a single piece of lamella, with the remaining masks ranked in order of agreement. For a volume, the masks are ranked by their agreement with the others, and for placenta, masks that better fit the image are weighted more. The judge uses no neural network, downloads nothing, and runs in about half a second per lamella image on a laptop.

This design was arrived at by elimination: over three days we assessed 40 published methods and logged over two hundred experiments. Large pretrained vision models such as Segment Anything performed worse than simpler checks. Our own network led on the masks supplied by the organisers but lost that lead on masks from other models, and so was excluded.

On 37 held-out lamella images, Grounded ranked the expert-corrected mask first out of four in 25 cases (68%; chance is 25%). Counted per milling sequence, this is 65% (95% interval 43% to 85%). In Balanced mode it accepted 26 of the 37 images without human review, one of which was incorrect (over 0.4% of pixels wrong). On the labelled volumes, the correlation between its rankings and the true order was 0.98 for vesicles (5 volumes) and 0.96 for placenta (2 volumes), where 1 is identical order and 0 is chance. In a separate lamella experiment, correcting the ten images selected by our checks and retraining a model reduced its pixel error from 5.5% to 3.1%, against 3.8% for ten random images.

These results have limits. The sample of seven labelled volumes is small. The Accept thresholds were calibrated on the organisers' masks and do not generalise to masks from unfamiliar models, so a laboratory should check them on its own data first. With only one or two masks, the decision is left to a person.

Grounded is available at https://try-grounded.vercel.app; the code and both 3D ranking files are at https://github.com/will700/mic-hackathon.

## How it was made, and what to check

- **Written from the repo's checked numbers, then put through the humaniser** (`humanize -n 3` on Will's workstation: Smaug-Humanizer through Ollama, nothing leaves the computer). The wording above is taken from its three rewrites, but every fact was set back by hand, because each rewrite changed some. It wrote that the 37 images were kept back "to tune the rules" (they were kept out of that), that the masks were ones "we provided", that our network "beat the masks", that the A-or-B choice is "yes/no", and it added a line of Georgian, the word "RESPOND" four times and three web addresses that do not exist. So: fine for rhythm, never for facts. Same finding as on the video labels (`workspaces/will/video/README.md`, "Dead end").
- **Professional tone, and more of the humaniser (22:30, Will's steer):** both texts were written again in a formal register and put through `humanize` again (16 rewrites of the short one, 3 of the long one). A formal draft comes back far closer to usable than a plain one: the long text above is the humaniser's wording, paragraph by paragraph, with four things set back by hand ("our network beat the organisers' masks", "correctly accepted", "Challenge 1.8 at the Rosalind Franklin Institute", and a last paragraph that ran on into unrelated text each time), then cut to 500 words. The short one cannot come out of it whole: every rewrite is longer than what goes in and most run on past the end (invented citations, a line of Georgian, "unseen" for the 37 images), so its phrases were taken from the rewrites and it was cut to 500 characters by hand.
- **The 37 images are "held-out" here,** the usual term and the one in the public README. Will does not want "held-back" in what we hand in. Not "unseen" either.
- **Where the numbers come from** (change a number in its own note first, then here): the 37 held-back images, 25 of 37, 65% per milling sequence with 43% to 85%, and 26 accepted with 1 bad: `2026-12-17-lamella-holdout-locked.md`. 0.98 and 0.96: `shared/app/mask_inbox/judge/v7/card.json`. 40 techniques, over two hundred experiments, Segment Anything, our own network, 5.5% to 3.1% against 3.8%: "Get these right" in `2026-12-17-video-script.md`. How the judge works: the same card. The limits: `shared/app/mask_inbox/docs/what-it-cannot-do.md`.
- **Kept to what is safe to say:** no "never seen" for the 37 images, nothing about our later versions being better on them, the 3D order compares masks and does not merge them into a true mask, and the Accept limit on other models' masks is stated.
- **Before it goes in the form:** the repository address in the last line only works once the repository is public. The form's description has no room for the limits, so the write-up must carry them.
- `[?]` Fred, Giorgia: does the short one lead with the right result? It gives lamella 68% and both 3D orders; the retraining result (5.5% to 3.1%) did not fit.

## For YouTube: the description under the video (draft, Fred with Claude, 17 Dec, ~23:00)

Shorter than the 500-word version, as YouTube shows only the first two lines before "more". The chapter times follow `workspaces/fred/video/TIMINGS.md` (2:10); check them against the final upload. YouTube needs the first at 0:00, at least three, each at least 10 s. The GitHub links work only once the repository is public.

> Which segmentation mask can you trust when there is no ground truth? Grounded ranks every candidate mask, shows where the best one is probably wrong, and sorts each image into Accept, Review or Reject. No neural network, nothing to download.
>
> Try it in your browser: https://try-grounded.vercel.app
> Code and our 3D rankings: https://github.com/will700/mic-hackathon
> All 40 methods we reviewed: https://github.com/will700/mic-hackathon/blob/submission/docs/methods-reviewed.md
>
> Our entry to challenge 1.8, "Segmentation quality assessment without ground truth" (Rosalind Franklin Institute), at the Machine Learning for Microscopy Hackathon 3, December 2026.
>
> On 37 held-out lamella images, Grounded put the expert-corrected mask first of four 68% of the time (chance 25%). On the labelled 3D volumes its order matched the true order at 0.98 for vesicles and 0.96 for placenta.
>
> 0:00 The problem
> 0:25 How it judges
> 1:08 The tool
> 1:29 Results
> 1:58 Try it
>
> Giorgia Riley, Fred Levy, Will Talbott, Yoel Gal
>
> #microscopy #segmentation #machinelearning #electronmicroscopy
