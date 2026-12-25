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
for l in P.lost: l[0] != 'wear' and print('  not placed:', *l)
P.save(D + '/out/downtown.json'); print(len(P.items), 'things,', len(P.flats), 'flat shapes,', len(P.bays), 'bays,', len(P.doors), 'doors,', len(P.wires), 'wires,', len(P.lost), 'refused,', round(os.path.getsize(D + '/out/downtown.json') / 1e6, 2), 'MB', round(time.time() - t, 1), 's')
