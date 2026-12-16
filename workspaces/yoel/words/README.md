# Every text in the app, and which ones go

_2026-12-16, for Yoel, by the agent for words. Source: a walk through the running app and its code. Status: **step 1 is done:** this list, the docs and the rule. **Step 2 waits** for the agents C, G and K: then the changes go into the page and the command line._

On the screens, 40% of the words would go. The docs lost a quarter of theirs today, outside the code. The rule for each text is in `shared/app/README.md`, "Words in the app".

- **A word** is anything with a letter in it that a person sees, at 1280 pixels, with every list cut to three rows. Names of images, folders and models do not count, and neither do commands to copy.
- **"Keep"** also stands at texts that another agent owns, such as the sentences of the judge (agent I).
- **To count again:** `folders.py` makes the test folders, `capture.py` walks through the screens into `screens.json`, and `make.py` writes this page. The changes are in the four files `cuts*.txt`.

## The ten biggest cuts

1. **The line under "6 images need you"** (how many were judged and settled). The three lists carry these numbers.
2. **What each list means,** and the second names "(Review)" and "(Rejected)". One name for each thing.
3. **The sentence under a result** that counts what fits, what is open and what is left. The ranking says "fits 3 of 3", and the blue button says what is left.
4. **"Image is bad", "masks are bad"** under "Retake the image" and "Redo the masks".
5. **"It says ..., mask 1 says the same"** in each line about a place. "Background, both others Lamella" is enough.
6. **"The tool accepted mask 2. It found no reason to ask you."** in every row of Accepted, and "No mask is good enough." in every row of Sent back.
7. **The explanations in the Export menu** and of the modes. What stays: "More mistakes can slip through."
8. **"Not connected",** under a notice that says the tool has stopped.
9. **On "Connect your lab":** the line under the title once it is connected, "No image has come in yet" beside an empty list, and two lines about asking.
10. **On the page about models:** how the comparison works. One sentence stays, and the limit: a mistake that all models make does not show.

## Not sure, for Yoel

- **"(Review)" and "(Rejected)"** are the words of the challenge (accept, review, reject). Somebody who compares the app with the brief may look for them. They stay in the docs and the files.
- **"No right answer needed."** on the first page. No button needs it, but it is what the challenge is about. It stays.
- **"Ranking" in the inbox.** Nobody decides anything by "1, 3, 2" in a list. It stays for now, as the challenge asks for a ranking.
- **The names of the materials** ("the thin slab") stay on the sample only. Who brings their own images knows them.
- **The tour** goes from six steps to five: "That image is off your list" says what the person sees.
- **"Open another folder" and "Connect your lab"** leave the inbox, as the name at the top now leads to the first page, which has both.

## Found on the way

- The link "Docs" on the screen with images that look the same led to a page that does not exist. Fixed (`web/series.js`).
- A run in the terminal says "1 need a person", and a mask with a wrong class number gets the same sentence once for each model.

## Words on each screen

| Screen | Words now | Words after | Left |
|---|---|---|---|
| First page | 65 | 57 | 88% |
| Open a folder | 45 | 35 | 78% |
| Open a folder: wrong path | 52 | 42 | 81% |
| Folder found: one mask each | 54 | 37 | 69% |
| Folder found | 37 | 29 | 78% |
| Folder found: lamella chosen | 43 | 35 | 81% |
| Folder found: both folds open | 48 | 35 | 73% |
| Folder found: other numbers | 58 | 40 | 69% |
| Folder found: another object | 103 | 63 | 61% |
| Inbox | 113 | 56 | 50% |
| Inbox: judging | 106 | 58 | 55% |
| Inbox: no progress | 113 | 64 | 57% |
| Inbox: paused | 109 | 55 | 50% |
| Inbox: stopped | 120 | 55 | 46% |
| Inbox: failed | 113 | 59 | 52% |
| Inbox: just finished | 116 | 57 | 49% |
| Inbox: menu of the modes | 154 | 79 | 51% |
| Inbox: Export | 203 | 109 | 54% |
| Inbox: Accepted | 96 | 48 | 50% |
| Inbox: Sent back | 93 | 45 | 48% |
| Notice: the tool has stopped | 135 | 70 | 52% |
| Notice: an agent waits | 127 | 64 | 50% |
| Notice: an agent goes on in 9 seconds | 122 | 65 | 53% |
| Notice: handed back | 125 | 62 | 50% |
| Notice: the lab does not answer | 134 | 64 | 48% |
| Notice: notes of the tool | 142 | 71 | 50% |
| Image: result, needs you | 134 | 83 | 62% |
| Image: what the tool checked | 194 | 143 | 74% |
| Question: A or B | 77 | 65 | 84% |
| Question: after an answer | 83 | 70 | 84% |
| Question: name the material | 82 | 63 | 77% |
| Draw | 49 | 35 | 71% |
| Image: result, some places open | 131 | 82 | 63% |
| Image: your answers fit | 138 | 90 | 65% |
| Image: your answers changed the ranking | 131 | 84 | 64% |
| Image: with your corrections | 133 | 101 | 76% |
| Next image after a decision | 86 | 74 | 86% |
| Image: you accepted it | 104 | 84 | 81% |
| Image: you sent it back | 117 | 86 | 74% |
| Image: no clear mistake | 111 | 74 | 67% |
| Question: what is inside the outline | 51 | 42 | 82% |
| Image: the tool accepted it | 101 | 67 | 66% |
| Image: the tool sent it back | 152 | 97 | 64% |
| Where your models go wrong | 162 | 131 | 81% |
| Images that look the same | 65 | 45 | 69% |
| Images that look the same: one large | 10 | 7 | 70% |
| Inbox: others look the same | 123 | 61 | 50% |
| Inbox: you are done | 106 | 44 | 42% |
| Tour: step 1 | 17 | 15 | 88% |
| Tour: step 2 | 11 | 7 | 64% |
| Tour: step 3 | 14 | 12 | 86% |
| Tour: step 4 | 12 | 10 | 83% |
| Tour: step 5 | 20 | 0 | 0% |
| Tour: step 6 | 15 | 7 | 47% |
| One mask: inbox | 183 | 84 | 46% |
| One mask: image 1 | 79 | 47 | 59% |
| One mask: image 2 | 79 | 47 | 59% |
| An image that could not be read | 64 | 40 | 62% |
| First page: with a folder open | 71 | 63 | 89% |
| Where your models go wrong: nothing to say | 30 | 26 | 87% |
| Volume: inbox | 77 | 29 | 38% |
| Volume: image 1 | 85 | 48 | 56% |
| Volume: image 2 | 93 | 53 | 57% |
| Volume: question | 43 | 27 | 63% |
| Another object: inbox | 117 | 55 | 47% |
| Another object: image 1 | 98 | 55 | 56% |
| Another object: image 2 | 101 | 58 | 57% |
| Another object: question | 38 | 32 | 84% |
| Connect your lab: first page | 82 | 59 | 72% |
| Connect your lab: on this computer | 140 | 72 | 51% |
| Connect your lab: fold open | 141 | 73 | 52% |
| Connect your lab: our network | 120 | 69 | 58% |
| Connect your lab: somewhere else | 100 | 56 | 56% |
| Connect your lab: our network, with a key | 210 | 127 | 60% |
| Connect your lab: somewhere else, with a key | 228 | 132 | 58% |
| Connect your lab: address saved | 170 | 88 | 52% |
| Connect your lab: test failed | 184 | 102 | 55% |
| Connect your lab: change the address | 162 | 80 | 49% |
| Connect your lab: change or disconnect | 73 | 47 | 64% |
| **Together** | **7,823** | **4,702** | **60%** |

## Words of the command line

| Screen | Words now | Words after | Left |
|---|---|---|---|
| maskcheck --help | 403 | 292 | 72% |
| maskcheck run --help | 224 | 159 | 71% |
| maskcheck view --help | 96 | 64 | 67% |
| maskcheck serve --help | 185 | 137 | 74% |
| maskcheck check-folder --help | 89 | 69 | 78% |
| maskcheck check-judge --help | 50 | 43 | 86% |
| maskcheck demo --help | 44 | 39 | 89% |
| maskcheck sample --help | 29 | 29 | 100% |
| maskcheck docs --help | 29 | 29 | 100% |
| maskcheck skill --help | 29 | 29 | 100% |
| maskcheck runn | 19 | 19 | 100% |
| maskcheck run one | 20 | 20 | 100% |
| maskcheck run one --object lamela | 22 | 22 | 100% |
| maskcheck run nowhere --object lamella | 7 | 7 | 100% |
| maskcheck view one | 12 | 12 | 100% |
| maskcheck run one --object lamella | 196 | 178 | 91% |
| maskcheck run one --object lamella (again) | 144 | 126 | 88% |
| maskcheck check-folder one --object lamella | 102 | 87 | 85% |
| maskcheck check-folder lamella --object lamella --picture check.png | 56 | 48 | 86% |
| maskcheck run deep --object vesicle | 59 | 50 | 85% |
| maskcheck run other --object other:Nucleus | 85 | 63 | 74% |
| maskcheck one --object lamella --timeout 2h | 27 | 13 | 48% |
| maskcheck --object lamella | 5 | 5 | 100% |
| maskcheck run lamella --object lamella --error-maps best --pictures best | 207 | 194 | 94% |
| **Together** | **2,139** | **1,734** | **81%** |

