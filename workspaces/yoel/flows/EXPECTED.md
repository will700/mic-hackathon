# Every flow of the app, and what should happen

_2026-12-16, for Yoel, by the overseer. Source: what Yoel and the team asked for, written before looking at the code or the behaviour. Status: expected outcomes fixed; results go into `RESULTS.md`._

Yoel: "We don't want to keep on catching little bugs like this." Two such bugs had one thing in common: each screen was right by itself, and the fault was BETWEEN two of them (copy a prompt, do the work elsewhere, come back; start with a path, press Judge later). So each flow here ends only when the person has come back and seen the result.

**For whoever checks:** do each flow as a person would, in the real tool. Compare with the expected outcome, and read the code behind it as well: would it also hold with other values? Do not change an expected outcome to fit what the tool does. If you think it is wrong, mark it "question" and say why.

**Asked of every flow, besides its own outcome**
- E1. At each moment the person can tell what is going on, and what to do next.
- E2. Going back, reloading, a second window, and closing and starting the tool again lose nothing that was saved, and show the same state.
- E3. If something goes wrong, the message says what is wrong in the place where it is wrong, and what to do. It never blames something else.
- E4. Nothing is said that is not true, also for one image, no images, one mask, many masks, and volumes.
- E5. A button that cannot be used yet says why. Nothing happens without a sign for more than a second.

## A. First minutes

| | The person | Expected |
|---|---|---|
| A1 | Starts the tool with one command | The browser opens on the first page. Started a second time: the second one says so or opens the first, and no error from a library |
| A2 | Presses "Try it on sample images" | The tour starts on real images. Skipped or finished, the samples stay usable. Nothing about the samples reaches their own work |
| A3 | Leaves the tour in the middle (back, reload, the name at the top) | No dead tip, and the tour can be started again from where it makes sense |
| A4 | Has samples open and wants their own folder | One click, from any screen of the samples |
| A5 | Comes back the next day and starts the tool without a folder | The first page offers the last folder, and one click goes on where they were |

## B. Their own folder

| | The person | Expected |
|---|---|---|
| B1 | Chooses a folder with the folder window | The folder is read, and they see how many images and which models. Cancel changes nothing |
| B2 | Types or pastes a path: with quotes, without the first slash, with `~`, with a slash at the end, with spaces and accents | All work |
| B3 | Types a path that does not exist | The message names the part that does not exist |
| B4 | Opens a folder one level too high or too deep, a folder without masks, an empty one, one with only some masks | Each time: what was found, what is missing, and the way to fix it |
| B5 | Says what is in the images; the tool guessed wrong | The guess can be changed before and after the run. Their decisions about the old kind are not used for the new one, and not lost |
| B6 | Has other class numbers | They are asked once, see an image in colours, and everything they export later has their own numbers |
| B7 | Presses "Judge" | Progress at once, with the number of images and the time left. They can already check the first images |
| B8 | Pauses, closes the tool in the middle, starts again | It goes on where it stopped, and judges nothing twice |
| B9 | Opens the same folder again later | Nothing is judged again, all decisions are there |
| B10 | Adds images, replaces an image, or replaces masks, and opens it again | Only these are judged. A decision about files that changed is asked for again, and the page says why |
| B11 | Opens a second folder, then goes back to the first | Both keep their state |
| B12 | Opens a folder they may not write in, or the disk is full | Said before the work starts, or at once when it happens, with another place offered. No decision counts that was not saved |
| B13 | Opens a copy of a folder that was checked | All decisions are there |
| B14 | Starts with `--results` and any kind of path, also one from here | Works the same on the command line and on the page |

## C. Checking

| | The person | Expected |
|---|---|---|
| C1 | Presses "Start checking" | The worst image that waits, on its first question, or on the result if there is none |
| C2 | Answers A or B | The mask is corrected if they chose the other one. The next place comes. The order of A and B does not tell whose mask it is |
| C3 | Chooses "Neither", "Draw it myself", "Not sure" | Each does what it says, and the questions go on |
| C4 | Undoes the last answer, and an answer of long ago | The mask, the ranking and the picture are as before it |
| C5 | Accepts with corrections | The saved file is exactly what was on the screen. It is off the list, the count is right, the next image opens |
| C6 | Accepts without corrections; accepts another mask than the first | Exactly that mask is saved |
| C7 | Undoes a decision, at once or the next day | The image waits again, its file is gone from `approved`, a lab that was told hears it |
| C8 | Sends back: new image, or new masks | In the list "Sent back", with which of the two, and out of `approved` |
| C9 | Puts in the new image or the new masks | It is judged again and comes back by itself where it belongs. The same files again: said so |
| C10 | Opens an accepted image and finds a mistake | Can mark it, correct it, or send it back |
| C11 | Accepts one image of a series | The others of the scene come with their masks. Unticked ones wait, ticked ones are accepted, one by one undoable. "Not now" is not asked again for this scene |
| C12 | Changes the mode (cautious, balanced, lenient) with decisions made | Their own decisions stay. The tool's are sorted again. `approved` follows. If nothing changes, it says so |
| C13 | Finishes the last image | "You are done", with the way to the files. New images arrive later: the list is back |
| C14 | Presses keys fast, holds a key, double-clicks | Never decides about an image they did not see |
| C15 | Works in two windows | Both show the same within seconds. No answer is lost |
| C16 | Opens an image that could not be read | Why, which file, what to do |
| C17 | One mask for each image | What the tool can say with one mask and what not. No picture full of red |
| C18 | A volume: moves through slices, answers, accepts | As on flat images. Where an answer does not correct the mask, it says so |
| C19 | "Another object" | Their names everywhere. The tool never accepts by itself, and says so |
| C20 | "Where your models go wrong" | True for these images, the list can be saved, a click opens the image. Not there when it would say nothing |

