#!/bin/bash
W=/Users/adityapatel/Documents/GitHub/gta-amherst/_worktrees; cd $W
while pgrep -f tools/s11-lots.sh >/dev/null; do sleep 3; done
cp -p detail-pass/Assets/Amherst/{Lots10,NightLights}.cs labs/s11/proj/Assets/Amherst/
again() { local lab=$1 run=$2; shift 2; echo $lab > labs/.first; "$@" > review/s11/$run.log 2>&1; local r=$?; while [ $r = 75 ]; do tools/lab.sh wait $lab >> review/s11/$run.log 2>&1; r=$?; done; echo "== $run exit $r"; }
trap 'rm -f labs/.first' EXIT
again s11 swap4 tools/swap.sh s11; tail -1 review/s11/swap4.log
again s11 lots2 tools/lab.sh shots s11 $W/tools/lots11.csv lots2 -detail
again s11 perfc tools/lab.sh shots s11 $W/tools/perf11.csv perfc -detail -shotHud
again s11 lots10b tools/lab.sh run s11 lots10b 700 -offscreenTour -detail -lots10Probe
grep -a -c Exception labs/s11/out/{lots2,perfc,lots10b}/game.log
grep -a "lots10 probe" labs/s11/out/lots10b/game.log | grep -a "PASS\|FAIL" | cut -c1-200
for p in lots2 perfc; do echo "-- $p"; grep -a "timing" labs/s11/out/$p/game.log | sed -E 's/.*shot ([a-z-]+) timing frames [0-9]+ (.*) mode.*/\1 \2/'; done
node /private/tmp/claude-501/s/715817039994/scratchpad/sheet.mjs /private/tmp/claude-501/s/715817039994/scratchpad/lots11b.jpg 2 labs/s11/out/lots2/{hm,mf}-*.png labs/s11/out/perfc/p-mf*.png < /dev/null