## Words in the docs

Done and on `main`. Without code, tables count. What could not be halved is reference: the tables of the result files, the limits and the keys.

| Page | Words before | Words now | Left |
|---|---|---|---|
| README.md | 219 | 178 | 81% |
| checking-images.md | 1687 | 1153 | 68% |
| coding-agent.md | 284 | 235 | 83% |
| on-a-lab-computer.md | 630 | 447 | 71% |
| pipelines.md | 411 | 296 | 72% |
| quick-start.md | 558 | 391 | 70% |
| reading-the-results.md | 1925 | 1466 | 76% |
| receiving-decisions.md | 1494 | 1032 | 69% |
| sending-images.md | 1399 | 990 | 71% |
| what-it-cannot-do.md | 1750 | 1558 | 89% |
| writing-a-judge.md | 1159 | 855 | 74% |
| your-folder.md | 1537 | 1213 | 79% |
| your-models.md | 477 | 345 | 72% |
| all | 13530 | 10159 | 75% |

## Every text: the screens

Each text stands under the first screen that shows it. `N` is any number, `IMAGE` the name of an image, `PATH` a folder.

### First page

| Words | Verdict | New words |
|---|---|---|
| Docs | keep |  |
| Segmentation check | keep |  |
| Accepts the good masks, sends back the bad ones and asks you about the rest. | keep |  |
| No right answer needed. | keep |  |
| Image | cut |  |
| Mask of a model | shorter | Mask |
| Likely wrong | keep |  |
| Try it on sample images | keep |  |
| With a short tour | cut |  |
| Open your own folder | keep |  |
| Your images stay on this computer | keep |  |
| Connect your lab | keep |  |
| New images come in by themselves | keep |  |
| Picture: Berger and Darrow, CC BY N, red added | keep |  |

### Open a folder

| Words | Verdict | New words |
|---|---|---|
| Choose a folder | keep |  |
| Or type where it is | shorter | Or type its path |
| Open | keep |  |
| What it needs | keep |  |
| my-folder | keep |  |
| images a.tif b.tif | keep |  |
| masks | keep |  |
| model_N a.tif b.tif | keep |  |
| One folder for each model. A mask has the name of its image. | shorter | A mask has the name of its image. |
| More about the folder | cut |  |

### Open a folder: wrong path

| Words | Verdict | New words |
|---|---|---|
| There is no folder called nothing in /. | keep |  |

### Folder found: one mask each

| Words | Verdict | New words |
|---|---|---|
| N images in one | keep |  |
| PATH | cut |  |
| Masks from model_N. N other thing is in these folders and not a TIFF, MRC or PNG file, so left out: images/notes.docx. | shorter | Masks from model_N. Left out, as not TIFF, MRC or PNG: images/notes.docx. |
| What is in the images? | keep |  |
| Pick one to start. | cut |  |
| Lamella | keep |  |
| Vesicles | keep |  |
| Placenta | keep |  |
| Another object | keep |  |
| Results are saved in a folder called results inside it | shorter | Results go into its folder results |
| Judge N images | keep |  |
| Another folder | keep |  |

### Folder found

| Words | Verdict | New words |
|---|---|---|
| N images in lamella | keep |  |
| Masks from model_N, model_N and model_N. | keep |  |

### Folder found: lamella chosen

| Words | Verdict | New words |
|---|---|---|
| N is platinum, N is lamella, N is crack, N is vacuum. Not right? | shorter | N platinum, N lamella, N crack, N vacuum. Not right? |

### Folder found: both folds open

| Words | Verdict | New words |
|---|---|---|
| IMAGE, mask from model_N | shorter | IMAGE, model_N |
| Save them here | cut |  |

### Folder found: other numbers

| Words | Verdict | New words |
|---|---|---|
| N images in other | keep |  |
| Your masks use other numbers. What does each one mean? | shorter | What does each number mean? |
| Check in the image that each colour is in the right place. | shorter | Check the colours in the image. |

### Folder found: another object

| Words | Verdict | New words |
|---|---|---|
| What is its name? | shorter | Its name |
| You decide about every image. The tool has no limits for this object, so it only puts the masks in order and marks places to look at. | shorter | You decide about every image. The tool only ranks the masks and marks places. |
| What is each number in your masks? | shorter | What does each number mean? |
| Leave a number empty if it is the same thing. Check in the image that each colour is in the right place. | shorter | Check the colours in the image. |
| For example: Nucleus | keep |  |
| The same | keep |  |

### Inbox

| Words | Verdict | New words |
|---|---|---|
| These are sample images. Nothing you do here is kept. | shorter | Sample. Nothing you do is kept. |
| Take the tour | shorter | Tour |
| Balanced mode | keep |  |
| Export | keep |  |
| N images need you | keep |  |
| The tool judged N images and settled N on its own. Where your models go wrong | shorter | Where your models go wrong |
| Start checking | keep |  |
| Needs you | keep |  |
| (Review) | cut |  |
| The tool is not sure. You decide. | cut |  |
| Accepted | keep |  |
| The best mask is used. | cut |  |
| Sent back | keep |  |
| (Rejected) | cut |  |
| Needs a new image or new masks. | cut |  |
| Error map | keep |  |
| Image, the worst first | shorter | Image |
| Places to check | shorter | Places |
| Ranking of masks | shorter | Ranking |
| Score | keep |  |
| IMAGE | keep |  |
| Biggest doubts | keep |  |
| Is it platinum or lamella? | shorter | Platinum or lamella? |
| Is it lamella or background? | shorter | Lamella or background? |
| Images and masks: Casper Berger and Michele Darrow, Zenodo N, CC BY N. We made them smaller. | shorter | Berger and Darrow, CC BY N, made smaller |

### Inbox: judging

| Words | Verdict | New words |
|---|---|---|
| Judging image N of N | keep |  |
| img_N. About N seconds left | other words | About N seconds left |
| Pause | keep |  |

### Inbox: no progress

| Words | Verdict | New words |
|---|---|---|
| No progress for N seconds | keep |  |
| Still on img_N. Very large images can take this long. | shorter | Still on img_N. Large images can take this long. |

### Inbox: paused

| Words | Verdict | New words |
|---|---|---|
| Paused. N of N images judged | shorter | Paused at N of N |
| What is done is saved. | cut |  |
| Continue | keep |  |

### Inbox: stopped

| Words | Verdict | New words |
|---|---|---|
| N of N images judged. | cut |  |
| Stopped. N of N images judged | shorter | Stopped at N of N |
| The tool was closed before it was done. What is done is saved. | cut |  |

### Inbox: failed

| Words | Verdict | New words |
|---|---|---|
| Something went wrong. N of N images judged | shorter | Stopped at N of N |
| The disk is full. | keep |  |

### Inbox: just finished

| Words | Verdict | New words |
|---|---|---|
| Finished. N images judged | shorter | Finished |

### Inbox: menu of the modes

| Words | Verdict | New words |
|---|---|---|
| How often should it ask you? | keep |  |
| Cautious | keep |  |
| Asks about anything it doubts. | cut |  |
| N images | keep |  |
| Balanced | keep |  |
| Asks when it is not sure. | cut |  |
| Lenient | keep |  |
| Asks only about the hardest. More mistakes can slip through. | shorter | More mistakes can slip through. |
| Your own decisions never change. | keep |  |

### Inbox: Export

| Words | Verdict | New words |
|---|---|---|
| For your software | keep |  |
| N approved masks, ready to use | shorter | N approved masks |
| N images still need you. Opens the folder. | shorter | N images still need you. |
| Error maps | keep |  |
| Where the best masks may be wrong: as TIFF files and as tables, with positions and values. | shorter | TIFF files, and tables of places and values |
| Decisions | keep |  |
| One row per image: accept, review or reject. | shorter | One row for each image |
| Scores and ranking | keep |  |
| One row per mask, best first for each image. | shorter | One row for each mask |
| Your answers | keep |  |
| One row per place you checked. | shorter | One row for each place |
| To look at | keep |  |
| Pictures | keep |  |
| Each image with its mask in colour, and with its error map. | shorter | The mask in colour, beside its error map |
| These are the results of the sample images. | cut |  |

### Inbox: Accepted

| Words | Verdict | New words |
|---|---|---|
| Image | keep |  |
| Places in doubt | shorter | Places |
| none clear | keep |  |
| none | keep |  |

### Notice: the tool has stopped

| Words | Verdict | New words |
|---|---|---|
| The tool has stopped. Nothing you do now is saved, but everything before is. Start the tool and open the same folder again. | shorter | The tool has stopped, so nothing you do now is saved. Start it again and open the same folder. |
| Not connected | cut |  |
| The tool has stopped. This page shows the last it heard. | cut |  |

