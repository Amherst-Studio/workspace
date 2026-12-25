#!/bin/bash
# town/downtown/shots.sh [view ...]   prepares and draws the eye-height pictures (two at a time) into out/shots
D=$(cd "$(dirname "$0")" && pwd); cd "$D/../geo"; V=("$@"); [ $# -eq 0 ] && V=($(python3 -c "import json;print(*json.load(open('$D/views.json')))"))
./run.sh py ../downtown/view.py "${V[@]}" || exit 1
printf '%s\n' "${V[@]}" | xargs -P 2 -I{} ./run.sh blender ../downtown/render.py {} --samples ${SAMPLES:-28} --size ${SIZE:-1300x780}
