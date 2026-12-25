#!/bin/bash
# Sprint 7 rebuilt with the people fix: street pictures, the five walks, then the paced drive once nobody is using the Mac
W=/Users/adityapatel/Documents/GitHub/gta-amherst/_worktrees; cd $W || exit 1; L=sprint7
tools/lab.sh build $L > review/sprint7-rebuild.log 2>&1; r=$?; while [ $r = 75 ]; do tools/lab.sh wait $L >> review/sprint7-rebuild.log 2>&1; r=$?; done
[ $r = 0 ] || { echo "BUILD FAILED $r"; tail -5 review/sprint7-rebuild.log; exit 1; }; echo "$(date +%T) built"
tools/lab.sh shots $L $W/tools/sprint7-folk.csv folk > review/sprint7-folk.log 2>&1; r=$?; while [ $r = 75 ]; do tools/lab.sh wait $L >> review/sprint7-folk.log 2>&1; r=$?; done
echo "$(date +%T) pictures $(ls labs/$L/out/folk/*.png | wc -l) exceptions $(grep -a -c Exception labs/$L/out/folk/game.log)"
for w in ridgeWalk strollWalk hearthWalk eastWalk hawthornWalk; do
  tools/lab.sh run $L $w 170 -offscreenTour -$w > review/walk7-$w.log 2>&1; r=$?; while [ $r = 75 ]; do tools/lab.sh wait $L >> review/walk7-$w.log 2>&1; r=$?; done
  echo "$w: $(grep -a 'walk passed\|Exception' labs/$L/out/$w/game.log | head -1 | cut -c1-120)"
done