### Notice: an agent waits

| Words | Verdict | New words |
|---|---|---|
| Your agent waits for you, also when you close this tab. | shorter | Your agent waits for you. |
| Hand back now | keep |  |

### Notice: an agent goes on in 9 seconds

| Words | Verdict | New words |
|---|---|---|
| Done. Your agent carries on in N seconds. | keep |  |
| Not yet | keep |  |

### Notice: handed back

| Words | Verdict | New words |
|---|---|---|
| Done. Your agent carries on from here. You can close this tab. | shorter | Done. You can close this tab. |

### Notice: the lab does not answer

| Words | Verdict | New words |
|---|---|---|
| Your lab's address, https://lab.example, does not answer, as no program is listening there. N messages wait. The tool keeps trying. See why | shorter | https://lab.example does not answer. N messages wait. See why |

### Notice: notes of the tool

| Words | Verdict | New words |
|---|---|---|
| Placeholder scores. This judge is not marked as real, so do not use them. | shorter | Placeholder scores. Do not use them. |
| N masks have no image with the same name, so they are left out: a, b. | shorter | Left out, as they have no image: a, b. |

### Image: result, needs you

| Words | Verdict | New words |
|---|---|---|
| All images | keep |  |
| N images left | shorter | N left |
| Other masks that disagree | keep |  |
| Mask | keep |  |
| Image only | shorter | Image |
| Whole image | keep |  |
| Mask N looks best, but it is likely wrong in N places, shown in red. | shorter | Mask N looks best, but is likely wrong in N places |
| Score: how sure the tool is that mask N is good | shorter | Score |
| N of N | keep |  |
| Send back | keep |  |
| Ask you | keep |  |
| Accept | keep |  |
| Masks, best first | shorter | Best first |
| Mask N | keep |  |
| model_N | keep |  |
| What the tool checked in mask N | shorter | What it checked |
| Where mask N is likely wrong | shorter | Likely wrong |
| Disagree | keep |  |
| It says Background, both others Lamella. | shorter | Background, both others Lamella |
| And N less clear places. | cut |  |
| Check N places | keep |  |
| C | keep |  |
| Accept mask N | keep |  |
| Y | keep |  |
| Or send it back | keep |  |
| Retake the image | keep |  |
| The image is bad | cut |  |
| Redo the masks | keep |  |
| The masks are bad | cut |  |

### Image: what the tool checked

| Words | Verdict | New words |
|---|---|---|
| Platinum | keep |  |
| Vacuum | keep |  |
| The best mask is the same as the others in N% of its pixels. Of the masks we tested with that much agreement, N in N were good. | keep |  |
| Fits the image | keep |  |
| Where the masks differ, this one fits the image best. | keep |  |
| Right shape | keep |  |
| The lamella is in one piece. | keep |  |
| Matches others | keep |  |
| On average, N% of its pixels are the same as in the other masks. | keep |  |

### Question: A or B

| Words | Verdict | New words |
|---|---|---|
| A | keep |  |
| B | keep |  |
| Hold to see the plain image | shorter | Hold for the plain image |
| P | keep |  |
| Place N of N | cut |  |
| Which one fits the image better? | shorter | Which one fits better? |
| Your answer corrects what is between the corners. | keep |  |
| Neither fits, name the material | keep |  |
| E | keep |  |
| Neither fits, draw the edge | keep |  |
| D | keep |  |
| Not sure | keep |  |
| U | keep |  |
| Stop and see the result | shorter | See the result |

### Question: after an answer

| Words | Verdict | New words |
|---|---|---|
| Place N: you chose A. | shorter | You chose A. |
| Undo answer | keep |  |

### Question: name the material

| Words | Verdict | New words |
|---|---|---|
| What is inside the outline? | keep |  |
| protective layer on its edge | keep |  |
| the thin slab | keep |  |
| Crack | keep |  |
| a crack or hole | keep |  |
| empty space | keep |  |
| Background | keep |  |
| what surrounds it | keep |  |
| A mix | keep |  |
| more than one of these | cut |  |
| X | keep |  |
| Back to A and B | shorter | Back |

### Draw

| Words | Verdict | New words |
|---|---|---|
| Draw around the mistake | keep |  |
| Press, hold and follow its edge. For a small one, zoom in first. | shorter | Hold and follow its edge. |
| Cancel | keep |  |

### Image: result, some places open

| Words | Verdict | New words |
|---|---|---|
| Mask N fits what you saw | keep |  |
| It fits your answer. N place is still open. N place is not checked yet. | cut |  |
| Undo last answer | shorter | Undo answer |
| Masks, closest to your answers first | shorter | Closest to your answers first |
| fits N of N | keep |  |
| You said background. Mask N says the same. | shorter | You said background |
| You said not sure. Nothing changed. | shorter | Not sure |
| Check N more place | keep |  |

### Image: your answers fit

| Words | Verdict | New words |
|---|---|---|
| It fits your N answers. N less clear places are left. | cut |  |
| Mark a mistake it missed | keep |  |
| Check N less clear places | keep |  |

### Image: your answers changed the ranking

| Words | Verdict | New words |
|---|---|---|
| It fits your N answers. Your answers fit mask N better than mask N, so you see mask N now. It has N place of its own to check. | shorter | It fits your answers better than mask N. |
| You said lamella. Mask N says the same. | shorter | You said lamella |

### Image: with your corrections

| Words | Verdict | New words |
|---|---|---|
| Corrected | keep |  |
| Before | keep |  |
| Mask N, with your corrections | keep |  |
| N places changed, shown brighter in the image. Mask N fits without changes. N less clear places are left. | shorter | N places changed. Mask N fits without changes. |
| Was background, now lamella. | shorter | Background, now lamella |
| Put back | keep |  |
| Accept mask N with my corrections | shorter | Accept with my corrections |
| Accept without my corrections | keep |  |

### Next image after a decision

| Words | Verdict | New words |
|---|---|---|
| : mask N accepted, with your corrections. | keep |  |
| Undo decision | keep |  |

### Image: you accepted it

| Words | Verdict | New words |
|---|---|---|
| You accepted mask N, with your corrections | keep |  |

### Image: you sent it back

| Words | Verdict | New words |
|---|---|---|
| : sent back. Next step: Retake the image. | shorter | : sent back. Next: retake the image |
| You sent this back | keep |  |
| Next step: Retake the image. | shorter | Next: retake the image |
| What should happen next? | keep |  |

### Image: no clear mistake

| Words | Verdict | New words |
|---|---|---|
| No clear mistake, but N places to check | keep |  |
| There, only some of the other masks disagree with mask N. | cut |  |
| N less clear places | keep |  |

### Question: what is inside the outline

| Words | Verdict | New words |
|---|---|---|
| Something else | keep |  |

### Image: the tool accepted it

| Words | Verdict | New words |
|---|---|---|
| The tool accepted mask N | keep |  |
| This mask is used, unless you decide otherwise. | cut |  |
| N places in doubt | keep |  |
| Check one place | keep |  |

### Image: the tool sent it back

| Words | Verdict | New words |
|---|---|---|
| The tool sent this back | keep |  |
| No mask is good enough. It needs a new image or new masks, unless you accept one. | shorter | No mask is good enough. |
| It says Lamella, both others Platinum. | shorter | Lamella, both others Platinum |
| It says Lamella, both others Background. | shorter | Lamella, both others Background |
| It says Platinum, both others Background. | shorter | Platinum, both others Background |
| It says Platinum, both others Lamella. | shorter | Platinum, both others Lamella |

### Where your models go wrong

| Words | Verdict | New words |
|---|---|---|
| Where your models go wrong | keep |  |
| N images. The model with the largest wrong area comes first. Nobody knows the right answer here, so each model is compared with the others, and with your N answers. Correct the images shown first, then retrain. | shorter | Each model against the others and your N answers, the worst first. Correct these images, then retrain. |
| Save this list | keep |  |
| model_N marks Lamella where the others say Background | keep |  |
| In N of N images. | keep |  |
| Marks Lamella where the others say Platinum | keep |  |
| No single kind of mistake stands out. | keep |  |
| Marks Vacuum where the others say Lamella | keep |  |
| Marks Vacuum where the others say Background | keep |  |
| Marks Lamella where the others say Background | keep |  |
| Marks Platinum where the others say Lamella | keep |  |
| Marks Platinum where the others say Background | keep |  |
| model_N marks Background where the others say Lamella | keep |  |
| Marks Background where you say Lamella | keep |  |
| A mistake that all models make does not show here. Your answers count more than the other masks. | shorter | A mistake that all models make does not show here. |

### Images that look the same

| Words | Verdict | New words |
|---|---|---|
| N more images look the same | keep |  |
| Look at each mask and untick the ones that look wrong. You check those one by one later. | shorter | Untick the masks that look wrong. You check those later. |
| You accepted this one | shorter | Accepted |
| Accept | cut |  |
| Accept these N | keep |  |
| Hold to see the plain images | shorter | Hold for the plain images |
| Not now | keep |  |
| N | keep |  |

