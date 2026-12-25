#!/bin/bash
# final Sprint 7 build, pictures, then the five walking checks on that same build
W=/Users/adityapatel/Documents/GitHub/gta-amherst/_worktrees; cd $W || exit 1; L=sprint7
tools/sprint.sh $L $W/tools/sprint7.csv s7 > review/sprint7.log 2>&1 || { tail -5 review/sprint7.log; exit 1; }
grep "built\|pictures done\|FAILED" review/sprint7.log; echo "pictures $(ls labs/$L/out/s7/*.png | wc -l) exceptions $(grep -a -c Exception labs/$L/out/s7/game.log)"
for w in ridgeWalk strollWalk hearthWalk eastWalk hawthornWalk; do
  tools/lab.sh run $L $w 170 -offscreenTour -$w > review/walk7-$w.log 2>&1; r=$?; while [ $r = 75 ]; do tools/lab.sh wait $L >> review/walk7-$w.log 2>&1; r=$?; done
  echo "$w: $(grep -a 'walk passed\|Exception' labs/$L/out/$w/game.log | head -1 | cut -c1-220)"
done
