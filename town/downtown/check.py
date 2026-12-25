"""Tests out/downtown.json against the map: town/geo/run.sh py ../downtown/check.py [--list]   Exit 1 when anything fails. About a minute.
FAILS on: solid things inside a building, in a street lane, within 1 m of (or in front of, unless front: true) a hand-made building or hung on one; less than 1.5 m of clear walk;
a blocked door or drive; a bay a 4.8 x 1.9 m car cannot get into from the street with every other bay taken; overlapping solids; floating or buried things; over 150,000 near
triangles in any 100 m square; a model file that is missing or over its limits. LISTS paved areas over 60 m2 and building backs over 6 m that are still empty."""
import json, sys, os, math, time
from concurrent.futures import ProcessPoolExecutor
import dt, car; from dt import *; from car import raster, bay_poly
T0 = time.time(); LOW = {'wheel_stop'}; bad = {}; note = {}; shut = []
def load(j):
    global J, IT, FL, BY, SOL, STREE, BPOLY, BEDS
    J = j; IT = J['placements']; FL = J['flats']; BY = J['bays']; bad.clear(); note.clear(); del shut[:]
    SOL = [(k, g) for k, i in enumerate(IT) for g in outline(i[0], i[1], i[2], i[3], i[5])]; STREE = shapely.STRtree([g for _, g in SOL]); [open_mouth(m) for m in J['mouths']]; BPOLY = [bay_poly(b) for b in BY]
    BEDS = [Polygon(list(zip(f['p'][::2], f['p'][1::2]))) for f in FL if f.get('raised')]                         # planted islands are as solid for a car as a wall
def fail(k, *a): bad.setdefault(k, []).append(' '.join(str(v) for v in a))
def tag(i): return f'{i[0]} at ({i[1]:.1f}, {i[2]:.1f}) [{i[7].get("block")}]'
def buildings():
    for k, g in SOL:
        i = IT[k]; wall = i[7].get('wall'); M = meta(i[0])
        for q in BTREE.query(g.buffer(1.0)):
            B = LOCAL[q]; d = B.poly.distance(g)
            if B.protected and d < .995: fail('too near a hand-made building', tag(i), f'{d:.2f} m from {B.id}')
            if B.poly.intersection(g).area > .02 and B.id != wall: fail('inside a building', tag(i), B.id)
        if M['hi'][2] > .25:
            for q in FTREE.query(g):
                if FRONTS[q].intersection(g).area > .03:
                    if not i[7].get('front'): fail('in front of a hand-made building', tag(i), FOWN[q].id)
                    elif M['hi'][2] > 1.7 and not i[7].get('slim'): fail('hides a hand-made front', tag(i), FOWN[q].id)
        b = g.bounds; u, v = np.meshgrid(np.arange(b[0], b[2] + .2, .2), np.arange(b[1], b[3] + .2, .2))
        if ((kind(u, v) == STREET) & shapely.contains_xy(g, u, v)).any(): fail('in a street lane', tag(i))
    for i in IT:
        w = i[7].get('wall')
        if w and BUILD[w].protected: fail('hung on a hand-made building', tag(i), w)
        if w and BUILD[w].poly.exterior.distance(Point(i[1], i[2])) > .12: fail('not on its wall', tag(i), w)
        if meta(i[0])['kind'] == 'wall' and not w: fail('wall piece without a wall', tag(i))
def mouths():
    for m in J['mouths']:
        g = Polygon(m)
        for q in BTREE.query(g):
            if LOCAL[q].poly.intersection(g).area > .02: fail('an entrance runs into a building', LOCAL[q].id, *g.centroid.coords[0])
def overlaps():
    n = 0
    for a, (k, g) in enumerate(SOL):
        s = affinity.scale(g, .86, .86) if g.length > 4.5 else g
        for b in STREE.query(s):
            if SOL[b][0] <= k: continue
            t = SOL[b][1]; t = affinity.scale(t, .86, .86) if t.length > 4.5 else t
            if s.intersection(t).area > .004: fail('solid things overlap', tag(IT[k]), 'and', tag(IT[SOL[b][0]]))
    t = shapely.STRtree(BPOLY)
    for k, g in SOL:
        if IT[k][0] in LOW: continue
        for b in t.query(g):
            if BPOLY[b].intersection(g).area > .02: fail('stands in a parking bay', tag(IT[k]))
    for a, g in enumerate(BPOLY):
        for b in t.query(g):
            if b > a and g.intersection(BPOLY[b]).area > .25: fail('bays overlap', f'({BY[a]["x"]}, {BY[a]["y"]}) and ({BY[b]["x"]}, {BY[b]["y"]}) [{BY[a]["block"]}]')
        q = BPOLY[a].buffer(-.45); b = q.bounds; u, v = np.meshgrid(np.arange(b[0], b[2], .25), np.arange(b[1], b[3], .25)); m = shapely.contains_xy(q, u, v); k = kind(u, v)[m]
        if len(k) and (~np.isin(k, (PAVED, STREET))).mean() > .06: fail('bay off the asphalt', f'({BY[a]["x"]}, {BY[a]["y"]}) [{BY[a]["block"]}] {(~np.isin(k, (PAVED, STREET))).mean():.0%}')
