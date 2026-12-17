# How last year's winning videos are built, and a skeleton for ours

_2026-12-17, Yoel with Claude. Source: all 13 winning videos of 2025, linked from https://kaliningroup.github.io/mic_hackathon_2/submissions/, downloaded, machine-transcribed and looked at as 20 stills each. Status: times are good to a few seconds; where one part ends and the next starts is our reading. Our own skeleton comes from the team call of 17 Dec; its details are a proposal._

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

## Our skeleton (2:20), from the team call of 17 Dec

_Redone 17 Dec after the call at 10:31 UK (all four, 47 minutes, read in full from the machine transcript), then changed the same day by Yoel and Fred: more on why to trust it, training models, and labs and industry. Status: the order comes from the call; seconds, speakers and shots are Claude's proposal for the team to change._

**Agreed on the call:** faces first, all four joining a call, in about 10 seconds. Problem in at most 20. Then method, results, conclusion. Everybody speaks, about 30 seconds each, faces in the corner.
Method and results matter more than the product demo: about 10 seconds of its best parts and a link. Show the loop from the lab to review and back. Hit every point of the brief, with 5 to 10 seconds on the priority strategy.
Made by people, a bit artistic, with a soundscape and no AI look. Lean on being young and mostly not microscopists.

**Added by Yoel and Fred (17 Dec):** the bigger picture (training models, where else it fits, any lab can run it itself), and a short moment that shows the work behind it. Without that, a viewer may think we fitted our rules to a small set.

| Time | Speaks | What is said | On screen |
|---|---|---|---|
| 0:00 to 0:10 **Us** | All, Giorgia leads | Who we are, that we met surfing, and one line: we built [NAME], which judges segmentations when nobody has the answer | Four windows join a call. Names and places as small text, not spoken |
| 0:10 to 0:30 **Problem** | Giorgia | Microscopes now make more images than anybody can check by hand, and new data has no right answer to compare with. The Rosalind Franklin Institute gave us three very different sets | One lamella image, then its four masks over it: "Which one is right?" Then the three sets side by side: lamella (2D), vesicles in brain (3D), placenta (3D) |
| 0:30 to 0:55 **How it judges** | Fred | Three questions. Does the mask fit the image? Is it physically possible: a lamella is one piece? Do the other masks back it up? Then a rank, a map of where it is probably wrong, and a verdict. No neural network, so every verdict has a reason you can read | One diagram that stays up. Zoom into each question, drawn on the same lamella, with its paper in small type under it. The error map appears last |
| 0:55 to 1:07 **Why these three** | Fred | We didn't guess. We went through 40 published ways to do this, ran over 200 logged experiments, and threw out what failed, our own neural networks too | A wall of 40 techniques. Most go grey, the few we kept stay lit and slide into the diagram. One or two seconds of it is enough to make the point |
| 1:07 to 1:30 **The loop** | Yoel | It accepts the sure ones, sends bad ones back to the microscope, and asks a person about the rest, worst first. One answer, A or B, corrects the mask. Then back to the lab | Cut from the 41-second loop film, going into the app for about 10 seconds. Small text: "microscope and segmentation replayed" |
| 1:30 to 1:50 **Results** | Will | On 37 images we kept back until the judge was final, it picks the corrected mask out of four 68% of the time; luck is 25%. It accepted 26 by itself, and one was bad. In 3D its order nearly matches the true one. One limit: with new models it accepts too many bad masks, so start with a person checking | Bar: 68 against 25. Then 26 accepted, 1 bad. Then 0.98 vesicles and 0.96 placenta, with "5 and 2 labelled volumes" |
| 1:50 to 2:00 **Better models** | Will | It also tells you what to train on next. Correct the 10 images it finds worst, and a model's error falls from 5.5% to 3.4%. With 10 random images: 4.3% | Two falling lines. Small text: "our experiment, lamella images" |
| 2:00 to 2:20 **Use it** | Yoel, then all | It is open source and runs on a lab's own computer, so no image leaves the building. It plugs into the software a lab already has. And checking masks nobody has time to check is not only a problem of this challenge | One install command, then the loop once more with other labels on it. Then the four faces, name, link |

