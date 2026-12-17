# Making our video: start here

_17 Dec 2026, Yoel with Claude, written so that anybody can go on from here. Status, 16:05: the film is whole, in one look, 1:59.9 long and voiced by a machine. Our own voices and faces are still missing. With real voices it will be longer, so first candidates to cut are named in the script note._

The video is **two minutes at most**, and due with everything else on 17 Dec, 11:59 PM US Eastern (05:00 UK time on 18 Dec).

## Which file is for what

| You want to | Go to |
|---|---|
| Change what is **said** | `docs/notes/2026-12-17-video-script.md`. Only the lines that start with a name in bold are spoken. The section "Get these right" says which claims are safe |
| Change what is **shown, and when** | `workspaces/fred/video/timeline.json`, then `node build.mjs` there. Its `README.md` explains the rest |
| Make a picture fit a sentence | [words-and-pictures.md](words-and-pictures.md): the rules, and a check for each scene |
| Make a clip **look and move** like the others | [frame.md](frame.md) |
| Change a **picture**, or put in your **own voice** | [scenes/](scenes/README.md): every scene, drawn to the voice. The tool is in `workspaces/yoel/part3-film/` |
| Change Will's clips | `workspaces/will/video/` |
| **Record** your face and voice | [recording.md](recording.md), with [teleprompter.html](teleprompter.html) |
| See who does what | `docs/notes/2026-12-17-video-production-plan.md` |

## How to work on it

1. Pull `main`. Say in `AGENTS.md`, under "Open questions", which sections you take. Two agents on one scene lose each other's work.
2. Write the sentence first, then the picture, then the timing. Doing it the other way round gave us 37 second films in 13 second slots.
3. Look at stills before you draw a whole clip. A sheet of 12 to 16 small stills shows most mistakes in a minute:
   `ffmpeg -i film.mp4 -vf "fps=1,scale=480:-1,tile=6x5" -frames:v 1 sheet.jpg`
4. Then look at two or three frames at full size, and watch it once with sound.
5. Push, and remove your line from `AGENTS.md`.

## Get the whole film on your computer, about five minutes

**Install once.** Mac: `brew install node ffmpeg`. Windows: `winget install OpenJS.NodeJS.LTS` and `winget install Gyan.FFmpeg`, then open a new terminal. Both: `npm install -g --allow-scripts=esbuild hyperframes`, then `hyperframes browser ensure`.

**Then, from the top folder of the repo:**

```
git switch main && git pull
cd workspaces/fred/video
gh release download video-media -p voice.zip -D assets --clobber
cd assets && unzip -o voice.zip && cd ..
node build.mjs
hyperframes render -o out/grounded.mp4
```

**HyperFrames needs Node 22.19 or newer.** With an older default Node, `node build.mjs` only prints "hyperframes tts failed, so no voice" and the film is silent: switch first (e.g. `fnm use 22`). Will's workstation, 17 Dec: with Node 22 the voice is made on the computer, no download of `voice.zip` needed.

**To draw scenes without `agent-browser`** (Will's workstation, 17 Dec): `render.mjs` only needs a command of that name that opens headless Chrome with a debugging port and answers `open URL`, `get cdp-url` and `close`. A ten-line shell script that starts `google-chrome --headless=new --remote-debugging-port=9377` does it. The pictures come from `assets.py` and `slices.py` (both need `data/`), plus an empty `assets/wall.json` (`{"ids":[],"said":[],"order":[]}`) unless you draw `s4c`, and the Valency logo as `assets/valency.svg` (from docs.valency.io).

Checked on 17 Dec, 16:10, in a new copy of the repo: this gives the whole film, 1:59.9, with sound. The scenes are in git (`scenes/clips/`). The machine voice is in the release.

**Only if you change the words** you also need the speech model, or the changed sentence is silent: `uv venv ~/.cache/hyperframes/tts-venv --python 3.12`, then `uv pip install --python ~/.cache/hyperframes/tts-venv/bin/python kokoro-onnx soundfile` (Windows: `Scripts/python.exe` in place of `bin/python`). If you put in your own voice, you don't need it.

**Only if you change a picture** you also need `agent-browser` (`npm install -g agent-browser`) and the working files of the scenes: [scenes/README.md](scenes/README.md).

## What we learned, so you don't have to

**The film**
- A clip that is too long for its slot must be cut or made again, never sped up. Above 1.2 times the speed nobody can read it.
- Ask for each scene: what is the one thing to look at? If there are two, make two scenes.
- App screens need somebody who knows the app. Crop to the part that matters, or draw it simply, and keep the real data.
- Everything on screen gets read, also a column nobody meant to show. Giorgia and Fred stopped at "Places 4" and "35 of 100" before they saw the picture.
- What changes on screen has to match what the viewer is shown to cause it. A line drawn around half of a mistake that then vanishes completely looks fake.
- Put a scene in the middle. An empty side "for the speaker" looks like a mistake until the speaker is there.
- People say about 2.7 words a second, the machine voice up to 3.4. Numbers take longer than they look: "5.5%" is four words. So about **280 words** fit in two minutes.

**The voice**
- Use our own. The machine voice only holds the place. It does not know which word matters.
- Cut the pictures to the voice, not the other way round. Every scene here has a list of times at the top for that.
- Upload captions to YouTube as a file. Don't burn them in.

**Honesty.** The judges may know the data better than we do.
- Never change a number, a score or an answer to make a picture nicer.
- If something is sped up, replayed or only an example, say so in small text.
- Use dev images only, never the 37 held-back ones (`shared/splits/`), except for the results counted on them.
- "Upload" is the wrong word for the tool: images stay on the computer, and we say so.

## Before it is handed in

- [ ] Under two minutes with our real voices
- [ ] Each of the four has recorded their lines, and their name for the opening
- [ ] Every sentence passes the check in [words-and-pictures.md](words-and-pictures.md)
- [ ] Every number is in "Get these right" in the script note
- [ ] The ranking, the error map and the review order can all be seen: the brief asks for them
- [ ] Somebody who has never seen it watches it once and says what the tool does
- [ ] On YouTube, with captions as a file, and opened once while logged out
- [ ] **REQUIRED BEFORE SUBMITTING:** Put the final video URL in the submission form **and** replace `VIDEO = None` (and `SUMMARY = None`) in `workspaces/yoel/public/build.py`, then rebuild and push the `submission` branch so `[VIDEO LINK]` and `[SUMMARY LINK]` are gone from the `submission` README (exact commands in `workspaces/yoel/public/README.md`)
- [ ] The GitHub release `video-media` is deleted (`gh release delete video-media --cleanup-tag --yes`): its working files would confuse the judges