### Images that look the same: one large

| Words | Verdict | New words |
|---|---|---|
| Close | keep |  |
| Esc | keep |  |

### Inbox: others look the same

| Words | Verdict | New words |
|---|---|---|
| The tool judged N images and settled N on its own. You settled N. Where your models go wrong | shorter | Where your models go wrong |
| N images look like IMAGE, which you accepted. See their masks | shorter | N images look like IMAGE. See their masks |

### Inbox: you are done

| Words | Verdict | New words |
|---|---|---|
| Nothing needs you | keep |  |
| You are done | cut |  |
| All N images have an outcome. N masks are approved. Decisions, scores and your answers are under Export. | shorter | N masks are approved. |
| Open the approved masks | keep |  |

### Tour: step 1

| Words | Verdict | New words |
|---|---|---|
| The tool is not sure about these | keep |  |
| Your answers correct their masks. | keep |  |
| Skip the tour | shorter | Skip |
| Next | keep |  |

### Tour: step 2

| Words | Verdict | New words |
|---|---|---|
| Blue is your next step | keep |  |
| Click it. | cut |  |

### Tour: step 3

| Words | Verdict | New words |
|---|---|---|
| Look, then click your answer | keep |  |
| It goes into the mask. | keep |  |

### Tour: step 4

| Words | Verdict | New words |
|---|---|---|
| Mask N fits your answers | keep |  |
| Accept it to finish. | keep |  |

### Tour: step 5

| Words | Verdict | New words |
|---|---|---|
| N of N | cut |  |
| That image is off your list | cut |  |
| You can open it again and change your mind. | cut |  |
| Skip the tour | cut |  |
| Next | cut |  |

### Tour: step 6

| Words | Verdict | New words |
|---|---|---|
| Take the results with you | keep |  |
| The approved masks, your decisions and all scores. | cut |  |
| Finish | keep |  |

### One mask: inbox

| Words | Verdict | New words |
|---|---|---|
| Open another folder | cut |  |
| The tool judged N images. | cut |  |
| N other thing is in these folders and not a TIFF, MRC or PNG file, so left out: images/notes.docx. | shorter | Left out, as not TIFF, MRC or PNG: images/notes.docx. |
| N images have only one or two masks, and the extra file for those is not here. So the tool cannot say where they are wrong. How to get the file: Docs, Your folder, One or two masks. | shorter | The extra file for one or two masks is missing, so the tool cannot say where they are wrong. How to get it |
| Looks worst. N more like it | keep |  |
| With one mask, the tool cannot say where it is wrong. Look for yourself. | shorter | Look for yourself |
| cannot tell | keep |  |
| one mask | keep |  |
| Connect your lab | cut |  |

### One mask: image 1

| Words | Verdict | New words |
|---|---|---|
| Look for yourself | keep |  |
| With one mask, the tool cannot say where it is wrong. | keep |  |
| Mark a mistake | keep |  |
| Score: how sure the tool is that mask N is good | cut |  |
| It cannot tell for this kind of image. | cut |  |

### An image that could not be read

| Words | Verdict | New words |
|---|---|---|
| There is no image to show. | cut |  |
| The image could not be read. It may be damaged, or not a TIFF, MRC or PNG file. | keep |  |
| Fix the file and run the tool again. The image then comes back here by itself. | shorter | Fix the file and run the tool again. |

### First page: with a folder open

| Words | Verdict | New words |
|---|---|---|
| one | keep |  |
| Go on | keep |  |

### Where your models go wrong: nothing to say

| Words | Verdict | New words |
|---|---|---|
| This page compares models, so it needs masks of two or more, each in a folder with the model's name. | shorter | This needs the masks of two or more models, each in a folder with its name. |

### Volume: inbox

| Words | Verdict | New words |
|---|---|---|
| N image needs you | keep |  |
| The tool judged N images and settled N on its own. | cut |  |
| N slices | keep |  |
| No clear mistake. Check N places. | shorter | No clear mistake |

### Volume: image 1

| Words | Verdict | New words |
|---|---|---|
| Vesicle | keep |  |
| Slice N of N | keep |  |
| Tall bars have more to check | cut |  |

### Volume: image 2

| Words | Verdict | New words |
|---|---|---|
| N image left | shorter | N left |

### Volume: question

| Words | Verdict | New words |
|---|---|---|
| a small round bubble | cut |  |
| Not a vesicle | keep |  |

### Another object: image 1

| Words | Verdict | New words |
|---|---|---|
| Nucleus | keep |  |
| Membrane | keep |  |

### Another object: image 2

| Words | Verdict | New words |
|---|---|---|
| N more like it | keep |  |

### Connect your lab: first page

| Words | Verdict | New words |
|---|---|---|
| Your lab's software sends each image here by itself, and gets the decision back. | shorter | Your software sends each image and gets the decision back. |
| Where does the software run that makes your masks? | shorter | Where does your software run? |
| On this computer | keep |  |
| On another computer in our network | shorter | In our network |
| Somewhere else | keep |  |
| For example a cluster or a cloud | shorter | A cluster or a cloud |
| Where should the images be kept? | keep |  |
| Choose a folder on this computer. It can be a new one. | shorter | A new folder, or an empty one |
| Folder | cut |  |
| Choose | keep |  |
| Connect | keep |  |

### Connect your lab: on this computer

| Words | Verdict | New words |
|---|---|---|
| Your lab's software sends each image here by itself, and gets the decision back. | cut |  |
| Images are kept in PATH, as Lamella. Change or disconnect | shorter | PATH, Lamella. Change or disconnect |
| Send images | keep |  |
| No image has come in yet | cut |  |
| Terminal | keep |  |
| Python | keep |  |
| curl http://N.N:N/cases \ | keep |  |
| -F case=my-image \ | keep |  |
| -F image=@image.tif \ | keep |  |
| -F model_N=@mask.tif | keep |  |
| Copy | keep |  |
| Change the names to your own. Or save the files in the folder above, and the tool finds them. More about sending | shorter | More about sending |
| Get the decisions | keep |  |
| No address yet | keep |  |
| We call your address | other words | The tool calls you |
| Your software asks us | other words | You ask the tool |
| Your lab's address | keep |  |
| The tool calls it each time something is decided. | shorter | The tool calls it for each decision. |
| Save | keep |  |
| What a message holds | shorter | More about messages |
| Activity | keep |  |
| Nothing yet. | other words | Nothing yet |
| How to start it like this next time | shorter | As a command |
| Let a coding agent set this up | cut |  |
| https://lab.example/decisions | keep |  |

### Connect your lab: fold open

| Words | Verdict | New words |
|---|---|---|
| maskcheck serve PATH --object lamella --port N | keep |  |

### Connect your lab: our network

| Words | Verdict | New words |
|---|---|---|
| It needs a key to get in, which you get now. It can only send images and hear decisions. This page and your images stay on this computer. | shorter | With a key, other computers can send images and hear decisions. They never see this page or your images. |
| Let other computers send images | keep |  |
| If this computer asks whether to accept incoming connections, click Allow. | shorter | If this computer asks about incoming connections, click Allow. |

### Connect your lab: somewhere else

| Words | Verdict | New words |
|---|---|---|
| First get a key here. Then Tailscale or a web server on this computer lets the calls in, encrypted. | shorter | First get a key. Then Tailscale or a web server lets the calls in, encrypted. |

### Connect your lab: our network, with a key

| Words | Verdict | New words |
|---|---|---|
| Your key. Copy it now, as it is shown only once. It is in the examples below too. | shorter | Your key. Copy it now: it is shown only once. |
| KEY | keep |  |
| New key | keep |  |
| Turn off | keep |  |
| Try it at the other computer. It must answer: It works. | shorter | Try it there. It must answer: It works. |
| curl http://N.N:N/cases | keep |  |
| No answer, or the number has changed? Use this computer's name: http://lab-computer:N/cases | shorter | No answer? Try http://lab-computer:N/cases |
| N images from N.N, the last at TIME | keep |  |
| N.N was refused, TIME: it sent a wrong key | keep |  |
| These calls are not encrypted, so others in your network could read them, and the key. "Somewhere else" shows how to avoid that. | shorter | Not encrypted: others in your network could read the images and the key. |
| Change the names to your own. More about sending | shorter | More about sending |

### Connect your lab: somewhere else, with a key

| Words | Verdict | New words |
|---|---|---|
| Let the calls in. Run one of these on this computer. | shorter | Run one of these on this computer. |
| Tailscale joins your computers in a private network. This prints the address to use. | shorter | Tailscale, a private network. It prints the address to use. |
| tailscale serve --bg N | keep |  |
| Caddy is a web server with HTTPS. Use a name that leads to this computer. | shorter | Caddy, a web server. Use a name that leads to this computer. |
| caddy reverse-proxy --from masks.your-lab.example --to N.N:N | keep |  |
| Address others use | keep |  |
| Ask about one image, or for everything that was decided since you last asked. Nothing has to reach your software from outside. | cut |  |
| # One image | keep |  |
| curl http://N.N:N/cases/my-image | keep |  |
| # All decisions. Next time, put the answer's "next" in place of N | keep |  |
| curl "http://N.N:N/decisions?after=N" | keep |  |
| What an answer holds | shorter | More about answers |
| https://masks.your-lab.example | keep |  |

