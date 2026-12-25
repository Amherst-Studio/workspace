#!/bin/bash
# Final Sprint 12 build: bring the lab up to date, build, take pictures, then every release test.
W=/Users/adityapatel/Documents/GitHub/gta-amherst/_worktrees; cd $W; R=review/s12
again() { local log=$1; shift; "$@" > $log 2>&1; local r=$?; while [ $r = 75 ]; do tools/lab.sh wait s12 >> $log 2>&1; r=$?; done; return $r; }
date; rsync -a --exclude='*.mat' detail-pass/Assets/ labs/s12/proj/Assets/ || exit 1
for f in StreamingAssets/Amherst/fabric.bin StreamingAssets/Amherst/campus10.bin Resources/GroundLayers/GroundLayers.hlsl Amherst/Walk12Slide.cs Amherst/Move10.cs; do cmp -s detail-pass/Assets/$f labs/s12/proj/Assets/$f || { echo "NOT IN LAB: $f"; exit 1; }; done
again $R/build2.log tools/lab.sh build s12 || { echo BUILD FAILED; tail -25 $R/build2.log | cut -c1-220; exit 1; }; echo "built $(date +%T)"
again $R/shots2.log tools/lab.sh shots s12 $W/tools/s12b.csv final -detail; echo "pictures exit $? $(date +%T), exceptions $(grep -a -c Exception labs/s12/out/final/game.log)"
tools/s10-final.sh s12 none
