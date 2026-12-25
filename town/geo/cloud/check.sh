#!/bin/bash
# Is this machine ready to model buildings? Prints READY or what is missing.
G=$(cd "$(dirname "$0")/.." && pwd); cd "$G"; bad=0
command -v uv >/dev/null || { echo "MISSING uv"; bad=1; }
command -v "${BLENDER:-blender}" >/dev/null || { echo "MISSING blender: add it to the environment's setup script (see town/CLOUD.md)"; bad=1; }
[ $bad = 0 ] || exit 1
cloud/run.sh py lib/landmark.py landmarks/old_campus_boyden.py || { echo "MODEL TEST FAILED"; exit 1; }
for i in toa-10805 toa-3578 toa-10781 toa-10766 toa-9464; do cloud/run.sh py lib/scan.py $i || exit 1; done
cloud/run.sh blender lib/preview.py out/shots/ready.png --view three --size 600x400 out/landmarks/toa-10598.npz; [ -s out/shots/ready.png ] || { echo "PICTURE TEST FAILED"; exit 1; }
echo READY
