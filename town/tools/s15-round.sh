#!/bin/bash
# Phone on Sprint 14: build, switch-off test, full phone probe, playthrough, pictures. Waits for the Sprint 14 tests.
. "$(dirname "$0")/places.sh"; cd $W; R=review/s15; mkdir -p $R
again() { local log=$1; shift; "$@" > $log 2>&1; local r=$?; while [ $r = 75 ]; do tools/lab.sh wait s15 >> $log 2>&1; r=$?; done; return $r; }
again $R/build.log tools/lab.sh build s15 || { echo "BUILD FAILED"; tail -20 $R/build.log | cut -c1-220; exit 1; }; echo "built $(date +%T)"
go() { local run=$1 limit=$2; shift 2; again $R/$run.log tools/lab.sh run s15 $run $limit "$@"; local r=$? g=labs/s15/out/$run/game.log
  echo "$run: exit $r, pass $(grep -a PASS $g | grep -a -v -c 'done:'), fail $(grep -a FAIL $g | grep -a -v -c 'done:'), exceptions $(grep -a -c Exception $g), $(date +%T)"
  grep -a "FAIL\|AMHERST passed\|AMHERST failed\|Exception:" $g | grep -a -v "done:" | sort | uniq -c | head -14 | cut -c1-260; }
go off 600 -phoneProbe -nophone14 -detail -batchmode
go default 900 -offscreenTour -detail
go probe 3000 -phoneProbe -detail -batchmode
go pics 2400 -phoneShots -detail
