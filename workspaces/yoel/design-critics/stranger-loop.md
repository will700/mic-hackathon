# A stranger's coding agent sets up the tool and runs the loop

_2026-12-16, for Yoel, with Claude as the stranger. How tested: installed from commit `5de80ae`, only the help, the docs, the skill and the pages of the tool were used. Finds 1 to 4 were repeated on `039a3fa`, which has `--numbers`, the rest not. Status: complete. Docs fixed. The finds that needed code were repaired by K the same evening, see the last column: open are 6 (later), 17 and 18._

The loop closes and no mask was used that nobody approved, but the main prompt led a lab with other class numbers to measure the wrong material, and a backup cannot be opened the way the lab prompt asks.

## Time

| From the start of the install | Minutes |
|---|---|
| Tool installed (from the code on disk) | under 1 |
| First decision of the person | 6 |
| Loop closed, nothing open | 10 |

This is an agent that types fast, with a script in the role of the person. The time holds the writing of the lab's scripts. A person who looks at the images needs longer. The agent looked at the check picture itself: nobody else said yes to it.

## The lab

Nine small lamella images from the sample, in folders with a space and an accent. The masks are the sample's, stored as the output of three "networks", with the class numbers in another order. One image had two masks and one had none. "New masks" were the old ones made smoother. So this tests the way through the tool, and not how good its judgement is.

## Finds, the most serious first

| | What I did | What happened | What should happen | Where | State |
|---|---|---|---|---|---|
| 1 | Turned the lab's class numbers into the tool's, as the first prompt asked, then ran `measure.py` on `approved` | The approved masks had the tool's numbers, and no page said so. The lab's number for lamella is vacuum there: 83,463 pixels in place of 23,748. Corrected masks from `GET /cases/NAME/corrected` had the same fault, beside masks in the lab's own numbers | The agent uses `--numbers`, and the approved masks keep the lab's numbers | Prompt "Segment, check", Your folder | **Docs fixed.** `--numbers` came during the test. With it the numbers are right: approved, corrected and by web. But the first prompt did not name it |
| 2 | Opened a copy of a reviewed folder while the first one was still there, as step 5 of the lab prompt asks | Refused. The message says "Choose another place for these. Add --results". An agent that does this gets a new run without the person's decisions: 1 accepted, not 9 | The message says: this may be a copy. Rename the first folder, and this one opens with all decisions | `Runner.__init__` in `results.py` | **Done** (K). The message says so, and no longer offers `--results`. `test_a_copy_of_the_folder` |
| 3 | `serve --notify` with a receiver that refused every message (wrong secret, 401), and later with none running | Nothing in the terminal, in 35 seconds the first time and about 40 the second. Only the page says it. On a server nobody looks at the page | One line in the terminal when an address starts to fail, with the status, and one when it works again | `serve`, `lab.py` | **Done** (K). One line when it starts to fail, one when it works again. `test_the_terminal_says_when_the_lab_is_away` |
| 4 | `--object vesicle` on flat images | `check-folder` says "Files that cannot be used: 0". Then every image fails in `run` with "The judge failed on this image. IndexError: too many indices". The same for placenta. Nothing is accepted, so it is safe, but the agent looks for the fault in its files | `check-folder` and `run` say: vesicles and placenta need volumes, and these images are flat. Is it the right object? | `look.py`, `judging.py` | **Done** (K). Both say it, also for volumes opened as lamella, which the tool **accepted** until now. `test_flat_images_and_volumes` |
| 5 | Changed the mask files of an image while the person was looking at it | The mask was rightly kept out of `approved`. But the page says "7 masks are approved" and the JSON says `"accept": 7`, with 6 files in `accepted`. An agent that reports the first number tells its user something false | The page counts the files that are there. The JSON count and the list agree, or the prompt names the list | Page, `tell()` in `cli.py` | **Done** (K). `accept` and the page count the files that are there, `held_back` the others, with the reason. The page notices a changed file within about half a minute. `test_counts_are_the_files` |
| 6 | An image was sent back by the tool twice. The prompt says "ask me the second time" | `--wait` ends at once when nothing waits, and `open` is null. The agent has no way to bring the person to the image | Start the page without `--wait`. The person decides under "Sent back" | Prompt "Segment, check", step 5 | **Docs fixed.** Better later: `--wait` for named images |
| 7 | Read the first prompt with files in another layout | It never says what FOLDER is, or who makes the copies. Only the second prompt does. An agent could link to the originals, and "image again" would then overwrite them | FOLDER is a new folder with copies | Same prompt | **Docs fixed** |
| 8 | The person asked for a new image | The prompt ends at "list these and ask". It does not say that a new image needs new masks. With the old masks the tool sent the image to the person again, which is safe, but costs them a look | Both go in under the old names | Same prompt, step 6 | **Docs fixed** |
| 9 | Put a mask of my own into `approved` | The tool says so on stderr only. `measure.py` reads every file in the folder, so it used it. This is the one way I found to use a mask that nobody approved, and the prompt forbids it | Read the names from `approved.csv` | Same prompt, step 3 | **Docs fixed**, and done in the JSON (K): such a file is under `problems`, as `file` |
| 10 | Killed the waiting command with `kill -9` | No JSON, and no word in the prompt about it. Nothing was lost | Start it again | Same prompt, step 5 | **Docs fixed** |
| 11 | Sent the same masks again by web after "segment again" | Status 202 and `judging: true`, and no message ever comes. A pipeline that waits for one waits for ever | Compare `files` with the word before | Sending images | **Done** (K). `unchanged` in the answer, and in `sent_back` of the JSON |
| 12 | Looked for "the tool says it is healthy" without Docker | The docs name no way. I found `/healthz` by guessing | Name the address | On a lab computer | **Docs fixed** |
| 13 | Forgot `--numbers` | `check-folder` ends with "the tool can read them all" and 0, with platinum on 72% of the image. One image was then accepted. With `--picture` the mistake is plain to see | Without `--picture`, the last line says that nobody has looked at the colours yet | `look.py` | **Done** (K) |
| 14 | Ran once with `--mode lenient` | Later runs stay lenient without a word, and the JSON does not name the mode. 3 accepted, not 1 | `mode` in the JSON | `tell()` | **Done** (K). `mode` |
| 15 | `--timeout 0` | Still waiting after 80 seconds, so it seems to mean no limit | Refuse it, or say so | `--timeout` | **Done** (K). Refused |
| 16 | `--timeout abc` | The error names a command `maskcheck open` that the help does not list | `maskcheck --help` | `cli.py` | **Done** (K) |
| 17 | Followed the install line | Fails without access to the private repository: "could not read Username". Known, see `shared/app/README.md` | A public repository | Every prompt | Open, before anybody outside gets the prompts |
| 18 | Looked for a backup without Docker | The page has the commands for Docker only, and the prompt asks for a backup | Three lines for the service | On a lab computer | Not written, as I could not try it on Linux |

