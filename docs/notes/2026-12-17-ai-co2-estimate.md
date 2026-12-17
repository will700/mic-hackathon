# CO2 from the AI we used in this project: an estimate

_2026-12-17, Fred with Claude. Source: the token counts in Fred's own Claude Code transcripts, the git history of `main`, the run notes
for Will's workstation, and four published energy figures (links at the end). Status: a first estimate. Only Fred's share is measured;
Yoel's and Will's are scaled from it until they run the script below._

**About 60 kg of CO2e for the whole project, most likely between 20 and 160 kg.** That is roughly what an average petrol car emits over
350 km. Nine tenths of it is the coding agents (Claude and Gemini), not our own model training.

| Part | Electricity (kWh) | CO2e (kg) | How we know |
|---|---|---|---|
| Fred's coding agents | 14.5 (5 to 23) | 5 | Measured tokens (Claude); Gemini added as a guess |
| Yoel's coding agents | 69 (38 to 126) | 24 | Scaled from Fred's |
| Will's coding agents, with the headless day and night runs | 69 (38 to 126) | 24 | Scaled from Fred's |
| Giorgia's coding agents and Valency | 4 (1 to 8) | 1.5 | Scaled from Fred's |
| Will's workstation: training and scoring | 29 (18 to 43) | 4.3 | Hours from the run notes, power assumed |
| CSF3 extras, GitHub checks, the two websites | about 3 | under 1 | A guess |
| **Total** | **about 190** | **about 60** | |

## What was measured

Claude Code keeps every reply with its token counts in `~/.claude/projects`. `workspaces/fred/co2/tally_tokens.py` adds them up for
every folder of this project, counting each reply once. On Fred's laptop, 15 Dec 13:04 to 17 Dec 22:30 UTC:

| | Requests | Output (M tokens) | Cache write (M) | Cache read (M) | kWh, central |
|---|---|---|---|---|---|
| Fred | 1,161 | 1.12 | 11.4 | 181.2 | 12.6 |
| Yoel | to come | | | | |
| Will | to come | | | | |

Almost all of the 194 million tokens are the conversation being read again from the cache at every step, which is cheap. Fresh input
typed or read once is under 3,000 tokens.

**Yoel, Will: after the deadline, please run `python3 workspaces/fred/co2/tally_tokens.py` on each machine you used (the workstation
too) and put the last line it prints into the table.** It reads only token counts, prints no conversation text and sends nothing
anywhere. It does not count Gemini, Antigravity or Codex sessions: add a line saying roughly how much of your work those did.

## How tokens became kWh

Anthropic and Google publish no energy figure per token for these models, so this rests on two outside estimates for Claude Code:

- **Couch (January 2026):** for Claude Opus 4.5 with a 100,000-token context, about 1,950 Wh per million output tokens, 390 for
  input, 490 for a cache write and 39 for a cache read. He scales Epoch AI's estimate for a long GPT-4o query by Anthropic's price
  ratios and calls it napkin maths. With Fred's tokens: 14.9 kWh.
- **Hausfather (August 2026):** 170 kWh (70 to 330) for 3.2 billion tokens of his own Claude Code use over eight weeks, which is
  53 Wh per million tokens of any kind. With Fred's tokens: 10.3 kWh (4.2 to 20).

The central figure is the mean of the two, 12.6 kWh. Fred also ran five Gemini sessions in Antigravity whose tokens cannot be read;
2 kWh is added for them as a guess from the size of the files.

## How Fred's share became the team's

Nobody else's transcripts are on Fred's laptop, so Yoel and Will are scaled from the git history of `main` (1,242 commits at 22:25 UTC on 17 Dec):

| | Commits | Hours with a commit | Lines added |
|---|---|---|---|
| Fred | 63 | 17 | 43,000 |
| Yoel | 624 | 45 | 143,000 |
| Will | 534 | 56 | 154,000 |
| Giorgia | 19 | 4 | 100 |

By commits Yoel and Will each used about ten times Fred's tokens, by hours and lines about three times. Both ran several agents at
once, and Will's ran through both nights (commits in 56 of the 58 hours), so the truth is probably between: 5.5 times each is used
here, with 3 and 10 as the bounds. This is the weakest step in the estimate and the one the script replaces.

## The workstation

The overnight run, the day run and Night 2 kept Will's workstation (RTX PRO 6000, 128 cores) busy from 15 Dec 22:48 to about
17 Dec 11:00, some 36 hours. At an assumed average of 0.8 kW (0.5 to 1.2) that is 29 kWh. **[?] Will: the real draw and hours, if
the workstation logged them.**

## From kWh to CO2

- **Data centres:** 0.35 kg CO2e per kWh, about the average of the United States grid, since we do not know where our requests ran.
  Bounds: 0.12 (the figure implied by Google's own account of Gemini, which counts the clean power it buys) and 0.45.
- **The workstation:** 0.15 kg per kWh for the British grid (the government's 2025 factor is 0.177 and the 2026 one about a quarter
  lower; the exact 2026 number was not looked up).

The range of 20 to 160 kg combines three uncertainties: the teammates' tokens (a factor of 1.8 either way), energy per token (a
factor of 2) and the grid (a factor of 1.5). If every one of them were at its lowest the total would be 7 kg, at its highest 235 kg.

## Not counted

- Training the Claude and Gemini models, and building the chips and data centres. Mistral's life-cycle study of its own model
  counts both and gives 1.14 g for one 400-token answer, against Google's 0.03 g for electricity alone, so the full footprint is
  higher than the figure here, perhaps several times.
- Water, our four laptops, video calls, the machine voice used in early cuts of the video, and Slack.
- The chat use of Claude or Gemini outside the coding agents.

## Sources

- Simon P. Couch, "Electricity use of AI coding agents": https://www.simonpcouch.com/blog/2026-01-20-cc-impact/
- Zeke Hausfather, "The real energy use of agentic AI": https://skepticalscience.com/print.php?n=6600
- Epoch AI, "How much energy does ChatGPT use?": https://epoch.ai/blog/how-much-energy-does-chatgpt-use
- Google, "Measuring the environmental impact of AI inference" (0.24 Wh and 0.03 g CO2e for a median Gemini text prompt):
  https://cloud.google.com/blog/products/infrastructure/measuring-the-environmental-impact-of-ai-inference
- Mistral's life-cycle figure (1.14 g CO2e for a 400-token answer), as reported in:
  https://huggingface.co/blog/sasha/environmental-impact-disclosures
- UK government conversion factors 2026: https://www.gov.uk/government/publications/greenhouse-gas-reporting-conversion-factors-2026
