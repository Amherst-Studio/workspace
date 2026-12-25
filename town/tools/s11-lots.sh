#!/bin/bash
W=/Users/adityapatel/Documents/GitHub/gta-amherst/_worktrees; cd $W; trap 'rm -f labs/.first' EXIT
again() { local lab=$1 run=$2; shift 2; echo $lab > labs/.first; "$@" > review/s11/$run.log 2>&1; local r=$?; while [ $r = 75 ]; do tools/lab.sh wait $lab >> review/s11/$run.log 2>&1; r=$?; done; echo "== $run exit $r"; }
again s11 swap3 tools/swap.sh s11; tail -1 review/s11/swap3.log
again s11 lots tools/lab.sh shots s11 $W/tools/lots11.csv lots -detail
grep -a -c Exception labs/s11/out/lots/game.log; grep -a "timing" labs/s11/out/lots/game.log | sed -E 's/.*shot ([a-z-]+) timing frames [0-9]+ (.*) mode.*/\1 \2/'
node /private/tmp/claude-501/s/715817039994/scratchpad/sheet.mjs /private/tmp/claude-501/s/715817039994/scratchpad/lots11.jpg 2 labs/s11/out/lots/{hm,mf}-*.png < /dev/null