### Connect your lab: address saved

| Words | Verdict | New words |
|---|---|---|
| No message has arrived yet | cut |  |
| Decisions go to http://N.N:N/… | keep |  |
| Signing secret. Your software uses it to check that a message is really from this tool. Copy it now, as it is shown only once. | shorter | Signing secret, to check that a message is from this tool. Copy it now: it is shown only once. |
| whsec_KEY | keep |  |
| Send a test message | keep |  |
| Change address | keep |  |
| Nothing waits to be sent. | cut |  |

### Connect your lab: test failed

| Words | Verdict | New words |
|---|---|---|
| It did not arrive. http://N.N:N does not answer, as no program is listening there. | keep |  |

### Connect your lab: change the address

| Words | Verdict | New words |
|---|---|---|
| New address, in place of http://N.N:N/… | keep |  |
| The new address gets what still waits and all that follows, not what the old one already has. | shorter | It gets what still waits, not what the old one already has. |
| Stop sending | keep |  |

### Connect your lab: change or disconnect

| Words | Verdict | New words |
|---|---|---|
| Change the folder or what is in the images | shorter | Change the folder or the object |
| Images that came in stay in the folder they are in. Your lab sends to the same address, with the same key. | shorter | Old images stay where they are. The address and the key stay the same. |
| All images are judged again. | keep |  |
| Change | keep |  |
| Disconnect | keep |  |

## Every text: the page, in rare states

### First page and folder (start.js, kinds.js)

| Words | Verdict | New words |
|---|---|---|
| Used before | keep |  |
| N others. Type the first letters. | keep |  |
| Waiting for the folder window | keep |  |
| This computer has no folder window for the tool to open. Type where the folder is. | shorter | This computer cannot open a folder window. Type the path. |
| Choose a folder, or type where it is. | shorter | Choose a folder, or type its path. |
| No masks. | keep |  |
| N images without a mask: the tool will ask you about them. | shorter | N images have no mask, so they will need you. |
| The images that are being judged now will wait. Open their folder again to carry on. | keep |  |
| Reading the first masks (on the button and under the question) | shorter | Reading the first masks (on the button only) |
| Reading the files | keep |  |
| With one or two masks it finds loose pieces and borders in odd places, and can miss other mistakes. | cut |  |
| Is the mask the right way up? | keep |  |
| If it is upside down, save the masks as MRC files too. More about this | keep |  |
| Every number above N is vesicle. Not right? | keep |  |

### Inbox (app.js)

| Words | Verdict | New words |
|---|---|---|
| Waiting for new images. N images judged so far. | shorter | Waiting for new images |
| N of N images could not be judged. They are under Needs you. | shorter | N of N images could not be judged |
| For the images in this folder, all three give the same result. | shorter | All three give the same result here. |
| The limits for accepting were set on other models' masks. Look through some of these first. | shorter | The limits were set on other models' masks. Look through some of these first. |
| The tool accepted mask N. It found no reason to ask you. | shorter | Mask N |
| No mask is good enough. (the same in every row of Sent back) | cut |  |
| You accepted mask N beside X, which looks the same, corrected in N places. | shorter | You: mask N, like X, corrected in N places |
| You sent it back. Next step: Retake the image. | shorter | You: retake the image |
| New images look worse. Check the first | keep |  |
| N new images. Update the list | keep |  |
| Nothing here yet. Images appear here as the tool judges them. | shorter | Nothing here yet |
| No images here. Images appear here once you or the tool decide on them. | shorter | No images here |
| No approved masks yet | keep |  |
| N more held back. X | keep |  |
| N more on the way. | keep |  |
| Saves one zip file. | cut |  |
| Masks and tables are always up to date in PATH. Error maps and pictures are as of now. | shorter | Also in PATH |
| The folder with the approved masks is open. | shorter | The folder is open. |
| The download of the approved masks has started. | shorter | Download started. |
| Error maps of N masks saved. The folder is open. | shorter | Error maps of N masks saved. |
| Saved X.csv to your downloads. | keep |  |
| X.csv could not be saved. Is the tool still running? | keep |  |

### Notices (app.js)

| Words | Verdict | New words |
|---|---|---|
| The tool is not answering. | keep |  |
| The tool gave an answer this page does not understand. Reload the page. | shorter | Something went wrong. Reload the page. |
| Nothing needs you. Your agent waits until you hand back. | shorter | Your agent waits until you hand back. |
| Not saved. X | keep |  |

### Why an image is held back (app.js: never cut, only shorter)

| Words | Verdict | New words |
|---|---|---|
| You changed your answers after you accepted this mask. Look at it and decide again. | shorter | You changed your answers after you accepted this mask. Decide again. |
| You accepted a mask before. Its files have changed since, so decide again. | keep |  |
| You sent this back before. Its files have changed since, so decide again. | keep |  |
| You sent this same image back before. | keep |  |
| The best mask is one you turned down before. | keep |  |
| You found a mistake in the mask the tool ranks first. | keep |  |
| The image changed after its masks came, so they may not belong to it. | keep |  |
| The tool leaves this one to you (as the heading over one of these lines) | shorter | (the line itself is the heading) |

### One image (app.js)

| Words | Verdict | New words |
|---|---|---|
| This mask may be wrong in N places, shown in red. | shorter | This mask may be wrong in N places |
| Where it may be wrong | shorter | May be wrong |
| It says Background. The tool doubts that. | shorter | Background |
| Look for yourself | keep |  |
| With one mask, the tool cannot say where it is wrong. | keep |  |
| Nothing stands out, so look for yourself. Nowhere do most of the other masks disagree with mask N. They can all share a mistake. | shorter | Nothing stands out, so look for yourself. All masks can share a mistake. |
| This mask does not fit what you saw. It is wrong in the place you checked. | shorter | This mask does not fit what you saw |
| No mask fits what you saw. Every mask is wrong in the places you checked. | shorter | No mask fits what you saw |
| Mask N is wrong in N of the N places you checked | keep |  |
| Mask N comes closest to what you saw. It fits N of your N answers. | shorter | Mask N comes closest to what you saw |
| Mask N fits part of what you saw. It fits N of your N answers. | shorter | Mask N fits part of what you saw |
| You were not sure. One place is still open. Look at the whole image and decide. | shorter | You were not sure. Look at the whole image and decide. |
| This is your call. The mask is wrong in places you checked. | shorter | This mask is wrong in places you checked. |
| Accept mask N anyway | keep |  |
| Look again at the open place | keep |  |
| Check the next N of N | keep |  |
| It says X. The others draw it a little differently. | shorter | X. The others draw it a little differently |
| You drew somewhere else. This place is still open. | keep |  |
| Place N: you drew it yourself. | shorter | You drew it yourself. |
| Answer lamella for places N and N too | keep |  |
| Back to place N | keep |  |
| Draw it again | keep |  |
| Remove it | keep |  |
| The image could not be loaded. Reload the page to try again. | shorter | The image could not be loaded. Reload the page. |
| The masks could not be loaded. Reload the page to try again. | shorter | The masks could not be loaded. Reload the page. |
| protective layer on its edge, the thin slab, a crack or hole, empty space, what surrounds it (under the names of the materials) | shorter | (only on the sample: who brings their own images knows their materials) |

### Images that look the same (series.js)

| Words | Verdict | New words |
|---|---|---|
| These are the first N. | keep |  |
| Accept (beside each ticked box) | cut |  |
| Check it later | keep |  |
| Could not be loaded | keep |  |
| Check them one by one | keep |  |
| N masks accepted. Undo | keep |  |

### Where your models go wrong (models.js)

| Words | Verdict | New words |
|---|---|---|
| Comparing the masks of all images. | shorter | Comparing the masks |
| and N like it | keep |  |

### Tour (app.js)

| Words | Verdict | New words |
|---|---|---|
| One moment. The tool is still judging the images. | shorter | The tool is still judging the images |
| Your answers corrected the mask. What changed is brighter in the image. Accept it to finish. | shorter | Your answers corrected the mask. Accept it to finish. |
| Mask N fits best now. So it moved to first place. Accept it to finish. | shorter | Mask N fits best now. Accept it to finish. |
| Some places are still open. Click blue to go on. | shorter | Some places are still open |
| No mask is clearly right. Accept one anyway, or send the image back. | keep |  |

### Connect your lab (connect.js, agent G is changing it)

