"""Hadley's scanned ridge heights into records/buildings.json.   ./run.sh py engine/apply_heights.py [--write]
Only records that are Hadley's, not hand-made, without a model of their own, marked A in hadley-heights.json, without a
surveyed height, and without a measured roof in roofs.json (that one already carries its ridge). Without --write it only counts."""
import json, os, sys
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/records/'
load = lambda f: json.load(open(G + f))
recs, H, S, F = load('buildings.json'), load('hadley-heights.json'), load('hadley-heights-skip.json'), load('roofs.json')
skip = set(S['protected']) | set(S['own_model'])
ids = []
for r in recs:
    h = H.get(r['id'])
    if r['town'] != 'hadley' or r['protected'] or r['id'] in skip or r['id'] in F or r['height'] or not h or h['q'] != 'A':
        continue
    r['height'] = h['ridge']
    ids.append(r['id'])
print(len(ids), 'records take a scanned height')
if '--ids' in sys.argv:
    print(*ids, sep='\n')
if '--write' in sys.argv:
    raw = open(G + 'buildings.json').read()
    a, b = raw.find('\n') > 0, raw.endswith('\n')
    json.dump(recs, open(G + 'buildings.json.new', 'w'), separators=(',', ':') if '": ' not in raw[:300] else None, ensure_ascii='\\u' in raw)
    print('written beside it: buildings.json.new; lines before', raw.count('\n'))
