# Set it up with a coding agent

Do you work with Claude Code, Codex, Cursor or a similar program? Let it do the setup. It reads these docs, asks you what it cannot know, and shows you that the result works. You need [uv](https://docs.astral.sh/uv/getting-started/installation/) on your computer.

There are two ways. **Copy one of the prompts below** into your agent. Or **add the skill:** the same three jobs, which your agent then knows by itself. After [installing the tool](quick-start.md), for Claude Code:

```sh
maskcheck skill ~/.claude/skills
```

For Codex, and others that read the folder `.agents/skills`:

```sh
maskcheck skill ~/.agents/skills
```

Then start your agent again, and say what you want, for example "check my masks with maskcheck". The skill is one file, `SKILL.md`, in the [format that many agents share](https://agentskills.io). After an update of the tool, type the command again.

## Try it on my images

Your images and masks can be in any form: the agent arranges them for the tool. Start it in their folder, or say where that is.

```prompt
Try the tool maskcheck on my images. It looks at masks that models drew on microscope images, and says which ones I cannot trust.

READ FIRST. Follow the tool's own docs and not your memory. Install it and print them:
  uv tool install "git+https://github.com/will700/mic-hackathon#subdirectory=shared/app"
  maskcheck docs                 (lists the pages)
  maskcheck docs your-folder     (prints one page)
Read quick-start, your-folder, reading-the-results and what-it-cannot-do.

LOOK. Change nothing yet. Open some files of each kind with a program, and do not judge them by their names alone. Find out:
- which files are images, which are masks, and which are neither (previews, overlays, notes, hidden files);
- file type, size, number type and channels of each kind, and whether a file holds one picture, a volume or several pictures;
- every value in the masks, and how much of the image it covers. Masks can also be colours, probabilities, one file for each class, or a number for each object;
- how names say which mask belongs to which image and which model drew it. Read notes and code that lie there, as they may say what the numbers mean.

THEN ASK ME all of this at once, and wait for my answer:
1. What is in the images? Offer the kinds the docs name. If it is none of them, stop: the tool does not know it.
2. The class numbers, as a table: my value, how much it covers, what you think it means and why, and the number of the tool. Mark what you are not sure of.
3. The names, with three real examples: this image, these masks, these models. Say how many images have all masks, and which do not.
4. What you would leave out, and why.
Do not guess any of these, also when it looks obvious. 0 is not always the background. A wrong class number gives results that look fine and are wrong.

RULES
- Never change, move, rename or delete my files. Write copies into a new folder, maskcheck-images, beside mine. If it exists, ask me.
- Convert only what the tool cannot read as it is. Turn values into class numbers only by the table I said yes to, and stop at a value that is not in it.
- Never resize, smooth or repair a mask. If a mask and its image differ in size, leave that mask out and tell me.
- Everything stays on this computer. Do not use --listen or --notify.

ARRANGE the copies with one script that I can read and run again. Try it on one image with its masks first. Let the script itself check, and stop if one of these is not true:
- Every image and every mask of mine is in the new folder, or in a list of those left out, with the reason.
- Every copied image has the same size and the same pixel values as mine.
- Every copied mask has, for each class, as many pixels as mine had.

CHECK IT TOGETHER WITH ME, before anything is judged:
  maskcheck check-folder maskcheck-images --object ... --picture check.png
1. Every image must have found its masks. Explain each line that says otherwise, or correct the script.
2. Look at check.png yourself. Then show it to me, say in words which colour lies on what, and ask: is each colour on the right thing? Wait for my yes. If I say no, correct the table and start again with fresh copies.

THEN RUN IT with "maskcheck run", without a page, and read all it prints. If it cannot read an image, look for a mistake in the copies first.

TELL ME AT THE END
- How many images were accepted, need me, and were sent back, and the reasons for the last two in a few words.
- Which mask to use for each accepted image, and where the tables are.
- What the docs say an Accept means, and does not mean. Do not tell me that a mask is correct: the tool does not know that.
- The command that opens the page on these results, so that I can answer its questions. Do not answer them for me.
- How to run your script again when I have new images.
```

## Wire it into my pipeline

For code of yours that makes masks. Start the agent in the folder of that code.

```prompt
Connect the tool maskcheck to my pipeline. Each new image goes to the tool with its masks, and what was decided comes back to my code.

READ FIRST. Follow the tool's own docs and not your memory. Install it and print them:
  uv tool install "git+https://github.com/will700/mic-hackathon#subdirectory=shared/app"
  maskcheck docs                 (lists the pages)
  maskcheck docs your-folder     (prints one page)
Read your-folder, sending-images, receiving-decisions and what-it-cannot-do.

LOOK, THEN ASK ME. Find where my code saves the masks, and where it uses them next. Change nothing yet. Tell me what you found in a few lines. Then ask me all of this at once, and wait for my answer:
1. Is that the right place to send from?
2. What is in the images, and what does each number in my masks mean? Show me the values you found and the class number of the tool you would turn each into.
3. What should my code do after each outcome in the table of receiving-decisions, and while an image waits for a person?
4. Where does my code run: on the same computer as the tool, on another one in our network, or as jobs on a cluster? Can a program there be called from the tool's computer? Look for signs of it first, such as job scripts and host names, and tell me what you think.

CHOOSE from the docs the way that fits answer 4, and tell me in two lines which one and why:
- How images get to the tool. From another computer that needs the tool's second address and its password.
- How decisions come back. If a program of mine can be called, the tool sends them to a receiver. If not, as on most clusters, my code asks the tool.

BUILD, as little as possible and in the style of my code:
- A sender, called where the masks are saved. If the tool does not answer, my pipeline must go on, and the image is sent later.
- The way back you chose. Start from the code in the docs, and do everything the page asks for: check that a message is from the tool, act once on a decision that comes twice, ignore an older version, and save a decision before you confirm it.
- A switch that is off at first. While it is off, my code only writes down what it would do.

RULES
- Never delete, move or overwrite my images and masks, also not after a decision. The tool gets copies.
- Never act on a decision before the tests below have passed and I have said yes. Never act on one with placeholder_scores true.
- Passwords and secrets come from the environment. They are never in the code, in a log or in the repository.
- The tool's page stays on its own computer. Open the second address only if answer 4 needs it, and only after my yes.

TEST with the sample images, before any of mine. "maskcheck sample FOLDER" makes a folder of them. Start the tool on a new empty folder, with --no-browser. Show me what each test prints, and keep the tests beside my code:
1. An image sent by my sender arrives, and its decision comes back with the name of one of my models.
2. The same decision twice: my code acts once. An older version after a newer one: it does nothing.
3. Only with a receiver: a message that is not from the tool is refused.
4. The way back is stopped, an image is sent, the way back starts again: the decision still comes.
5. The tool is stopped, an image is sent, the tool starts again: the pipeline went on, and the image arrives.
6. If my code runs elsewhere: tests 1 and 5 once more from there. If you cannot get there, give me the commands.
Stop everything you started.

THEN do one of my own images, with the switch off, and show me what came back beside what my code would have done. Ask me before you turn the switch on.
```

## Run it on my lab's computer

For a computer that is always on, with you at another one.

```prompt
Set up the tool maskcheck on my lab's computer so that it is always on, and I can open its page from here.

READ FIRST. Follow the tool's own docs and not your memory. Install it here and print them:
  uv tool install "git+https://github.com/will700/mic-hackathon#subdirectory=shared/app"
  maskcheck docs                       (lists the pages)
  maskcheck docs on-a-lab-computer     (prints one page)
Read on-a-lab-computer, your-folder and what-it-cannot-do.

ASK ME all of this at once, and wait for my answer:
1. Which computer is it, and may you go there with ssh? Use the name and the key that I give you.
2. What is in the images?
3. Where should the folder with images and results be? Show me the disks of that computer and how full they are. It must not be a network drive.
4. Should other computers send images to it? If not, leave that closed.
5. Where should backups go, and how often?

LOOK THERE before you change anything: is Docker there, is the port free, does the folder exist? Without Docker, use the way without it from the docs.

RULES
- The page has no password. Its port stays on 127.0.0.1, and I reach it through ssh. Never publish it, also not "for a test".
- Touch nothing else on that computer: no other containers, services, users or files, and not the firewall.
- Show me each command that needs sudo, and wait for my yes.
- If a folder is already there, do not write into it before I say so.
- Passwords go into the settings file only, which nobody else can read.

SHOW ME THAT IT WORKS, with what each step prints:
1. The tool says it is healthy.
2. Through ssh, the page answers here. Without ssh, the address of that computer does not answer on that port.
3. A sample image is judged. Use a trial folder for this and the next two steps, and not the one for my images.
4. The tool is restarted, and the result is still there.
5. A backup is made and opened again in another folder, with the same results.
Then switch to the real folder.

GIVE ME AT THE END, on half a page: the command that opens the page from here, how to stop, start and update the tool, where everything is, and a line that makes the backups. Do not turn that last one on before I say yes.
```

## For agents

Every page is plain markdown. `maskcheck docs` lists the pages with their places on disk, and `maskcheck docs NAME` prints one. While the tool runs, the same list is at `http://127.0.0.1:8321/llms.txt`, in the form of [llmstxt.org](https://llmstxt.org).
