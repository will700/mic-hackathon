#!/bin/sh
# Serve Yoel's explorer with the Task tab added, without touching Yoel's workspace: builds a copy in
# data/_site_will (git-ignored), adds views/task.js and a Task entry in the nav, links /data to data/_web.
# Usage: sh serve.sh [port]   (default 8019). Run uv run prep_task.py first.
set -eu
cd "$(dirname "$0")"
SITE=../../../data/_site_will
rm -rf "$SITE" && mkdir -p "$SITE"
cp -R ../../yoel/explorer/web/. "$SITE/"
cp task.js "$SITE/views/task.js"
sed -i.bak "s/const VIEWS = { overview: 'Overview',/const VIEWS = { task: 'Task', overview: 'Overview',/" "$SITE/app.js" && rm "$SITE/app.js.bak"
grep -q "task: 'Task'" "$SITE/app.js" || { echo "could not add the Task tab: Yoel's app.js changed shape" >&2; exit 1; }
ln -s ../_web "$SITE/data"
exec python3 -m http.server "${1:-8019}" --directory "$SITE"