## D. Taking the results

| | The person | Expected |
|---|---|---|
| D1 | Opens `results/approved` | One file for each accepted image, right now, with corrections. A note if not complete |
| D2 | Each entry of the menu Export | The file holds what its name says, opens in the usual programs, and has today's state |
| D3 | Changes a decision after an export | The tables on disk follow. What does not follow says so |
| D4 | Opens the tables in Excel, also while the tool is at work | Readable. Nothing lost when it is closed |
| D5 | Gives the folder to a colleague | The colleague opens it and sees the same |

_Added after Yoel's question about exports in a stream (`workspaces/yoel/export/DESIGN.md`), before it was built:_

| | The person | Expected |
|---|---|---|
| D6 | Exports for the first time, works on, exports again | The second holds only what is new, changed or taken back. Both together give today's state, with nothing lost and nothing doubled |
| D7 | Changes a decision that was exported | The earlier export says that something changed since. The next one has the image, marked as changed or taken back |
| D8 | Opens an export a month later | Finds in it what it holds, from when to when, which judge, and what was left out |
| D9 | Exports while images come in and decisions are made | One clean cut: what is not in this export is in the next |
| D10 | Opens an export made "To train a model" with this tool | It works as a folder of images and masks |

## E. A lab

| | The person | Expected |
|---|---|---|
| E1 | "Connect your lab" for the first time, three places where the software can run | A working example for exactly that place. A sample sent from the page shows the whole way |
| E2 | Copies the prompt, lets a coding agent do it, comes back to the page | The page was connected by copying, has followed the agent's work, and says "Connected" with the first real image |
| E3 | Closes everything and starts again, with `serve` and without | Connected again with the same address, key and folder, after one click at most |
| E4 | The lab's program is down while decisions are made | They arrive when it is back, once, in the right order. The page says that it waits |
| E5 | Changes the address, the key, the folder or the object | The old ones stop, the new ones work, nothing arrives twice |
| E6 | Disconnects | Nothing is sent or taken any more. The images stay and can be checked |
| E7 | A wrong key, an unknown address, a damaged upload, a huge one, the same one twice | A clear answer to the program, a line on the page, no harm |
| E8 | The folder is watched, and files are copied into it slowly | Judged once, when complete |

## F. Command line and coding agents

| | The person | Expected |
|---|---|---|
| F1 | Each command and option that `--help` names | Does it. A wrong one: what is wrong, and the nearest right one |
| F2 | `run --json`, `--wait`, `--exit-code`, `--timeout` | One JSON object, true numbers, the codes as documented |
| F3 | Each prompt of "Set it up with a coding agent" | Can be followed to the end by an agent that knows nothing else |
| F4 | Runs it on the command line, then opens the page (and the other way round) | The same state in both |
| F5 | `--judge` with a judge of their own, with v5, with v6; changes it between two runs | It is used, the page names it, old results are judged again, decisions stay as written in B10 |
| F6 | Follows the quick start word by word on a fresh computer | Works |

## G. The demo on the web

| | The person | Expected |
|---|---|---|
| G1 | Opens the link | Knows in ten seconds what it is, and that it is a demo |
| G2 | Does A2 to A4 and C1 to C11 there | As in the tool. What the demo cannot do is not offered |
| G3 | Opens their own folder: the organisers' lamella set as it comes, a folder in our layout, one of nonsense | As in B1 to B7. Nothing is uploaded, and it says so |
| G4 | Reloads or closes the page | The samples' answers are kept. Before their own work is lost, the page warns |
| G5 | Takes the results | The same files as from the tool |

## H. Everything else that leads somewhere

| | The person | Expected |
|---|---|---|
| H1 | Every link and button, on every screen | Leads where it says. The back button returns |
| H2 | Every name of a button, file, command or screen in the docs, the README and the tour | Exists, with exactly this name |
| H3 | Reads a number in one place and the same thing in another (heading, list, export, JSON, message) | The same number |
