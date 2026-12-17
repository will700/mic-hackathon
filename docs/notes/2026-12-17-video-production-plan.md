# Making the video: decisions, open choices and the to-do list

_2026-12-17 (updated 15:45: the placeholder edit is built), Fred with Claude. Source: Fred's steers on 17 Dec, Yoel's shared video plan (https://claude.ai/artifact/Vn3oPz5tDU6FDy42ZGgKUD) and the script note. Status: live working list; Fred leads the video, jointly with Giorgia once she is back (Will and Yoel are busy)._

**Working copy: the shared claude.ai Video plan (Will, 17 Dec, 13:15):** https://claude.ai/artifact/Vn3oPz5tDU6FDy42ZGgKUD. The Google Doc tried at 12:55 is dropped: no Google Docs for the plan or the script. Will copies what is needed into the artifact by hand; agents don't write to it or to any Google Doc.

> **Out of date since 17 Dec, 16:00, kept for the record.** The film is whole: see `shared/video/README.md`. All pictures are made, so "For Will to decide" and the list "To make" below are settled, except for our voices, our faces, the sound and the channel.

## Fred's steers for our recorded faces and voices (17 Dec, ~21:10, for Will)

1. **Square, not a circle.** The picture of whoever is speaking should be a square (rounded corners are fine), not the round picture (`frame.md`, `speaker`; `recording.md` step 3).
2. **No zoom at the cuts.** Cutting a recording is fine, but don't zoom in or out between pieces (the 3.5% "hide the jump" step in `recording.md`, "Cut it tight", step 4). In Yoel's parts the small zoom at each cut looks odd.
3. **Natural pace over the machine-voice timing.** Keep each person's take mostly as it was spoken, and move the pictures to the voice. Cutting to fit the time is fine now and then, or to remove a big gap, but much less than in the cuts so far: fewer cuts and jumps flow and sound better.
4. **Words may differ slightly from the script.** We humanised some lines as we read them: don't treat that as a mistake, and don't cut or re-take to match the script word for word.

What we still have to choose and make for the video. The words live in `2026-12-17-video-script.md` and what is safe to say is there too; this note is only about making it.

## Who does what

- **Fred (video lead; joint lead with Giorgia once she is back):** story, look, animations, sound, editing. Giorgia is away now.
- **Yoel (until about 16:30 today) and Will:** the screen clips of the tool, and a check that every number and technical picture is true.
- **Will decides which screen clips (real footage) go in (Fred, 17 Dec, 13:15).** Only the clips: the animations and everything else stay with Fred. His choices are in "For Will to decide" below.
- **Agents:** build the animated graphics in HyperFrames (Yoel's recommendation) from the numbers in the repo.

## For Will to decide (sent by Fred, 17 Dec)

Nothing on the footage side has been agreed by all four yet. Will: say yes or no to each, and write the answer here.

**Planned by Yoel for his own part (confirm they go in):**
1. The loop film, recorded again with the name Grounded, no captions burnt in, twice 1080p (part 3, and again in part 5). The films now on Yoel's laptop still show the old name.
2. One image a person corrects with "A or B?", recorded again the same way (part 3; `workspaces/yoel/clip-fix/`).
   _Yoel, 17 Dec, 14:40: for part 3, one new film replaces 1 and 2: `yoel-part3.mp4`, **21.5 seconds**, on the cream `#f7f5ef` of the edit, no captions burnt in. What it shows and when: part 3 of `2026-12-17-video-script.md`. **It is in the repo: `workspaces/yoel/part3-film/yoel-part3.mp4`. Fred:** copy it to `assets/media/` in your edit, and give the row `s3` in `timeline.json` `"clips": ["yoel-part3"]` and `"fixed": 21.5`. The loop film is then only needed for part 5._
3. The install line typed and the tool opening, about 5 s (part 5).
4. Yoel's line-by-line shot list for part 3, with Yoel as a round picture in the bottom left corner (in the script note). Is the round picture the format for every speaker? It decides how everyone films their webcam.

**Your own wishes (decide with Fred, as part 2 is his):**
5. Your 3D renders in part 4 (vesicle turntable; judge v7's first against last mask for vesicles and placenta). They leave your workstation only with your yes.
6. The experiment timeline (every logged experiment as a dot) under your ~20 s about what we tried and dropped, opening part 2 before Fred's three questions.

**Proposed by Fred's Claude, nobody has said yes:**
7. The opening as a fake call: each of the four films their own webcam window, put together in a grid in the edit (Giorgia is away, so a live call is not possible).
8. Real footage of the error map appearing on one mask (end of part 2), or an animation instead.
9. Real footage of switching between cautious, balanced and lenient (part 4), if the tool shows it, or the animated dial.
10. A two-second flash of a folder being judged and sorted, to show the work is real.

**Undecided:**
11. A real microscope on film (you said you could ask).
12. (For Fred, not Will) Which animations we make: part 1 four masks, part 2 techniques and three questions, part 4 numbers, end card. Anything not filmed becomes an animation.
13. Ask Yoel before he leaves at about 16:30: is Grounded final, so nothing is filmed twice?

**The film after Will's review rounds (17 Dec, 19:00, Will with Claude): 2:12 with the machine voice for Giorgia, Fred and Will, and Yoel's own recording for parts 3 and 5b.** Will: about two minutes is asked for, not a hard limit. What is different from Yoel's 1:59.9 film: (1c) vesicles and placenta are stacks of real slices with a given mask in colour (`shared/video/scenes/slices.py`), and the line is "We built it for three kinds of microscopy data, in 2D and 3D". (2) The Valency logo and six real journal names on the 40 papers; 219 experiments "on our own compute"; then two findings, each named and with its paper: image fit on 2D lamellae (builds on Zhang et al. 2008, CVIU) and STAPLE on 3D vesicles (Warfield et al. 2004, IEEE TMI); then the 40 methods flick past with where each fits, and "check out our GitHub": the page is `docs/methods-reviewed.md`, made from `shared/explorer/web/techniques.json` by `workspaces/will/video/methods_doc.py` and carried into the public version. The bars 25 / 31 / 61 and the audits are out. (3) Yoel's finished recording, unchanged but for one caption laid over it: "The shade of red shows how likely it is wrong" (`cover` in `timeline.json`). (4) "The masks we're evaluating", "only first place counts: second best scores zero" with the best mask beside the second best (19:45: the maths olympiad champion is out again, and 2b says the judge combines several checks for each kind of data), "37 new lamella images" in place of "held back", no "guessing gets 25"; the dial counts accepted, good and bad (19, 19, 0 on cautious; 28, 26, 2 on lenient); the retraining numbers and "with a new model, keep a person checking" are out (scene `s4c` is still in `scenes.html`). (5) The end: "So if you need to evaluate your segmentations, give it a go!" **Still to do:** the real voices and faces of Giorgia, Fred and Will, and the webcams of the opening.

**Second review, of Yoel's 1:59.9 film (Will and Fred, 17 Dec, ~16:30; first half only, 0:00 to 1:15; Will with Claude is making the changes, nothing changed yet).** Parts 1a, 1b and Yoel's part 3 stay as they are. Wanted: (1) 1c, the two 3D tiles are one grey colour: show a mask in colour and that a volume is a stack of 2D slices. (2) 2a, "Literature review: Valency" is unclear: show Valency as a company, with its logo, and let a few real journal names flash on the papers, so the review reads as rigorous. (3) 2a, say and show a little more about how the experiments were run, without crowding the screen. (4) 2a, the bars 25 / 31 / 61 go: they are one dataset of three, dev images only, and read as a promise. Explain what worked, not what failed: one technique for 2D and one for 3D, about equal time each, each with its paper, worded as "on our 2D data", not as a general rule. (5) 2b, don't describe one technique: say that the judge uses what tested best on each dataset and gives a ranking, an error map and a verdict. (6) How to work: agree the changes and look at stills before any full render. The second half (from 1:15) is still to review.

**Review of 17 Dec (Will, Fred and Yoel; notes shared by Yoel), all eight points done the same day by Will with Claude (~15:50), film 1:59.8 with the AI voice:** the white labels flashing at 0:20 were a bug in `look.py` (`text()` drew unseen text in the page colour over pictures; fixed for every clip); the "?" marks at 0:15 became one "Which is best?" line, and the reveal marks the best mask "best"; part 1 opens on "how do you know which segmentation models are good?" and says before the 3D part that the question comes up in 2D and 3D on every microscope and sample; "Literature review with Valency" sits under the 40 papers (a line of text: the Valency logo would be a download, not done); the vesicle scores and the image-fit film are out, the lamella (2D) bars stay, and 2b shows the simple judge v7 picture; Fred's lines are more technical; every clip is in the cream look of `shared/video/frame.md`. Words: top of the script note.

**Will's clips placed in the HyperFrames edit (Will with Claude, 17 Dec, ~15:00; a first cut for Fred to change). Cut to 1:58 at ~15:15 (Will: "2 min limit"; which words went: top of the script note):** 1a 5 s (webcams, still a card); 1b `1b_name_card`; 1c `1c_four_masks`, `1c_four_masks_reveal`, `1c_three_datasets` (1.44x); 2a `2a_techniques_manim` (1.5x, its last ~2 s cut); 2b `2a_judge_inside` (1.5x, **only its first 21 s fit the 14 s slot: it needs a shorter cut, steps 2, 3 and 5 only**); 3 Yoel's film (21 s, still a card); 4a `4a_tiny_diff`, `4a_68_vs_25`; 4b `4b_dial` (5 s); 4c `4c_retrain`; 5b `5b_install`; 5c `5c_end_card`. Sections 2c (volumes) and 5a (Fred's loop line) are gone. Not used: data cards and candidates, `2a_judge_v7`, the architecture film, `2a_judge_volumes`, one piece, error map, dropped, the 3D beauty renders, `4b_3d_order`, scores explained, judge progress, folder sorted, `5a_loop`. How: `workspaces/fred/video/README.md`. A render of the whole film takes under a minute on Will's workstation; it waits for the clips in the cream look of `shared/video/frame.md`.

## Decided (Fred, 17 Dec)

- **Order of work: the clips come first, then the script.** Yoel films short clips of the tool doing each thing, and we write the script to fit them, not the other way round. Yoel's stuff gets done before he leaves.
- **Steps, in order (Fred, 17 Dec, 12:50):** (1) logo drawn (Fred) and the look locked with Yoel; (2) all four agree the list of screen clips and send it to Yoel; (3) the other animations; (4) the script. Keep the script in mind throughout.
- **Look: `shared/video/frame.md`** (Yoel, 17 Dec, 14:45): the exact colours, type, spacing and motion for every clip, with do's and don'ts, code to paste and six example pictures. It takes the cream page `#f7f5ef` that Fred's edit and Yoel's film already have. **Will's clips are on white: his to change,** three lines in `look.py` do most of it. Fred leads the look, so if he changes a value, it changes there.
- **Each person films a webcam video while recording their part,** so faces can go in later if we want.
- **Name, degree and university stay on screen under each face** whenever that person is visible, so nobody says them aloud and the opening is shorter.
- **A new YouTube channel with the tool's name** for the video we submit, so it looks like its own thing. Will can also post it on his own channel.

## Timeline skeleton (Fred's Claude, 17 Dec; now built, 15:45)

The sections by time now live in the edit itself, `workspaces/fred/video/`: `timeline.json` says which lines of the script each section covers, what is on screen and where it comes from, and `node build.mjs` re-times everything from the script's words (2.7 words a second, Yoel's measured pace, plus a short silent hold) and writes the current times to `workspaces/fred/video/TIMINGS.md`. A placeholder film of the whole video, one card per section with the words lit at speaking pace, renders from it (`hyperframes render`).

**Now 1:59 (17 Dec, after Will's cut of the script to two minutes):** Will's clips play in ten sections and Yoel's part 3 film (in git) in section 3; only 1a, the webcams, is still a card. Current times: `workspaces/fred/video/TIMINGS.md`. To check before voices are recorded: several films are much longer than their new slots and are sped up to 1.5x and then cut (2b: a 37 s film in 14 s; 2a: 29 s in 17 s; 4b: 10 s in 5 s), so they need shorter versions or a chosen part; and Yoel's words need 21.9 s against his 21.5 s film. Will's films are not on Fred's laptop yet (they leave the workstation with Will's yes), so its preview shows cards for those sections. Earlier state: What it shows (17 Dec, 16:10, after Giorgia rewrote part 2): **about 2:43**, inside the form's "2–3 minutes max" but over the 2:00 asked for; the script's cut list (Fred's part 5 line, then "You choose how careful it is") saves about 15 s. **Yoel's part 3 words need about 23 s, but his film is 21 s**: trim the words or slow the film. Will's optional 20 s for part 2 does not fit on top.

## Software (Fred chose HyperFrames for the edit itself, 17 Dec, ~15:00)

Checked on Fred's laptop on 17 Dec: Windows 11, Intel Iris Xe graphics (no separate graphics card), 16 GB memory. Only Clipchamp was installed; HyperFrames and what it needs are now installed (below).

- **Animations, captions, end card: HyperFrames** (Yoel's recommendation, https://github.com/heygen-com/hyperframes). Each shot is an HTML page that an agent can write from the repo's numbers and re-render when a number changes; it can use the tool's own CSS (font Inter, the tool's colours), which settles the look. Needs **Node.js 22 or later and ffmpeg** (it renders frames in headless Chrome and joins them with ffmpeg). Render each shot as its own MP4 at 1920×1080, named by its row above (`1c-problem.mp4`), so the editor only places them.
- **The edit itself: HyperFrames too (Fred, 17 Dec).** The whole cut is one HTML timeline in the repo (clips, voice takes, captions, round faces, music, each with a start time), so any of our agents can change it and render it again; nobody can drive a mouse editor for us. Big media (clips, voices) stay out of git: they go in one shared folder and the timeline names them by file name. Clipchamp (installed) stays as a fallback for last touches by hand. Yoel builds his part 3 film the same way, with his own HTML and Chrome renderer (`workspaces/yoel/part3-film/`), and Will's clips come from `workspaces/will/video/clips.py`.
- **Recording:** OBS Studio (free) for screen and webcam at once, or the Windows Camera app for the webcam takes.
- **Voices:** Audacity (free, offline) to cut noise and level the takes. Online "enhance" services upload our voices: ask everyone first.
- **Sound:** only music and sounds whose licence allows use in a public video (YouTube Audio Library, Pixabay, Freesound CC0); write each source and licence in the YouTube description.
- **Subtitles:** YouTube's automatic ones, corrected by hand, or Clipchamp's.
- **Installed on Fred's laptop (17 Dec, ~15:00) and checked with a test render** (2 s at 1920×1080, 30 fps, about 23 s to render): Node.js 26.15 (`winget install OpenJS.NodeJS.LTS`), ffmpeg 9.1 (`winget install Gyan.FFmpeg`), uv 0.13 (`winget install astral-sh.uv`), HyperFrames 0.10.46 (`npm install -g --allow-scripts=esbuild hyperframes`), its own headless Chrome (`hyperframes browser ensure`) and its agent skills (`hyperframes skills`, into `~/.claude/skills`). **Traps:** open a new terminal after winget, or PATH misses the new tools; without `--allow-scripts=esbuild` npm silently skips a build step; `hyperframes telemetry disable` turns off its usage reporting (done); `hyperframes doctor` warns when free memory is low (1.5 GB free at the time), so close other apps before a long render. OBS and Audacity are not installed yet.

## Still to decide

- **The name:** Grounded for now (Yoel, 17 Dec, a placeholder). Final? Needed for the logo, the channel, the captions and the end card.
- **Who talks about the techniques and runs:** Will would like to (his wish in the script note); it is Fred's part 2 now. Fred and Will settle it.
- **The script:** once the clips are in. Is Yoel's draft the start, and do our own lines sound like us?
- **Sound:** soundscape only, or with light music (Fred comes back to this).
- **Faces:** in a corner, full screen, or not at all (decided once the webcam videos are in).
- **A real microscope on film** (Will can ask; Fred comes back to this).
- **The end link and QR code:** for Will and Yoel. The demo is online: https://try-grounded.vercel.app. The repo is not public yet.
- **Captions:** burned in, YouTube subtitles, or both.

## To make

**Screen clips for Yoel: the list for all four to agree, then send.** Part 3 has Yoel's own line-by-line shot list in `2026-12-17-video-script.md`. Every clip: the name Grounded, no captions burnt in, twice 1080p (Yoel's plan, as shots get zoomed), nothing private on screen.
- [x] 1. The loop film, recorded again (part 3; the whole loop once more in part 5). Done 17 Dec, 14:00, name Grounded and logo, no captions, 3840 x 2160, 60 fps, on Yoel's laptop in `data/_work/films/`: `loop-short-quiet-4k.mp4` (0:40, 33 MB), `loop-quiet-4k.mp4` (1:25, 44 MB). With captions, 1080p, to watch: `loop-short-captions.mp4`, `loop-captions.mp4`
- [x] 2. One image that a person corrects: it is inside both films above, near 0:25 in the short one (`img_0146`). Four clicks: the first corrects the mask, three say that it is right there. Wrong pixels against the key: 1,501 before, 1,040 after, of 393,216. The `v2` and `v3` films and `clip-fix.mp4` have the old name, so don't use them
- [x] 3. The install line typed and the tool opening, about 5 s (part 5): `5b_install`, an animation with a real screenshot (17 Dec)
- [ ] 4. Optional: the error map appearing on one mask (end of part 2), if real footage beats an animation
- [ ] 5. Optional: switching between cautious, balanced and lenient (part 4), if the tool shows it
- [ ] 6. Optional: a folder being judged and sorted, or the series screen, as a two-second flash

**Feedback on the part 3 film (Fred and Giorgia with Yoel, 17 Dec, about 14:00). All of it is in the film of 14:40, and the labels in the app are changed too:**
- They like the movement, the zooms and the darkened screen. Keep those.
- It shows too much of the app. "Places", "Ranking 2, 3, 1" and "35 of 100" mean nothing to somebody who sees the tool for the first time, and it is not clear at 0:10 that the red is an error map. Show the pictures large and simple instead.
- Show drawing the right edge by hand as well as "A or B?" (Giorgia's favourite, as somebody who segments). About 3 more seconds.
- The end makes it look as if our tool runs the whole loop. Show an export, and the loop as something a lab can connect.
- Background: not plain white, rather a pale earth colour. Fred's palette (`workspaces/fred/branding/palette.html`) has Paper, `#f7f5ef`.
- **The same 35 on every row is not a coincidence, and must not be changed for the video.** Judge v7 gives only a few levels: on our 132 dev images with three masks, 8 different scores, 19 images with 35. So keep the score column out of the picture.

**3D pictures (Will):** second versions, 17 Dec, 13:30, in the tool's look (near-black stage `#0b0b0c`, depth of field, vignette), made by `workspaces/will/video/beauty.py`:
`beauty_vesicles` (the labelled vesicles of `CryoET020` rising out of the tomogram slice they were drawn on, a slow 60° camera move, 10 s) and `beauty_placenta` (`WL011` as an image block at full resolution with one corner cut away; in the corner, the spaces between the tissue as the label draws them, 10 s).
Also `experiments_timeline.png` (every logged experiment as a dot). **White-background versions (17 Dec, 13:30, Will):** `beauty_vesicles_white.mp4`, `beauty_placenta_white.mp4` (same 10 s, 60° camera move, no vignette) and `experiments_timeline_white.png`, made with `--bg white` on both scripts; outputs in `data/_work/video/` on Will's workstation. The first drafts (`render3d.py`) are superseded; judge v7's first against last mask did not read well and is dropped for now.
Will put them in his private Drive folder "Grounded video" (17 Dec, 14:10) and pastes them into the Video plan artifact himself. Will is still improving them (he finds them "a bit ugly").

**Animated clips on a white page (Will's Claude, 17 Dec, ~14:45; Will asked for white, not black, wherever possible):** 15 clips, 1920×1080, 30 fps, 5 to 11 s each, made by `workspaces/will/video/clips.py` (`uv run clips.py [NAME]`) in the tool's font and colours, from the real data and the numbers in the script note. They are in `data/_work/video/clips/` on Will's workstation (44 MB, each with a still `.png`) and leave it only with Will's yes. Lamella pictures are dev images only. Only small labels are burnt in; the voice says the rest.
`1c_four_masks` (img_0146, four masks flick over it, then side by side), `1c_four_masks_reveal` (the corrected one marked), `1c_three_datasets` (lamella, vesicles, placenta with their labels), `2a_techniques` (40 techniques and our network; most go grey, three become the three questions), `2a_experiments_timeline` (219 experiments as dots appearing over three days, 122 kept, 42 dropped), `2a_dropped` (for Will's lines: voting 29–34%, SAM2 46%, learned mix 64% then 8–15% on unseen runs, against guessing 25%), `2a_one_piece` (img_0023: corrected mask one piece; a model's has 10,005 pixels broken off), `2b_error_map` (judge v7's map on a model mask of img_0146, then where it was really wrong: 91% of the marked pixels are truly wrong), `3_folder_sorted` (132 dev images with 3 model masks sorted by v7 balanced: 85 accepted, 38 to a person worst first, 9 sent back, the same as `card.json`), `4a_tiny_diff` (99.2% of pixels the same, zoom in to the 12,775 that differ), `4a_68_vs_25`, `4b_dial` (19/0, 26/1, 28/2 of 37), `4b_3d_order` (0.98 vesicles, 0.96 placenta), `4c_retrain` (5.5% to 3.1% vs 3.8% at 10 images, and 15, 20), `5c_end_card` (logo, try-grounded.vercel.app and its QR code; no repository link until it is public).
These are drafts for Fred to use, cut or restyle: Fred leads the look.
**More clips, 17 Dec, ~16:00 (Will's Claude), same script and folder:** `1b_name_card` (logo and one line, 4 s; waits for the final name), `5a_loop` (the whole loop for part 5: microscope images, a model draws the masks, Grounded ranks them, a person answers A or B, fixed masks train a better model, 9 s), `5b_install` (Yoel's part 5 line: the submission README's one `uvx` command typed in a terminal, its real reply, then a real screenshot of `grounded demo`, 6 s; clip 3 below as an animation, so no screen recording is needed), and `captions/<name>.png` (transparent name captions for the opening call; **`[?]` Giorgia's subject and Fred's year are still placeholders**: fix `PEOPLE` in `clips.py` and rerun `uv run clips.py 1a_captions`). `2a_techniques` now shows two papers in small type under each of the three questions (from `techniques.json`).

**All in one folder (17 Dec, ~17:00, Will's Claude):** `data/_work/video/for-edit/` on Will's workstation, one subfolder per part of the script and `figures/` for the write-up, with an `INDEX.md` (made by `workspaces/will/video/collect.py`). New since the list above: `2a_method_manim` (the method in pictures, made with Manim: three questions, ranking, error map, verdict, on real masks; 24 s), `2a_architecture` (the architecture, few words; `fig_architecture.png` is the version with every explanation, for the write-up), `data_cards` (the three datasets: images or volumes, masks each, how many with the answer) and `data_candidates` (every given mask for one case of each dataset). Will's steer: few words on screen, pictures instead of text; the long footers of the results clips were cut. **Later (Will):** vesicles and placenta always in 3D, never a slice (done in every clip); the techniques part is now `2a_techniques_manim` (40 papers, 219 experiments, 3 questions, in pictures; the wordy card wall is kept as an older version).

**Part 2 redone (17 Dec, ~14:40, Will's Claude, on Will's steer that it oversimplified what we tested and what the judge does):** `2a_techniques_manim` now ends on the eight families, a bar per thing we ran on lamellae (kept, dropped, left out), the vote on vesicles and the recipe per object, not on three questions. New: `2a_judge_inside` (37 s, judge v7 step by step on dev image `img_0147`) and `2a_judge_volumes` (17 s, in 3D). They replace `2a_method_manim`. Script part 2 rewritten to match; it is now about 65 s, so the cuts are listed there.

**People**
- [ ] Each of the four: a webcam video for the opening, and their own lines, 2 or 3 takes. **How, with a teleprompter page:** `shared/video/recording.md`
- [ ] The name line on its own, in case the name changes

**Graphics (HyperFrames; Will or Yoel check that they are true)**
- [ ] Part 1: one lamella image with its four masks, then brain tissue and placenta
- [ ] Part 2: the search (8 families, what each did, the vote that works only on volumes, a recipe per object), then judge v7 step by step on a lamella and on volumes: `2a_techniques_manim`, `2a_judge_inside`, `2a_judge_volumes` (Manim, made 17 Dec ~14:40; "three questions" dropped as an oversimplification, Will)
- [ ] Part 4: the few different pixels, 68 against 25, the dial, the two falling lines
- [ ] Captions under faces; the end card with name, link and QR code

**Sound and editing**
- [ ] Soundscape, clean voices, rough cut at about 2:00, final cut, 1080p export

**Channel**
- [ ] The YouTube channel with the name, its picture and banner in the website's look

## Before upload

- [ ] Will or Yoel confirm every number and claim
- [ ] The "Get these right" list in the script note
- [ ] No private details in any footage
- [ ] Someone who has not seen it watches it once
- [ ] Upload Unlisted (or Public), with title, description (repo link, credits, all four names) and subtitles; put the link on the Tally form; check it logged out

_17 Dec, 14:40 (Will with Claude): every clip and still for the video is on one page, playable, by part: https://claude.ai/artifact/Dwz2XubDDtpAKCPrV5kvBz (opens once Will has shared it with you). How it is made: `workspaces/will/video/README.md`._