| Words | Verdict | New words |
|---|---|---|
| All images are judged again. You decided about N images. They come back to you. | keep |  |
| The tool runs in a container here. Put a password in X in its settings, and start it again. Other computers then get in with that password. How | keep |  |
| The command that started the tool let other computers in. The key is the password you gave it. | keep |  |
| Other computers can still send images with the key. Turn off | keep |  |
| Other computers cannot get in now. X The tool keeps trying. | shorter | Other computers cannot get in now. X |
| No other computer has called yet. You see it here when one does. | shorter | No other computer has called yet. |
| N messages wait, and go out when you save an address. | keep |  |
| It arrived. X answered with status N, in N seconds. | shorter | It arrived. |
| It was not taken. X answered with status N, in N seconds. | shorter | It was not taken. X answered with status N. |
| The tool has stopped sending. A test message that arrives starts it again. | keep |  |
| The old one works for one more day. | keep |  |
| One program does both: it sends your images and waits for the decisions. It is below. | cut |  |

### The public demo (demo/demo.js, agent D is changing it)

| Words | Verdict | New words |
|---|---|---|
| This is a demo with sample images. To check your own, install the tool. | shorter | Demo. For your own images, install the tool |
| Watch it judge N images | keep |  |
| On your own images. This demo shows finished results and cannot open your files or connect to a lab. The tool does both, on your own computer, and your images stay there. How to install it | cut |  |
| We made the pictures smaller, and added the red. What you answer here stays in this browser. | shorter | Made smaller, red added. Your answers stay in this browser. |
| A replay of a real run, faster. Skip to the end | keep |  |
| Demo with finished results. Answers stay in this browser. | shorter | Demo. Answers stay in this browser. |
| The tour runs on a copy of the images. Your own answers are kept. Back to them | shorter | The tour runs on a copy. Back to your answers |

## Every text: the command line

| Words | Verdict | New words |
|---|---|---|
| Judges the masks that models drew on microscope images. It accepts the good ones, sends back the bad ones, and asks you about the rest. | shorter | Judges masks that models drew on microscope images: accepts the good ones, sends back the bad ones, asks you about the rest. |
| the same in the terminal, without a page | shorter | the same without a page |
| open the inbox on sample images that come with the tool | shorter | try it on sample images |
| judge a folder without opening a page | shorter | judge a folder without a page |
| open the inbox on results you already have, and judge nothing | shorter | open results, and judge nothing |
| copy the sample images to a new folder, to try things on | shorter | copy the sample images to a new folder |
| the docs as plain text. Without a name: the list of pages | shorter | list the docs, or print one page |
| for a lab: the inbox, a watched folder, and cases by web call | shorter | for a lab: take images by web call or in a folder |
| check that a judge of your own returns what the tool needs | shorter | check a judge of your own |
| before a run: did every image find its masks, and what do the class numbers mean? | shorter | check the files and the class numbers, and judge nothing |
| save the skill for coding agents in a folder, for example ~/.claude/skills | shorter | save the skill for coding agents in a folder |
| what is in the images. Needed once for each folder. For example other:Nucleus | shorter | what is in the images. Needed once for each folder |
| what the numbers in your masks mean, if they are not ours: 10=lamella,20=platinum. Also needed once | shorter | what other class numbers mean: 10=lamella,20=platinum |
| how often it asks you (balanced, unless you chose another) | shorter | how often it asks you (default: balanced) |
| where results go (default: a folder called results inside the one you open) | shorter | where results go (default: results, inside your folder) |
| the number at the end of the page's address | shorter | port of the page |
| for scripts and coding agents: end when no image needs a person any more, and print what happened as JSON | shorter | for scripts and agents: end when no image needs a person, and print JSON |
| with --wait: the longest to wait, such as 30m or 2h | other words | with --wait: wait at most this long, such as 30m or 2h |
| also save where each mask may be wrong, as TIFF files and as tables: of the best mask of each image, or of all masks | shorter | also save error maps, of the best mask of each image or of all |
| also save pictures to look at: each image with its mask in colour, and with its error map | shorter | also save pictures of the masks in colour, beside their error maps |
| end with 3 if images still need a person, instead of 0 | shorter | end with 3 if images need a person |
| images judged at the same time (default: up to 4). Big volumes always run one by one | shorter | images judged at the same time (default: up to 4) |
| a judge of your own, in place of the one that comes with the tool | shorter | use a judge of your own |
| the folder with your images and masks | cut |  |
| the folder with your images, or the one with the results | cut |  |
| print what happened as one JSON object, and everything else on stderr | shorter | print one JSON object on stdout, and all else on stderr |
| keep going and judge new images as they land | other words | keep going, and judge new images as they come |
| your own address, which is told each decision | shorter | send each decision to this address |
| a second address that takes cases from other computers. Needs a password in MASKCHECK_PASSWORD | shorter | let other computers send images to this address. Needs MASKCHECK_PASSWORD |
| what to call it on: the sample image for lamella (the default), or a small made-up volume | shorter | lamella (default): a sample image. Else: a small made-up volume |
| save a picture of some images with each class in a colour, to look at | shorter | save some images with their classes in colour |
| Leave this window open while you work. Press Ctrl-C to stop. | shorter | Keep this window open. Press Ctrl-C to stop. |
| PLACEHOLDER SCORES. Do not use them: this judge does not say that it is real. When it is, its file says: | shorter | PLACEHOLDER SCORES. Do not use them. When this judge is tested, add to its file: |
| To see it on your own computer, type this there, and then open the address: | shorter | To open it from your own computer, type this there first: |
| The scores and decisions are in | shorter | Scores and decisions: |
| The approved masks are in | shorter | Approved masks: |
| error maps are in | shorter | error maps: |
| pictures are in | shorter | pictures: |
| To open the N images that need you: | shorter | To check these N images: |
| To open the N image that needs you: | shorter | To check this N image: |
| N other thing is in these folders and not a TIFF, MRC or PNG file, so left out: | shorter | Left out, as not TIFF, MRC or PNG: |
| N of N cases were already judged. | other words | N of N images were judged before. |
| You decide about every image. The tool has no limits for this object, so it only puts the masks in order and marks places to look at. | shorter | You decide about every image. The tool only ranks the masks and marks places. |
| Nobody has looked yet whether the numbers mean the right things. Add --picture check.png, and look at it. | shorter | Do the numbers mean the right things? Add --picture check.png, and look at it. |
| The picture is in check.png. Look at it: does each colour lie on the right thing? The tool cannot know that. | shorter | Look at check.png: is each colour on the right thing? The tool cannot know that. |
| How much of the images each class covers, on average: | shorter | How much of an image each class covers: |
| --timeout, --exit-code, --error-maps and --pictures need --wait here. On the page, the error maps and pictures are under Export. Without a page: | shorter | These options need --wait here. Without a page: |

Everything else it prints stays.

## Every text: messages from Python

For the page, the terminal and a lab's software. The sentences of the judge (`judge/`) are agent I's, so they are not here. `{…}` is a value.

### approved.py

| Words | Verdict | New words |
|---|---|---|
| The folder approved is not up to date. {…} | keep |  |
| The folder approved also holds {…}, which did not come from this tool. | keep |  |
| Its files changed or are gone, so run the tool again. | keep |  |
| It is being copied. | keep |  |
| It is not copied yet. | keep |  |
| Its files changed, so it must be judged again. | keep |  |
| {…} is accepted, but its mask is not here. {…} | keep |  |
| This folder is not complete. | keep |  |
| The old mask, {…} in the folder approved, cannot be taken away. If another program has it open, close it there and try again. | keep |  |
| {…} wait{…} for a person: {…}. | keep |  |
| {…} {…} not judged yet. | keep |  |
| To go on: {…} | keep |  |
| This file goes away by itself when nothing is left to do. | keep |  |

### correct.py

| Words | Verdict | New words |
|---|---|---|
| The mask from {…} | keep |  |
| That is too small. Zoom in and draw it again. | keep |  |
| Your answers changed in another window. Look at the image again before you accept it. | keep |  |
| The file of this mask changed or is gone, so it cannot be corrected. Run the tool again on this folder. | keep |  |
| The results of this image cannot be read any more. Run the tool again on this folder. | keep |  |
| Your masks have no number for {…}, so the corrected mask cannot be written. Accept it as it came in, or open the folder again and say which number means {…}. | keep |  |

### errormaps.py

| Words | Verdict | New words |
|---|---|---|
| The results of {…} cannot be read any more. Run the tool again on this folder. | keep |  |
| {…} holds {…}, which did not come from this tool. Move it away, and try again. | keep |  |
| There is no error map to save. With one or two masks for each image, the tool cannot say where they are wrong. | keep |  |
| There is nothing to draw yet. | keep |  |

### judging.py

