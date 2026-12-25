#!/bin/bash
# One full playthrough on the Sprint 14 player, then install it as a preview. The long tests come after.
. "$(dirname "$0")/places.sh"; cd "$W"; g=labs/s14/out/default/game.log; NAME="Amherst Sprint 14 Preview"
echo s14 > labs/.first
while pgrep -f tools/s14-round.sh > /dev/null; do sleep 1; done; echo "pictures done $(date +%T)"
tools/lab.sh run s14 default 900 -offscreenTour -detail > review/s14/default.log 2>&1
while grep -q "NOT FINISHED YET" review/s14/default.log; do tools/lab.sh wait s14 > review/s14/default.log 2>&1; done
grep -a "AMHERST passed\|AMHERST failed\|AMHERST sample" $g | cut -c1-130; echo "exceptions $(grep -a -c Exception $g)"
grep -aq "AMHERST passed driving" $g && ! grep -aq "Exception\|AMHERST failed" $g || { echo "NOT RELEASED: playthrough"; exit 1; }
tools/release.sh s14 "$NAME" 2>&1 | tail -3; ls -d "/Applications/$NAME.app"; date +%T
