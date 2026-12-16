# Every text in the app, and which ones go

_2026-12-16, for Yoel, by the agent for words. Source: a walk through the running app before and after, and its code. Status: **done and on `main`,** but for "Connect your lab" (agent G takes the words below for the new page) and the judge's own sentences (agent I)._

The screens have {left} fewer words, and the docs a quarter fewer, outside the code. The rule for each text is in `shared/app/README.md`, "Words in the app". Six screens before and after: `data/_work/shots/words/before-after.png`.

- **A word** is anything with a letter in it that a person sees, at 1280 pixels, with every list cut to three rows. Names of images, folders and models do not count, and neither do commands to copy.
- **"Keep"** also stands at texts that another agent owns, such as the sentences of the judge (agent I).
- **To count again:** `folders.py` makes the test folders, `capture.py` walks through the screens into `screens.json`, and `make.py` writes this page. With `-v` it says where the app and the list differ. `shots.py` and `sheet.py` make the pictures. The changes are in the four files `cuts*.txt`.

## The ten biggest cuts

1. **The line under "6 images need you"** (how many were judged and settled). The three lists carry these numbers.
2. **What each list means.** The name says it.
3. **The sentence under a result** that counts what fits, what is open and what is left. The ranking says "fits 3 of 3", and the blue button says what is left.
4. **"Image is bad", "masks are bad"** under "Retake the image" and "Redo the masks".
5. **"It says ..., mask 1 says the same"** in each line about a place. "Background, both others Lamella" is enough.
6. **The path of the folder** on the page where it is opened, often two lines long. It shows when somebody points at the title.
7. **The explanations in the Export menu** and of the modes. What stays: "More mistakes can slip through."
8. **"Not connected",** under a notice that says the tool has stopped.
9. **"Open another folder" and "Connect your lab" in the inbox.** The name at the top leads to the first page, which has both.
10. **On the page about models:** how the comparison works. One sentence stays, and the limit: a mistake that all models make does not show.

## Decided on the way

- **Stay, by Yoel:** "(Review)" and "(Rejected)", the words of the challenge, and the four columns of the inbox with Ranking. Also "No right answer needed."
- **The names of the materials** ("the thin slab") stay where a person has to name one.
- **The tour** has five steps. "That image is off your list" said what the person sees.
- **"With a short tour" came back:** without it the blue card on the first page had a hole.
- **"Which one fits the image better?"** stays whole, as "better" alone does not say fits what.

## Words on each screen

{screens}

"Connect your lab" is as it was. This is what it has today:

{lab}

## Words of the command line

{terminal}

## Words in the docs

Done and on `main`. Without code, tables count. What could not be halved is reference: the tables of the result files, the limits and the keys.

{docs}