| Words | Verdict | New words |
|---|---|---|
| The image is fine, the judge is not. Fix the judge and run the tool again. | keep |  |
| No clear mistake. Check {…} place{…}. | keep |  |
| With {…}, the tool cannot say where {…} wrong. Look for yourself. | keep |  |
| Some parts look wrong. | keep |  |
| This volume is too big for this computer. | keep |  |
| It needs about {…} GB of memory and there are {…} GB. | keep |  |
| Run the tool on a bigger computer, or cut the volume into parts. | keep |  |
| Open the folder again and choose another object, or use --object. | keep |  |
| There is no mask for this image. | keep |  |
| No folder in masks has a file with the same name. | keep |  |
| There is no judge at {…}. Write it as path/to/file.py:function. | keep |  |
| There is no function called {…} in {…}. | keep |  |
| {…}.cuts are in the wrong order. A more cautious mode must accept later and send back later: {…}. | keep |  |
| Is it {…} or {…}? | keep |  |
| The judge failed on this image. | keep |  |
| The judge gave an answer the tool cannot use. | keep |  |
| The tool found no reason to ask you. | keep |  |
| The judge in {…} needs the package {…}, which is not installed beside this tool. How to add it: Docs, Writing a judge, Bigger judges. | keep |  |
| The judge in {…} could not be loaded. {…}: {…} | keep |  |
| {…}.cuts must give two numbers for each of {…}: accept from, send back below. Both from 0 to 1. | keep |  |
| This image could not be judged. | keep |  |
| Look at the files of this image and run the tool again. | shorter | Check its files and run the tool again. |
| But nobody has set limits for this object, so a person decides. | keep |  |
| So the tool asks you. | keep |  |
| Fix the file and run the tool again. The image then comes back here by itself. | shorter | Fix the file and run the tool again. |

### kinds.py

| Words | Verdict | New words |
|---|---|---|
| The object {…} needs {…}, and {…} {…}. Is it the right object? | keep |  |
| {…} is too long. Use at most 40 characters. | keep |  |
| {…} has a character in it that cannot be used. Leave out &lt; > & = , and quotes. | keep |  |
| There is no kind of object called {…}{…}{…}. Choose one of {…}, or other:NAME for anything else. | keep |  |
| The object cannot be called Background, as that is the name for everything around it. | keep |  |
| Say what the object is, for example {…}:Nucleus. | keep |  |
| The name of what is in the images | keep |  |
| The name of number {…} | keep |  |
| The image does not hold plain numbers. | keep |  |
| Write --numbers as number=name, with commas between them, for example 10=lamella,20=platinum. This part does not fit: {…}. | keep |  |
| --numbers gives two meanings to {…}. | keep |  |
| {…} cannot be a number in a mask. Use whole numbers from 0 to {…}. | keep |  |
| All numbers are background, so nothing would be left to check. | keep |  |
| some of these images are | keep |  |
| Those are {…} different names, and the page can show {…}. Give some numbers the same name, or call them background. | keep |  |
| Number {…} cannot be {…}. {…} has: {…}. | keep |  |

### lab.py

| Words | Verdict | New words |
|---|---|---|
| A person accepted a corrected mask and changed the answers after that. | keep |  |
| A person decided about this image before, and the files have changed since. | keep |  |
| A person sent this same image back before. | keep |  |
| The best mask is one that a person turned down before. | keep |  |
| A person found a mistake in the mask the tool ranks first. | keep |  |
| The image changed after its masks came, so they may not belong to it. | keep |  |
| A test of the connection. This is not a decision. | keep |  |
| has a name that this computer cannot find | keep |  |
| does not answer, as no program is listening there | keep |  |
| does not answer within 20 seconds | keep |  |
| has a certificate that this computer does not trust | keep |  |
| does not speak HTTPS | keep |  |
| ends the call without an answer | keep |  |
| {…} is too long. Use at most 100 characters. | keep |  |
| {…} cannot be used as a file name. Use letters, numbers, - and _. | keep |  |
| {…} ends in {…}. Leave that out. | keep |  |
| A person asked for {…}. | keep |  |
| This signing secret was shown before. Make a new one. | keep |  |
| {…} to the message about {…} | keep |  |
| {…} to the messages about {…} images | keep |  |
| {…} has other things in it. Choose an empty folder, or one that holds the folders images and masks. | keep |  |
| The folders images and masks must be on the same disk as the folder they are in. | keep |  |
| {…} cannot be used: {…}. | keep |  |
| The upload stopped before its end. | keep |  |
| There is no mask. Send each mask in a field with the name of its model, for example model_1. | keep |  |
| The image's file name | keep |  |
| The name {…} is too close to {…}, which is already here. Use another name. | keep |  |
| There is no case called {…}, so send its image too, in the field image. | keep |  |
| A person corrected it and accepted it. | keep |  |
| A person accepted it. | keep |  |
| The best mask scores above the limit of this mode. | keep |  |
| There is no case called {…}. | keep |  |
| The lab's address cannot be used. It must look like https://lab.example/decisions. | keep |  |
| This account has no home folder, so the lab's address cannot be kept. Give it with --notify. | keep |  |
| The connection to your lab was saved in {…}, and cannot be read from there. Delete that file, and set it up again. | keep |  |
| The connection to your lab could not be saved in {…}: {…}. Make that folder one you may write in, or give all of it when you start the tool: --notify with {…}, and --listen with {…}. | keep |  |
| The signing secret cannot be used. It must be whsec_ and then 24 to 64 random bytes in base64. Is {…} right? | keep |  |
| Save an address first. | keep |  |
| Decisions do not reach {…}: it {…}. They wait here. {…}. | keep |  |
| answers with error {…} | keep |  |
| The upload has a field that is too long. | keep |  |
| The upload has a name in it that is not UTF-8 text. | keep |  |
| The name of the case | keep |  |
| The field case is for the name of the case, not for a file. | keep |  |
| The mask name {…} | keep |  |
| The upload has two files for {…}. | keep |  |
| The upload has more than {…} files. | keep |  |
| There is no image. To add masks to a case you sent before, put its name in the field case. | keep |  |
| The case has no name. Put one in the field case. | keep |  |
| There is a file called {…} in the folder masks, so no model can have that name. | keep |  |
| {…} takes decisions again. | keep |  |
| The field {…} holds text and not a file. With curl, put an @ in front of the file's name. | keep |  |
| The upload has two names for the case. | keep |  |
| The file for {…} is not a TIFF, MRC or PNG file. | keep |  |
| The mask name {…} is too close to {…}, which is already here. Use one of the two. | keep |  |
| answers that it wants no more messages (410 Gone) | keep |  |

### look.py

| Words | Verdict | New words |
|---|---|---|
| {…} images, and masks from {…} models: {…}. | keep |  |
| No colour: 0 {…} | keep |  |
| How much of the images each class covers, on average: | keep |  |
| The picture is in {…}. Look at it: does each colour lie on the right thing? The tool cannot know that. | keep |  |
| Images that lack a mask: {…}. Files that cannot be used: {…}. The tool sends such images to a person. | keep |  |
| {…}: no mask from {…}. | keep |  |
| Nobody has looked yet whether the numbers mean the right things. Add --picture check.png, and look at it. | keep |  |
| Every image has a mask from every model, and the tool can read them all. | keep |  |
| The files are fine, but not for this object. | keep |  |
| The picture could not be saved as {…}. {…} | keep |  |

### models.py

| Words | Verdict | New words |
|---|---|---|
| No single kind of mistake stands out. | keep |  |
| , which show only {…} different scene{…} | keep |  |
| This page compares models on flat images. It does not work for volumes yet. | shorter | This does not work for volumes yet. |
| This page compares models, so it needs masks of two or more, each in a folder with the model's name. | shorter | This needs the masks of two or more models, each in a folder with its name. |
| There are too few images to say where a model goes wrong. It takes {…} or more. | shorter | This needs {…} images or more. |
| The results of these images cannot be read any more. Run the tool again on this folder. | keep |  |
| Its mistakes are large, but in too few images to see a pattern. | keep |  |
| Too few mistakes found to say where it goes wrong. | keep |  |
| , mostly in {…} parts of the image | keep |  |
| With two models, nobody can tell which one is wrong. Answer questions in the inbox, then look here again. | shorter | With two models, nobody can tell which one is wrong. Answer questions first, then look here again. |
| The masks are nearly the same everywhere, so there is nothing to compare. | keep |  |

### pictures.py

| Words | Verdict | New words |
|---|---|---|
| With one mask, the tool cannot say where it is wrong | keep |  |
| Where it may be wrong{…} | keep |  |

### readers.py