def seats():
    for i in IT:
        M = meta(i[0])
        if M['kind'] == 'wall': continue
        lo, hi = base(i[0], i[1], i[2], i[3], i[5]); lo -= i[4]; hi -= i[4]
        if lo < -(M['skirt'] * i[5] + .06): fail('floats', tag(i), f'{-lo:.2f} m, foot reaches {M["skirt"]:.2f}')
        if hi > (.18 if M['kind'] == 'large' else .15): fail('buried', tag(i), f'{hi:.2f} m')
def doors():
    for d in J['doors']:
        g = Polygon([turn(d['x'], d['y'], d['heading'], u, v) for u, v in ((-d['width'] / 2, .05), (d['width'] / 2, .05), (d['width'] / 2, 1.45), (-d['width'] / 2, 1.45))])
        for q in STREE.query(g):
            if SOL[q][1].intersection(g).area > .02 and IT[SOL[q][0]][0] != 'steps_metal': fail('blocks a door', tag(IT[SOL[q][0]]), f'{d["kind"]} door at ({d["x"]}, {d["y"]})')
        for g2 in BPOLY:
            if g2.distance(g) == 0 and g2.intersection(g).area > .5: fail('a bay blocks a door', f'door at ({d["x"]}, {d["y"]})')
def walks():
    s = .1; R = 6.4
    for k, g in SOL:
        c = g.centroid; x0, y0 = c.x - R, c.y - R; b = g.bounds; u, v = np.meshgrid(np.arange(b[0], b[2] + .2, .2), np.arange(b[1], b[3] + .2, .2))
        if not (kind(u, v) == WALK).any(): continue
        X, Y = np.meshgrid(x0 + (np.arange(128) + .5) * s, y0 + (np.arange(128) + .5) * s); W = kind(X, Y) == WALK; W = ND.binary_closing(np.pad(W, 8, 'edge'), iterations=2)[8:-8, 8:-8]
        near = [SOL[q][1] for q in STREE.query(box(x0, y0, x0 + 2 * R, y0 + 2 * R))]; O = raster(x0, y0, x0 + 12.8, y0 + 12.8, s, near); e = lambda m: ND.distance_transform_edt(np.pad(m, 1, 'edge'))[1:-1, 1:-1] * s > .74
        before = e(W); after = e(W & ~O); lb, nb = ND.label(before); la, na = ND.label(after); edge = np.zeros_like(W); edge[:3] = edge[-3:] = True; edge[:, :3] = edge[:, -3:] = True
        near_ = ND.binary_dilation(raster(x0, y0, x0 + 12.8, y0 + 12.8, s, [g]), iterations=9)
        for i in range(1, nb + 1):                                                                              # a real cut leaves two pieces of some size, both going on past the window
            m = lb == i
            if not (m & near_).any(): continue
            got = [j for j in np.unique(la[m & (la > 0)]) if (la == j).sum() * s * s > 3.5 and ((la == j) & edge).sum() > 12]
            whole = not got and (m & edge).sum() > 25 and len(ND.find_objects(ND.label(m & edge)[0])) > 1
            if len(got) > 1 or whole: fail('less than 1.5 m of clear walk', tag(IT[k])); break
