#!/bin/bash
W=/Users/adityapatel/Documents/GitHub/gta-amherst/_worktrees; cd $W
tools/s10-final.sh s11 none default crashProbe | tee review/s11/final2.txt
echo s11 > labs/.first; trap 'rm -f labs/.first' EXIT
tools/lab.sh shots s11 $W/tools/feet11.csv feet -detail > review/s11/feet.log 2>&1; r=$?; while [ $r = 75 ]; do tools/lab.sh wait s11 >> review/s11/feet.log 2>&1; r=$?; done; echo "feet exit $r"
grep -a "camera\|Exception" labs/s11/out/feet/game.log | cut -c1-200 | head
node /private/tmp/claude-501/s/715817039994/scratchpad/sheet.mjs /private/tmp/claude-501/s/715817039994/scratchpad/feet.jpg 2 labs/s11/out/feet/*.png < /dev/null
if grep -q "^default: exit 0, .*fail 0, exceptions 0" review/s11/final2.txt && grep -q "^crashProbe: exit 0, .*fail 0, exceptions 0" review/s11/final2.txt && grep -a -q "AMHERST passed" labs/s11/out/default/game.log; then tools/release.sh s11 "Amherst Sprint 11"; else echo "NOT RELEASED"; fi
grep -a "AMHERST sample" labs/s11/out/default/game.log | cut -c1-110
