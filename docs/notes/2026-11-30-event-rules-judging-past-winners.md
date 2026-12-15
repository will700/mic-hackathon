# The event: dates, rules, how it is judged, prizes and past winners

_2026-11-30, Yoel. Sources: the hackathon Slack ([our Slack]), the 2026 site
(kaliningroup.github.io/mic_hackathon_3) and the 2025 and 2024 sites. Status: read on 30 Nov. Submission,
prizes, compute and timeline updated 15 Dec from Will's re-read of the site, including the Sites, Resources, Beyond Hackathon, About and Code of Conduct pages (merged here from Will's digital twins
note so event facts have one home)._

What the organisers have said about the rules and the judging, and what won in the last two years.

## The event

- **Name:** Machine Learning for Microscopy Hackathon 3, run by Sergei Kalinin's group (University of Tennessee).
- **Dates:** 15 to 17 December 2026. It started on 15 Dec at 9am US Eastern (2pm UK).
- **Day 1 timings (UK):** talks 14:00 to 15:00, hacking starts 15:00. Organisers are on Slack and Zoom 14:00 to
  22:00. (Added 15 Dec from the schedule Fred posted in Slack #b4, converted from US Eastern.)
- **Deadline:** final submissions are due 17 Dec, 11:59 PM US Eastern (05:00 UK on 18 Dec). Final presentations are
  also on 17 Dec.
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
  `docs/reference/2026-12-14-challenge-board.txt`.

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
- **Submission format (agenda page):** a "~2-minute video about the project", a "1-2-page summary (Google docs
  preferred)" and "Code – GitHub link or shared drive folder". The page also says "Submission procedure will be
  updated soon", so check it again on 17 Dec.

## How it is judged

- A panel uses a rubric that is not published, "focused on domain understanding, physical significance, and
  solution robustness". Local site organisers sit on the jury.
- Organiser, 11 Nov: "The simpler solution with strong domain knowledge would generally be valued higher."
- Language models are allowed, but understanding the problem counts for more.
- The main prizes are judged across all challenges, not per challenge. With 62 challenges and about 68 entries
  last year, most challenges get a handful of entries at most. So the contest is for the most convincing project
  overall, not for first place on one leaderboard.
- Some sponsors pick their own winners.

## Prizes this year, as listed on 15 Dec

| Prize | Amount | Notes |
|---|---|---|
| Quantum Design | $7,000 | Overall winner |
| Covalent Metrology | $5,000 | General |
| NTT DATA | $5,000 | Category not announced |
| Anthropic | Claude API credits | Three awards: "Overall Winner, Overall Runner-up, and The best agent-driven instrument project" |
| DECTRIS | $1,000 | Detector maker |
| JEOL | $1,000 | Electron microscope maker |
| Theia Scientific | $1,000 | "Outstanding application of AI to microscopy" |
| MSA Student Council | $500 plus conference registration | Best student team |

Also a popular-vote poster prize (to be announced). Blue Scientific's £500 is for the best solution at the University
of Sheffield, so it isn't open to us at Manchester. The rest are for AFM (Oxford Instruments $4,000, Nanosurf, Park)
or for other regions, except Valency's below.

**Valency MCP prize ($750 / $500 / $250), cheap to aim for.** Valency MCP connects Claude to scientific papers with
source links. It is free for academics (sign up at app.valency.io/hub-signup; setup at docs.valency.io), and the
prize is "judged on how well Valency MCP helped your project". If we use it for the literature behind our quality
checks (vesicle sizes, placenta morphology, known segmentation failure modes) and say so in the summary, we enter
for free. Source: the site's Resources page, read 15 Dec. Thermo Fisher sponsors but has no named prize.

## Past winners

**2025 (68 submissions)**

- **Overall winner, $7,000:** "Interpretable Digital Twins for Autonomous STEM Aberration Correction" (a Berkeley
  Lab group with Peter Ercius). They read the corrector's logs with a language model, fitted simple formulas to
  them, built a simulated corrector, then trained a controller on it.
- **Second overall, $3,000:** autonomous EBSD. It compressed diffraction patterns into a small code and used that
  to steer where the microscope looks next, with no person in the loop.
- **Covalent second, $3,000:** TwinSpec, a simulated X-ray scattering instrument with a physics-aware model.
- **Covalent third, $2,000:** RONIN, a network that reads lens aberrations directly from a Ronchigram, trained on
  simulated Ronchigrams.
- **Smaller prizes:** nanoparticle sizing in noisy cryo-TEM, an active-learning SEM/STEM agent, ferroelectric
  domain wall analysis, a plain-English image analysis tool, denoising of X-ray diffraction maps, and matching
  micrographs to papers.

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
