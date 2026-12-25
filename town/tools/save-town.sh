#!/bin/bash
# Copies the building tools, records and custom models into the Git repository as town/. It never commits or pushes.
R=/Users/adityapatel/Documents/GitHub/gta-amherst; W=$R/_worktrees; T=$R/town; mkdir -p $T/geo/out/landmarks $T/tools
X="--exclude=.locks --exclude=__pycache__ --exclude=.DS_Store --exclude=*.log"
rsync -a --delete $X --exclude=/out $W/geo/ $T/geo/ && rsync -a --delete --include='*.npz' --exclude='*' $W/geo/out/landmarks/ $T/geo/out/landmarks/ && rsync -a --delete $X $W/tools/ $T/tools/
du -sh $T; git -C $R status --short town | head -5
