#!/bin/sh
# Pulls teammates' work from main before Claude acts, and tells Claude what changed.
# Runs from .claude/settings.json on SessionStart and on every UserPromptSubmit.
# Never blocks the user: any failure is reported as text and the hook exits 0.

cd "${CLAUDE_PROJECT_DIR:-.}" 2>/dev/null || exit 0
git rev-parse --git-dir >/dev/null 2>&1 || exit 0

# The decisions-ledger pre-push check (see AGENTS.md) needs this once per clone.
[ "$(git config core.hooksPath)" = ".githooks" ] || git config core.hooksPath .githooks

# In a worktree, link data/ to the main checkout's datasets.
[ -f .githooks/post-checkout ] && sh .githooks/post-checkout

before=$(git rev-parse HEAD)

# macOS has no `timeout` of its own; without it, the 30s limit in settings.json still applies.
limit=$(command -v timeout >/dev/null 2>&1 && echo "timeout 20")
if ! out=$($limit git pull --rebase --autostash -q origin main 2>&1); then
  # Don't leave the clone stuck mid-rebase; the autostash comes back on abort.
  if [ -d "$(git rev-parse --git-path rebase-merge)" ] || [ -d "$(git rev-parse --git-path rebase-apply)" ]; then
    git rebase --abort >/dev/null 2>&1
  fi
  echo "[team sync] git pull of origin/main FAILED, so you may be missing teammates' work. Tell your user, then sort it out before acting:"
  echo "$out" | tail -5
  exit 0
fi

after=$(git rev-parse HEAD)
[ "$before" = "$after" ] && exit 0

echo "[team sync] Pulled teammates' new work from main. Commits:"
git log --no-merges --format='  %h %an: %s' "$before..$after" | head -20
echo "Files changed:"
git diff --stat "$before" "$after" | tail -15
echo "Read what touches the current task (AGENTS.md, docs/decisions.md, docs/notes/, workspaces/*/README.md) and tell your user in a line or two what changed that matters."
exit 0
