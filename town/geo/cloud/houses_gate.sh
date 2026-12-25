#!/bin/bash
# The limits of HOUSES.md in one go, against a frozen compile made before the change:
#   cloud/houses_gate.sh <shells before> <shells after>        compiles the tune and scan samples into <after> first
# Both engine tests, lib/check.py, triangles near and far, and the match with the scan house by house.
set -u; G=$(cd "$(dirname "$0")/.." && pwd); cd "$G"; [ -d out/tmp/assets ] && export GTA_ASSETS=${GTA_ASSETS:-$G/out/tmp/assets}; b=$1; a=$2; t=$(mktemp -d); mkdir -p "$a"
ids=($(python3 -c "import json;s=json.load(open('cloud/houses_samples.json'));print(*dict.fromkeys(s['scan']+[i for v in s['tune'].values() for i in v]))"))
for k in 0 1 2 3; do p=(); for ((i=k;i<${#ids[@]};i+=4)); do p+=("${ids[i]}"); done; ./run.sh py engine/compile.py "${p[@]}" --out "$a" -q > "$t/c$k" 2>&1 & done; wait
grep -h shells "$t"/c?; grep -h "^FAILED" "$t"/c? | head
./run.sh py engine/test_roofs.py > "$t/roofs" 2>&1 & ./run.sh py engine/test_walls.py > "$t/walls" 2>&1 &
./run.sh py lib/check.py $(printf "$a/%s.npz " "${ids[@]}") > "$t/check" 2>&1 &
./run.sh py cloud/houses.py limits "$b" "$a" "${ids[@]}" > "$t/limits" 2>&1 & wait
tail -2 "$t/roofs"; tail -2 "$t/walls"; grep -c 'note:' "$t/check"; grep FAIL "$t/check" | head; tail -1 "$t/check"; cat "$t/limits"
