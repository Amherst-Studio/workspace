#!/bin/bash
# sprint.sh <lab> <views.csv> <out>: compile check, new lab from the main sandbox, build, take pictures.
W=/Users/adityapatel/Documents/GitHub/gta-amherst/_worktrees; cd "$W" || exit 1
tools/compile-check.sh | tail -1
[ -e "labs/$1" ] && { echo "lab $1 already exists and would be built with its OLD data: use a new name"; exit 1; }
tools/lab.sh new "$1" | tail -1
tools/lab.sh build "$1"; r=$?; while [ $r = 75 ]; do tools/lab.sh wait "$1"; r=$?; done
[ $r = 0 ] || { echo "BUILD FAILED $r"; exit 1; }
echo "$(date +%T) built"
tools/lab.sh shots "$1" "$2" "$3"; r=$?; while [ $r = 75 ]; do tools/lab.sh wait "$1"; r=$?; done
echo "$(date +%T) pictures done ($r)"
