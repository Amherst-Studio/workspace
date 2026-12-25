#!/bin/sh
# tune.py for all four-wheelers at once, each in its own folder, then the results into specs.json
S=$(mktemp -d); for n in hatchback sedan suv pickup van taxi police ambulance fireengine townbus schoolbus wagon muscle; do mkdir -p $S/$n/physics; cp *.py $S/$n/physics/; (cd $S/$n/physics && python3 tune.py $n) & done; wait
python3 tune.py coupe roadster; python3 tune2.py
python3 - $S <<'P'
import json,sys,glob
p='../specs.json';J=json.load(open(p))
for f in glob.glob(sys.argv[1]+'/*/specs.json'):
    for n,v in json.load(open(f))['vehicles'].items():J['vehicles'].setdefault(n,{})['physics']=v['physics']
json.dump(J,open(p,'w'),indent=1);open(p,'a').write('\n')
P
rm -r "$S"
