# Record your face while your clip plays

_17 Dec 2026, Yoel with Claude. Status: the page is tested in Chrome on a Mac. Yoel records with it today. Later the same day (Will with Claude): buttons that fill in each person's lines, and keys to move on by hand; tested in Chrome on Linux, not yet tried on Windows._

Open **[teleprompter.html](teleprompter.html)** by double-clicking it in your copy of the repo (GitHub only shows its code). It counts 3, 2, 1, then shows your words big at the top, the next phrase in grey, and your clip under them. The words are at the top so that your eyes stay near the camera.

## Set it up

1. Pull the repo, so that the lines are the latest. Click your name, then **All my lines** (no clip, at your own pace) or one part (its clip plays, and the words keep its time). The lines come from `lines.js`, which `workspaces/fred/video/build.mjs` writes from the script on every run. You can still paste any words yourself.
2. For other words, pick your clip yourself, if you have one. Yoel's is `workspaces/yoel/part3-film/yoel-part3.mp4`.
3. Look at the words per second. Over 3 sounds rushed, so cut a few words.
4. If a phrase comes too early or too late, give each phrase its own line with the second it starts:

```
0 So this is the actual tool.
1.9 It checks every mask you give it.
4.3 Good ones get accepted, bad ones rejected,
```

## Record

1. Start your camera app first, then press Start on the page. On Windows the Camera app is enough. In OBS, hide the screen capture and let the camera fill the frame (click the camera, then Cmd+F or Ctrl+F). Otherwise your face is a few pixels in a corner.
2. Check that the sound moves when you talk, and that writing on your clothes is not mirrored.
3. Look at the camera, with the light in front of you. Leave space around your head, as it gets cut to a circle.
4. Clap once when the countdown ends, so that the sound is easy to line up with the clip.
5. Do two or three takes in one recording. After a mistake, stop for a second and say the whole sentence again.
6. Record five quiet seconds at the end. They help to remove noise.

**Afterwards:** `uv run shared/video/scenes/voice.py RECORDING YOURNAME` cuts it into sentences and puts them in the film. See "Put in our own voices" in [scenes/README.md](scenes/README.md).

To keep the words in a strip at the top of the screen, under the camera, untick **Fill the whole screen**, make the browser window low and wide, and drag it to the top. In a strip the clip is hidden and only the words show.

While it runs, **Space** or **→** goes to the next phrase and **←** goes back, so you can read at your own pace.

Don't chase the words if you fall behind. The clip can be cut to your voice, not the other way round.

## Cut it tight

People who make short videos rarely use one long shot. They cut out every pause, so that each phrase starts exactly with its picture. We do the same (Yoel, 17 Dec). One command does it for a whole recording:

```
uv run shared/video/scenes/talk.py RECORDING WILL WORK OUT
```

**Add `--natural` (Fred, 17 Dec, for every part):** the speaker is a square, there is no zoom at the cuts, and the take stays as it was spoken, with only gaps of nearly a second shortened; where one is shortened, the two pictures melt into each other for 0.2 s, so the head does not jump (Will, 17 Dec). `--tail 1.4` keeps a part going after its last word (the end card). Each part ends and starts in the middle of the silence between two sentences, so parts cut from one take never share a sliver of sound; check a finished film with `python3 workspaces/will/video/repeats.py FILM.mp4`. Points 2 and 4 below then do not apply. `WORK` holds the working files of the scenes ([scenes/README.md](scenes/README.md)). You get each of your parts twice: only your head, and the finished part with the pictures. Yoel's are in `workspaces/yoel/recording/`.

What it does, and what to do if you cut by hand:

1. **Cut on the sound, not on the words of a transcript.** A transcript is up to half a second off. Cut just before the first sound (0.07 s) and just after the last (0.12 s), so that no breath or consonant is lost.
2. **Make all pauses the same.** At most 0.2 s inside a sentence and 0.3 s between two. Yoel's 24.1 seconds became 20.8 without speaking faster.
3. **Take the best take of each sentence,** not the best whole take. The command keeps the last one that fits the script, so after a mistake just say the sentence again.
4. **Hide the jump.** Every second piece is 3.5% closer. Without that a cut looks like a fault, and with more it looks restless.
5. **Then draw the pictures to the cut voice,** never the other way round. A picture starts about 0.1 s before its phrase.
6. **Fade the sound in and out over a hundredth of a second** at each cut, or it clicks.
7. **Check the mirror.** Many webcams record mirrored. If writing in the background is backwards, add `--flip`.
8. **Leave room around the head.** `--crop LEFT,TOP,SIDE` sets the square. Head and shoulders are better than only a face.

Listen once with your eyes closed afterwards: you should not hear a single cut.

## If you want it as a video file

Yoel's version is a film with the words in it, for playing in any player: `node render.mjs FILM out.mp4 --words` in `workspaces/yoel/part3-film/`. That only works for films made there. For all others, use the page.
