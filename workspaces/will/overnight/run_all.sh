#!/bin/bash
# Rebuild every number from the tables: designs (main + outside), then all analyses in parallel, outputs in design/out/.
set -u
cd "$(dirname "$0")"
uv run designs.py > design/out/designs.log 2>&1
DESIGN_DIR=design_outside uv run designs.py > design/out/designs_outside.log 2>&1 &
cd design
for s in compare per_tech r7 r1 verdict r6 track3 track6 d5 d8; do
  if [ $s = d8 ]; then (uv run d8.py ../design_outside > out/d8.md 2> out/d8.err &) ; else (uv run $s.py > out/$s.md 2> out/$s.err &); fi
done
wait; sleep 2
while pgrep -f "uv run (compare|per_tech|r7|r1|verdict|r6|track3|track6|d5|d8).py" > /dev/null; do sleep 10; done
cd ../judge && uv run make_judge.py > ../design/out/make_judge.log 2>&1
echo ALL DONE
