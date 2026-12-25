#!/bin/bash
W=/Users/adityapatel/Documents/GitHub/gta-amherst/_worktrees; cd $W
tools/lab.sh shots s11 $W/tools/downtown11.csv downtown -detail > review/s11/downtown.log 2>&1; r=$?; while [ $r = 75 ]; do tools/lab.sh wait s11 >> review/s11/downtown.log 2>&1; r=$?; done; echo "pictures exit $r"; ls labs/s11/out/downtown/*.png | wc -l
