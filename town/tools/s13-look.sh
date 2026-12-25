#!/bin/bash
# Wait for the s13 build, give the player the newest town file, photograph every new cloud building.
. "$(dirname "$0")/places.sh"; cd $W
for t in $(seq 1 12); do o=$(tools/lab.sh wait s13 2>&1); echo "$o" | grep -q "NOT FINISHED" || break; done
D=$(find "labs/s13/Amherst Bridges.app" -type d -path '*StreamingAssets/Amherst' | head -1); [ -n "$D" ] || { echo "$o" | tail -15; exit 1; }
for f in fabric.bin fabrickit.bin fabrictall.txt; do cp -c "$GAME"/Assets/StreamingAssets/Amherst/$f "$D/$f.new" && mv "$D/$f.new" "$D/$f"; done
for t in $(seq 1 6); do tools/lab.sh shots s13 tools/s13.csv look -detail > review/s13-look.log 2>&1; grep -q "still busy with\|NOT FINISHED" review/s13-look.log || break; for k in $(seq 1 6); do tools/lab.sh wait s13 2>&1 | grep -q "NOT FINISHED" || break 2; done; done
echo "exceptions $(grep -ci exception labs/s13/out/look/game.log)  pictures $(ls labs/s13/out/look/*.png | wc -l)"; tail -5 review/s13-look.log | cut -c1-200
