#!/bin/bash
# Full playthrough on the preview player, then install it as "Amherst Sprint 13 Preview".
. "$(dirname "$0")/places.sh"; cd "$W"; g=labs/s13/out/default/game.log
diff -rq "$GAME"/Assets/Amherst labs/s13/proj/Assets/Amherst | grep -v '\.meta$' | grep '\.cs' && { echo "lab code differs"; exit 1; }
for f in fabric.bin fabrickit.bin campus10.bin shops12.bin; do cmp "$GAME"/Assets/StreamingAssets/Amherst/$f "labs/s13/Amherst Bridges.app/Contents/Resources/Data/StreamingAssets/Amherst/$f" || exit 1; done
while :; do tools/lab.sh run s13 default 900 -offscreenTour -detail > review/s13p/default.log 2>&1; grep -q "still busy with" review/s13p/default.log || break; tools/lab.sh wait s13 >/dev/null 2>&1; done
while grep -q "NOT FINISHED YET" review/s13p/default.log; do tools/lab.sh wait s13 > review/s13p/default.log 2>&1; done
grep -a "AMHERST passed\|AMHERST failed\|AMHERST sample" $g | cut -c1-120; echo "exceptions $(grep -a -c Exception $g)"
grep -aq "AMHERST passed driving" $g && ! grep -aq "Exception\|AMHERST failed" $g || { echo "NOT RELEASED: playthrough"; exit 1; }
tools/release.sh s13 "Amherst Sprint 13 Preview"; ls -d "/Applications/Amherst Sprint 13 Preview.app"; date +%T
