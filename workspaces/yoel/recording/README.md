# Yoel's recording

_17 Dec 2026, 16:21. One take, all his lines right. Made with `shared/video/scenes/talk.py`._

| File | What it is |
|---|---|
| `yoel-raw.mp4` | The recording as it came out of OBS, 47 s. **It is mirrored:** flip it (`hflip`) whenever you use it. His name for the opening is at 5.7 to 6.2 s |
| `s3-preview.mp4` | The tool part, finished: 20.75 s, with his voice, his head in the corner, and the pictures drawn to his voice |
| `s5b-preview.mp4` | The open source part, finished: 5.5 s |
| `s3-face.mp4`, `s5b-face.mp4` | Only his head, 600 by 600, cut to exactly the same times, with his voice. For another place or size |

He says "the good ones get accepted" and "red indicates the areas". Both are fine.

Again: `uv run shared/video/scenes/talk.py workspaces/yoel/recording/yoel-raw.mp4 YOEL WORK workspaces/yoel/recording --crop 525,30,880 --flip --only s3,s5b`
