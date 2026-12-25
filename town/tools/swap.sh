#!/bin/bash
# tools/swap.sh <lab>: put this lab's current C# into a finished player in about a minute, instead of a 20-minute Unity build.
# Works for code and for StreamingAssets files: any other new or changed shader, texture, resource, scene or project setting still needs lab.sh build.
set -uo pipefail
W=/Users/adityapatel/Documents/GitHub/gta-amherst/_worktrees; name=${1:?lab}; L=$W/labs/$name; P=$L/proj; APP="$L/Amherst Bridges.app"; BASE="${SWAP_BASE:-$W/labs/s9b/Amherst Bridges.app}"
U=/Applications/Unity/Hub/Editor/6000.7.0f1/Unity.app/Contents/Resources/Scripting/DotNetSdk
[ -d "$P/Assets" ] || { echo "no lab $name"; exit 2; }
pgrep -f "$L/Amherst Bridges.app/Contents/MacOS/" >/dev/null && { echo "this lab's player is running: wait for it to end"; exit 75; }
# Everything that is not code must be what the player already contains.
since="$L/base-Assets"; [ -f "$L/player.stamp" ] && since="$L/player.stamp"
if [ -d "$APP" ] && [ ! -f "$L/swapped" ] && [ -f "$L/build.log" ]; then since="$L/build.log"; fi
other=$(find "$P/Assets" "$P/ProjectSettings" "$P/Packages" -type f -newer "$since" ! -name '*.cs' ! -name '*.meta' ! -name '.DS_Store' ! -path '*/Assets/StreamingAssets/*' ! -path '*/Assets/Editor/*' 2>/dev/null | head -20)
[ -n "$other" ] && { echo "NOT SWAPPED: these are not code, so this lab needs lab.sh build once:"; echo "$other"; exit 3; }
if [ ! -d "$APP" ]; then /bin/cp -c -R "$BASE" "$APP" || exit 1; touch "$L/swapped"; fi
T=$(mktemp -d "${TMPDIR:-/tmp}/amherst-swap.XXXXXX"); trap 'rm -rf "${T:?}"' EXIT
cd "$P" || exit 1
grep -v -e '^-out:' -e '^-refout:' -e '^"Assets/' -e '^Assets/' Library/Bee/artifacts/200b0aP.dag/Assembly-CSharp.rsp > "$T/args.rsp"
{ echo "-out:\"$T/Assembly-CSharp.dll\""; echo -nologo; find Assets -not -path '*/Editor/*' -name '*.cs' | sort | sed 's/.*/"&"/'; } >> "$T/args.rsp"
nice -n 5 "$U/dotnet" "$U/sdk/10.0.303/Roslyn/bincore/csc.dll" "@$T/args.rsp" > "$T/out.txt" 2>&1 || { echo "NOT SWAPPED: does not compile"; grep ': error ' "$T/out.txt" | sort -u | head -40; exit 1; }
# Unity's own trimming step, with the command it recorded, so the system files match the code.
mkdir -p "$T/in" "$T/managed"; /bin/cp -c Library/Bee/PlayerScriptAssemblies/* "$T/in/" && /bin/cp -f "$T/Assembly-CSharp.dll" "$T/in/Assembly-CSharp.dll" || exit 1
python3 -I "$W/tools/swap_link.py" "$P" "$T/in" "$T/managed" > "$T/link.txt" 2>&1 || { echo "NOT SWAPPED: trimming failed"; tail -15 "$T/link.txt" | cut -c1-300; exit 1; }
rsync -a --exclude "*.meta" --exclude .DS_Store "$P/Assets/StreamingAssets/" "$APP/Contents/Resources/Data/StreamingAssets/" || exit 1   # plain data files are copied as they are
M="$APP/Contents/Resources/Data/Managed"; [ -f "$T/managed/Assembly-CSharp.dll" ] && [ -f "$T/managed/mscorlib.dll" ] || { echo "NOT SWAPPED: trimmed files are missing"; exit 1; }
/bin/cp -f "$T/managed/"*.dll "$M/" || exit 1
/usr/libexec/PlistBuddy -c "Set :CFBundleIdentifier local.amherst.lab" "$APP/Contents/Info.plist"
codesign --force --deep -s - "$APP" >/dev/null 2>&1 || { echo "could not sign the player"; exit 1; }
echo "swapped: $APP now runs this lab's code ($(stat -f '%z bytes, %Sm' "$APP/Contents/Resources/Data/Managed/Assembly-CSharp.dll"))"
