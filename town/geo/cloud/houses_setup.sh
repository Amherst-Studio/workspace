#!/bin/bash
# Fetches what engine/compile.py needs besides the repository (the terrain and the walks, 58 MB + a few files) from this
# project's own release files, checks them against their published sha256 and puts them where the tools look.
# Then: export GTA_ASSETS=$PWD/out/tmp/assets      Nothing of this is committed.
set -eu; G=$(cd "$(dirname "$0")/.." && pwd); cd "$G"; d=out/tmp/inputs; mkdir -p $d; repo=amherst-studio/workspace
get() { # release tag, file, sha256
  [ -f "$d/$2" ] && echo "$3  $d/$2" | sha256sum -c --quiet && return
  id=$(gh api "repos/$repo/releases/tags/$1" --jq ".assets[]|select(.name==\"$2\").id")
  gh api -H 'Accept: application/octet-stream' "repos/$repo/releases/assets/$id" > "$d/$2"; echo "$3  $d/$2" | sha256sum -c; }
get town-20261225b town-map.zip 49b2921e1677d74121756a2830464a7ad3098eb475ea8151509ee036f8595200
get assets-brookside-1 unity-world.zip 3c606e661bc0d12398d22b9fb5cb68a6d9b4d487d9e197a2257b813d8d2b6023
a=out/tmp/assets/StreamingAssets/Amherst; mkdir -p $a
unzip -qoj $d/town-map.zip '*ground.bin' -d out
for f in survey grading walks routes aprons; do unzip -qoj $d/unity-world.zip "*StreamingAssets/Amherst/$f.bin" -d $a; done
ls -la out/ground.bin $a; echo "READY: export GTA_ASSETS=$G/out/tmp/assets"
