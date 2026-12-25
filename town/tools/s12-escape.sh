#!/bin/bash
# Swap the current probe code into the lab player and see if the stuck walker can get out.
cd /Users/adityapatel/Documents/GitHub/gta-amherst/_worktrees; n=${1:-escape}; shift
while :; do tools/swap.sh s12 && break; [ $? = 75 ] || exit 1; sleep 5; done
while :; do tools/lab.sh run s12 $n 400 -offscreenTour -detail -moveProbe -moveRandom "$@" > review/s12/$n.log 2>&1; grep -q "still busy with" review/s12/$n.log || break; tools/lab.sh wait s12 >/dev/null 2>&1; done
grep -a "move10 random\|random moves\|beside it\|escape" labs/s12/out/$n/game.log | cut -c1-330
