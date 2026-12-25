#!/bin/bash
# release.sh <lab> "<App name>": turn a lab player into a playable app in builds/ and /Applications. Never overwrites.
W=/Users/adityapatel/Documents/GitHub/gta-amherst/_worktrees; B="$W/builds/$2.app"; A="/Applications/$2.app"
[ -e "$B" ] || [ -e "$A" ] && { echo "already exists: $2"; exit 1; }
# A build that covers a hand-made building with a generated one never ships.
"$W/geo/run.sh" py "$W/tools/bespoke_guard.py" "$W/labs/$1/Amherst Bridges.app/Contents/Resources/Data/StreamingAssets/Amherst" || { echo "NOT RELEASED: a hand-made building is covered"; exit 1; }
cp -Rc "$W/labs/$1/Amherst Bridges.app" "$B"; P="$B/Contents/Info.plist"
/usr/libexec/PlistBuddy -c "Set :CFBundleIdentifier local.amherst.homecoming" "$P"
/usr/libexec/PlistBuddy -c "Set :CFBundleName $2" "$P"; /usr/libexec/PlistBuddy -c "Set :CFBundleDisplayName $2" "$P" 2>/dev/null
codesign --force --deep -s - "$B" 2>/dev/null; codesign --verify "$B" && cp -Rc "$B" "$A" && codesign --verify "$A" && echo "released $A"
defaults read local.amherst.homecoming | grep -E 'Resolution (Width|Height)"'
