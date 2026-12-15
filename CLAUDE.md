@AGENTS.md

## Claude Code notes

All shared team rules, high-agency principles and "Current state" live in `AGENTS.md` (imported above via `@AGENTS.md`) so Claude, Gemini, Codex and any other agent read the same single source of truth. Always edit `AGENTS.md`, not this wrapper.

- **Auto-sync hook:** `.claude/settings.json` runs `.claude/hooks/sync.sh` automatically on `SessionStart` and `UserPromptSubmit`.
- **Slack:** read `#b4` (`[channel id removed]`) with `slack_read_channel` (configured in claude.ai connector settings).
