"""Writes lake.json: shores, docks, brooks, frogs and loons of Lake Wyola. python3 src/make_lake.py [folder with lake.json and land.json]

Shore, docks, brooks and the dam are read from town/lake/out. Where frogs sit and how often a loon calls is written below.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.join(HERE, '..')
FROM = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HOME, '..', 'lake', 'out')


def pairs(p):
    return list(zip(p[::2], p[1::2]))


def thin(p, off):
    """Leaves out what lies closer than off to the line without it (Douglas and Peucker)."""
    keep, todo = {0, len(p) - 1}, [(0, len(p) - 1)]
    while todo:
        a, b = todo.pop()
        if b - a < 2:
            continue
        (ax, ay), (bx, by) = p[a], p[b]
        n = math.hypot(bx - ax, by - ay)
        d = [abs((x - ax) * (by - ay) - (y - ay) * (bx - ax)) / n if n > .01 else math.hypot(x - ax, y - ay) for x, y in p[a + 1:b]]
        m = max(range(len(d)), key=d.__getitem__)
        if d[m] > off:
            keep.add(a + 1 + m)
            todo += [(a, a + 1 + m), (a + 1 + m, b)]
    return [p[i] for i in sorted(keep)]


def flat(p):
    return [round(v, 1) for q in p for v in q]


def main():
    L, G = (json.load(open(os.path.join(FROM, f + '.json'))) for f in ('lake', 'land'))
    rings = [pairs(L['water'][0]['o'])] + [pairs(q) for q in L['water'][0].get('i', [])] + [pairs(q) for q in G['islands']]
    lines = []
    for i, r in enumerate(rings):
        r = thin(r + r[:1], 2.5)
        # pieces of at most 40 points, so that far ones are skipped by their box
        for k in range(0, len(r) - 1, 40):
            lines.append({'id': f'lake {i} {k // 40}', 'kind': 'lake', 'p': flat(r[k:k + 41])})
    for s in G['streams']:
        p = thin([(q[0], q[1]) for q in s['p']], 2)
        for k in range(0, len(p) - 1, 40):
            lines.append({'id': f"{s['name']} {len(lines)}", 'kind': 'stream', 'p': flat(p[k:k + 41]), 'gain': -4 if s['w'] < 2 else 0})
    docks = [{'kind': d['kind'], 'p': [round(v, 1) for v in d['p']]} for d in L['docks']]
    a, b = L['spill']['a'], L['spill']['b']
    points = [{'id': 'dam, a film of water over the crest', 'sound': 'water/falls', 'x': (a[0] + b[0]) / 2, 'y': (a[1] + b[1]) / 2, 'h': 0, 'gain': -9}]
    # frogs sit in the shallow ends: where brooks come in (inferred), one chorus for each
    ends = [(s['p'][-1] if min(math.dist(s['p'][-1][:2], q) for q in rings[0]) < min(math.dist(s['p'][0][:2], q) for q in rings[0]) else s['p'][0]) for s in G['streams']]
    coves = []
    for e in ends:
        if min(math.dist(e[:2], q) for q in rings[0]) < 40 and all(math.dist(e[:2], q) > 200 for q in coves):
            coves.append((round(e[0]), round(e[1])))
    for x, y in coves:
        points.append({'id': f'peepers {x} {y}', 'sound': 'lake/peepers', 'x': x, 'y': y, 'h': .2, 'gain': 0, 'hours': [18.5, 26], 'months': [3.6, 6.2]})
        points.append({'id': f'green frogs {x} {y}', 'sound': 'lake/frogs', 'x': x, 'y': y, 'h': .1, 'gain': 0, 'hours': [20, 28], 'months': [6, 9]})
    # single calls while the listener is within 500 m of the water. rate a minute in the months given (month and part of it; 10.5 is the middle of October)
    calls = [
        {'sound': 'lake/peeper', 'per_minute': .5, 'hours': [16.5, 22], 'months': [9, 11.7], 'near': 15, 'far': 70, 'land': True, 'mild': True},
        {'sound': 'lake/loon_wail', 'per_minute': .5, 'hours': [19, 29.5], 'months': [4.5, 9.3], 'near': 250, 'far': 600},
        {'sound': 'lake/loon_tremolo', 'per_minute': .22, 'hours': [5, 22], 'months': [4.5, 9.3], 'near': 250, 'far': 600},
        {'sound': 'lake/loon_wail', 'per_minute': .1, 'hours': [17, 20], 'months': [9.3, 11], 'near': 300, 'far': 600},
        {'sound': 'lake/fish', 'per_minute': .4, 'hours': [5.5, 20], 'months': [4, 11], 'near': 12, 'far': 45},
        {'sound': 'bird/goose', 'per_minute': .3, 'hours': [6, 20], 'months': [9, 12], 'near': 150, 'far': 400},
    ]
    x = [q[0] for q in rings[0]]
    y = [q[1] for q in rings[0]]
    with open(os.path.join(HOME, 'lake.json'), 'w') as f:
        f.write('{"about": "Made by src/make_lake.py. Shore, docks, brooks, dam: town/lake/out. Coves with frogs: inferred, where brooks come in. Calls and their months: see STUDY.md. x east, y south, metres.",\n'
                + f'"box": {[round(min(x)), round(min(y)), round(max(x)), round(max(y))]},\n"outline": {json.dumps(flat(thin(rings[0] + rings[0][:1], 8)))},\n'
                + ',\n'.join(f'"{k}": [\n' + ',\n'.join(json.dumps(q) for q in v) + '\n]' for k, v in (('lines', lines), ('docks', docks), ('points', points), ('calls', calls))) + '}\n')
    print(f"{sum(len(l['p']) // 2 for l in lines)} points of shore and brooks in {len(lines)} lines, {len(docks)} docks, coves {coves}, {os.path.getsize(os.path.join(HOME, 'lake.json')) / 1000:.0f} kB")


main()
