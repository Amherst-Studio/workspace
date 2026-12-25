#!/bin/bash
# Sprint 9b candidate (s10town): whole crash test and whole playthrough with room to finish, then solid and light checks.
W=/Users/adityapatel/Documents/GitHub/gta-amherst/_worktrees; cd $W; mkdir -p review/s10town
go() { local run=$1 limit=$2; shift 2; tools/lab.sh run s10town $run $limit -offscreenTour -detail "$@" > review/s10town/$run.log 2>&1; local r=$?; while [ $r = 75 ]; do tools/lab.sh wait s10town >> review/s10town/$run.log 2>&1; r=$?; done; local g=labs/s10town/out/$run/game.log; echo "$run: exit $r, pass $(grep -a -c PASS $g), fail $(grep -a -c FAIL $g), exceptions $(grep -a -c Exception $g), $(grep -c 'TIMED OUT' review/s10town/$run.log) timeouts"; grep -a "FAIL\|AMHERST passed\|AMHERST failed" $g | head -5 | cut -c1-260; }
go default 1500
go crashProbe 1500 -crashProbe
go solidProbe 700 -solidProbe
go lightProbe 700 -lightProbe
grep -a "crash frames" labs/s10town/out/crashProbe/game.log | cut -c1-140
