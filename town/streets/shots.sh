#!/bin/bash
# town/streets/shots.sh [place ...]   prepares and draws the before and after pictures (two at a time) into out/shots
D=$(cd "$(dirname "$0")" && pwd); cd "$D/../geo"; V=("$@"); [ $# -eq 0 ] && V=($(python3 -c "import json;print(*json.load(open('$D/views.json')))"))
./run.sh py ../streets/view.py "${V[@]}" || exit 1
for v in "${V[@]}"; do echo "${v}_before"; echo "${v}_after"; done | xargs -P 2 -I{} ./run.sh blender ../streets/render.py {} --samples ${SAMPLES:-28} --size ${SIZE:-1300x780}
