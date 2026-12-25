#!/bin/bash
# Newest town file into the s13 player, then pictures of the buildings not yet seen in the game.
. "$(dirname "$0")/places.sh"; cd $W; D="labs/s13/Amherst Bridges.app/Contents/Resources/Data/StreamingAssets/Amherst"
for f in fabric.bin fabrickit.bin fabrictall.txt; do cp -c "$GAME"/Assets/StreamingAssets/Amherst/$f "$D/$f.new" && mv "$D/$f.new" "$D/$f"; done
cmp "$GAME"/Assets/StreamingAssets/Amherst/fabric.bin "$D/fabric.bin" && echo "newest town file in place"
tools/lab.sh shots s13 tools/s13b.csv look2 -detail > review/s13b-look.log 2>&1
for k in $(seq 1 12); do tools/lab.sh wait s13 2>&1 | grep -q "NOT FINISHED" || break; done
grep "fabric ready" labs/s13/out/look2/game.log; echo "exceptions $(grep -ci exception labs/s13/out/look2/game.log)  pictures $(ls labs/s13/out/look2/*.png | wc -l)"
