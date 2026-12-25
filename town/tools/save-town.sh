#!/bin/bash
# Copies the building tools, records and custom models into the Git repository as town/. It never commits or pushes.
R=/Users/adityapatel/Documents/GitHub/gta-amherst; W=$R/_worktrees; T=$R/town; mkdir -p $T/geo/out/landmarks $T/geo/out/kit $T/tools
# Work that arrived through Git and is not in the working folder yet would be deleted by the copy.
for f in $T/geo/landmarks/*.py $T/geo/out/landmarks/*.npz; do [ -f "$f" ] && [ ! -e "$W/${f#$T/}" ] && { echo "STOPPED: ${f#$R/} is not in the working folder. Run tools/load-town.sh first."; exit 1; }; done
X="--exclude=.locks --exclude=__pycache__ --exclude=.DS_Store --exclude=*.log"
rsync -a --delete $X --exclude=/out $W/geo/ $T/geo/ && for d in landmarks kit; do rsync -a --delete --include='*.npz' --exclude='*' $W/geo/out/$d/ $T/geo/out/$d/ || exit 1; done && rsync -a --delete $X $W/tools/ $T/tools/
du -sh $T; git -C $R status --short town | head -20
