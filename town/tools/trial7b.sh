#!/bin/bash
. "$(dirname "$0")/places.sh"; cd $W
tools/sprint.sh sprint7b $W/tools/sprint7-road2.csv road > review/sprint7b.log 2>&1
grep "built\|pictures done\|FAILED\|exists" review/sprint7b.log
cmp "$GAME"/Assets/StreamingAssets/Amherst/fabric.bin "labs/sprint7b/Amherst Bridges.app/Contents/Resources/Data/StreamingAssets/Amherst/fabric.bin" && echo "town file is the new one"
echo "exceptions: $(grep -a -c Exception labs/sprint7b/out/road/game.log)"; ls labs/sprint7b/out/road | grep -c png