| Words | Verdict | New words |
|---|---|---|
| There is no folder called {…} in {…}.{…} | keep |  |
| The mask from {…} | keep |  |
| This folder needs two folders inside it: images, and masks with one folder for each model. | keep |  |
| {…} is a file. Open the folder it is in. | keep |  |
| The path of this folder has letters in it that are not UTF-8 text. Rename it. | keep |  |
| This is only a part of a set of images. Open the folder around it: {…}. | keep |  |
| {…} mask{…} no image with the same name, so {…} left out: {…}{…}. | shorter | Left out, as they have no image: {…}{…}. |
| {…} name{…} not UTF-8 text, so left out. Rename {…}: {…}{…}. | other words | Left out, as their names are not UTF-8 text: {…}{…}. Rename them. |
| {…} other thing{…} in these folders and not a TIFF, MRC or PNG file, so left out: {…}{…}. | shorter | Left out, as not TIFF, MRC or PNG: {…}{…}. |
| Some images are MRC files and their masks are not, or the other way round. Some programs turn a picture upside down between the two. Check on the first image that the mask is the right way up. | shorter | Some images are MRC files and their masks are not, or the other way round. Check on the first image that the mask is the right way up. |
| The lamella set can only be opened inside our repository: shared/splits says which images are kept for the final check. | keep |  |
| {…} is {…} and the image is {…}. | keep |  |
| its size does not fit its header | keep |  |
| {…} holds complex numbers. The tool needs plain ones. | keep |  |
| {…} has its axes in an order the tool does not know. | keep |  |
| {…} is in colour or has several channels. The tool needs one grey image. | keep |  |
| its end is missing | keep |  |
| {…} has the shape {…}. The tool needs a flat image or one volume. | keep |  |
| The image holds {…} values. The tool needs plain numbers. | keep |  |
| The image has missing values in it. | keep |  |
| The image is blank. Every pixel has the same value. | keep |  |
| {…} does not hold whole class numbers. If it holds probabilities, turn them into classes first. | keep |  |
| {…} uses class number {…}. This kind of object has classes 0 to {…}, unless you say what your numbers mean. | keep |  |
| {…} is empty. Nothing is marked in it. | keep |  |
| There are several sets of images in this folder. Open one of them: {…}. | keep |  |
| The folder {…} could not be read: {…}. | keep |  |
| There are no folders inside masks. Put each model's masks in a folder of its own. | shorter | Put each model's masks in a folder of its own, inside masks. |
| The masks folder is empty. | keep |  |
| data.csv names a file outside this folder. | keep |  |
| {…} images are kept for the team's final check and were left out. | keep |  |
| a checksum is wrong | keep |  |
| {…} is too big for the memory of this computer. | keep |  |
| {…} could not be read. It may be damaged, or not a TIFF, MRC or PNG file. | keep |  |
| {…} uses class number {…}, and nobody has said what that means. | keep |  |
| Open the folder again and say what each number means. | keep |  |
| There are no images to check in {…}. | keep |  |
| {…} is spread over several files. Save it as one. | keep |  |
| a part of it is in a file that is not here | keep |  |

### results.py

| Words | Verdict | New words |
|---|---|---|
| The judge crashed on this image. | keep |  |
| Its process stopped without a message. Often the computer ran out of memory. | keep |  |
| Fix the judge, or close other programs, and run the tool again. | keep |  |
| Another run is working in {…}. Stop that one first. | keep |  |
| The results folder {…} cannot be found. Was a disk or a stick taken out? Put it back, as nothing can be saved until then. | shorter | The results folder {…} cannot be found, so nothing can be saved. Was a disk or a stick taken out? |
| {…} is not accepted any more, and could not be deleted. Is it open in another program? Delete it yourself. | keep |  |
| That cannot be marked here. | keep |  |
| That outline cannot be used. Draw it again. | keep |  |
| {…} holds the results of another folder, {…}. Choose another place for these. | keep |  |
| {…} holds the results of another judge, {…}. Start the tool with that one, --judge FILE.py:{…}, or choose another place for these results. | keep |  |
| {…} holds your decisions about {…}. Choose that kind, or another place for these results. | keep |  |
| {…} image{…} only one or two masks, and the extra file for those is not here. So the tool cannot say where they are wrong{…}. How to get the file: Docs, Your folder, One or two masks. | shorter | The extra file for one or two masks is missing, so the tool cannot say where they are wrong{…}. How to get it: Docs, Your folder, One or two masks. |
| You decide about every image. The tool has no limits for this object, so it only puts the masks in order and marks places to look at. | shorter | You decide about every image. The tool only ranks the masks and marks places. |
| The folder {…} cannot be found any more. | keep |  |
| The files of this image give something else each time they are read. | keep |  |
| Check the disk, or copy the files again. | keep |  |
| Results cannot be saved in {…}: {…}. | keep |  |
| Results cannot be saved in {…}: {…}. Choose another place for them. | keep |  |
| run.json was damaged, so it was made again from the cases. | keep |  |
| The results in this folder were made for {…}, which is still there. So this may be a copy. Rename or move {…}, and this folder opens with all decisions. | keep |  |
| {…} image{…} no longer in the folder. The results are kept. | keep |  |
| The run stopped and tries again in {…} seconds. {…} | keep |  |
| {…} already holds a {…} that this tool did not make. Choose another place for the results. | keep |  |
| {…} holds images or masks. Choose another place for the results. | keep |  |
| There are no results in {…}. Choose the folder that holds run.json. | keep |  |
| This image or its masks changed since you opened it. Look at it again before you decide. | keep |  |
| This image was decided in another window a moment ago. Look at it again. | keep |  |
| There is no such mask. | keep |  |
| {…}.csv could not be updated. {…} | keep |  |
| There is no such mode. | keep |  |
| You decided about this image. Undo that first, then change your answers. | keep |  |
| That is not a decision. | keep |  |
| That is neither an answer nor a decision. | keep |  |
| a mix, or something else | keep |  |
| The disk is full. | keep |  |
| These images changed since you opened them. Look at them again. | keep |  |
| That is not an answer. | keep |  |
| It is open in another program. Close it there. | keep |  |
| This account may not write in {…}. | keep |  |
| Results can no longer be saved. Is the disk full, or was it taken out? | keep |  |

### server.py

| Words | Verdict | New words |
|---|---|---|
| Port {…} is taken or not allowed. Leave out --port and the tool finds a free one. | keep |  |
| Choose the folder with your images and masks | keep |  |
| Write --listen as HOST:PORT, for example 0.0.0.0:8400. | keep |  |
| This computer does not let the tool open a page. Use it without one: {…} run FOLDER --object lamella. | keep |  |
| The command that started the tool connected it. Stop the tool, and start it with another folder or another --object. | keep |  |
| The command that started the tool opened it to other computers, with --listen and {…}. Change it there. | keep |  |
| Other computers cannot send images yet. | keep |  |
| Paste the whole path of the folder, from the start. | keep |  |
| There is nothing here. | keep |  |
| No folder is open. | keep |  |
| sent a wrong key | keep |  |
| This computer sent a wrong key a moment ago. Try again in a second. | keep |  |
| The key or password is missing or wrong. Send it as Authorization: Bearer and the key. | keep |  |
| This address only knows /cases and /decisions. | keep |  |
| The tool cannot listen on {…}: {…}. | keep |  |
| The sample cannot be connected to a lab. | keep |  |
| A program waits for your decisions here. To connect your lab, start {…} once more. | keep |  |
| Choose what is in the images. | keep |  |
| Your lab is not connected. | keep |  |
| Connect your lab first. | keep |  |
| The address came with the command that started the tool, after --notify. Change it there. | keep |  |
| Save an address first. | keep |  |
| The signing secret came with the command that started the tool, in {…}. Change it there. | keep |  |
| Other computers can send images already. | keep |  |
| The tool runs in a container. Put a password in {…} in its settings, and start it again. | keep |  |
| Choose where your software runs. | keep |  |
| These results were made by another version of the tool. Run it again on {…}. Your answers and decisions are kept. | keep |  |
| A program waits for your decisions about {…}. To check another folder, start {…} once more. | keep |  |
| This window works for your lab, on {…}. To check another folder, start {…} once more, or disconnect your lab first. | shorter | This window works for your lab. To check another folder, start {…} once more, or disconnect your lab. |
| Paste the whole path of the place for the results, from the start. | keep |  |
| This run was made with another judge, {…}. Continue it with the command that started it. | keep |  |
| This address only answers its own page. | keep |  |
| This address only answers programs on this computer, at 127.0.0.1 or localhost. For others, see "Connect your lab" on the page. | keep |  |
| This window does not take cases. Start the tool with {…} serve. | keep |  |
| Send cases to /cases, with the name in the field case. | keep |  |
| Send the files as multipart/form-data, as curl -F does. | keep |  |
| Say how long the upload is, in Content-Length. | keep |  |
| The upload is larger than {…} GB. Save big volumes in the watched folder instead. | keep |  |
| The case could not be saved. {…}. | keep |  |
| The upload could not be understood. Send it as multipart/form-data, as curl -F does. | keep |  |
| The page sent something the tool does not understand. | keep |  |
| There is no such export. | keep |  |
| Nobody waits for this page. | keep |  |
| That is not an answer. | keep |  |
| used https://, and this address only speaks http:// | keep |  |
| sent the key without the word Bearer before it | keep |  |
| The sample needs a place for temporary files, and there is none: {…}. Is the disk full? | keep |  |
| Leave out everything after the name, such as a key or a password. It must look like https://masks.your-lab.example. | keep |  |
| Put the word that the last answer called next after after=, or leave it out to get all. | keep |  |
| It works. Send images to this address. | keep |  |
| It works, but nothing is judged now. Images are kept. | keep |  |
| The folder could not be opened. It is here: {…} | keep |  |
| Your agent has carried on already. To change something, open the folder again. | other words | Your agent has carried on already. Open the folder again to change something. |
| That could not be saved or read. {…}. | keep |  |
| There is no corrected mask for this case. | keep |  |
| Cases go to /cases. | keep |  |

### upnext.py

| Words | Verdict | New words |
|---|---|---|
| {…} more like it | keep |  |
