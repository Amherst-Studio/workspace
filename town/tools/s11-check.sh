#!/bin/bash
W=/Users/adityapatel/Documents/GitHub/gta-amherst/_worktrees; cd $W; trap 'rm -f labs/.first' EXIT
again() { local lab=$1 run=$2; shift 2; echo $lab > labs/.first; "$@" > review/s11/$run.log 2>&1; local r=$?; while [ $r = 75 ]; do tools/lab.sh wait $lab >> review/s11/$run.log 2>&1; r=$?; done; echo "== $run exit $r"; }
again s11 swap2 tools/swap.sh s11; tail -1 review/s11/swap2.log
again s11 slides tools/lab.sh run s11 slides 500 -detail -solidProbe -solidSlides
again s11 slides-nolots tools/lab.sh run s11 slides-nolots 500 -detail -solidProbe -solidSlides -nolots10
for r in slides slides-nolots; do echo "-- $r"; grep -a "solid slides site\|diagonal slide" labs/s11/out/$r/game.log | cut -c1-160; grep -a "slide held" labs/s11/out/$r/game.log | sed 's/.*slide held //' | sort > review/s11/$r.held; wc -l < review/s11/$r.held; done
echo "-- held only with the lots"; comm -23 review/s11/slides.held review/s11/slides-nolots.held | head -30; echo "-- by kind"; cut -d' ' -f1 review/s11/slides.held | sort | uniq -c
again s10all perf10b tools/lab.sh shots s10all $W/tools/perf11.csv perf10b -detail -shotHud
again s11 perfb tools/lab.sh shots s11 $W/tools/perf11.csv perfb -detail -shotHud
for p in s10all/out/perf10b s11/out/perfb; do echo "-- $p"; grep -a "timing" labs/$p/game.log | grep -a " p-" | sed -E 's/.*shot (p-[a-z]+) timing frames [0-9]+ (.*) mode.*/\1 \2/'; done