About 320 words. Speaking time: Giorgia 30 s, Fred 37, Yoel 43, Will 30.

**Why 2:20:** the form allows 2 to 3 minutes; the organisers' last message says about 2. The two new parts cost 20 seconds. If it must be 2:00, cut "Why these three" to its picture under Fred's voice (-8), Us to 6 (-4) and Use it to 12 (-8).

**Check against what is marked.** The rubric is not published; this uses the brief's four expected outputs and what the organisers said they value.

| Asked for | Where |
|---|---|
| Quality without ground truth | 0:30, and the number at 1:30 |
| Ranking of all predictions | 0:30, and the 3D order at 1:40 |
| Metrics or maps of wrong regions | 0:50, the error map |
| Strategy for expert review | 1:07, worst first, A or B; 1:50, what to correct first |
| Domain understanding, physical meaning | 0:35 to 0:45. The weakest part: give the physical rule a clear picture |
| Robustness | 0:55 and 1:30: what we tried and dropped, held-back images, a stated limit |
| A closed loop | 1:07 to 1:30, 1:50, and again at the end |
| Understood by reviewers outside the field | 0:10: say what a mask is, in pictures |

**Get these right**

- **"Backed by literature":** the ideas are, our exact settings are not. Say "built on published methods, tested by us". What each part rests on: `2026-12-15-targeted-literature.md`, section 7.
- **40, 79 and 200:** 40 techniques with 79 sources (`shared/explorer/web/techniques.json`; mostly abstracts were read, so say "went through", not "read 79 papers"). 219 entries in the experiment log on 17 Dec, 42 of them dropped (`shared/explorer/web/results/experiments.json`).
- **The 37 images:** 25 of 37, with a wide range (43 to 85% per milling sequence). Even the low end beats luck. "Bad" is more than 0.4% wrong pixels. `2026-12-17-lamella-holdout-locked.md`. Don't say "never seen", and don't say they prove that our later versions got better: read the caveats there. 3D numbers: `shared/app/mask_inbox/judge/v7/card.json`.
- **5.5 to 3.4%:** our experiment, outside the app, with the one-mask checks that judge v7 took over from v6. The gain over random is 0.9 points (0.5 to 1.6). With 3 or 5 images it is not clear, one of the run's own checks failed, and on vesicles and mitochondria it is not proven. `shared/night2/out_closed_loop_lamella.md`.
- **"Any lab can run it today":** yes for installing it (one command, or a container built from the code). No for trusting its Accept on their own models without checking. The code must be public first; the ready-made container is not published.
- **Industry:** nothing was tested there, so name it as where it could go. On an object it doesn't know, it ranks and marks places, and a person decides about every image.
- **Agreement:** the organisers said on 16 to 17 Dec that rebuilding the truth by combining the masks is against the purpose of the challenge (`2026-12-15-challenge-1.8-brief-and-data.md`, "Organiser Q&A"). Our 3D order does compare each mask with the others. So say that it picks the best mask and compares them as evidence, never that it merges or votes for a true mask.
- **Physical rule:** use "the lamella is one piece". Not "vesicles are round": judge v7 has no such check.
- **Tests on other data** (synapses, mitochondria, nuclei): those scores are from judges before v7, so leave them out or run v7 first.

**Still open**

- **The name.** Front runners on the call: JudgeMent and Truthpaste (one for, one against). Needed before anybody records.
- **The link.** A short demo only works if people can try it, and the browser demo is not online yet. Waits for Yoel's yes.
- **Who speaks where.** Giorgia leads the introduction (Yoel, 17 Dec). The rest is a guess from what each person built.
- **Recording together.** One of us has to leave at about 16:30 today, so film the opening call before that.
- Will can ask about filming at a microscope. It would suit 0:10 or the end.

## To watch or read them again

- The Box video of H-065 opens in a browser without signing in. The newest `yt-dlp` gets the YouTube ones (older versions fail on three).
- The overall winner's summary can be read without signing in by putting `/export?format=txt` at the end of the Google Docs link in place of `/edit`. H-065's is a public PDF on Box.
