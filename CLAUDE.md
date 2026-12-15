# MIC Hackathon: shared rules for every Claude on this team

Four people work in this repo, each with their own Claude: Will, Fred, Yoel and Giorgia.
Claudes don't share memory with each other. They share only what's committed here.
So the repo itself is the team's memory, and keeping it current is part of every task.

## Read first
At the start of every session, before any other work:
1. Run `git pull --rebase` to get your teammates' latest context.
2. Read `docs/decisions.md` and the "Current state" section below.
3. Don't reopen a decision recorded there unless the user asks to change it.

## Record decisions as you go
A decision is anything a teammate's Claude would need to know so it doesn't contradict it or redo it. For example:
- scope or what we're building (and not building)
- architecture, data formats, interfaces between people's parts
- choice of library, model, dataset, tool or service
- who owns which part
- an approach tried and abandoned, and why

When one is made, whether the user states it or you agree on it together, append an entry to `docs/decisions.md` straight away. Don't wait until the end of the session. Use this format:

```
## YYYY-MM-DD: <short title>
- **Who:** <person you're working with>
- **Decision:** <what was decided>
- **Why:** <the reason, including alternatives rejected>
- **Affects:** <files, components or people>
```

If a new decision replaces an old one, add a new entry and mark the old one's title `(superseded by: <new title>)`. Never delete entries.

## Keep "Current state" current
When the overall picture changes (what works, what's in progress, who's on what, what's blocked), edit the section below. Keep it short and replace stale lines rather than adding to them.

## Commit and push context promptly
- Commit context updates together with the change they describe, or on their own if no code changed, using a message like `context: <title>`.
- Push context updates right away (`git pull --rebase && git push`) so other Claudes see them. Don't leave them sitting locally.
- `docs/decisions.md` is append-only, so on a merge conflict keep both sides' entries.
- Tell the user in one line whenever you've recorded or pushed a decision.

## Current state
_Last updated: 2026-12-15_

- **Project:** Challenge 1.8, segmentation quality assessment without ground truth (see docs/decisions.md)
- **Owners:** TBD
- **Working:** nothing yet
- **In progress:** downloading the 3 datasets into data/
- **Blocked / open questions:** split of work; which dataset to start on; GitHub usernames for Fred and Giorgia
