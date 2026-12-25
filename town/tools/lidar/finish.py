"""Merge the shards into records/roofs.json and count."""
import glob, json, collections
from common import *
allb = [b for b in json.load(open(G + '/records/buildings.json')) if not b['protected'] and b['kind'] in ('house', 'large') and b['area'] >= 40]
res = {}
for f in glob.glob(W + '/fits/*.json'):
    res.update(json.load(open(f)))
out, why = {}, collections.defaultdict(collections.Counter)
tot, got = collections.Counter(), collections.Counter()
for b in allb:
    k = (b['town'], b['kind'])
    tot[k] += 1
    if too_new(b):
        why[k]['built 2015 or later'] += 1
        continue
    r = res.get(b['id'])
    if r is None:
        why[k]['not processed'] += 1
    elif 'skip' in r:
        why[k][r['skip']] += 1
    else:
        out[b['id']] = r
        got[k] += 1
json.dump(out, open(G + '/records/roofs.json', 'w'), separators=(',', ':'))
for k in sorted(tot):
    print(k, f'{got[k]} of {tot[k]}', dict(why[k]))
med = [r['median_error'] for r in out.values()]
print(len(out), 'written; median of median errors', round(float(np.median(med)), 3), '90th', round(float(np.percentile(med, 90)), 3))
print('main kinds', collections.Counter(r['kind'] for r in out.values()))
print('multi part', sum(len(r['parts']) > 1 for r in out.values()), 'chimneys', sum(bool(r['chimney']) for r in out.values()),
      'with dormers', sum(bool(r['dormers']) for r in out.values()), 'no year', sum(1 for b in allb if b['id'] in out and not b.get('year')))
