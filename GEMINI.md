@./AGENTS.md

## Gemini notes

All shared team rules, high-agency principles and "Current state" live in `AGENTS.md` (imported above via `@./AGENTS.md` in Gemini CLI, and loaded natively alongside this file in Antigravity). Always edit `AGENTS.md`, not this wrapper.

- **Pulling `main`:** unlike Claude Code's `.claude/hooks/sync.sh`, Gemini sessions do not have an automatic pre-prompt pull hook enabled here. Run `git pull --rebase --autostash origin main` yourself at session start, on every user message, before starting each new piece of work in a long task, before decisions, and before every push.
