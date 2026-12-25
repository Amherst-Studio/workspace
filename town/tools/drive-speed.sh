#!/bin/bash
# drive-speed.sh <run flag> <lab> [lab ...]: the scripted Eastbank drive in a focused full-size window, paced like real play.
W=/Users/adityapatel/Documents/GitHub/gta-amherst/_worktrees; flag=$1; shift; n=0
for l in "$@"; do
  n=$((n+1)); out=$W/labs/$l/out/drive-$n; mkdir -p "$out"; rm -f "$out"/*
  if ps -Axo comm= | grep '/Contents/MacOS/Amherst$' | grep -qv '/_worktrees/labs/'; then echo "owner is playing, stopped"; exit 75; fi
  open -n -W --env "AMHERST_OUTPUT=$out" "$W/labs/$l/Amherst Bridges.app" --args -amherstTest -force-metal -screen-fullscreen 1 -screen-width 1920 -screen-height 1080 -logFile "$out/game.log" -manualRide $flag -pacedRide &
  o=$!; for t in $(seq 1 110); do kill -0 $o 2>/dev/null || break; sleep 1; done
  kill -0 $o 2>/dev/null && { echo "timed out"; pkill -f "$W/labs/$l/Amherst Bridges.app/Contents/MacOS/"; }
  wait $o
  echo "== $l run $n"; grep -a "Exception:\|trip\|AMHERST window\|AMHERST manual\|fps" "$out/game.log" | cut -c1-420; ls "$out"
done
