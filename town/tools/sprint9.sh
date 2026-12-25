#!/bin/bash
# sprint9.sh <new lab>: combined Sprint 9 build, pictures, five walks and three probes with full detail on
W=/Users/adityapatel/Documents/GitHub/gta-amherst/_worktrees; cd $W || exit 1; L=${1:?lab}; LOG=review/$L; mkdir -p $LOG
tools/sprint.sh $L $W/tools/${2:-sprint9-key.csv} s9 > $LOG/build.log 2>&1 || { tail -8 $LOG/build.log; exit 1; }
grep "built\|pictures done\|FAILED" $LOG/build.log; echo "pictures $(ls labs/$L/out/s9/*.png | wc -l) exceptions $(grep -a -c Exception labs/$L/out/s9/game.log)"
go() { local run=$1 sec=$2; shift 2; tools/lab.sh run $L $run $sec -offscreenTour -detail "$@" > $LOG/$run.log 2>&1; local r=$?; while [ $r = 75 ]; do tools/lab.sh wait $L >> $LOG/$run.log 2>&1; r=$?; done; }
for p in crashProbe solidProbe lightProbe grassProbe folkProbe9; do go $p 500 -$p; echo "== $p: $(grep -a 'PASS\|FAIL\|Exception' labs/$L/out/$p/game.log | sort | uniq -c | grep -a 'FAIL\|Exception' | head -12 | cut -c1-240)"; echo "   passes $(grep -a -c PASS labs/$L/out/$p/game.log)"; done
for w in ridgeWalk strollWalk hearthWalk eastWalk hawthornWalk; do go $w 170 -$w; echo "$w: $(grep -a 'walk passed\|Exception' labs/$L/out/$w/game.log | head -1 | cut -c1-220)"
  grep -aq 'walk passed' labs/$L/out/$w/game.log || { go $w-nofolk 170 -$w -nofolk; echo "$w without people: $(grep -a 'walk passed\|Exception' labs/$L/out/$w-nofolk/game.log | head -1 | cut -c1-220)"; }; done
go default 400; echo "default: $(grep -a 'AMHERST passed\|AMHERST failed' labs/$L/out/default/game.log | head -2 | cut -c1-240)"
echo "ALL DONE"
