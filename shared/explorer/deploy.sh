#!/bin/sh
# Publish https://seg-explorer.vercel.app. Needs the Vercel CLI, logged in as the project's owner (Yoel).
#   ./deploy.sh         the code (web/): a few seconds. Run after every change to the site.
#   ./deploy.sh data    the prepared data (data/_web/): run after a prep script has changed it.
# The data is not in git, so it is its own Vercel project (seg-explorer-data); the site reads it through the
# /data rewrite in web/vercel.json. The free plan caps an upload at 100 MB, so data/_web must stay under that.
set -eu
cd "$(dirname "$0")"
DATA=../../data
# One deploy at a time: several agent sessions may pick up the same request, and they share data/_site.
mkdir -p "$DATA/_site"
[ "${DEPLOY_LOCKED:-}" ] || DEPLOY_LOCKED=1 exec lockf -k "$DATA/_site/.lock" ./deploy.sh "$@"
if [ "${1:-}" = data ]; then
  SITE=$DATA/_site/seg-explorer-data            # under data/, so git ignores it
  mkdir -p "$SITE" && find "$SITE" -mindepth 1 -maxdepth 1 ! -name .vercel -exec rm -rf {} +
  for d in fibsem cryoet placenta task learn samples; do [ -d "$DATA/_web/$d" ] && cp -R "$DATA/_web/$d" "$SITE/"; done
  rm -rf "$SITE/fibsem/cases"                   # the prep script's own cache; the browser never asks for it
  du -sh "$SITE"
  vercel deploy "$SITE" --prod --yes
else
  SITE=$DATA/_site/seg-explorer                 # holds the link to the Vercel project
  mkdir -p "$SITE" && find "$SITE" -mindepth 1 -maxdepth 1 ! -name .vercel -exec rm -rf {} +
  cp -R web/. "$SITE/"
  git log -1 --format=%H -- web > "$SITE/version.txt"   # read by .claude/hooks/sync.sh to tell Yoel when the site is behind
  vercel deploy "$SITE" --prod --yes
fi
