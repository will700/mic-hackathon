#!/bin/sh
# The whole film: the voice, the scenes drawn to it, then the film. Run it after any change to the words, the pictures or the voice.
# usage: shared/video/scenes/all.sh WORK [s2a s2b ...]     WORK: a folder with assets/ (assets.py) and part3-source/ (workspaces/yoel/part3-film/README.md). Names: only draw those scenes.
set -e
cd "$(dirname "$0")/../../.."; WORK=$(cd "$1" && pwd); shift
(cd workspaces/fred/video && node build.mjs)                                       # the voice, and cues.json: when each sentence starts
node shared/video/scenes/render.mjs "$WORK" "$@"
NEW=$(node -e 'const {seconds:n,say:s}=JSON.parse(require("fs").readFileSync("workspaces/fred/video/cues.json")).s3;console.log(JSON.stringify([0,s[2][0]-.1,s[3][0]-.1,s[4][0]-.2,s[4][0]+.45*(s[4][1]-s[4][0]),s[5][0]+.45,n].map(x=>+x.toFixed(2))))')
node workspaces/yoel/part3-film/render.mjs "$WORK/part3-source" shared/video/scenes/clips/s3.mp4 "--new=$NEW"
(cd workspaces/fred/video && node build.mjs && hyperframes render -o out/grounded.mp4)
