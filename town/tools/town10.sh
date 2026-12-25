#!/bin/bash
# Pack the town with the one-off buildings, put it in the s10town player, take the pictures.  tools/town10.sh [nopack]
W=/Users/adityapatel/Documents/GitHub/gta-amherst/_worktrees; cd $W; mkdir -p review/s10town
while pgrep -f "engine/pack.py" >/dev/null; do sleep 2; done
T=labs/s10town/proj/Assets/StreamingAssets/Amherst/fabrictall.txt
[ "${1:-}" = nopack ] && [ -f $T ] || (cd geo; SHELLS=$W/geo/out/shells7 ./run.sh py engine/pack.py --out $W/labs/s10town/proj/Assets < /dev/null 2>&1 | tail -4 | cut -c1-500)
[ -f $T ] || { echo "PACK FAILED"; exit 1; }
tools/swap.sh s10town || exit 1
go() { local verb=$1 run=$2; shift 2; tools/lab.sh "$verb" s10town "$@" > review/s10town/$run.log 2>&1; local r=$?; while [ $r = 75 ]; do tools/lab.sh wait s10town >> review/s10town/$run.log 2>&1; r=$?; done; echo "$run exit $r, exceptions $(grep -a -c Exception labs/s10town/out/$run/game.log)"; }
[ "${2:-}" = b ] || go shots town-a $W/tools/town10a.csv town-a -detail
go shots town-b $W/tools/town10b.csv town-b -detail
grep -a "fabric cpu" labs/s10town/out/town-?/game.log | tail -4 | cut -c1-240
