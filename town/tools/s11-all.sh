#!/bin/bash
W=/Users/adityapatel/Documents/GitHub/gta-amherst/_worktrees; cd $W; mkdir -p review/s11 review/s10all
SWAP_BASE="$W/labs/s10all/Amherst Bridges.app" tools/s10-final.sh s11 swap
echo s11 > labs/.first; trap 'rm -f labs/.first' EXIT
perf() { local lab=$1 run=$2; shift 2; echo $lab > labs/.first; tools/lab.sh shots $lab $W/tools/perf11.csv $run -detail -shotHud "$@" > review/s11/$run.log 2>&1; local r=$?; while [ $r = 75 ]; do tools/lab.sh wait $lab >> review/s11/$run.log 2>&1; r=$?; done; echo "== $run exit $r"; grep -a "AMHERST shot" labs/$lab/out/$run/game.log | grep -a "p-" | cut -c1-230; }
perf s11 perf; perf s11 perf-nolots -nolots10; perf s10all perf10
node /private/tmp/claude-501/s/715817039994/scratchpad/sheet.mjs /private/tmp/claude-501/s/715817039994/scratchpad/perf.jpg 2 labs/s11/out/perf/p-*.png < /dev/null
