# The event: dates, rules, how it is judged, prizes and past winners

_2026-11-30, Yoel. Sources: the hackathon Slack ([our Slack]), the 2026 site
(kaliningroup.github.io/mic_hackathon_3) and the 2025 and 2024 sites. Status: read on 30 Nov. Submission,
prizes, compute and timeline updated 15 Dec from Will's re-read of the site, including the Sites, Resources, Beyond Hackathon, About and Code of Conduct pages (merged here from Will's digital twins
note so event facts have one home). Submission, judging and student prize updated again 15 Dec from the opening session
(Yoel's recording, machine-transcribed, so spoken numbers could be misheard)._

What the organisers have said about the rules and the judging, and what won in the last two years.

## The event

- **Name:** Machine Learning for Microscopy Hackathon 3, run by Sergei Kalinin's group (University of Tennessee).
- **Dates:** 15 to 17 December 2026. It started on 15 Dec at 9am US Eastern (2pm UK).
- **Day 1 timings (UK):** talks 14:00 to 15:00, hacking starts 15:00. Organisers are on Slack and Zoom 14:00 to
  22:00. (Added 15 Dec from the schedule Fred posted in Slack #b4, converted from US Eastern.)
- **Deadline:** final submissions are due 17 Dec, 11:59 PM US Eastern (05:00 UK on 18 Dec). _(Corrected 16 Dec, Yoel: there are no live presentations on 17 Dec; we have all of 17 Dec to work before the submission deadline.)_
- **After:** judging runs 18 Dec to January 2027. Prizes are announced about 2 to 3 weeks after the deadline.
- **Size:** about 79 local sites plus online. 2025 had more than 250 people and 68 submissions.
- **Where we are:** the Manchester site. On 15 Dec the Sites page still gave its building and contact as TBA; room
  details are emailed to registered participants. Other UK sites: Sheffield, Leeds, Imperial, Ulster, and the
  Rosalind Franklin Institute (Didcot, capped at 25), which set our challenge 1.8. There is also an online option
  over Zoom and Slack.
- **After the event (Beyond Hackathon and home pages):** 2027 is for "paper writing and open-source integration",
  and UTK offers joint projects running code on its Python-controlled STEM and SPM instruments. Nothing there adds
  rules. The Code of Conduct is generic (true identity at registration, no recording talks without permission) and
  says nothing about AI use, teams or licences.
- **Challenges:** 62 of them, released on 14 Dec on a Miro board. Our copy of the full text is
  `docs/reference/2026-12-14-challenge-board.txt`. The opening talk said 64; the board text has 62.

## Rules

- **Everything submitted must be open source:** code, data and results.
- **No ongoing projects.** The organiser (Alla Slautina, in Slack) said twice:
  - 27 Oct: "presenting the ongoing projects is the only restriction we have".
  - 11 Nov: "it's preferred to work on the proposed problems", to avoid projects "in work prior to the hackathon"
    being submitted. Bringing your own datasets is "absolutely welcome".
- **No team size limit.**
- **No GPU or cloud credits are provided.** The organisers expect Google Colab and are "exploring" cloud
  sponsorship (not confirmed). The organisers say they prefer "original, scientific solutions over
  brute force computing".
- **Claude API credits are available,** one request per team, through https://tally.so/r/J12BPr. No amount or
  deadline is given. Page: https://kaliningroup.github.io/mic_hackathon_3/api-credits/
- **Submission format and live form (checked 16 Dec on `/submissions/` and Tally `https://tally.so/r/rD64k2`):** one form per team per challenge (multiple solutions go in one submission and give no advantage). **There is no file upload field on the form**, so our 3D ranking CSVs must live in the public code repo (clearly linked in the top-level README) unless RFI provides a separate upload route. Exact required fields on `tally.so/r/rD64k2`:
  - **Project title** and **Problem number** (`1.8`).
  - **Brief Project Description:** 2–3 sentences summarizing problem, approach, and result (**max 500 characters**).
  - **Modality / prize tags** (multi-select checkboxes): `SEM/TEM/STEM`, `SPM/AFM`, `Digital Twin`, `AI agents`, `Valency MCP`, `Claude API credits`, `Student team*` (single person or 2+ students), `Other`. Optional **Keywords** field.
  - **Code Repository Link:** public GitHub/GitLab repo (or Colab), accessible without login, including a README (non-public links may be deemed ineligible for awards; no PR required — organisers archive with credit).
  - **Video Pitch Link:** preferred YouTube (Public or Unlisted), **2–3 minutes max**. The submissions page and the agenda say "~2 minutes" (checked 17 Dec), so we aim for 2:00.
  - **Documentation / Write-up Link:** preferred Google Docs or PDF, **2 pages max**, sharing set to *"Anyone with the link can view"*.
  - **Team Information:** Team Lead first; per member: Full Name, Email, Affiliation, Role (High-school / Undergrad / Grad / Postdoc / Faculty-Staff / Industry-Other), Participation Site (e.g., `Manchester` or `Online`).
  - **Confirmations:** Hackathon Integrity Agreement (public/open access without login or paywall; any pre-hackathon work disclosed; external code/data/pretrained models attributed; developed primarily by listed team) + Public Showcase Consent.
- **How submitting works (opening session, 15 Dec):** no registration of the team or challenge beforehand. You pick a
  challenge, then name all team members and contributors in the submission form. The code link must be publicly
  accessible (a repository or an archive). With our permission the organisers copy it to the hackathon GitHub with
  credit, so no pull request is needed and we can keep working in our own repo. Several teams may take the same
  challenge.
- **Questions about a challenge:** email the contacts on its board card first (replies are not immediate, because of
  time zones), then the Slack channels, where some challenge authors are active.

## How it is judged

- A panel uses a rubric that is not published, "focused on domain understanding, physical significance, and
  solution robustness". Local site organisers sit on the jury.
- Organiser, 11 Nov: "The simpler solution with strong domain knowledge would generally be valued higher."
- Language models are allowed, but understanding the problem counts for more.
- The main prizes are judged across all challenges, not per challenge. With 62 challenges and about 68 entries
  last year, most challenges get a handful of entries at most. So the contest is for the most convincing project
  overall, not for first place on one leaderboard.
- Some sponsors pick their own winners.
- **Reviewers (opening session, 15 Dec):** a jury of about 70 (as transcribed) from AI, microscopy and solid-state
  physics. Each submission is promised at least five independent reviews. So most of our readers may not know cryo or
  segmentation: the summary and video must make sense without that background.
- **What the organisers said they value (opening session, 15 Dec; not scoring rules):** Sergei Kalinin called physics
  the "gold standard" for analysis, with machine learning for where physical models are missing, partial or too slow,
  and said the goal is to answer scientific questions with the smallest amount of data, not big models. Another UTK
  speaker said last year was mostly computer vision and image analysis, and hoped this year would lean towards
  automating instruments. Ours is an image-analysis entry, so showing the decision it drives (what to accept, review
  or re-acquire) matters more.

## Prizes this year, as listed on 15 Dec

| Prize | Amount | Notes |
|---|---|---|
| Quantum Design | $7,000 | Overall winner |
| Quantum Design | $3,000 | The QD Beyond The Surface Award (added from `/awards/`, 16 Dec) |
| Covalent Metrology | $5,000 | General |
| NTT DATA | $5,000 | Category not announced |
| Anthropic | Claude API credits | Three awards: "Overall Winner, Overall Runner-up, and The best agent-driven instrument project" |
| Zurich Instruments | $1,000 | Award for Cross-Correlative Measurements & Control in Microscopy (added 16 Dec) |
| DECTRIS | $1,000 | Detector maker |
| JEOL | $1,000 | Electron microscope maker |
| Theia Scientific | $1,000 | "Outstanding application of AI to microscopy" |
| MSA Student Council | $500 plus conference registration | Best student team ("Individual student project or 2+ students team project"). The winners are also invited to send someone to speak at the student pre-meeting congress of the Microscopy & Microanalysis conference, Pittsburgh, summer 2027 (opening session) |
| Waviks | $500 | Waviks Award (added 16 Dec) |
| npj Computational Materials | $200 | npj Computational Materials Award (added 16 Dec) |
| Gin-Situ | Mystery Prize | Added 16 Dec |

Also a popular-vote poster prize (to be announced). Blue Scientific's £500 is for the best solution at the University
of Sheffield, so it isn't open to us at Manchester. The rest are for AFM (Oxford Instruments $4,000, Nanosurf, Park)
or for other regions, except Valency's below.

**Valency MCP prize ($750 / $500 / $250), cheap to aim for.** Valency MCP connects Claude to scientific papers with
source links. It is free for academics (sign up at app.valency.io/hub-signup; setup at docs.valency.io), and the
prize is "judged on how well Valency MCP helped your project". If we use it for the literature behind our quality
checks (vesicle sizes, placenta morphology, known segmentation failure modes) and say so in the summary, we enter
for free. Source: the site's Resources page, read 15 Dec. Thermo Fisher sponsors but has no named prize.

## Past winners

**2025 (68 submissions, H-001 to H-068)**

_Detail added 15 Dec by Will's Claude from a crawl of https://kaliningroup.github.io/mic_hackathon_2/awards/,
/submissions/ and the winners' GitHub READMEs. (Corrected 17 Dec: the summaries and videos can be opened without a
sign-in; how, and what the 13 videos look like: `2026-12-17-winning-video-skeletons.md`.) Also, no judges' comments are published: the awards page says only "based on judging scores and sponsor
selections". 13 distinct projects won something, and several won two prizes._

| ID | Prize | Project | What it did | Repo |
|---|---|---|---|---|
| H-051 | Overall winner $7,000, plus Mat3ra $5,000 compute | Interpretable Digital Twins for Autonomous STEM Aberration Correction (Berkeley Lab, Peter Ercius) | A language-model agent loop ("gate → measure → decide → apply") corrects aberrations. The rules it learns are written to a readable `decision_rules.md` and compiled into a standalone program with no language model in it. Has `--mock` and `--dry-run` modes | https://github.com/tyh0123/RL_STEM |
| H-065 | Second overall $3,000, plus Polaron $1,000 | Autonomous identification of metal microstructure by latent-space mapping that steers the microscope (EBSD) | An encoder turns each diffraction pattern into 128 numbers; where neighbouring points differ, the scan adds points between them, in a loop. Shown on recorded data: the summary says microscope control "was not implemented" | Box only |
| H-068 | Covalent second $3,000 | TwinSpec: a digital twin for GIWAXS X-ray scattering | A data twin, an instrument twin, and a planner that suggests settings | https://github.com/twinspec, https://www.twinspec.org |
| H-064 | Covalent third $2,000 | RONIN: reads aberrations from a Ronchigram | Two notebooks, no README | https://github.com/msunda17/RONIN |
| H-043 | Theia $1,000, plus DENS mystery prize | **NanORange: vesicle and particle detection and sizing in cryo-TEM** | Denoise, Otsu threshold, separate touching particles, fit circles and ellipses, report size statistics, then an explicit **human review** step. No accuracy numbers given | https://github.com/MJRaei/NanORange |
| H-022 | Toyota Research "Best Interactivity" $1,000 | DeepScan Pro | Unsupervised anomaly scoring of image patches to decide where to scan. "Teacher mode": click one defect and it finds the others. Live Streamlit demo | https://github.com/msehabibur/mic-hackathon-25 |
| H-035 | Asylum best AFM $1,000 | Ferroelectric domain walls | A network finds the walls, then morphology statistics (for example sinuosity 1.1 ± 0.3 against 1.2 ± 0.5, Spearman ρ ≈ 0.56). Candid about what didn't work | https://github.com/rbulanadi/TeamLASER |
| H-042 | Polaron runner-up, plus Waviks $500 | EM-Caddie | Plain-English front end to segmentation and image tools (Streamlit) | https://github.com/jmgerac/EM-Caddie |
| H-041 | JEOL $1,000 | Self-supervised (Noise2Self) denoising of X-ray diffraction maps "without requiring clean reference data" | Compares three networks; states its limit on weak signals | https://github.com/navyanthkusampudi/Denoise_2DXRD |
| H-014 | MSA student $500, plus COMMAT Canada $500 | VLRIMM: find papers from an SEM micrograph | Blends image and text embedding similarity | https://github.com/iamthomaspruyn/VLRIMM |
| H-002 | Hugging Face | CLIP-style pretraining on STEM images and their metadata | | https://github.com/benke97/Stemson_Hackathon_2025 |
| H-062 | Hitachi Canada $300 | ANCHOR: registering histology images on matched nuclei | | https://github.com/Jonah-Wilbur/Microscopy_Hackathon_2025 |
| H-011 | AISCIA MENA | Foam stability simulator | | https://github.com/sidsouhil/Aiscia-Foam-Stability-Simulator |

**Closest to 1.8:** no 2025 winner did cryoET, CT, FIB-SEM or segmentation quality assessment. NanORange (H-043) is
the nearest: cryo-TEM vesicle segmentation with a human-review step, and it won the Theia AI-in-microscopy prize
without reporting any accuracy numbers. An entry that adds a measured quality score to that kind of pipeline goes
further than it did. Non-winning 2025 entries worth a look, not read: H-037 ice-artefact detection in cryo-EM
(https://github.com/tharushi94-hub/ML-Cryo-EM-ice-detection-hacakthon), H-044 3D reconstruction from one FIB-SEM
slice (https://github.com/ahmxdd/3DreconstructionMIChack), H-063 one-shot segmentation with refinement
(https://github.com/sushant-k-sinha/microseg_lab), H-020 STEM segmentation with unsupervised anomaly detection, and
H-055 uncertainty-driven AFM sampling.

**How the 2025 winners presented their work** (from READMEs; the summary documents could not be read):
- A runnable entry point: a live demo (Streamlit), a GIF in the README, or a mock mode that runs without hardware.
- Human review designed in: NanORange's review step, DeepScan's teacher mode, the winner's supervised first run.
- Named physical quantities with their spread, plus a frank limitations section.
- READMEs organised as problem, solution, how it works (with a diagram), install, usage and output layout. The
  denoising repo mapped each figure in its summary and video to the notebook that makes it.
- A 2025 submission was a code link, a video link and a document link, the same as this year.

**2024 (19 submissions)**

1. GANder: translating between two kinds of ferroelectric domain image.
2. AutoScriptCopilot (Argonne and USC): a language model that writes microscope control scripts.
3. An image-to-graph model for structure discovery from AFM (Aalto).

## What the winners have in common

This is Yoel's Claude's reading of the lists above, not something the organisers said.

1. **They close a loop:** read something, decide, act. Analysis of a finished image rarely took a top prize.
2. **The physics can be inspected.** The 2025 winner fitted readable formulas, not a black box, which matches the
   rubric.
3. **Trained on simulation, shown on something real.**
4. **Chat assistants and agents are crowded and did not win.** About 15 of the 2025 entries were "a language model
   or agent for microscopy", and one took a side prize.

## What this suggests for challenge 1.8

Also a reading, to be argued with.

- **Lead with domain knowledge.** Checks that come from what the objects physically are (a vesicle is a sphere, a
  villous tree is connected) fit the rubric better than a black-box quality predictor.
- **Have a decision at the end.** The 1.8 brief asks for "a strategy for prioritizing datasets or regions
  requiring expert review". Deciding accept, review or reject is the loop that past winners had.
- **Show a hard number on held-out cases.** The lamella set makes this possible, because it has the answer for
  all 169 images.
