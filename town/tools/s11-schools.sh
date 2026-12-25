#!/bin/bash
W=/Users/adityapatel/Documents/GitHub/gta-amherst/_worktrees; cd $W; echo s11 > labs/.first; trap 'rm -f labs/.first' EXIT
tools/lab.sh shots s11 $W/tools/bespoke11.csv bespoke -detail > review/s11/bespoke.log 2>&1; r=$?; while [ $r = 75 ]; do tools/lab.sh wait s11 >> review/s11/bespoke.log 2>&1; r=$?; done; echo "pictures exit $r"
grep -a "Exception" labs/s11/out/bespoke/game.log | cut -c1-200 | head -5; ls labs/s11/out/bespoke/*.png | wc -l
