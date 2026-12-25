#!/bin/bash
# Combined preview: new trees + newest map + newest code. Waits for the plain preview, tests, installs, then takes the tour pictures.
. "$(dirname "$0")/places.sh"; cd "$W"; L=labs/s13show; g=$L/out/default/game.log; NAME="Amherst Sprint 13 Autumn"
trap '[ "$(cat labs/.first 2>/dev/null)" = s13show ] && rm -f labs/.first' EXIT
job(){ tools/lab.sh "$@" > review/s13show/$3.log 2>&1; while grep -q "NOT FINISHED YET" review/s13show/$3.log; do tools/lab.sh wait s13show > review/s13show/$3.log 2>&1; done; }
for f in fabric.bin fabrickit.bin campus10.bin shops12.bin; do cmp "$GAME"/Assets/StreamingAssets/Amherst/$f "$L/Amherst Bridges.app/Contents/Resources/Data/StreamingAssets/Amherst/$f" || exit 1; done
while [ -d labs/.locks/heavy.1 ] && [ "$(cat labs/.first)" = s13 ]; do sleep 2; done
echo s13show > labs/.first; date +%T
job run s13show default 900 -offscreenTour -detail
grep -a "AMHERST passed\|AMHERST failed\|AMHERST sample" $g | cut -c1-130; echo "exceptions $(grep -a -c Exception $g)"
grep -aq "AMHERST passed driving" $g && ! grep -aq "Exception\|AMHERST failed" $g || { echo "NOT RELEASED: playthrough"; exit 1; }
tools/release.sh s13show "$NAME"; ls -d "/Applications/$NAME.app"; date +%T
job shots s13show "$PWD/$L/work/tour.csv" tour -detail
ls $L/out/tour/small; date +%T
