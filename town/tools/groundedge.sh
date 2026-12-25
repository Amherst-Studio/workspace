#!/bin/bash
# Usage: tools/groundedge.sh <Assets folder> [fabric.bin] [flights.csv]
# Rebuilds groundedge.bin (ground mend and front paths, GroundEdge.cs) and edgefix.bin (edgefix.py). Takes about
# one minute. Run after ground.bin, fabric.bin, fabrickit.bin, paint.bin or routes.bin change. Unity's compiler only.
set -euo pipefail
U=/Applications/Unity/Hub/Editor/6000.7.0f1/Unity.app/Contents/Resources/Scripting/DotNetSdk
here=$(cd "$(dirname "$0")" && pwd)
T=$(mktemp -d "${TMPDIR:-/tmp}/groundedge.XXXXXX"); trap 'rm -rf "${T:?}"' EXIT
ref=$(ls -d "$U"/shared/Microsoft.NETCore.App/*/ | tail -1)
ver=$(basename "$ref")
refs=(); for d in "$ref"System.*.dll; do case "$d" in *Native*) ;; *) refs+=("-r:$d");; esac; done
"$U/dotnet" "$U"/sdk/*/Roslyn/bincore/csc.dll -nologo -optimize -langversion:latest -nostdlib "${refs[@]}" -r:"$ref"mscorlib.dll -out:"$T/g.dll" "$here/GroundEdge.cs"
printf '{"runtimeOptions":{"tfm":"net%s","framework":{"name":"Microsoft.NETCore.App","version":"%s"}}}' "${ver%.*}" "$ver" > "$T/g.runtimeconfig.json"
"$U/dotnet" "$T/g.dll" "$@"
python3 -I "$here/edgefix.py" "$1"
