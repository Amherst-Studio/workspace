#!/bin/bash
# Sprint 14 test round: pictures of the new places, the tour, frame times without a window, then every probe.
. "$(dirname "$0")/places.sh"; cd $W; R=review/s14; mkdir -p $R; echo s14 > labs/.first
again() { local log=$1; shift; "$@" > $log 2>&1; local r=$?; while [ $r = 75 ]; do tools/lab.sh wait s14 >> $log 2>&1; r=$?; done; return $r; }
while [ ! -x "labs/s14/Amherst Bridges.app/Contents/MacOS/Amherst" ] || [ -d labs/.locks/heavy.1 ]; do
  [ -f labs/s14/job.exit ] && [ "$(cat labs/s14/job.exit)" != 0 ] && { echo "BUILD FAILED"; exit 1; }; sleep 3; done
diff -rq "$GAME"/Assets/Amherst labs/s14/proj/Assets/Amherst | grep '\.cs ' && { echo "lab code differs"; exit 1; }
for f in fabric.bin fabrickit.bin campus10.bin shops12.bin; do cmp "$GAME"/Assets/StreamingAssets/Amherst/$f "labs/s14/Amherst Bridges.app/Contents/Resources/Data/StreamingAssets/Amherst/$f" || exit 1; done
echo "player ready $(date +%T)"
again $R/new.log tools/lab.sh shots s14 $W/tools/s14.csv new -detail; echo "new places: exit $?, exceptions $(grep -a -c Exception labs/s14/out/new/game.log), pictures $(ls labs/s14/out/new/*.png | wc -l), $(date +%T)"
