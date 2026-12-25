#!/bin/bash
# After a cloud branch is merged into main and pulled: copies the new building scripts, then rebuilds nothing. Lists what it did.
R=/Users/adityapatel/Documents/GitHub/gta-amherst; G=$R/_worktrees/geo; T=$R/town/geo; n=0
for f in $T/landmarks/cloud_*.py; do [ -f "$f" ] || continue; d=$G/landmarks/$(basename $f); cmp -s $f $d || { cp $f $d; echo "script $(basename $f)"; n=$((n+1)); }; done
for f in $T/out/landmarks/*.npz; do d=$G/out/landmarks/$(basename $f); [ -e $d ] || { cp $f $d; echo "model $(basename $f)"; n=$((n+1)); }; done
echo "$n copied. Check them against the scan before packing."
