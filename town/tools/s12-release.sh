#!/bin/bash
# Last playthrough on the exact player that ships, then install it as Sprint 12.
cd /Users/adityapatel/Documents/GitHub/gta-amherst/_worktrees; g=labs/s12/out/default/game.log
diff -rq detail-pass/Assets/Amherst labs/s12/proj/Assets/Amherst | grep -v '\.meta$' | grep '\.cs' && { echo "lab code differs"; exit 1; }
for f in fabric.bin fabrickit.bin campus10.bin shops12.bin; do cmp detail-pass/Assets/StreamingAssets/Amherst/$f "labs/s12/Amherst Bridges.app/Contents/Resources/Data/StreamingAssets/Amherst/$f" || exit 1; done
while :; do tools/lab.sh run s12 default 900 -offscreenTour -detail > review/s12/default.log 2>&1; grep -q "still busy with" review/s12/default.log || break; tools/lab.sh wait s12 >/dev/null 2>&1; done
grep -a "AMHERST passed\|AMHERST failed\|AMHERST sample" $g | cut -c1-120; echo "exceptions $(grep -a -c Exception $g)"
grep -aq "AMHERST passed driving" $g && ! grep -aq "Exception\|AMHERST failed" $g || { echo "NOT RELEASED: playthrough"; exit 1; }
tools/release.sh s12 "Amherst Sprint 12"; ls -d "/Applications/Amherst Sprint 12.app"; date +%T
