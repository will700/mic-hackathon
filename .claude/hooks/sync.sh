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

# Tell Yoel's agent when the live explorer (seg-explorer.vercel.app) is behind main. deploy.sh stamps the site with
# the last commit that touched shared/explorer/web; we compare that with main. Checked at most every 10 minutes, and
# each pending commit is announced once per clone.
explorer_deploy_check() {
  stamp=$(git rev-parse --git-path explorer-deploy-check)
  [ -n "$(find "$stamp" -mmin -10 2>/dev/null)" ] && return
  head=$(git log -1 --format=%H origin/main -- shared/explorer/web 2>/dev/null)
  [ -n "$head" ] || return
  live=$(curl -fs -m 3 https://seg-explorer.vercel.app/version.txt 2>/dev/null | tr -d '[:space:]')
  told=$(sed -n 2p "$stamp" 2>/dev/null)
  printf '%s\n%s\n' "$(date +%s)" "$told" > "$stamp"
  [ "$live" = "$head" ] && return
  [ "$told" = "$head" ] && return
  printf '%s\n%s\n' "$(date +%s)" "$head" > "$stamp"
  if [ -n "$live" ] && git cat-file -e "$live" 2>/dev/null; then
    n=$(git rev-list --count "$live..$head" -- shared/explorer/web)
    msg="the live site is $n explorer commit(s) behind main:"
    list=$(git log --format='  %h %an: %s' "$live..$head" -- shared/explorer/web | head -8)
  else
    msg="the live site has no version stamp yet, so it may be behind main."
    list=""
  fi
  echo "[explorer deploy] seg-explorer.vercel.app: $msg"
  [ -n "$list" ] && echo "$list"
  echo "Only Yoel can publish it. If your user is Yoel, offer to deploy it in the background (AGENTS.md, \"Deploying the site\"); with an open deploy request, don't ask, just do it. Otherwise say nothing about it."
}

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

# A teammate asked for a deploy. Only Yoel's machine has the Vercel link, so only agents there are told.
if [ -d data/_site/seg-explorer/.vercel ] && asks=$(grep '^ *- \*\*Deploy request' AGENTS.md); then
  echo "[deploy request] Open in AGENTS.md. Handle it now, in the background, as \"Deploying the site\" in AGENTS.md says, and carry on with your user's task:"
  echo "$asks"
fi

# Teammates' compute requests (shared/compute/README.md). Only Will's workstation runs oom-watchdog, so only agents
# there are told. They ask Will before starting anything.
if systemctl --user is-active -q oom-watchdog 2>/dev/null; then
  pending=$(for r in shared/compute/requests/*.req; do
    [ -f "$r" ] && grep -q '^status: *pending' "$r" && echo "  $(basename "$r") from $(sed -n 's/^who: *//p' "$r" | head -1)"
  done)
  if [ -n "$pending" ]; then
    echo "[compute request] Teammates ask to run jobs on this workstation:"
    echo "$pending"
    echo "Tell Will now. For each, run workspaces/will/tools/team-run check <request> and show him the output. Start one only on his explicit yes for it in this chat (shared/compute/README.md, \"For Will's agent\")."
  fi
fi

[ "$before" = "$after" ] && { explorer_deploy_check; exit 0; }

echo "[team sync] Pulled teammates' new work from main. Commits:"
git log --no-merges --format='  %h %an: %s' "$before..$after" | head -20
echo "Files changed:"
git diff --stat "$before" "$after" | tail -15
echo "Read what touches the current task (AGENTS.md, docs/decisions.md, docs/notes/, workspaces/*/README.md) and tell your user in a line or two what changed that matters."
explorer_deploy_check
exit 0
