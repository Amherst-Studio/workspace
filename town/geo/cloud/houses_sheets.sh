#!/bin/bash
# Pictures of compiled houses: cloud/houses_sheets.sh <shells dir> <pictures dir> <ids or tune|check ...>   (4 Blenders at once)
# VIEWS=street,three SIZE=480x320 may be set. Then: ./run.sh py cloud/houses.py sheet out.jpg <before> <after|-> ids
set -u; G=$(cd "$(dirname "$0")/.." && pwd); cd "$G"; [ -d out/tmp/assets ] && export GTA_ASSETS=${GTA_ASSETS:-$G/out/tmp/assets}; shells=$1; out=$2; shift 2
ids=($(python3 -c "import json,sys;s=json.load(open('cloud/houses_samples.json'));print(*[i for a in sys.argv[1:] for i in (s['scan'] if a=='scan' else [i for v in s[a].values() for i in v] if a in s else [a])])" "$@"))
m=out/tmp/merged/$(basename "$out"); ./run.sh py cloud/houses.py merge "$shells" "$m" "${ids[@]}" || exit 1
n=${JOBS:-4}; for ((k=0;k<n;k++)); do part=(); for ((i=k;i<${#ids[@]};i+=n)); do part+=("${ids[i]}"); done
  [ ${#part[@]} -gt 0 ] && ./run.sh blender cloud/houses_render.py "$m" "$out" --views "${VIEWS:-street,three}" --size "${SIZE:-480x320}" "${part[@]}" & done; wait
