#!/bin/bash
# Sprint 2 chain: finish the town, repack, compile check, build, take pictures.
W=/Users/adityapatel/Documents/GitHub/gta-amherst/_worktrees; cd "$W" || exit 1
until [ -z "$(ps -Axo args | grep '[c]ompile.py --all')" ]; do sleep 3; done
echo "$(date +%T) town compiled"; tail -n 3 geo/out/tmp/all?.log
geo/run.sh py geo/tex/make_glass.py || exit 1
geo/run.sh py geo/engine/pack.py --out "$W/detail-pass/Assets" | tail -4 || exit 1
echo "$(date +%T) packed"; tools/compile-check.sh | tail -3
tools/lab.sh new sprint2 | tail -1
tools/lab.sh build sprint2; r=$?; while [ $r = 75 ]; do tools/lab.sh wait sprint2; r=$?; done
[ $r = 0 ] || { echo "BUILD FAILED"; exit 1; }
echo "$(date +%T) built"
tools/lab.sh shots sprint2 tools/sprint2.csv s2; r=$?; while [ $r = 75 ]; do tools/lab.sh wait sprint2; r=$?; done
echo "$(date +%T) pictures done"
