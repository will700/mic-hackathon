# Flows E, F and H: what happened

_2026-12-16, for Yoel, by the agent that checks groups E, F and H. Source: the real tool as a separate process, a headless browser, and the code behind it. Status: **done: 7 as expected, 10 repaired, none open.** Expected outcomes: `EXPECTED.md`._

| | Result | What happened |
|---|---|---|
| F1 | repaired | `run --port` said "Did you mean --port?". Now it names the commands the option goes with. `maskcheck FOLDER --numbers` or `--mode` without `--object` forgot both and said nothing. Now it asks for the object. The hint after `--exit-code` named another option |
| F2 | repaired | One JSON object with the codes as documented, also for a time limit and Ctrl-C. A run that a workflow program stopped (SIGTERM) gave no JSON and code 143. Now it ends like Ctrl-C, with 130. Images that failed before counted as judged while they were tried again ("[20/20]" on each line, "Judging image 20 of 20") |
| F3 | repaired | Prompt 1 and 3 followed to the end. 1 and 2 named `--numbers` only for `check-folder`, so an agent would have judged with the wrong class numbers. 1 read "unchanged" as "no new try" in the wrong place. 3 asked for a switch that kept the last step from working, and for a port that changes when the tool starts again. 4: the container could not be told other class numbers. Not run: prompt 4 in a container, as Docker was off |
| F4 | repaired | Same state both ways. But after a run in the terminal an open page showed the old number of approved masks for over 30 seconds |
| F6 | as expected | Fresh home folder and fresh uv environment, with the local code. Not tried: the install from GitHub, as the repository is private |
| H1 | as expected | A script pressed every link and button on 16 screens, and Back after each one. All lead where they say, and no error in the browser |
| H2 | repaired | `names.py` looks up 500 names of the docs, the README and the tour. One was wrong: the question "Which one fits the image better?" had two words more in the docs |
| H3 | as expected | Three folders, before and after decisions: heading, lists, menu, export, first page, tables, `approved`, `NOT-COMPLETE.txt`, JSON and terminal say the same. (The one difference I found is under F4) |
| E1 | as expected | "On this computer" and "somewhere else": the sample sent from the page, then each example on the page typed as it stands, in the terminal and in Python. "In our network" only on this computer, not from another one |
| E2 | repaired | I was the coding agent: pressed "Connect and copy the prompt", followed the text in a small lab project with the page open, up to "Connected" with my own image. Three faults in the text: the port of the test copy changes when it starts again, the switch was unclear, and for other computers it promised docs at an address that has none |
| E3 | repaired | One click after a restart, same folder, address and key. But until that click the tool answered 404, and the program of our own docs ends at a 404, so the lab's software was dead before the person clicked. Now 503 and "try again later". What the software got last was forgotten if the tool closed within a minute |
| E4 | repaired | Nothing lost, nothing twice. But several decisions that waited went out in the order of the folder and not of the decisions. And after "Send a test message" the page never again said that messages wait, nor "Connected", until it was loaded anew |
| E5 | as expected | Address, key, folder and object. The old ones hear nothing more, the versions go on |
| E6 | as expected | 404 for the software, no message, images and decisions stay |
| E7 | repaired | Clear answer and a line on the page each time, no harm. The page counted the same image sent twice as two images. Now it says "uploads" |
| E8 | as expected | Image and masks written over 20 seconds: judged once, when complete. If a program pauses for over 3 seconds in the middle of a file, the half file is judged once, and again when it is complete |
| F5 | repaired | v5, v6 and a judge of one's own: each is used, the page names it (menu of the mode), old results are judged again, decisions stay, and results of a tested judge of one's own are not mixed with another's. Wrong were: the command the tool prints to go on (a path that worked only in the same folder), and "Answers about single places start again" after another judge. 11 of 25 stayed, as the new judge marks the same places. The sentence now says which stay |

## What I did

Every flow for real, with the tool as a process of its own, then the code behind it. Also asked for: the line "The model file for one or two masks could not be fetched" at each start is gone. The missing file is said once, and only if a run has images with one or two masks.

## The net

`uv run shared/app/test_flows_lab.py` (about a minute, ends by itself after three, names the flow that failed). It covers F1, F2, F4, F5, H1, H2, H3 and E1 to E8. I took out three of the repairs one after the other, and it found each. `names.py` is the long version of H2, for a person to read.
Not in it: F3 (only that the commands in the prompts exist), F6, and other computers.

## Not done

The whole `test_app.py` ran once, all 78 checks passed, before judge v6 came in. After that only the net and the checks near what I changed. The install from GitHub (private repository), prompt 4 in a container or on another computer, "In our network" from a second computer, Windows and Linux. In F3 I was both the agent and the person, so nobody tested if the prompts are clear to a stranger.
