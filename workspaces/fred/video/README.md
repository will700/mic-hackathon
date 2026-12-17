# The video edit (HyperFrames)

17 Dec, Fred with Claude. The whole video as one HyperFrames project, so any of our agents can change it and render it again. Plan and decisions: `docs/notes/2026-12-17-video-production-plan.md`. Current times: `TIMINGS.md` (made by the build).

**Where the words come from:** `docs/notes/2026-12-17-video-script.md` only (Giorgia edits it throughout). `build.mjs` reads the spoken lines from it, so the words are never copied here. After a script edit, run the build again and every section is re-timed.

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

## Replacing a placeholder with the real thing

1. Put the media in `assets/media/` (git-ignored; clips and voices are too big for git, and Will's clips leave his workstation only with his yes).
2. Set `"placeholder": false` on the section's row in `timeline.json`, so the build stops overwriting its file.
3. Edit `compositions/<id>.html` by hand: a `<video>` or `<img>` from `assets/media/` (HyperFrames wants every path under `assets/`), the voice as an `<audio>` with an `id`.

`assets/` and `out/` are git-ignored.
