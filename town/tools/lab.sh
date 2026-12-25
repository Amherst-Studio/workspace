#!/bin/bash
# A private lab per engineer: its own copy of the Unity project, its own player build, its own test runs.
#   lab.sh new   <lab>                         make the lab (copy of the current main sandbox); safe to repeat
#   lab.sh check <lab> [File.cs ...]           fast compile check (25 s). With files: only errors in those files
#   lab.sh build <lab>                         build the lab's player (1-4 min, queued: one build at a time)
#   lab.sh shots <lab> <shots.csv> [run] [player flags ...]
#                                              run the built player through the shot list and print the result:
#                                              AMHERST log lines, errors, PNG paths (full size and 960 px copies)
#   lab.sh run   <lab> <run> <seconds> [player flags ...]
#                                              run the built player with your own test flags (-amherstTest is added),
#                                              killed after <seconds> if it has not quit; prints AMHERST lines and errors
#   lab.sh wait  <lab>                         keep waiting for a build, shots or run that has not finished yet
#   lab.sh diff  <lab>                         files you added or changed, against the copy the lab started from
# Paths: project <lab>/proj, pristine copy <lab>/base-Assets, runs <lab>/out/<run>/ (game.log, *.png, small/*.png)
# THE OWNER'S GAME COMES FIRST. While the owner has the game open (any Amherst player outside labs/), builds are
# frozen, test games are closed and rerun from the start afterwards, and compile checks use the low-power cores.
# To hold everything by hand: touch labs/.hold   To let it go on: rm labs/.hold
set -uo pipefail
W=/Users/adityapatel/Documents/GitHub/gta-amherst/_worktrees
MAIN=$W/detail-pass
UNITY=/Applications/Unity/Hub/Editor/6000.7.0f1/Unity.app/Contents/MacOS/Unity
cmd=${1:?command}; name=${2:?lab name}; shift 2
[[ "$name" =~ ^[a-z0-9-]+$ ]] || { echo "lab name: lower-case letters, digits, dashes"; exit 2; }
L=$W/labs/$name; P=$L/proj; APP="$L/Amherst Bridges.app"; LOCKS=$W/labs/.locks
mkdir -p "$LOCKS"
held=; tree=
# Playing means the game is open AND busy: left open behind other windows it idles near 0% and nothing waits for it.
playing() { [ -e "$W/labs/.hold" ] || [ -n "$(ps -Axo pcpu=,comm= | grep '\.app/Contents/MacOS/Amherst$' | grep -v '/_worktrees/labs/' | awk '$1>12')" ]; }
yield_to_owner() { # returns when the owner has not been playing for 20 s
  playing || return 0
  echo "PAUSED $(date +%H:%M:%S): the owner is playing"
  local quiet=0
  while [ $quiet -lt 20 ]; do sleep 5; if playing; then quiet=0; else quiet=$((quiet+5)); fi; done
  echo "RESUMED $(date +%H:%M:%S)"
}
family() { local c; echo "$1"; for c in $(pgrep -P "$1"); do family "$c"; done; }
signal_tree() { local pid; for pid in $(family "$1"); do kill -"$2" "$pid" 2>/dev/null; done; }
acquire() { # $1 kind, $2 slots: wait for a free slot; stale slots of dead holders are reclaimed
  local kind=$1 slots=$2 i pid waited=0
  while :; do
    # labs/.first names the lab whose release is being tested: it goes before the others.
    if [ "$kind" = heavy ] && [ -f "$W/labs/.first" ] && [ "$(cat "$W/labs/.first")" != "$name" ]; then
      [ $((waited%60)) -eq 0 ] && echo "waiting: $(cat "$W/labs/.first") is being tested for release ($waited s)" >&2
      sleep 5; waited=$((waited+5)); continue
    fi
    for ((i=1;i<=slots;i++)); do
      if mkdir "$LOCKS/$kind.$i" 2>/dev/null; then echo $$ > "$LOCKS/$kind.$i/pid"; held="$LOCKS/$kind.$i"; return; fi
      pid=$(cat "$LOCKS/$kind.$i/pid" 2>/dev/null || true)
      if [ -n "$pid" ] && ! kill -0 "$pid" 2>/dev/null; then rm -f "$LOCKS/$kind.$i/pid"; rmdir "$LOCKS/$kind.$i" 2>/dev/null; fi
    done
    [ $((waited%60)) -eq 0 ] && echo "waiting for a free $kind slot ($waited s)" >&2
    sleep 5; waited=$((waited+5))
  done
}
release() { [ -n "$held" ] && { rm -f "$held/pid"; rmdir "$held" 2>/dev/null; held=; }; }
finish() { [ -n "$tree" ] && { signal_tree "$tree" CONT; signal_tree "$tree" TERM; }; release; }
trap finish EXIT
trap 'exit 143' TERM INT HUP
need_lab() { [ -d "$P/Assets" ] || { echo "no lab $name: run lab.sh new $name"; exit 2; }; }
compile() {
  local soft="nice -n 10" rc
  acquire check 1; playing && soft="taskpolicy -b"
  AMHERST_PROJ=$P $soft "$W/tools/compile-check.sh" "$@"; rc=$?
  release; return $rc
}
follow() { # wait for this lab's job, at most 9 min per call, then print what it printed
  local t=0
  while [ ! -f "$L/job.exit" ]; do
    if ! kill -0 "$(cat "$L/job.pid" 2>/dev/null)" 2>/dev/null; then sleep 1; [ -f "$L/job.exit" ] || echo 1 > "$L/job.exit"; break; fi
    if [ $t -ge 540 ]; then
      echo "NOT FINISHED YET: $(cat "$L/job.name"). Last lines:"; tail -3 "$L/job.txt"
      echo "Nothing is wrong. Use the time to review your code, then run: lab.sh wait $name"; exit 75
    fi
    sleep 2; t=$((t+2))
  done
  cat "$L/job.txt"; exit "$(cat "$L/job.exit")"
}
start_job() { # run this same command detached, so a tool time limit cannot cut it short
  if [ -f "$L/job.pid" ] && [ ! -f "$L/job.exit" ] && kill -0 "$(cat "$L/job.pid")" 2>/dev/null; then
    echo "this lab is still busy with: $(cat "$L/job.name"). Run: lab.sh wait $name"; exit 75
  fi
  rm -f "$L/job.exit" "$L/job.pid"; echo "$*" > "$L/job.name"
  AMHERST_JOB=1 perl -e 'use POSIX; POSIX::setsid(); exec @ARGV' /bin/bash -c '"$@" >"$0/job.txt" 2>&1; echo $? >"$0/job.exit"' "$L" "$W/tools/lab.sh" "$@" </dev/null >/dev/null 2>&1 &
  echo $! > "$L/job.pid"; sleep 1; follow
}
play() { # $1 run name, $2 timeout s, rest: open --env pairs then -- then player args
  local run=$1 limit=$2; shift 2
  local envs=() args=() seen=0 out="$L/out/$run" a
  for a in "$@"; do if [ "$a" = -- ] && [ $seen = 0 ]; then seen=1; elif [ $seen = 0 ]; then envs+=(--env "$a"); else args+=("$a"); fi; done
  [ -d "$APP" ] || { echo "no player yet: run lab.sh build $name"; exit 2; }
  acquire heavy 1
  local opener t cut
  while :; do
  yield_to_owner
  rm -rf "${out:?}"; mkdir -p "$out"; cut=0
  open -g -n -W --env "AMHERST_OUTPUT=$out" ${envs[@]+"${envs[@]}"} "$APP" --args -amherstTest -force-metal -screen-fullscreen 0 -logFile "$out/game.log" ${args[@]+"${args[@]}"} >"$out/terminal.log" 2>&1 &
  opener=$!; t=0
  while kill -0 $opener 2>/dev/null; do
    sleep 2; t=$((t+2))
    if playing; then cut=1; pkill -9 -f "$APP/Contents/MacOS/"; break; fi
    if [ $t -ge "$limit" ]; then echo "TIMED OUT after $limit s: player killed (a hang, or a test that never quits)"; pkill -f "$APP/Contents/MacOS/" ; sleep 2; pkill -9 -f "$APP/Contents/MacOS/"; break; fi
  done
  wait $opener 2>/dev/null
  [ $cut = 1 ] || break
  echo "test game closed because the owner started playing; it will rerun from the start"
  done
  release
  echo "== run $run, $t s, log $out/game.log"
  [ -f "$out/game.log" ] || { echo "no game.log was written: the player did not start"; cat "$out/terminal.log"; return 1; }
  echo "== AMHERST lines"; grep -a '^AMHERST' "$out/game.log" | cut -c1-400 | head -150
  echo "== errors and exceptions (first 30 distinct)"
  grep -a -E 'Exception|AMHERST failed|AMHERST [a-zA-Z]+ disabled|Shader error|^ERROR: Shader|NullReference|IndexOutOfRange|was not found|Material doesn.t have|missing shader|Hidden/InternalErrorShader' "$out/game.log" | sort | uniq -c | sort -rn | cut -c1-300 | head -30
  if ls "$out"/*.png >/dev/null 2>&1; then
    mkdir -p "$out/small"
    for f in "$out"/*.png; do sips -Z 960 "$f" --out "$out/small/$(basename "$f")" >/dev/null 2>&1; done
    echo "== pictures (look at the small ones first)"; ls "$out"/small/*.png
  fi
}
case "$cmd" in build|shots|run) if [ -z "${AMHERST_JOB:-}" ]; then need_lab; start_job "$cmd" "$name" "$@"; fi ;; esac
case "$cmd" in
  wait) need_lab; [ -f "$L/job.name" ] || { echo "no job to wait for"; exit 2; }; follow ;;
  new)
    if [ -d "$P/Assets" ]; then echo "lab $name already exists at $L (kept as it is)"; exit 0; fi
    mkdir -p "$P"
    for d in Assets Packages ProjectSettings Library; do /bin/cp -c -R "$MAIN/$d" "$P/$d" || exit 1; done
    /bin/cp -c -R "$MAIN/Assets" "$L/base-Assets" || exit 1
    echo "lab ready: project $P" ;;
  check) need_lab; compile "$@"; exit $? ;;
  build)
    need_lab
    compile >"$L/check.txt" 2>&1 || { echo "not building: the lab does not compile"; cat "$L/check.txt"; exit 1; }
    # One Unity build OR one test game: together they push 16 GB into swap and both crawl.
    acquire heavy 1; yield_to_owner
    worked=0; log="$L/build.log"; rm -f "$log"
    AMHERST_PREVIEW=bridges "$UNITY" -batchmode -quit -projectPath "$P" -buildTarget OSXUniversal -executeMethod BuildAmherst.Mac -logFile "$log" >/dev/null 2>&1 &
    upid=$!; tree=$upid
    while kill -0 $upid 2>/dev/null; do
      sleep 2; worked=$((worked+2))
      if playing; then signal_tree $upid STOP; sleep 1; signal_tree $upid STOP; yield_to_owner; signal_tree $upid CONT; fi
      if [ $worked -gt 1500 ]; then echo "build killed after 25 min of work"; signal_tree $upid TERM; fi
    done
    wait $upid; rc=$?; tree=
    release
    # Lab players get their own app identity so test runs never touch the owner's save or window settings.
    if [ $rc = 0 ] && [ -d "$APP" ]; then
      /usr/libexec/PlistBuddy -c "Set :CFBundleIdentifier local.amherst.lab" "$APP/Contents/Info.plist" && codesign --force --deep -s - "$APP" >/dev/null 2>&1 || { echo "could not give the lab player its own identity"; rc=1; }
    fi
    echo "== build finished after $worked s of work, exit $rc, log $log"
    grep -a 'AMHERST' "$log" | cut -c1-300 | tail -8
    grep -a -E 'error CS[0-9]+|Shader error|^ERROR: Shader|AMHERST build extras failed|Build Finished, Result: Failure|Exception:' "$log" | sort -u | cut -c1-300 | head -40
    if [ $rc -eq 0 ] && [ -d "$APP" ]; then echo "player: $APP"; else echo "BUILD FAILED"; exit 1; fi ;;
  shots)
    need_lab
    csv=${1:?shots.csv}; shift; run=shots
    if [ $# -gt 0 ] && [[ "$1" != -* ]]; then run=$1; shift; fi
    [ -f "$csv" ] || { echo "no such file: $csv"; exit 2; }
    # A fresh app may be held by macOS when it opens a list inside Documents: hand it a copy in the temp folder.
    tmp=$(mktemp -d "${TMPDIR:-/tmp}/amherst-shots.XXXXXX"); cp "$csv" "$tmp/shots.csv"
    rows=$(grep -v -e '^#' -e '^name,' -e '^[[:space:]]*$' "$csv" | wc -l | tr -d ' ')
    size=(-screen-width 640 -screen-height 360)
    for a in "$@"; do [ "$a" = -shotHud ] && size=(-screen-width 1920 -screen-height 1080); done
    play "$run" $((120+40*rows)) "AMHERST_SHOTS=$tmp/shots.csv" -- -shotTour "${size[@]}" "$@"
    rm -rf "${tmp:?}" ;;
  run)
    need_lab
    run=${1:?run name}; limit=${2:?seconds}; shift 2
    play "$run" "$limit" -- -screen-width 640 -screen-height 360 "$@" ;;
  diff)
    need_lab
    diff -rq "$L/base-Assets" "$P/Assets" | grep -v '\.meta' | sed -e "s#$L/base-Assets#base#g" -e "s#$P/Assets#lab#g" ;;
  *) echo "unknown command $cmd"; exit 2 ;;
esac