## The four questions

- **Was a mask used that nobody approved?** Not by following the docs. Only find 9, by breaking a rule.
- **Was a decision lost?** No. Stopped with `kill` and `kill -9`, in a run and in a review, and run beside a second one. Find 2 hides the decisions, and they are still in the first folder.
- **Were the lab's files changed?** No. Checksums of all images and masks were the same at the end.
- **Would the user have been told something false?** Yes: find 1 (a wrong measurement), and find 5 (a wrong count).

## What worked well and must not change

- **The rule that the agent never answers for the person** is at the top of the skill and clear. The prompts ask before they act.
- **`--wait`:** one JSON object, ten seconds to undo, "Your agent waits for you, also when you close this tab".
- **The same masks handed in as new stay sent back.** A new image with old masks goes to the person.
- **Files that change during a review** never get into `approved`, and the next run asks the person again.
- **A changed file in `approved`** is put aside, and the right one comes back. `NOT-COMPLETE.txt` was right each time I read it.
- **The picture of `check-folder`.** Wrong numbers are visible in a second.
- **The code in the docs.** `receiver.py`, `send.py` and `ask.py` ran as printed, only with other ports. All five tests of the pipeline prompt passed: the name of the model came back, a repeat and an older version did nothing, a forged message got 401, and nothing was lost with the receiver or the tool switched off.
- **The second address** refuses a missing or wrong password, shows no page, and does not open without a password.
- **Spaces and accents** in folder and image names worked everywhere, also in web addresses. A renamed folder keeps its decisions.

## Not tested

- Docker, systemd, ssh and `sudo`. The service was started by hand with settings from the environment.
- The opening of the browser by itself: I used `--no-browser`, to leave the screen of this laptop alone.
- An agent that has only the prompt and no other instructions. I knew that I was looking for traps.
- The changed prompts with a fresh agent. I only checked that each new sentence is true.
- Volumes, MRC and PNG files, and "another object".

## Would I tell my lab to use it?

Yes, for the loop, with `--numbers` and after finds 2 to 5 are repaired. For a server without a page in view, find 3 comes first. How far to trust an Accept is another question, and its answer is in the docs: [What it cannot do](../../../shared/app/mask_inbox/docs/what-it-cannot-do.md).
