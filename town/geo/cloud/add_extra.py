"""Build Mac only: give a building that is newer than the town records (an `extra-*` model) a record, so pack.py draws it.
add_extra.py <outline.json> "<name>" <height> [court radius holes come from the outline's circle] ; safe to repeat."""
import json, math, os, sys
from shapely.geometry import Polygon
G = os.path.dirname(os.path.abspath(__file__)) + '/..'; P = G + '/records/buildings.json'
d = json.load(open(sys.argv[1])); R = json.load(open(P)); base = next((r for r in R if r['id'] == d['origin_of']), None) or next(r for r in R if r['id'] == d['model'])
ring = d['outline'][:-1] if d['outline'][0] == d['outline'][-1] else d['outline']
hx = next((r for r in R if r['holes']), None); sign = Polygon(base['ring']).exterior.is_ccw
if Polygon(ring).exterior.is_ccw != sign: ring = ring[::-1]
c = d.get('circle'); holes = []
if c: holes = [[[round(c['centre'][0] + c['court'] * math.cos(a * math.pi / 16), 2), round(c['centre'][1] + c['court'] * math.sin(a * math.pi / 16), 2)] for a in range(32)]]
new = {**base, 'id': d['model'], 'ring': ring, 'holes': holes, 'area': round(Polygon(ring, holes).area, 1), 'height': float(sys.argv[3]), 'name': sys.argv[2], 'front': 0, 'decks': [], 'porches': [], 'stairs': [], 'game': [], 'protected': None, 'use': None}
# buildings that were torn down for this one: their records go, and the older stand-ins they hid stay hidden through the new record
gone = set(d.get('gone', [])); bad = [r['id'] for r in R if r['id'] in gone and r['protected']]
assert not bad, f'hand-made buildings are never removed: {bad}'
prev = next((r for r in R if r['id'] == d['model']), None)
new['game'] = (prev or {}).get('game', []) + [p for r in R if r['id'] in gone for p in r['game']]
R = [r for r in R if r['id'] not in gone]
g = lambda r: Polygon([(r['origin'][0] + a, r['origin'][1] - b) for a, b in r['ring']]).buffer(0)
for r in R:
    if r['id'] != d['model'] and math.dist(r['origin'], new['origin']) < 260:
        o = g(r).intersection(g(new)).area
        if o > .5: print('OVERLAPS', r['id'], r['name'], round(o, 1), 'm2', 'PROTECTED' if r['protected'] else '')
R = [r for r in R if r['id'] != d['model']] + [new]
tmp = P + '.new'; json.dump(R, open(tmp, 'w'), separators=(',', ':')); os.replace(tmp, P)
print('added', new['id'], new['area'], 'm2; holes example in records:', hx and (hx['id'], len(hx['holes']), type(hx['holes'][0][0]).__name__))
