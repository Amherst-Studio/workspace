#!/bin/bash
# The one random walk that got stuck: the same 200 walks with the new slide, twice. Retries while the lab is busy.
cd /Users/adityapatel/Documents/GitHub/gta-amherst/_worktrees; R=review/s12
for v in new1 new2; do
  while :; do tools/lab.sh run s12 stuck-$v 400 -offscreenTour -detail -moveProbe -moveRandom > $R/stuck-$v.log 2>&1; grep -q "still busy with" $R/stuck-$v.log || break; tools/lab.sh wait s12 > /dev/null 2>&1; done
  echo "$v $(date +%T)"; grep -a "move10 random\|random moves\|step cost" labs/s12/out/stuck-$v/game.log | cut -c1-240
done