def one(g): return car.lot(BY, g, [q for k, q in SOL if IT[k][0] not in LOW] + BEDS)
def bays():
    G_ = {}
    for k, b in enumerate(BY): G_.setdefault((b['block'], b['lot'], int(b['x'] // 60), int(b['y'] // 60)) if b['kind'] == 'parallel' or b['lot'] == 'street' else (b['block'], b['lot']), []).append(k)
    L = []
    L = list(G_.values())
    L.sort(key=lambda g: -len(g))
    with ProcessPoolExecutor(4) as X:
        for r in X.map(one, L):
            for k, w in r: shut.append(k); fail('a car cannot reach a bay', f'({BY[k]["x"]}, {BY[k]["y"]}) {BY[k]["lot"]} [{BY[k]["block"]}]: {w}')
def lost_ground(name=False):
    """Everything a van could drive to before must still be reachable, except where the thing itself stands. {place: the things whose going would open the way again}"""
    s = .25; x0, y0, x1, y1 = CORE; X, Y = np.meshgrid(np.arange(x0 + s / 2, x1, s), np.arange(y0 + s / 2, y1, s)); k = dkind(X, Y); ok = np.isin(k, (STREET, PAVED)); O = raster(x0, y0, x1, y1, s, [g for a, g in SOL if IT[a][0] not in LOW]); e = lambda m: ND.distance_transform_edt(m) * s > 1.2
    def reach(m): l, n = ND.label(e(m)); q = np.unique(l[(k == STREET) & (l > 0)]); return np.isin(l, q)
    A = reach(ok)
    def gone(o): m = ND.binary_opening(A & ~reach(ok & ~o) & ~ND.binary_dilation(O, iterations=6), iterations=2); l, n = ND.label(m); return [(m_ := l[q] == i, q, m_.sum() * s * s) for i, q in enumerate(ND.find_objects(l), 1) if (l[q] == i).sum() * s * s > 14]
    out = {}
    for m, q, a in gone(O):
        cx, cy = x0 + (q[1].start + q[1].stop) / 2 * s, y0 + (q[0].start + q[0].stop) / 2 * s; w = f'{a:.0f} m2 around ({cx:.0f}, {cy:.0f}) can no longer be reached'; out[w] = set()
        if name: continue
        z = box(x0 + q[1].start * s, y0 + q[0].start * s, x0 + q[1].stop * s, y0 + q[0].stop * s).buffer(3.5); best = (a - 5, None)
        for k in {k for k, g in SOL if IT[k][0] not in LOW and g.intersects(z)}:
            o = O & ~raster(x0, y0, x1, y1, s, [g.buffer(.3) for c, g in SOL if c == k]); n = sum(v for m_, p, v in gone(o) if abs(x0 + (p[1].start + p[1].stop) / 2 * s - cx) < 25 and abs(y0 + (p[0].start + p[0].stop) / 2 * s - cy) < 25)
            if n < best[0]: best = (n, k)
        out[w] |= {best[1]} if best[1] is not None else {k for k, g in SOL if IT[k][0] not in LOW and g.intersects(z) and IT[k][0] != 'pole_utility'}          # no single thing does it: clear the lot
    return out
def drives(): [fail('blocks a drive', w) for w in lost_ground(True)]
def triangles():
    worst = (0, 0, 0); X = np.array([[i[1], i[2], J['models'][i[0]]['tris'][0]] for i in IT])
    for x in range(-820, 80, 25):
        for y in range(1040, 2080, 25):
            t = X[(X[:, 0] >= x) & (X[:, 0] < x + 100) & (X[:, 1] >= y) & (X[:, 1] < y + 100), 2].sum(); worst = max(worst, (int(t), x, y))
            if t > 150000: fail('too many triangles', f'{int(t)} in the 100 m square at ({x}, {y})')
    note['most near triangles in a 100 m square'] = [f'{worst[0]} at ({worst[1]}, {worst[2]})']
def files():
    for m, v in J['models'].items():
        if m[:5] == 'game/': continue
        if not os.path.exists(D + '/../../' + v['file']): fail('model missing', m)
        lim = dict(prop=(600, 60), wall=(600, 60), large=(2500, 250)).get(v['kind'])
        if lim and m[:4] != 'kit/' and (v['tris'][0] > lim[0] or v['tris'][1] > lim[1]): fail('model over its limit', m, v['tris'])
def empty():
    note['bare paved patches'] = [f'{a:.0f} m2 around ({x:.0f}, {y:.0f})' for a, x, y in bare_spots(IT, FL, BY)]          # 25 m2 more than 4.2 m from anything: a bare patch of well over 60 m2
    note['bare building backs'] = [f'{B.id} at ({B.x:.0f}, {B.y:.0f}), {n} m, {k:.0%} dressed' for B, n, k, _ in bare_backs(IT, BY, J['doors'])]
if __name__ == '__main__':
    load(json.load(open(D + '/out/downtown.json')))
    for f in (files, buildings, mouths, overlaps, seats, doors, walks, drives, triangles, empty, bays):
        t = time.time(); f(); '--time' in sys.argv and print(f'  {f.__name__} {time.time() - t:.1f} s')
    full = '--list' in sys.argv
    print(f'{len(IT)} things ({len(SOL)} solid parts), {len(BY)} bays, {len(J["doors"])} doors, {len(FL)} flat shapes, {len(J["models"])} models')
    for k, v in note.items(): print(f'{k}: {len(v) if k.startswith("bare") else v[0]}'); k.startswith('bare') and [print('   ', a) for a in v]
    for k, v in bad.items(): print(f'FAIL {k}: {len(v)}'); [print('   ', a) for a in (v if full else v[:12])]
    print('ok' if not bad else f'{sum(map(len, bad.values()))} failures', f'({time.time() - T0:.0f} s)'); sys.exit(bool(bad))
