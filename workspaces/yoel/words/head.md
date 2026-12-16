# Every text in the app, and which ones go

_2026-12-16, for Yoel, by the agent for words. Source: a walk through the running app and its code. Status: **step 1 is done:** this list, the docs and the rule. **Step 2 waits** for the agents C, G and K: then the changes go into the page and the command line._

On the screens, {left} of the words would go. The docs lost a quarter of theirs today, outside the code. The rule for each text is in `shared/app/README.md`, "Words in the app".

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

{screens}

## Words of the command line

{terminal}

## Words in the docs

Done and on `main`. Without code, tables count. What could not be halved is reference: the tables of the result files, the limits and the keys.

{docs}
