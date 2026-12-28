"""Writes out/downtown.json from the map with a fixed seed: town/geo/run.sh py ../downtown/place.py [block ...]
Use --details alone to refresh only block details on the reviewed layout.
"""
import sys, os, glob, importlib, time; D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D, D + '/blocks']
import dt, walks, wear
import json
import car


def from_layout(layout, names):
    # Rehydrate only the geometry used to place details. Never resettle parking,
    # entrances, grade, street wear or individual edits in the reviewed scene.
    plan = dt.Plan(seed=layout['about']['seed'])
    plan.items = [p for p in layout['placements'] if p[7].get('block') not in names]
    plan.flats = [f for f in layout['flats'] if f.get('b') not in names]
    plan.bays = layout['bays']
    plan.mouths = layout['mouths']
    plan.wires = layout['wires']
    for mouth in plan.mouths:
        dt.open_mouth(mouth)
    for bay in plan.bays:
        plan.bayg.add(car.bay_poly(bay), 'bay')
    for d in layout['doors']:
        plan.door(d['x'], d['y'], d['heading'], d['kind'], d['width'], b=d['building'])
    return plan


t = time.time()
path = D + '/out/downtown.json'
want = sys.argv[1:]
refresh = want == ['--details']
if '--details' in want and not refresh:
    sys.exit('Use --details alone to refresh the whole reviewed scene.')
detailed = []
if not refresh:
    P = dt.Plan()
    walks.run(P)
for f in sorted(glob.glob(D + '/blocks/b*.py')):
    n = os.path.basename(f)[:-3]
    if not refresh and want and n[:3] not in want and n not in want: continue
    m = importlib.import_module(n)
    if hasattr(m, 'detail'):
        detailed.append(m)
    if not refresh:
        a, b = len(P.items), len(P.bays)
        P.begin(n)
        m.build(P)
        print(f'{n}: {len(P.items) - a} things, {len(P.bays) - b} bays')
if refresh:
    with open(path) as f:
        layout = json.load(f)
    P = from_layout(layout, {m.__name__ + '_detail' for m in detailed})
else:
    import settle, finish
    settle.run(P); finish.run(P)
    if settle.run(P): finish.run(P); settle.run(P)
    wear.run(P); settle.run(P)

# Apply the reviewed drive setbacks after settlement, without rerolling
# the block. Match model, original position and seed before moving a prop.
setbacks = {} if refresh else {
    ('oddments', -560.783, 1516.682, 754152): (-561.013, 1516.072),
    ('game/wheeled_bin', -592.642, 1400.96, 256695): (-593.332, 1399.41),
    ('game/wheeled_bin', -591.847, 1400.783, 892361): (-592.537, 1399.233),
    ('game/wheeled_bin', -590.937, 1400.581, 889870): (-591.627, 1399.031),
    ('game/wheeled_bin', -590.149, 1400.405, 422729): (-590.839, 1398.855),
    ('game/bench', -563.765, 1610.623, 991587): (-566.065, 1610.743),
    ('game/planter', -563.919, 1609.244, 29970): (-566.219, 1609.364),
    ('transformer_pad', -564.352, 1599.309, 969977): (-566.102, 1599.399),
}
# Keep the Tuning shop entrance clear all the way to the kerb.
setbacks[('game/planter', -420.75, 1447.25, 315647)] = (-420.75, 1445.65)
for item in P.items:
    xy = setbacks.get((*item[:3], item[6]))
    if xy:
        item[1:3] = xy

# Rebuild the solid index after the setbacks. Reserve a separate seed and
# provenance for each block, so a later refresh replaces only its own rows.
P.solid = dt.Grid()
for item in P.items:
    for shape in dt.outline(*item[:4], item[5]):
        P.solid.add(shape, item[0])
for block in detailed:
    P.begin(block.__name__ + '_detail')
    block.detail(P)

for l in P.lost: l[0] != 'wear' and print('  not placed:', *l)
if refresh:
    if P.lost or any(p[0] not in layout['models'] for p in P.items):
        sys.exit('Cannot safely refresh details. Check refused placements and model metadata.')
    layout.update(placements=P.items, flats=P.flats)
    # Publish the new layout only after serialization has finished.
    import tempfile
    with tempfile.TemporaryDirectory(dir=os.path.dirname(path)) as tmp:
        output = os.path.join(tmp, 'downtown.json')
        dt.write_layout(layout, output)
        os.replace(output, path)
else:
    P.save(path)
print(len(P.items), 'things,', len(P.flats), 'flat shapes,', len(P.bays), 'bays,', len(P.doors), 'doors,', len(P.wires), 'wires,', len(P.lost), 'refused,', round(os.path.getsize(D + '/out/downtown.json') / 1e6, 2), 'MB', round(time.time() - t, 1), 's')
