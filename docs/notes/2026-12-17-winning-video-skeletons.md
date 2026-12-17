# How last year's winning videos are built, and a skeleton for ours

_2026-12-17, Yoel with Claude. Source: all 13 winning videos of 2025, linked from https://kaliningroup.github.io/mic_hackathon_2/submissions/, downloaded, machine-transcribed and looked at as 20 stills each. Status: times are good to a few seconds; where one part ends and the next starts is our reading. The skeleton for our video is a proposal._

Nearly all follow problem, what we built, show it, result, next step. They differ in how long they take to get to the tool, and few give a number.

Who won what, and the repositories: `2026-11-30-event-rules-judging-past-winners.md`.

## The skeletons

| Project (prize) | Length | Skeleton, with start times |
|---|---|---|
| Aberration corrector, H-051 (overall winner) | 2:27 | 0:00 name. 0:10 the daily manual job, as a film of him doing it. 0:28 the insight: the machine's log already records expert decisions. 0:37 the idea as one loop diagram. 1:16 how, in three steps. 1:49 the digital twin being used. 2:09 result: corrected in few steps. 2:15 "let them get back to their science" |
| Autonomous EBSD, H-065 (second overall) | 5:46 | 0:00 team. 0:33 why labs need this. 0:48 how it is done today. 1:31 its limits. 2:01 "from passive tool to autonomous", one loop diagram held for nearly two minutes. 3:57 the scan running next to the ground truth. 4:49 two materials, old way against new way. 5:37 thanks |
| TwinSpec, H-068 (Covalent second) | 3:46 | 0:00 problem: few people get time on the instrument. 0:36 what it is and what it is not. 0:57 the parts, as a block diagram. 2:09 the console in use. 3:02 a small result. 3:27 summary |
| RONIN, H-064 (Covalent third) | 4:13 | 0:00 team. 0:24 physics background. 1:29 problem. 2:18 what they did. 2:34 the network and its simulated training data. 3:30 result: 93%, R² 0.91. 3:49 what does not work yet, and the next step |
| NanORange, H-043 (Theia, DENS) | 2:53 | 0:00 hook: "Microscopy image analysis looks simple until the images aren't." 0:16 one real image, and seven standard methods failing on it. 0:44 the pipeline, shown as that image changing step by step. 1:14 demo. 2:10 harder images. 2:32 next |
| DeepScan Pro, H-022 (best interactivity) | 3:01 | 0:00 name and purpose in two sentences. 0:23 repository and PDF. 0:44 live web app, one feature after another, to the end. 2:56 one chart against random scanning |
| Domain walls, H-035 (best AFM) | 3:06 | Talking to the camera. 0:16 two reasons it matters now. 1:04 one question. 1:13 "the answer is yes". 1:20 evidence. 1:45 "but why?", explained on a whiteboard. 2:47 what else is in the submission |
| X-ray denoising, H-041 (JEOL) | 2:48 | 0:05 "Did we actually collect useful data? What should we do next?" 0:49 what goes wrong, and why the easy fix harms the data. 1:10 the goal in one line: remove noise without changing the physics. 1:17 method, no clean data needed. 1:49 raw, simple filter and ours side by side. 2:34 better decisions during the experiment |
| EM-Caddie, H-042 (Waviks, Polaron runner-up) | 1:48 | 0:00 "Myth: the best way is a better model." 0:17 name and one-line pitch. 0:38 screen recording with captions. 1:14 code and team. 1:29 next: connect it to the microscope |
| VLRIMM, H-014 (student, Canada) | 3:13 | 0:10 the gap in self-driving labs. 0:26 what it is. 1:05 workflow diagram for over a minute. About 2:20 a silent notebook demo with red captions |
| CMMP, H-002 (Hugging Face) | 2:00 | 0:05 the idea. 0:20 how. 0:50 what it could be used for. 1:21 "how far did we get?" 1:51 code |
| ANCHOR, H-062 (Canada runner-up) | 2:20 | 0:11 problem. 1:02 pipeline. 1:47 what it produces. 2:11 next. One still slide for the whole video |
| Foam simulator, H-011 (MENA) | 3:53 | 0:15 carbon capture. 0:51 goal. 1:05 plan and platform. 2:53 result: R² 0.9, real next to simulated. 3:37 team |

## What they share, and what they don't

- **They open on a person's job or a real image that goes wrong,** not on a method. The overall winner films the boring job.
- **One diagram carries the method.** The two top prizes both show a closed loop with the microscope in it.
- **The tool or the output is seen moving** in most of them. Old way next to new way is the strongest result shot (H-065, H-041).
- **Only 2 of 13 say an accuracy number** (H-064, H-011), and only H-064 says plainly what fails. A hard number and an honest limit would set ours apart.
- **They end on what changes for the scientist,** or on the next step.
- **Polish did not decide it.** Both top prizes are a person talking over slides; a one-slide video won a prize. Judges also read the code and the summary, so this does not show that a video won anything.
- **Length:** 1:48 to 5:46, middle 3:01. Don't copy that: our organisers ask for about 2 minutes, and the form says 2 to 3 at most.
- **A warning:** H-065 says in the video "we control the microscope", and its summary says that control "was not implemented". We say what is replayed.

## Proposed skeleton for ours (2:00)

NanORange's order, the overall winner's opening, and a number.

| Time | Part | On screen |
|---|---|---|
| 0:00 to 0:15 | The job: somebody has to check every mask by eye, and there is no answer key | One real image, its masks flicking past. Which one is right? |
| 0:15 to 0:25 | Name and one sentence: it judges masks without the right answer, and asks a person only when unsure | Name, then accept, needs you, sent back |
| 0:25 to 0:50 | How: do the masks agree, does the shape make sense, does it fit the image? No neural network | The same image, one check at a time drawn on it |
| 0:50 to 1:25 | Demo: a folder is judged, one "A or B?" question is answered, the mask is corrected | Screen recording of the app |
| 1:25 to 1:45 | One number against luck, and one limit | One chart |
| 1:45 to 2:00 | The loop: send bad images back to the microscope. Say that the microscope is replayed | The loop film |

What is safe to say: `2026-12-16-features-for-the-presentation.md`. Numbers: the card of the judge in the app, `shared/app/mask_inbox/judge/v7/card.json`.

## To watch or read them again

- The Box video of H-065 opens in a browser without signing in. The newest `yt-dlp` gets the YouTube ones (older versions fail on three).
- The overall winner's summary can be read without signing in by putting `/export?format=txt` at the end of the Google Docs link in place of `/edit`. H-065's is a public PDF on Box.
