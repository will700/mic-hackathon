# The film under Yoel's part of the video

**The film: `yoel-part3.mp4`,** with no captions and no sound. After every change, draw it again and replace it here.

21 seconds made from the real app on our 132 dev images. The words, the times and what is true about it: `docs/notes/2026-12-17-video-script.md`, part 3.

**To fit it to his voice,** change `CUT` in `film.html` (when each line starts, in seconds) and draw it again, which takes about a minute. The pictures from 17 Dec are on his laptop in `data/_work/films/part3-source/`:

`node render.mjs data/_work/films/part3-source out.mp4` (`--words` makes the version to read from while recording, `--at=3,9` only takes stills, `--big` doubles the size)

**To take the pictures again,** after the app has changed. `lab` is a folder with `images/` and `masks/model_1` to `model_3`, dev images only (`shared/splits/lamella_split.json`), with no corrected masks. The results and config folders have to be new, and `FILM/cap` has to exist.

1. `node capture.mjs lab results-1 FILM/cap config-1`: the app working through the folder
2. `line.py lab > line.json`: where a person draws on `img_0130`
3. `node capture_parts.mjs lab results-2 config-2 line.json FILM/parts`: the mask, the error map, A and B, and the drawing, in the real app
4. `wall.py lab FILM/parts results-1/decisions.csv FILM/assets`: the small pictures and their results. `FILM/assets` also needs `inter.woff2` and `logo.svg` from `shared/app/mask_inbox/web/`

Run the Python files with `uv run --with numpy --with scipy --with pillow --with tifffile --with imagecodecs python`.
