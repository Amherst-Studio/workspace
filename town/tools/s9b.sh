#!/bin/bash
# Sprint 9b: no crash pause, grass lit along the slope. Build, pictures, crash, light and grass checks, whole playthrough.
W=/Users/adityapatel/Documents/GitHub/gta-amherst/_worktrees; cd $W; mkdir -p review/s9b
tools/lab.sh build s9b > review/s9b/build.log 2>&1; r=$?; while [ $r = 75 ]; do tools/lab.sh wait s9b >> review/s9b/build.log 2>&1; r=$?; done; [ $r = 0 ] || { echo "BUILD FAILED $r"; tail -5 review/s9b/build.log; exit 1; }
go() { local verb=$1 run=$2; shift 2; tools/lab.sh "$verb" s9b "$@" > review/s9b/$run.log 2>&1; local r=$?; while [ $r = 75 ]; do tools/lab.sh wait s9b >> review/s9b/$run.log 2>&1; r=$?; done; }
go shots s9 $W/tools/s9b.csv s9
for p in crashProbe lightProbe grassProbe; do go run $p $p 500 -offscreenTour -detail -$p; echo "$p pass $(grep -a -c PASS labs/s9b/out/$p/game.log) fail $(grep -a -c FAIL labs/s9b/out/$p/game.log) exceptions $(grep -a -c Exception labs/s9b/out/$p/game.log)"; done
go run default default 400 -offscreenTour -detail
grep -a "crash frames" labs/s9b/out/crashProbe/game.log | cut -c1-160; grep -a "AMHERST passed\|AMHERST failed" labs/s9b/out/default/game.log | cut -c1-200
