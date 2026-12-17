# The description of our project for the submission: the form's 500 characters and a 500-word version

_2026-12-17, 22:00, Will with Claude. Source: the numbers and wordings already checked in the notes named at the end; nothing new was measured. Status: draft for Fred, Giorgia and Will to change; not yet in the form._

Two texts that describe Grounded for the submission: the short one for the form (it allows 500 characters, not 500 words) and a 500-word one for wherever a longer description is wanted.

## For the form: "Brief Project Description" (496 characters; the limit is 500)

> Models segment microscopy data faster than anyone can check it, with no ground truth to go on. We built Grounded, an open-source tool that ranks the candidate masks for each image or volume, shows where the top one is likely wrong, and sorts each image into Accept, Review or Reject, without a neural network. On 37 lamella images we set aside, it put the corrected mask first of four 68% of the time (chance: 25%). On labelled 3D volumes its order scored 0.98 for vesicles and 0.96 for placenta.

## The 500-word description (499 words)

Not asked for by the form. Use it as the start of the two-page write-up (which has no draft in the repo yet), as its summary, or as the text under the video on YouTube.

Segmentation models have outpaced anyone's ability to check microscopy images by hand. A lab is left with a batch of candidate masks for each image or volume, and no ground truth to compare them against. Which mask is best? Where does it go wrong? And which images must an expert still open? Challenge 1.8 from the Rosalind Franklin Institute asks this of three kinds of data: 2D FIB-SEM images of lamellae, 3D cryo-electron tomograms of synaptic vesicles and 3D X-ray volumes of placenta.

Our answer is Grounded, an open-source tool that runs in a browser or with a single command. For each image it ranks all the candidate masks, marks in red the regions where the top mask is most likely wrong, and sorts the image into Accept, Review or Reject. The image it is least sure of opens first, where the masks disagree most. On a lamella image the reviewer can pick A or B or draw around a mistake, and the masks are reordered.

Behind the app is a judge with one rule per type of object. For a lamella, the mask that fits the image best where the masks disagree comes first, as long as its lamella is in one piece, and the others follow in order of agreement. Masks of a volume are ranked by how well each agrees with the others, and for placenta the masks that fit the image better count for more. The judge uses no neural network, downloads nothing and takes about half a second per lamella image on a laptop.

We got there by elimination. In three days we went through 40 published techniques and logged over two hundred experiments. Pretrained vision models, including Segment Anything, did worse than simple checks. A network of our own led on the masks we were given but lost that lead on masks from other models, so we left it out.

On 37 lamella images we set aside while fixing the rules, Grounded ranked the expert-corrected mask first out of four in 25, or 68%, where guessing scores 25%. Counted per milling sequence it is 65% (95% range 43% to 85%). In Balanced mode it accepted 26 of the 37 without a person looking, and one of those was bad (over 0.4% of its pixels wrong). On the labelled volumes its order matched the true one at 0.98 for vesicles (5 volumes) and 0.96 for placenta (2 volumes), where 1 is the same order and 0 is random. In a separate lamella experiment, correcting the ten images our checks selected and retraining a model cut its pixel error from 5.5% to 3.1%, against 3.8% for ten random images.

Seven labelled volumes is not many. The Accept cut-offs were set on the masks we were given and don't transfer to masks from models they haven't seen, so a lab should check them on its own data first. With one or two masks, a person decides.

Try it: https://try-grounded.vercel.app. Code and both 3D ranking files: https://github.com/will700/mic-hackathon.

## How it was made, and what to check

- **Written from the repo's checked numbers, then put through the humaniser** (`humanize -n 3` on Will's workstation: Smaug-Humanizer through Ollama, nothing leaves the computer). The wording above is taken from its three rewrites, but every fact was set back by hand, because each rewrite changed some. It wrote that the 37 images were kept back "to tune the rules" (they were kept out of that), that the masks were ones "we provided", that our network "beat the masks", that the A-or-B choice is "yes/no", and it added a line of Georgian, the word "RESPOND" four times and three web addresses that do not exist. So: fine for rhythm, never for facts. Same finding as on the video labels (`workspaces/will/video/README.md`, "Dead end").
- **The short one (changed 22:00, Will: it had not been through the humaniser, and he does not want "held-back"):** `humanize -n 5` on the hand-cut version gave one rewrite over the limit (580 characters), one that fits but says the tool flags masks, not places in a mask, and three that ran on into invented facts (a "Zeno data set" of 472 lamella images, "unseen" images). The text above takes their plainer turns ("we built", "first of four", "68% of the time") with the facts as they were. The 37 images are "set aside", not "held-back" and not "unseen".
- **Where the numbers come from** (change a number in its own note first, then here): the 37 held-back images, 25 of 37, 65% per milling sequence with 43% to 85%, and 26 accepted with 1 bad: `2026-12-17-lamella-holdout-locked.md`. 0.98 and 0.96: `shared/app/mask_inbox/judge/v7/card.json`. 40 techniques, over two hundred experiments, Segment Anything, our own network, 5.5% to 3.1% against 3.8%: "Get these right" in `2026-12-17-video-script.md`. How the judge works: the same card. The limits: `shared/app/mask_inbox/docs/what-it-cannot-do.md`.
- **Kept to what is safe to say:** no "never seen" for the 37 images, nothing about our later versions being better on them, the 3D order compares masks and does not merge them into a true mask, and the Accept limit on other models' masks is stated.
- **Before it goes in the form:** the repository address in the last line only works once the repository is public. The form's description has no room for the limits, so the write-up must carry them.
- `[?]` Fred, Giorgia: does the short one lead with the right result? It gives lamella 68% and both 3D orders; the retraining result (5.5% to 3.1%) did not fit.
