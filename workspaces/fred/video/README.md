# The video edit (HyperFrames)

17 Dec, Fred with Claude. The whole video as one HyperFrames project, so any of our agents can change it and render it again. Plan and decisions: `docs/notes/2026-12-17-video-production-plan.md`. Current times: `TIMINGS.md` (made by the build).

**Where the words come from:** `docs/notes/2026-12-17-video-script.md` only (Giorgia edits it throughout). `build.mjs` reads the spoken lines from it, so the words are never copied here. After a script edit, run the build again and every section is re-timed.

**Since 17 Dec, 16:00 every section is a scene that is drawn to its voice (Yoel with Claude):** `shared/video/scenes/README.md`. They are in git, so `node build.mjs && hyperframes render -o out/grounded.mp4` gives the whole film on any computer. Our own voices go in `shared/video/voice/`. `cues.json` says when each sentence starts.

## Files

- `timeline.json`: the sections in order. Each says which part (`### N.` heading) and which spoken lines of the script it covers, what is on screen, where that comes from and its status. Length = words ÷ 2.7 a second (Yoel's measured pace) + a silent hold, or `fixed` for a film of known length.
- `build.mjs`: writes `index.html`, one card per section in `compositions/`, the guide strip (`compositions/hud.html`: progress bar, running time, logo) and `TIMINGS.md`. It warns about any script line that no section covers.
- Placeholder cards show the section, the time, the speaker, the words (lit at speaking pace, so the timing can be judged by watching) and what will replace them.

## Run it (Windows, PowerShell, in this folder)

```
node build.mjs                                     # after editing timeline.json or the script
hyperframes preview                                # watch and edit in the browser
hyperframes render -o out/grounded-placeholder.mp4 # about 2:42 of 1080p, 30 fps
```

Setup (Node 22+, ffmpeg, HyperFrames): "Software" in the production plan note.

**Teammates, to watch and edit it yourself:** pull `main`, install once, then open the editor in this folder.

- Mac: `brew install node ffmpeg && npm install -g --allow-scripts=esbuild hyperframes && hyperframes browser ensure`
- Linux: Node 22+ from nodejs.org or your package manager, `ffmpeg` from it too, then the same `npm install -g ...` and `hyperframes browser ensure`.
- Then: `cd workspaces/fred/video && node build.mjs && hyperframes preview`. It opens at http://localhost:3002, plays the video, and reloads when the files change.
- Every change to the edit is pushed to `main` straight away (Fred, 17 Dec), so `git pull` and the editor shows the newest version. Big media (footage, voices) is not in git: copy it into `assets/media/` from the team's shared folder.

## Who edits and who renders (Will, 17 Dec)

Anyone's agent may change the edit: the script note, `timeline.json`, `build.mjs`, then `node build.mjs` and push.

**The clips and the AI voice are in the GitHub release `video-media` (Will said yes, 17 Dec, 15:50):** https://github.com/will700/mic-hackathon/releases/tag/video-media, `media.zip` (25 MB: the 12 films the edit uses and the four name captions) and `voice.zip` (4 MB: one `.wav` per spoken line). To render the real film on any computer, in this folder:

```
gh release download video-media -D assets --clobber && cd assets && unzip -o media.zip && unzip -o voice.zip && cd ..
node build.mjs && hyperframes render -o out/grounded.mp4
```

A line whose words changed after the upload has no `.wav` in the zip: the build makes it with `hyperframes tts` if that is set up ("The AI voice" below), otherwise that line is silent. **When a clip or a voice line changes on Will's workstation,** his agent uploads new zips (`gh release upload video-media media.zip voice.zip --clobber`, zipped from `assets/` with only the files `index.html` and `compositions/` name); download again before a final render.

## The AI voice, and no placeholder cards (17 Dec, Will with Claude)

Will: no placeholder cards and no script on screen; an AI voice speaks the script over the pictures. `build.mjs` speaks each line of the script note with `hyperframes tts` (Kokoro-82M, runs offline), one voice per speaker (`"voices"` in `timeline.json`: Giorgia `bf_emma`, Fred `bm_george`, Will `am_michael`, Yoel `am_adam`), keeps each take in `assets/voice/` (made again only when a line changes) and lays them on the film as `<audio>`. Each section now lasts as long as its voice plus its `beat`; a film of fixed length (Yoel's part 3) gets a slightly faster voice if it would overrun. A section with no film shows the cream page, with its `"images"` if it has any (1a: the four name captions, each appearing as its name is spoken). The progress-bar strip is off (`"guide": true` brings it back). Total 1:59.

Setup once (Kokoro needs Python with two packages; HyperFrames downloads the ~340 MB model on first use): `uv venv ~/.cache/hyperframes/tts-venv --python 3.12 && uv pip install --python ~/.cache/hyperframes/tts-venv/bin/python kokoro-onnx soundfile` (the build finds that venv; elsewhere set `HYPERFRAMES_PYTHON`). Without it the build still runs, warns, and takes each take's length from `clips.json`, so the edit is the same on every computer (only the sound is missing there).

**A second version to record against (Will, 17 Dec): `node build.mjs --read-along`.** The same film with no voice: each line is a subtitle with the speaker's name, shown from a moment before its AI voice would start until it would end. Read it out while it plays, and the recording drops into the edit at the same times. Each subtitle is one row (at most 52 characters, cut at sentence and clause ends), shown for its share of the line. It turns `index.html` into that version (HyperFrames allows one top-level file): `node build.mjs --read-along && hyperframes render -o out/grounded-read-along.mp4`, then plain `node build.mjs` brings the voiced film back.

## Will's clips are in (17 Dec, Will with Claude)

Rows in `timeline.json` with a `"clips"` list (1b, 1c, 2a, 2b, 4a, 4b, 4c, 5b, 5c; the film is 1:58 since Will's cut to two minutes, 17 Dec) play Will's films from `assets/media/<name>.mp4` back to back instead of a card: sped up (at most 1.5x) when they are longer than the slot, then cut; the last one holds its final frame to the end of the slot. `TIMINGS.md` shows which clips and what speed. To change a section's picture, change its `clips` list and run `node build.mjs` again; don't edit its `compositions/` file. On Will's workstation the build copies the films in from `data/_work/video/for-edit/` (`workspaces/will/video/collect.py`), so a re-render of his clips is picked up by `node build.mjs && hyperframes render`. Elsewhere, put the `.mp4` files in `assets/media/` by hand (they leave Will's workstation only with his yes). Still a card: 1a (webcams).

**Part 3 is Yoel's film (Fred with Claude, 17 Dec):** `yoel-part3` is small enough to be in git (`workspaces/yoel/part3-film/`), so the build copies it in on every computer.

**On a computer without Will's films (Fred's laptop, for one)** the build still writes the same edit: `clips.json` keeps each film's length (a computer that has a film measures it again; the first values were worked back from Will's builds, so five are upper limits until his next build). In the preview a section whose film is missing shows its title and "Film not on this computer"; a film that loads hides the card. `hyperframes lint` reports the missing films as errors there, which is expected. Do not send a render from such a computer.

## Replacing a placeholder with the real thing

1. Put the media in `assets/media/` (git-ignored; clips and voices are too big for git, and Will's clips leave his workstation only with his yes).
2. Set `"placeholder": false` on the section's row in `timeline.json`, so the build stops overwriting its file.
3. Edit `compositions/<id>.html` by hand: a `<video>` or `<img>` from `assets/media/` (HyperFrames wants every path under `assets/`), the voice as an `<audio>` with an `id`.

`assets/` and `out/` are git-ignored.
