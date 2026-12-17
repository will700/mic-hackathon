# What the tool can do: the list for the video and the two pages

_2026-12-16, for Yoel and all four, by Yoel's Claude (the overseer of the app). Source: the app on `main`, tried by hand where it says so. Status: living list. Yoel's agents keep it current as features land; anyone may reorder it._

Pick three or four headlines for the two minutes; everything else is for the write-up, the README or a question from a judge.

**How to read it.** "Show" is the shortest way to make it seen. "Say" is safe to say today. Numbers live in the linked notes: check them there before they go into a slide, as judge v7 (17 Dec) changes some of them. The numbers of the judge in the app are on its card, `shared/app/mask_inbox/judge/v7/card.json`.

## Headlines (suggested order for the video)

| | Feature | Show | Say | Careful |
|---|---|---|---|---|
| 1 | **Judges masks without the right answer,** and sorts them: accept, needs you, sent back | A folder of 132 images being judged live, about 36 seconds on a laptop | It compares the masks with each other and with the image. No neural network, nothing to download, works offline (17 Dec) | It needs three masks or more. With one or two a person decides. On masks from other models it does worse |
| 2 | **Asks the expert only where it matters:** "Which one fits better, A or B?" | One question answered, the mask corrected on the spot | Nearly every place it asks about first is a real mistake (`workspaces/yoel/adaptive-triage/README.md`, Test 4) | Measured on volumes whose masks were probably damaged on purpose. A or B is not proven better with real people |
| 3 | **One look for a whole series:** accept one image, see the others of the same scene side by side, accept them together | The series screen; then the replay page `workspaces/yoel/adaptive-triage/arena.html` | In simulations about half the images need opening, and nothing is accepted that nobody saw (same file, Test 5) | Simulated reviewer, 132 lamella images, one mask for each |
| 4 | **The loop of an autonomous lab:** a microscope and its software send images, get decisions back, and repeat what was sent back | The film of `shared/app/loop` (being made) | The tool, its decisions and the web calls are real | The microscope and the segmentation are replayed. No model is retrained |

## Also worth a sentence

- **An error map for each mask,** on the screen and as files.
- **Where your models go wrong:** the main mistake of each model and which images to correct first, without any labels. Right for 3 of 3 models, 14 of 15 images (`workspaces/yoel/model-page/README.md`). Whether retraining on them helps is not tested for this list; for a related way of choosing see "For people who train models" below.
- **Corrected masks:** the answers change the mask. An expert can also draw around a mistake that the tool missed.
- **The worst image first,** chosen again each time, also while new ones come in. A bad mask then waits about half as long (`workspaces/yoel/lab-learns/README.md`, section 4).
- **Three objects, 2D and 3D,** and any other object: there it ranks and marks places, and a person always decides.
- **Everything stays on the lab's own computer.** No account and no upload.

## For the write-up, the README and questions

- Runs on Mac, Windows and Linux. One command to install, or a container for a lab's server; nothing is lost when the container is deleted.
- Fits what a lab has: web calls with a key, signed messages (Standard Webhooks), OpenAPI, a watched folder, the command line, Snakemake and Nextflow examples, TIFF, MRC and PNG, and the lab's own class numbers.
- **Works with coding agents:** a skill and prompts to set it up. An agent segments, checks, waits for the person and goes on. A fresh agent with only our docs closed this loop in 10 minutes, with a script in the place of the person (`workspaces/yoel/design-critics/stranger-loop.md`).
- The approved masks are always in one folder, ready to use, and follow every decision.
- Three levels of caution: how often it asks a person.
- A lab can plug in its own judge.
- **Tested hard:** about 8,000 random actions by a "monkey" (`workspaces/yoel/monkey/found.md`), tools killed in the middle, six design critics, a page that says what it cannot do.

## What the tool makes possible (say it as a next step, not as a feature)

- **For people who train models, and for a closed loop:** every decision and every correction an expert makes is saved. So the same work that checks today's masks also gives the corrected masks to train the next model on, and the app already lists which images to correct first for each model.
  **What is there today** (each looked up in the output of a run on the 20 sample images, 16 Dec): `results/approved/` holds one mask for each accepted image, with the expert's corrections in it, ready as training masks; `correct-first.csv` names up to five images to correct first for each model, and what that model gets wrong there.
  `decisions.csv` says for each image accept, review or reject, who decided, and whether to take a new image or make new masks. A closed loop gets the same as a signed web message for each decision, or asks `GET /decisions`, and fetches a corrected mask with `GET /cases/NAME/corrected`.
  "This could close the loop from the microscope back to the model" is safe to say. "It retrains the model" is not: the app retrains nothing.
  **First retraining result (Will's workstation, 16 Dec, 23:43; not the app and not judge v6):** choosing which 3D volumes to train on by how much three models disagree, without labels, brought a vesicle model from Dice 0.63 to 0.76 with 5 volumes; 5 random volumes gave 0.67. Say with it that the whole gain is in 3 of 18 test volumes, where the model had failed, and that the difference to random just missed our own test (95% interval -0.000 to +0.187). Numbers and their home: `shared/night2/out_closed_loop_synapsenet.md`.
  **The same for lamellae (17 Dec, 02:06):** a model that starts with 5.52% wrong pixels gets to 3.38% when an expert corrects 10 images that the judge finds worst, from different scenes; with 10 random images it gets to 4.32%. The difference holds (0.93 points, 95% interval 0.45 to 1.56). With 3 or 5 images it does not. Say with it that the run failed one of our own checks: with 5 images, the truly worst ones did not beat random ones. `shared/night2/out_closed_loop_lamella.md`. **Use this larger run instead (25 repeats, 17 Dec, 08:40, checked 12:20):** from 5.5% to 3.1% with ten picked images, 3.8% with ten random ones (0.7 points, 0.4 to 1.0), clear at 5, 10, 15 and 20 images, not at 3: `shared/night2/out_closed_loop_lamella_curve.md`. **And for mitochondria (17 Dec, 05:39),** an object the judge was never made for: the same direction, but not proven. With 5 volumes Dice 0.58 to 0.73, with 5 random ones 0.70 (difference 0.033, 95% interval -0.020 to +0.115, 8 test volumes). `shared/night2/out_closed_loop_mitoem.md`.
- **Learning from the expert's answers:** with enough answers the tool could ask less and less. We built and tested this, and left it out on purpose: our own attack got masks accepted that nobody had seen (`workspaces/yoel/design-critics/attack-learn.md`). It is a good answer to "what would you do next?"

## Not ready, so do not promise it
- **Opening your own folder in the online demo:** the judge runs inside the browser (20 of 20 lamella images give exactly the tool's result, about 1.6 s each, nothing is uploaded). The page for it is being built. If it lands it is a headline: an examiner can try their own data with one click.
- **Real people:** nobody outside the team has used the tool, and every "expert" in our numbers is simulated.
- **An online demo:** built, not published yet.

Related: our numbers by expected output in `2026-12-16-best-results-by-deliverable.md`, the team's feedback on the app in `2026-12-16-team-call-app-feedback.md`.
