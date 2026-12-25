#!/bin/bash
# First combined Sprint 12 build. Does not take priority: other teams' runs may go in between.
W=/Users/adityapatel/Documents/GitHub/gta-amherst/_worktrees; cd $W; mkdir -p review/s12
again() { local log=$1; shift; "$@" > $log 2>&1; local r=$?; while [ $r = 75 ]; do tools/lab.sh wait s12 >> $log 2>&1; r=$?; done; return $r; }
date; tools/lab.sh new s12 > review/s12/new.log 2>&1 || { tail -5 review/s12/new.log; exit 1; }
again review/s12/build.log tools/lab.sh build s12 || { echo BUILD FAILED; tail -25 review/s12/build.log | cut -c1-220; exit 1; }; echo "built $(date +%T)"
again review/s12/shots.log tools/lab.sh shots s12 $W/tools/s12.csv first -detail; echo "pictures exit $? $(date +%T)"
again review/s12/default.log tools/lab.sh run s12 default 1500 -offscreenTour -detail; echo "playthrough exit $? $(date +%T)"
for r in first default; do g=labs/s12/out/$r/game.log; echo "$r exceptions $(grep -a -c Exception $g)"; grep -a "AMHERST passed\|AMHERST failed\|AMHERST sample\|Exception:" $g | sort | uniq -c | head -12 | cut -c1-200; done
