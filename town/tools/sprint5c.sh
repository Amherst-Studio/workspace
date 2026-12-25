#!/bin/bash
# rebuild the measured buildings, pack, then a new lab with pictures
W=/Users/adityapatel/Documents/GitHub/gta-amherst/_worktrees; cd $W/geo || exit 1
cp engine/compile.py engine/walls.py out/tmp/stage5/engine/; cp styles/raised_ranch.py styles/split_level.py out/tmp/stage5/styles/
for i in 0 1 2; do ( while :; do ./run.sh py out/tmp/stage5/redo.py $i > out/tmp/stage5/redo$i.log 2>&1; [ $? = 75 ] || break; sleep 5; done ) & done; wait
grep -h "^part" out/tmp/stage5/redo?.log | cut -c1-220; [ "$(grep -h '^part' out/tmp/stage5/redo?.log | wc -l)" -eq 3 ] || { echo "REBUILD FAILED"; exit 1; }
SHELLS=$W/geo/out/shells5 ./run.sh py engine/pack.py --out $W/detail-pass/Assets | tail -2 || exit 1
cd $W && tools/sprint.sh sprint5c $W/tools/sprint5.csv s5 | tail -5 | cut -c1-200
ls labs/sprint5c/out/s5/*.png | wc -l
for w in ridgeWalk strollWalk hearthWalk eastWalk hawthornWalk; do
  tools/lab.sh run sprint5c $w 150 -$w > review/walk-$w.log 2>&1; r=$?; while [ $r = 75 ]; do tools/lab.sh wait sprint5c > review/walk-$w.log 2>&1; r=$?; done
  echo "$w: $(grep -a -h 'walk passed\|InvalidOperation' labs/sprint5c/out/$w/game.log | head -1 | cut -c1-200)"
done
