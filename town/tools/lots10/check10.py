"""Independent check of lots10.bin: no bay, island, pole, cart return or car overlaps a building, a
traffic lane, a lane's mouth into a lot, or another of its kind. Run: geo/run.sh py labs/s10lots/check10.py"""
import math, struct, pickle, sys
import numpy as np
import shapely as s
import lots10 as L

cache = pickle.load(open(L.ground.CACHE, 'rb'))['layers']
blds = L.ground.polygons(cache['bld'])
raw = open(L.STREAM + 'lots10.bin', 'rb').read()
n = struct.unpack_from('<i', raw, 4)[0]
at, recs = 8, []
for _ in range(n):
    cx, cy, m = struct.unpack_from('<hhi', raw, at)
    at += 8
    for _ in range(m):
        k, v, x, y, a, b, c = struct.unpack_from('<BBHHfff', raw, at)
        at += 18
        recs.append((k, cx * 144 + x / 400, cy * 144 + y / 400, a, b, c, v))
assert at == len(raw)

def rect(x, y, a, l, w):
    u = np.array((math.cos(a), math.sin(a))) * l / 2
    q = np.array((-math.sin(a), math.cos(a))) * w / 2
    o = np.array((x, y))
    return s.Polygon([o + u + q, o + u - q, o - u - q, o - u + q])

SIZE = [(4.6, 1.95)] * 6
things, kinds, bays = [], [], []
for k, x, y, a, b, c, v in recs:
    if k == L.ISLAND:
        g = rect(x, y, a + math.pi / 2, b, c)
    elif k == L.POLE:
        continue                                    # stands on its island
    elif k == L.CAR:
        g = rect(x, y, a, 4.9, 2.05)
    elif k == L.CORRAL:
        g = rect(x, y, a + math.pi / 2, b, c)
    else:
        continue
    things.append(g)
    kinds.append(k)
names = {L.ISLAND: 'island', L.CAR: 'car', L.CORRAL: 'corral'}
things = np.array(things, object)
tree = s.STRtree(things)
i, j = tree.query(things, predicate='intersects')
both = i < j
area = s.area(s.intersection(things[i[both]], things[j[both]]))
overlap = int((area > .05).sum())
print(f'{len(things)} islands, cars and cart returns; pairs overlapping: {overlap}', 'PASS' if not overlap else 'FAIL')
for a_, b_ in list(zip(i[both][area > .05], j[both][area > .05]))[:5]:
    print('   ', names[kinds[a_]], names[kinds[b_]], things[a_].centroid)

poles = [s.Point(x, y).buffer(.35) for k, x, y, *_ in recs if k == L.POLE]
islands = [t for t, k in zip(things, kinds) if k == L.ISLAND]
it = s.STRtree(islands)
off = sum(1 for p in poles if not any(islands[q].contains(p) for q in it.query(p)))
print(f'{len(poles)} poles; not wholly on an island: {off}', 'PASS' if not off else 'FAIL')

def hits(name, obstacles, shapes, labels):
    t = s.STRtree(obstacles)
    a_, b_ = t.query(shapes, predicate='intersects')
    bad = set()
    for p, q in zip(a_, b_):
        if s.intersection(shapes[p], obstacles[q]).area > .05:
            bad.add(p)
    print(f'{len(shapes)} {labels} against {len(obstacles)} {name}: {len(bad)} overlap', 'PASS' if not bad else 'FAIL')
    for p in list(bad)[:5]:
        print('   ', shapes[p].centroid)

roads, _ = L.routes()
lanes = []
for name, kind, p, half in roads:
    for q in range(len(p) - 1):
        lanes.append(s.LineString([p[q], p[q + 1]]).buffer(max(half[q], half[q + 1]), quad_segs=3))
lanes = np.array(lanes, object)
# Painted bay edges (the divider lines) as well as the solid things.
lines = np.array([rect(x, y, a, b, c) for k, x, y, a, b, c, v in recs if k == L.LINE], object)
for label, shapes in (('solid things', things), ('painted lines', lines)):
    hits('buildings', blds, shapes, label)
    hits('lane strips', lanes, shapes, label)

# Cars the game already had in these lots (world.bin instances 44..49).
world = L.world_items()
old = []
for c in sorted({(math.floor(x / 144), math.floor(y / 144)) for _, x, y, *r in recs}):
    for e in world(c):
        if 44 <= e[0] < 50:
            old.append(rect(e[1], e[3], e[4] - math.pi / 2, 4.6, 1.9))
hits('cars the game already had', np.array(old, object), things, 'solid things')
oa = np.array(old, object)
a_, b_ = s.STRtree(oa).query(things, predicate='intersects')
for p, q in zip(a_, b_):
    ar = s.intersection(things[p], oa[q]).area
    if ar > .05:
        c, d = things[p].centroid, oa[q].centroid
        print('   ', names[kinds[p]], round(c.x, 1), round(c.y, 1), 'over', round(d.x, 1), round(d.y, 1), round(ar, 1))
