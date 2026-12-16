# Flows E, F and H: what happened

_2026-12-16, for Yoel, by the agent that checks groups E, F and H. Source: the real tool as a separate process, a headless browser, and the code behind it. Status: **in progress.** Expected outcomes: `EXPECTED.md`._

| | Result | What happened |
|---|---|---|
| F1 | repaired | `run --port` said "Did you mean --port?". Now it names the commands the option goes with. `maskcheck FOLDER --numbers` or `--mode` without `--object` forgot both and said nothing. Now it asks for the object. The hint after `--exit-code` named another option |
| F2 | repaired | One JSON object with the codes as documented, also for a time limit and Ctrl-C. A run that a workflow program stopped (SIGTERM) gave no JSON and code 143. Now it ends like Ctrl-C, with 130. Images that failed before counted as judged while they were tried again ("[20/20]" on each line, "Judging image 20 of 20") |
| F3 | repaired | Prompt 1 and 3 followed to the end. 1 and 2 named `--numbers` only for `check-folder`, so an agent would have judged with the wrong class numbers. 1 read "unchanged" as "no new try" in the wrong place. 4: the container could not be told other class numbers. Not run: prompt 4 in a container, as Docker was off |
| F4 | repaired | Same state both ways. But after a run in the terminal an open page showed the old number of approved masks for over 30 seconds |
| F6 | as expected | Fresh home folder and fresh uv environment, with the local code. Not tried: the install from GitHub, as the repository is private |
| H1 | as expected | A script pressed every link and button on 16 screens, and Back after each one. All lead where they say, and no error in the browser |
| H2 | repaired | `names.py` looks up 500 names of the docs, the README and the tour. One was wrong: the question "Which one fits the image better?" had two words more in the docs |
| H3 | as expected | Three folders, before and after decisions: heading, lists, menu, export, first page, tables, `approved`, `NOT-COMPLETE.txt`, JSON and terminal say the same. (The one difference I found is under F4) |
