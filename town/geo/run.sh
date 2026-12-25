#!/bin/bash
# geo/run.sh blender <script.py> [args]   headless Blender, at most 2 at once, low priority
# geo/run.sh py <script.py> [args]        Python 3.12 with numpy scipy shapely pyproj pyogrio pillow, at most 3 at once
[ "$(uname)" = Linux ] && exec "$(dirname "$0")/cloud/run.sh" "$@"
set -u; G=$(cd "$(dirname "$0")" && pwd); W=$(dirname "$G"); kind=$1; script=$2; shift 2
case $kind in blender) slots=1;; py) slots=3;; *) echo "blender or py" >&2; exit 2;; esac
L=$G/.locks; mkdir -p "$L"; got=
owner() { [ -e "$W/labs/.hold" ] || [ -n "$(ps -Axo pcpu=,comm= | grep '\.app/Contents/MacOS/Amherst$' | grep -v '/_worktrees/labs/' | awk '$1>12')" ]; }
soft="nice -n 10"
# Scripts may run beside the owner's game at the lowest priority; Blender (GPU) waits.
[ $kind = py ] && owner && soft="nice -n 19"
t=0; while [ $kind = blender ] && owner; do [ $((t%60)) -eq 0 ] && echo "owner is playing: waiting ($t s)" >&2; sleep 5; t=$((t+5)); [ $t -ge 500 ] && { echo "NOT STARTED: owner is playing, try again" >&2; exit 75; }; done
while [ -z "$got" ]; do for ((i=1;i<=slots;i++)); do d=$L/$kind.$i
  if mkdir "$d" 2>/dev/null; then echo $$ >"$d/pid"; got=$d; break; fi
  p=$(cat "$d/pid" 2>/dev/null); [ -n "$p" ] && ! kill -0 "$p" 2>/dev/null && rm -f "$d/pid" && rmdir "$d" 2>/dev/null
  # a slot without a pid for a minute was left by a job that died; rmdir only ever takes an empty folder
  [ -z "$p" ] && [ -n "$(find "$d" -maxdepth 0 -mmin +1 2>/dev/null)" ] && rmdir "$d" 2>/dev/null; done
  [ -z "$got" ] && { sleep 1; t=$((t+1)); [ $t -ge 540 ] && { echo "NOT STARTED: no free $kind slot, try again" >&2; exit 75; }; }; done
trap 'rm -f "$got/pid"; rmdir "$got" 2>/dev/null' EXIT
export PYTHONPATH=$G/lib PYTHONDONTWRITEBYTECODE=1
if [ $kind = blender ]; then nice -n 10 /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-use-system-env -noaudio --python-exit-code 1 -t 4 -P "$script" -- "$@" 2>&1 | grep -v -E '^(Blender |Read |Fra:|Saved:| Time:|Info:|$)|quit$'; exit ${PIPESTATUS[0]}
else $soft uv run -q --no-project --python 3.12 --with numpy --with scipy --with shapely --with pyproj --with pyogrio --with pillow python "$script" "$@"; fi
