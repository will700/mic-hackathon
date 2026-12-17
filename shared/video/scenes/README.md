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
| `people.json` | Names and second lines of the opening. **Correct your own** |

## Change something

1. Words: `docs/notes/2026-12-17-video-script.md`, one sentence on each line that starts with a name. If you add or remove a sentence, also look at `lines` in `workspaces/fred/video/timeline.json` and at the numbers in `s(...)` in the scene.
2. Picture: the function of that section in `scenes.html`.
3. `shared/video/scenes/all.sh WORK s2b` draws that section and the whole film again: `workspaces/fred/video/out/grounded.mp4`.
4. Push the changed files in `clips/` too.

`WORK` is a folder outside git with `assets/` and `part3-source/`. Get both with `gh release download video-media -p 'scenes-*.zip' -D WORK && cd WORK && unzip -q scenes-assets.zip && unzip -q scenes-tool.zip`. That release is deleted before we hand in, so keep a copy if you still want to edit later.

## Put in our own voices

1. Cut your recording into one `.wav` for each sentence.
2. Save it as `workspaces/fred/video/assets/voice/own/<section>-<number>.wav`. The number counts the sentences of that section from 0, so "Which is best?" is `s1c-3.wav`. `workspaces/fred/video/TIMINGS.md` lists the sections.
3. Run `all.sh`. A sentence without a recording keeps the machine voice, so you can do it one by one.

Your own voice is slower than the machine. The script is about two minutes long at a quick pace. If the total goes over, cut a sentence and don't speed up.

## Put in our faces

The opening (`s1a`) has a coloured card with a letter for each of us. The webcam video goes in its place: 636 by 260 pixels, at the positions in `s1a()`. In all other scenes the bottom left corner and the last 110 pixels are free, for a round face and for captions.
