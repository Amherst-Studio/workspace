#!/bin/bash
# s10-final.sh <lab> [build|swap|none] [run ...]: the whole release test for a combined lab.
# With run names only those are repeated. The lab goes before the other teams while this runs.
W=/Users/adityapatel/Documents/GitHub/gta-amherst/_worktrees; cd $W
L=${1:?lab}; how=${2:-none}; shift; shift; only=" $* "; R=review/$L; mkdir -p $R
echo $L > labs/.first; trap 'rm -f labs/.first' EXIT
again() { local log=$1; shift; "$@" > $log 2>&1; local r=$?; while [ $r = 75 ]; do tools/lab.sh wait $L >> $log 2>&1; r=$?; done; return $r; }
date
case $how in
  build) again $R/build.log tools/lab.sh build $L || { echo "BUILD FAILED"; tail -30 $R/build.log | cut -c1-220; exit 1; }; echo "built $(date +%H:%M:%S)";;
  swap) tools/swap.sh $L || exit 1;;
esac
go() { local run=$1 limit=$2; shift 2; [ "$only" = "  " ] || [[ "$only" == *" $run "* ]] || return 0
  again $R/$run.log tools/lab.sh run $L $run $limit "$@"; local r=$? g=labs/$L/out/$run/game.log
  echo "$run: exit $r, pass $(grep -a PASS $g | grep -a -v -c 'done:'), fail $(grep -a FAIL $g | grep -a -v -c 'done:'), exceptions $(grep -a -c Exception $g), timeouts $(grep -c 'TIMED OUT' $R/$run.log), $(date +%H:%M:%S)"
  grep -a "FAIL\|AMHERST passed\|AMHERST failed\|Exception:" $g | grep -a -v "done:" | sort | uniq -c | head -8 | cut -c1-280; }
go default 1500 -offscreenTour -detail
go crashProbe 1500 -offscreenTour -detail -crashProbe
go driveProbe 1500 -offscreenTour -detail -driveProbe -drivePart line,turn,still
go ragProbe 900 -detail -ragProbe
go moveProbe 1500 -detail -moveProbe
go lots10Probe 700 -offscreenTour -detail -lots10Probe
go solidProbe 700 -offscreenTour -detail -solidProbe
go lightProbe 700 -offscreenTour -detail -lightProbe
date
