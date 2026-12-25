#!/bin/sh
# Everything of the lake in the right order; run from town/geo:   sh ../lake/rebuild.sh        (about 6 minutes; the first two lines need the public raw data, fetch.py)
# After a change of the one line in out/friend.json only:         sh ../lake/rebuild.sh friend (half a minute, no raw data)
set -e
if [ "$1" != friend ]; then
./run.sh py ../lake/ground.py; ./run.sh py ../lake/records.py; ./run.sh py ../lake/one_offs.py houses/park.py houses/dam.py
./run.sh py ../lake/build.py; ./run.sh py ../lake/houses.py; ./run.sh py ../lake/cover.py
fi
./run.sh py ../lake/place.py; ./run.sh py ../lake/one_offs.py houses/shore_grey.py houses/shore_pink.py houses/shore_cream.py; ./run.sh py ../lake/check.py
