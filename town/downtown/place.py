"""Writes out/downtown.json from the map with a fixed seed: town/geo/run.sh py ../downtown/place.py [block ...]"""
import sys, os, glob, importlib, time; D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D, D + '/blocks']
import dt, walks, wear
P = dt.Plan(); t = time.time(); walks.run(P); want = sys.argv[1:]
for f in sorted(glob.glob(D + '/blocks/b*.py')):
    n = os.path.basename(f)[:-3]
    if want and n[:3] not in want and n not in want: continue
    a, b = len(P.items), len(P.bays); m = importlib.import_module(n); P.begin(n); m.build(P); print(f'{n}: {len(P.items) - a} things, {len(P.bays) - b} bays')
import settle, finish
settle.run(P); finish.run(P)
if settle.run(P): finish.run(P); settle.run(P)
wear.run(P); settle.run(P)
# Apply the reviewed drive setbacks after settlement, without rerolling
# the block. Match model, original position and seed before moving a prop.
setbacks = {
    ('oddments', -560.783, 1516.682, 754152): (-561.013, 1516.072),
    ('game/wheeled_bin', -592.642, 1400.96, 256695): (-593.332, 1399.41),
    ('game/wheeled_bin', -591.847, 1400.783, 892361): (-592.537, 1399.233),
    ('game/wheeled_bin', -590.937, 1400.581, 889870): (-591.627, 1399.031),
    ('game/wheeled_bin', -590.149, 1400.405, 422729): (-590.839, 1398.855),
    ('game/bench', -563.765, 1610.623, 991587): (-566.065, 1610.743),
    ('game/planter', -563.919, 1609.244, 29970): (-566.219, 1609.364),
    ('transformer_pad', -564.352, 1599.309, 969977): (-566.102, 1599.399),
}
for item in P.items:
    xy = setbacks.get((*item[:3], item[6]))
    if xy:
        item[1:3] = xy

for l in P.lost: l[0] != 'wear' and print('  not placed:', *l)
P.save(D + '/out/downtown.json'); print(len(P.items), 'things,', len(P.flats), 'flat shapes,', len(P.bays), 'bays,', len(P.doors), 'doors,', len(P.wires), 'wires,', len(P.lost), 'refused,', round(os.path.getsize(D + '/out/downtown.json') / 1e6, 2), 'MB', round(time.time() - t, 1), 's')
