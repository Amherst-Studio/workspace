#!/bin/bash
# Fold one lab's source changes into the main sandbox.
#   merge.sh <lab> [--dry]
# New files are copied. Changed files are copied when main still equals the lab's starting copy,
# otherwise merged three ways (main, start, lab); a conflicted file is left untouched and reported.
# Only text sources are merged; anything else the lab changed (build-generated assets) is listed.
set -uo pipefail
W=/Users/adityapatel/Documents/GitHub/gta-amherst/_worktrees
name=${1:?lab}; dry=${2:-}
L=$W/labs/$name; B=$L/base-Assets; S=$L/proj/Assets; M=$W/detail-pass/Assets
[ -d "$S" ] && [ -d "$B" ] || { echo "no lab $name"; exit 2; }
added=0; copied=0; merged=0; conflicts=0; skipped=0
while IFS= read -r rel; do
  case "$rel" in *.meta) continue;; esac
  case "$rel" in
    *.cs|*.shader|*.hlsl|*.cginc|*.compute|*.json|*.csv|*.txt) ;;
    *) echo "skipped (not source): $rel"; skipped=$((skipped+1)); continue;;
  esac
  if [ ! -e "$B/$rel" ]; then
    if [ -e "$M/$rel" ] && ! cmp -s "$S/$rel" "$M/$rel"; then echo "CONFLICT new file already in main: $rel"; conflicts=$((conflicts+1)); continue; fi
    echo "add     $rel"; added=$((added+1))
    [ -z "$dry" ] && { mkdir -p "$(dirname "$M/$rel")"; cp "$S/$rel" "$M/$rel"; [ -f "$S/$rel.meta" ] && [ ! -e "$M/$rel.meta" ] && cp "$S/$rel.meta" "$M/$rel.meta"; }
  elif [ ! -e "$S/$rel" ]; then
    echo "skipped (lab deleted it): $rel"; skipped=$((skipped+1))
  elif cmp -s "$B/$rel" "$M/$rel"; then
    echo "replace $rel"; copied=$((copied+1)); [ -z "$dry" ] && cp "$S/$rel" "$M/$rel"
  else
    tmp=$(mktemp); cp "$M/$rel" "$tmp"
    if git merge-file -q "$tmp" "$B/$rel" "$S/$rel" 2>/dev/null; then
      echo "merge   $rel"; merged=$((merged+1)); [ -z "$dry" ] && cp "$tmp" "$M/$rel"
    else
      echo "CONFLICT $rel (left as it is in main)"; conflicts=$((conflicts+1))
    fi
    rm -f "$tmp"
  fi
done < <( (cd "$S" && find . -type f | sed 's#^\./##' | while IFS= read -r f; do if [ ! -e "$B/$f" ] || ! cmp -s "$B/$f" "$f"; then echo "$f"; fi; done; cd "$B" && find . -type f | sed 's#^\./##' | while IFS= read -r f; do [ -e "$S/$f" ] || echo "$f"; done) | sort -u )
echo "$name: $added added, $copied replaced, $merged merged, $conflicts conflicts, $skipped skipped${dry:+ (dry run)}"
[ $conflicts -eq 0 ]
# A skipped file under Resources that the build does not generate by itself stops the game while loading
# (Sprint 4: CanopyNear.mat). Files that a plain build made in labs/sprint3 are the generated ones.
while IFS= read -r f; do
  rel=${f#"$S"/}
  case "$rel" in *.meta|*.cs|*.shader|*.hlsl|*.cginc|*.compute|*.json|*.csv|*.txt) continue;; esac
  [ -e "$M/$rel" ] || [ -e "$B/$rel" ] || grep -qxF "$rel" "$W/tools/generated-assets.txt" && continue
  base=${rel##*/}; base=${base%.*}
  [ -e "$S/${rel%.*}.shader" ] && continue
  echo "COPY BY HAND (the game may need it): $rel"
done < <(find "$S/Resources" "$S/StreamingAssets" -type f 2>/dev/null)
