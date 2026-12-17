# The film under Yoel's part of the video

21 seconds of the real app on our 132 dev images. The words, the times and what is true about it: `docs/notes/2026-12-17-video-script.md`, part 3.

1. A folder `lab/` with `images/` and `masks/model_1` to `model_3`, dev images only (`shared/splits/lamella_split.json`), with no corrected masks.
2. `node capture.mjs lab results FILM/cap config` runs the app and takes the pictures. `results` and `config` are empty folders, and `FILM/cap` has to exist.
3. `uv run --with numpy --with tifffile --with imagecodecs --with pillow python assets.py lab FILM/assets model_3` makes the small pictures. Copy `inter.woff2` and `logo.svg` from `shared/app/mask_inbox/web/` there too.
4. `node render.mjs FILM out.mp4` draws the film. `--preview` adds a stand-in circle and the words, `--at=3,9` only takes stills.

The pictures from 17 Dec are on his laptop in `data/_work/films/part3-source/`, so steps 1 to 3 can be skipped. To fit it to his voice, change `CUT` in `film.html` (when each line starts, in seconds) and draw it again. That takes about two minutes.
