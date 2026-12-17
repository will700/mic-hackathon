# Fred's recordings for the video

_2026-12-17, 20:35, Fred with Claude. Source: Fred's webcam (Windows Camera app), read from `shared/video/teleprompter.html`. Status: cut into the film by Will. **The two takes are no longer in git (17 Dec, 22:29):** they are uncut footage, and the repository is public._

Fred's lines from part 2 of `docs/notes/2026-12-17-video-script.md` (and "Fred." in part 1), as recorded on Fred's laptop.

- `fred-long.mp4` (50.6 MB): the long take.
- `fred-short.mp4` (6.2 MB): the short take.

Where they are now: on Fred's laptop and on Will's workstation, in `data/_work/video-takes/` of the main checkout (not in git). `shared/video/scenes/names.py` and `talk.py` read them from this folder, so copy them back here to cut the film again; `.gitignore` here keeps them out of a commit.

To cut them into sentences and put them in the film: `uv run shared/video/scenes/talk.py RECORDING ...` or `voice.py` (`shared/video/recording.md`, "Cut it tight"). Windows Camera may record mirrored: add `--flip` if writing in the background reads backwards.
