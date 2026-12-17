# The scenes of the video, drawn to the voice

_17 Dec 2026, Yoel with Claude. Status: they are the film now, in one look, under two minutes with the machine voice._

Every sentence has its own picture, and the picture starts when the sentence does. If a sentence gets longer, shorter or is read by somebody else, the scenes are drawn again and still fit. Why it is done like this: [../words-and-pictures.md](../words-and-pictures.md).

| File | What it is |
|---|---|
| `clips/` | The finished films, one for each section. The edit (`workspaces/fred/video/`) takes them from here |
| `scenes.html` | All scenes except the tool. One function for each section, for example `s2b()`. In it, `s(1)` is the moment the second sentence starts, `e(1)` when it ends, and `part(1,.5)` halfway through |
| `assets.py` | Makes the pictures from real data: `img_0146`, a dev image, its four masks, and what judge v7 says about them |
| `render.mjs` | Draws the scenes. With `--at=1,3.5` it only takes stills |
| `all.sh` | Everything in one go: voice, scenes, film |
| `voice.py` | Cuts one recording into one file for each sentence |
| `talk.py` | One recording in, your finished parts out: cut tight, pictures drawn to your voice, your head in the corner. Changes nothing in the film itself |
| `people.json` | Names and second lines of the opening. **Correct your own** |

## Change something

1. Words: `docs/notes/2026-12-17-video-script.md`, one sentence on each line that starts with a name. If you add or remove a sentence, also look at `lines` in `workspaces/fred/video/timeline.json` and at the numbers in `s(...)` in the scene.
2. Picture: the function of that section in `scenes.html`.
3. `shared/video/scenes/all.sh WORK s2b` draws that section and the whole film again: `workspaces/fred/video/out/grounded.mp4`.
4. Push the changed files in `clips/` too.

`WORK` is a folder outside git with `assets/` and `part3-source/`. Get both with `gh release download video-media -p 'scenes-*.zip' -D WORK && cd WORK && unzip -q scenes-assets.zip && unzip -q scenes-tool.zip`. That release is deleted before we hand in, so keep a copy if you still want to edit later.

## Put in our own voices

Record all your lines in one go ([../recording.md](../recording.md)). Two or three takes are fine. Then, from the top folder of the repo:

```
uv run shared/video/scenes/voice.py my-recording.mov WILL      # or GIORGIA, FRED, YOEL. A video or a sound file
shared/video/scenes/all.sh WORK                                 # draws every scene to the new voice, then the film
git add shared/video/voice shared/video/scenes/clips workspaces/fred/video && git commit -m "video: Will's voice" && git push
```

The first line listens to the recording on your own computer, finds each sentence of the script, keeps the last take, and writes `shared/video/voice/<section>-<number>.wav`. Listen to them. `CHECK` or `MISSING` means: say that sentence again, or save your own cut under that name. The number counts the sentences of a section from 0, so "Which is best?" is `s1c-3.wav`.

A sentence without a recording keeps the machine voice, so we can do it one by one.

**We talk slower than the machine,** and the film has to stay under two minutes. `node build.mjs` in `workspaces/fred/video` prints the total. If it goes over, cut a sentence: the script note says which ones first. Don't speed up the voice.

## Put in our faces

The opening (`s1a`) has a card for each of us, 600 by 375 pixels, with that person's face saying their name (Will, 17 Dec). `uv run shared/video/scenes/names.py WORK OUT` makes it: it takes each name out of that person's recording (the list `NAMES` at its top: the file, the times, the part of the picture around the head), writes the faces as pictures to `WORK/assets/names/`, draws the scene to the four voices and writes `OUT/s1a-names.mp4` with their sound. Without those pictures a card shows the first letter on a colour, as before. In all other scenes the bottom left corner and the last 110 pixels are free, for a round face and for captions.
