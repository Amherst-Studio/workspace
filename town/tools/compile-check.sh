#!/bin/bash
# Fast C# compile check for the sandbox Unity project, without opening Unity.
# Reuses the compiler arguments Unity recorded for the player and editor
# assemblies, with the current source list. Safe to run concurrently.
#   tools/compile-check.sh            all errors (runtime + editor scripts)
#   tools/compile-check.sh Foo.cs ... only diagnostics mentioning those files
set -uo pipefail
P=${AMHERST_PROJ:-/Users/adityapatel/Documents/GitHub/gta-amherst/_worktrees/detail-pass}
U=/Applications/Unity/Hub/Editor/6000.7.0f1/Unity.app/Contents/Resources/Scripting/DotNetSdk
cd "$P"
T=$(mktemp -d "${TMPDIR:-/tmp}/amherst-cc.XXXXXX")
trap 'rm -rf "${T:?}"' EXIT
make_rsp() { # $1 source rsp, $2 output dll, rest: find args selecting sources
  local src=$1 out=$2; shift 2
  grep -v -e '^-out:' -e '^-refout:' -e '^"Assets/' -e '^Assets/' "$src" > "$T/args.rsp"
  { echo "-out:\"$out\""; echo "-nologo"; find Assets "$@" -name '*.cs' | sort | sed 's/.*/"&"/'; } >> "$T/args.rsp"
}
make_rsp Library/Bee/artifacts/200b0aP.dag/Assembly-CSharp.rsp "$T/Assembly-CSharp.dll" -not -path '*/Editor/*'
"$U/dotnet" "$U/sdk/10.0.303/Roslyn/bincore/csc.dll" "@$T/args.rsp" > "$T/runtime.txt" 2>&1; rc=$?
cp "$T/runtime.txt" "$T/all.txt"
if [ $rc -eq 0 ]; then
  make_rsp Library/Bee/artifacts/200b0aE.dag/Assembly-CSharp-Editor.rsp "$T/Assembly-CSharp-Editor.dll" -path '*/Editor/*'
  sed -i '' -e "s#-r:\"Library/Bee/artifacts/200b0aE.dag/Assembly-CSharp.ref.dll\"#-r:\"$T/Assembly-CSharp.dll\"#" "$T/args.rsp"
  "$U/dotnet" "$U/sdk/10.0.303/Roslyn/bincore/csc.dll" "@$T/args.rsp" > "$T/editor.txt" 2>&1; rc=$?
  cat "$T/editor.txt" >> "$T/all.txt"
else
  echo "(editor scripts not checked until runtime scripts compile)" >> "$T/all.txt"
fi
errs=$(grep -E ': error ' "$T/all.txt" | sort -u)
if [ $# -gt 0 ]; then
  pat=$(printf '%s|' "$@"); pat=${pat%|}
  mine=$(echo "$errs" | grep -E "($pat)\(" || true)
  echo "errors in your files: $(echo -n "$mine" | grep -c . )   errors overall: $(echo -n "$errs" | grep -c .)"
  [ -n "$mine" ] && echo "$mine" | head -60
  [ -z "$mine" ]; exit $?
fi
echo "errors: $(echo -n "$errs" | grep -c .)"
[ -n "$errs" ] && echo "$errs" | head -80
[ -z "$errs" ] && grep -q 'not checked' "$T/all.txt" && exit 1
[ -z "$errs" ]
