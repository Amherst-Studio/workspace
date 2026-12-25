#!/bin/bash
# the whole town with real back steps, rails and closed walls; check every shell; pack into detail-pass
W=/Users/adityapatel/Documents/GitHub/gta-amherst/_worktrees; cd $W/geo || exit 1
for i in 0 1 2; do ( while :; do ./run.sh py out/tmp/stage5/town6.py $i > out/tmp/stage5/town6-$i.log 2>&1; [ $? = 75 ] || break; sleep 5; done ) & done; wait
grep -h "^part" out/tmp/stage5/town6-?.log | cut -c1-220; [ "$(cat out/tmp/stage5/town6-?.log | grep -c '^part')" -eq 3 ] || { echo "REBUILD FAILED"; tail -5 out/tmp/stage5/town6-?.log; exit 1; }
grep -h '^part' out/tmp/stage5/town6-?.log | grep -vq 'failed 0 ' && { echo 'SOME BUILDINGS FAILED: not packed'; exit 1; }
for i in 0 1 2; do ./run.sh py out/tmp/slope/onpave.py shells6 $i & done; wait
for i in 0 1 2; do ./run.sh py out/tmp/slope/flood.py $W/geo/out/shells6 $i 1 & done; wait
mkdir -p $W/review/pre-sprint6; cp -n $W/detail-pass/Assets/StreamingAssets/Amherst/fabric.bin $W/review/pre-sprint6/
SHELLS=$W/geo/out/shells6 ./run.sh py engine/pack.py --out $W/detail-pass/Assets | tail -2
