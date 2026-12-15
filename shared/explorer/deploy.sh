#!/bin/sh
# Publish the explorer as a static site on Vercel: the app (web/) plus the prepared cache (data/_web) as /data.
# Needs the Vercel CLI, logged in. The free plan caps an upload at 100 MB, so the whole cache must stay under that.
set -eu
cd "$(dirname "$0")"
DATA=../../data
SITE=$DATA/_site/seg-explorer            # under data/, so git ignores it
mkdir -p "$SITE" && find "$SITE" -mindepth 1 -maxdepth 1 ! -name .vercel -exec rm -rf {} + && mkdir -p "$SITE/data"
cp -R web/. "$SITE/"
for d in fibsem cryoet placenta task learn samples; do [ -d "$DATA/_web/$d" ] && cp -R "$DATA/_web/$d" "$SITE/data/"; done
du -sh "$SITE"
vercel deploy "$SITE" --prod --yes "$@"
