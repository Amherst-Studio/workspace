#!/bin/bash
# Pictures with render3.py, several at once. usage: flora/src/shots3.sh OUT3 PICDIR N job [job ...]   (N at once)
# FLORA_ENGINE=eevee takes the slow, exact engine and needs xvfb-run when there is no display.
S=$(cd "$(dirname "$0")" && pwd); O=$(realpath "$1"); mkdir -p "$2"; P=$(realpath "$2"); N=$3; shift 3
one() { if [ "${FLORA_ENGINE:-}" = eevee ] && [ -z "${DISPLAY:-}" ] && [ "$(uname)" = Linux ]; then LIBGL_ALWAYS_SOFTWARE=1 xvfb-run -a "$S/../../geo/run.sh" blender "$S/render3.py" "$1" "$2" "$3"; else "$S/../../geo/run.sh" blender "$S/render3.py" "$1" "$2" "$3"; fi || echo "FAILED $3"; }
export -f one; export S; printf '%s\n' "$@" | xargs -P "$N" -I{} bash -c 'one "$0" "$1" "$2"' "$O" "$P" {}
