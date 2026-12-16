# What it cannot do

Read this before you trust an Accept.

## It does not know the right answer

The tool never sees a correct mask. It looks for signs that a mask is wrong. So a mask can look fine to the tool and still be wrong, above all when every model makes the same mistake.

**An Accept means:** this mask scored above the limit of the chosen mode, and the tool found no reason to ask you.

**An Accept does not mean:**

- that the mask is correct in every pixel
- that a person has looked at it, unless `decided_by` says `person`
- that the image is good enough for your question
- that the model will do well on your next images

## The scores are invented for now

The real judge is not built yet. A placeholder gives the scores, so that everything around it can be tried. The page, the result files and the messages all say so (`placeholder_scores`). Until that changes, do not use the scores, the ranking or the tool's own decisions. How often an Accept is wrong has not been measured.

## What it leaves to other tools

- **Fine drawing on masks.** It can [fill a place with another material](checking-images.md#the-corrected-mask). There is no brush, and volumes cannot be corrected.
- **Making masks,** or choosing a model for you.
- **Saying why an image failed.** When the tool sends an image back, it cannot tell whether the image or the masks are to blame.
- **Other objects.** It knows lamellae, vesicles and placenta tissue.
- **Other file types.** TIFF only.

## One person at a time

There are no accounts. The files say `person`, and not who. Two windows on the same results work, and the second one to decide about an image is told so. But it is not made for a team.

## A judge that hangs

There is no time limit for a judge. After a minute without news, or longer if your images are slow, the page and the terminal name the image it is on. Stop the tool. It continues from there next time.

## Who can see what

- **Your images and masks** stay on your computer. The tool sends them nowhere.
- **The page** can only be opened on the same computer. Everyone who is logged in to that computer while the tool runs can see it and decide.
- **Decisions leave the computer only if you ask for it,** with [`--notify`](receiving-decisions.md). The message holds the image's name and the decision, and no picture.
- **Other computers can send images only if you open a second address,** with [`--listen`](sending-images.md#from-another-computer) and a password. They cannot see anything.
- **The connection to that second address is not encrypted.** Put it behind your own HTTPS server.
- **The address you give to `--notify`** is visible to other users of the same computer, in the list of running programs. The page and the files show only its start.

## Never tested

- Windows and Linux. It was built and tested on a Mac.
- Folders on a network drive.
- A judge that uses the graphics card.
- Running for days without a stop, or behind a real HTTPS server.
- Two fingers to zoom, on a phone. It does not work there.
