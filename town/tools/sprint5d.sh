#!/bin/bash
# the whole town again, with the pavement map; pack; build; pictures; walking checks and a paced drive
W=/Users/adityapatel/Documents/GitHub/gta-amherst/_worktrees; cd $W/geo || exit 1
for i in 0 1 2; do ( while :; do ./run.sh py out/tmp/stage5/town.py $i > out/tmp/stage5/town$i.log 2>&1; [ $? = 75 ] || break; sleep 5; done ) & done; wait
grep -h "^part" out/tmp/stage5/town?.log | cut -c1-220; [ "$(grep -h '^part' out/tmp/stage5/town?.log | wc -l)" -eq 3 ] || { echo "REBUILD FAILED"; exit 1; }
for i in 0 1 2; do ./run.sh py out/tmp/slope/onpave.py shells5 $i & done; wait
SHELLS=$W/geo/out/shells5 ./run.sh py engine/pack.py --out $W/detail-pass/Assets | tail -2 || exit 1
cd $W && tools/sprint.sh sprint5d $W/tools/sprint5.csv s5 | grep -v /small/ | tail -4 | cut -c1-200
ls labs/sprint5d/out/s5/*.png | wc -l
