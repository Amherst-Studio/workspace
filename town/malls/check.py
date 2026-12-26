"""Tests out/malls.json: town/geo/run.sh py ../malls/check.py [--list] [--time]   Exit 1 when anything fails.
The tests are those of town/downtown/check.py, with three differences. The map has no paving here, so there are no surveyed edges to compare with: lost ways are looked for in the ground as laid out (ground.py) instead.
Shrubs count as triangles; trees are the game's own and are listed apart. Trees must keep off walls, lanes, walks and bays. sills() asks whether one can walk in at the doors."""
import os, sys, json; os.environ['SITE'] = 'malls'; HERE_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE_ + '/../downtown']
import dt
dt.RAW = dt.KIND.copy(); _r, _c = [((dt.CORE[k + 2] - o) * 2, (dt.CORE[k] - o) * 2) for k, o in ((1, dt.Y0), (0, dt.X0))]
for a, b in ((0, int(_r[1]) + 8), (int(_r[0]) - 8, None)): dt.RAW[a:b] = dt.BUILDING      # the rim of the box is cut through lots: not looked at
for a, b in ((0, int(_c[1]) + 8), (int(_c[0]) - 8, None)): dt.RAW[:, a:b] = dt.BUILDING
src = open(HERE_ + '/../downtown/check.py').read(); head, tail = src.split("if __name__ == '__main__':")
exec(compile(head, HERE_ + '/../downtown/check.py', 'exec'))
FL_ = G + '/../flora/out3/'; TRI = {n: json.load(open(f'{FL_}{n}/tree.json'))['triangles'][0]['total'] for n in os.listdir(FL_) if os.path.exists(f'{FL_}{n}/tree.json')}
def triangles():
    X = np.array([[i[1], i[2], J['models'][i[0]]['tris'][0]] for i in IT] + [[t[1], t[2], TRI[t[0]]] for t in J['shrubs']]); worst = (0, 0, 0)
    for x in range(int(CORE[0]) - 200, int(CORE[2]) + 200, 25):
        for y in range(int(CORE[1]) - 240, int(CORE[3]) + 250, 25):
            t = int(X[(X[:, 0] >= x) & (X[:, 0] < x + 100) & (X[:, 1] >= y) & (X[:, 1] < y + 100), 2].sum()); worst = max(worst, (t, x, y))
            if t > 150000: fail('too many triangles', f'{t} in the 100 m square at ({x}, {y})')
    note['most near triangles in a 100 m square, trees not counted'] = [f'{worst[0]} at ({worst[1]}, {worst[2]})']; note['trees and shrubs'] = [f"{len(J['trees'])} trees, {len(J['shrubs'])} shrubs"]
_edges = edges
def edges():
    """As downtown, but a corner that is the street's own (lots open straight onto the lanes here, and streets do not move) is not a kink of ours."""
    import re; _edges(); sb = SURF['street'].boundary; K = [a for a in bad.pop('kink in an edge', []) if sb.distance(Point(*map(float, re.search(r'\((-?[\d.]+), (-?[\d.]+)\)', a).groups()))) > .12]; note.pop(next((k for k in note if k.startswith('places where')), None), None)
    if K: bad['kink in an edge'] = K
def trees():
    for n, x, y, h, H, _ in J['trees'] + J['shrubs']:
        c = Point(x, y); k = int(kind(x, y)); low = n.startswith('shrub')
        if k in (STREET, BUILDING) or not low and k == WALK: fail('a tree in the way', n, f'({x}, {y})', {STREET: 'street', BUILDING: 'building', WALK: 'walk'}[k])
        for q in BTREE.query(c.buffer(1)):
            if LOCAL[q].protected and LOCAL[q].poly.distance(c) < .995: fail('a tree too near a hand-made building', n, f'({x}, {y})')
        if not low and any(FRONTS[q].contains(c) for q in FTREE.query(c)): fail('a tree hides a hand-made front', n, f'({x}, {y})')
    for g in BEDS:
        if g.intersection(SURF['street']).area > .3: fail('an island on a street', f'({g.centroid.x:.1f}, {g.centroid.y:.1f}) {g.intersection(SURF["street"]).area:.1f} m2')
    t = shapely.STRtree(BPOLY)
    for n, x, y, *_ in J['trees']:
        if any(BPOLY[q].distance(Point(x, y)) < .1 for q in t.query(Point(x, y).buffer(.2))): fail('a tree in a bay', n, f'({x}, {y})')
import ramps
_seats, _bare, _tri, _near = seats, ground, {}, {}
def raised(x, y):
    """The ground with the ramps on it."""
    g = np.array(_bare(x, y), float); X, Y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); T = _tri['T'] if 'T' in _tri else _tri.setdefault('T', ramps.triangles(J))
    if not len(T): return g
    lo, hi = T[:, :, :2].min((0, 1)), T[:, :, :2].max((0, 1)); f = np.atleast_1d(g).ravel(); near = _near
    for k, (a, b) in enumerate(zip(X.ravel(), Y.ravel())):
        if lo[0] < a < hi[0] and lo[1] < b < hi[1]:
            c = (int(a // 4), int(b // 4)); c in near or near.setdefault(c, T[(T[:, :, 0].min(1) < c[0] * 4 + 4) & (T[:, :, 0].max(1) > c[0] * 4) & (T[:, :, 1].min(1) < c[1] * 4 + 4) & (T[:, :, 1].max(1) > c[1] * 4)]); f[k] = max([f[k], *ramps.over(near[c], a, b)])
    return f.reshape(g.shape) if g.shape else float(f[0])
def seats():
    """As downtown, but a thing on a ramp stands on the ramp."""
    global IT; keep = IT, dt.ground; X = np.array([i[1:3] for i in IT], float); up = raised(X[:, 0], X[:, 1]) - _bare(X[:, 0], X[:, 1]); IT = [[*i[:4], i[4] - float(u), *i[5:]] if u > .02 else i for i, u in zip(IT, up)]; dt.ground = raised
    _seats(); IT, dt.ground = keep
def sills():
    """Straight out from every door whose sill is known: no step of more than 15 cm down to the walk, up to the curb of the first lane; ramps no steeper than 1 in 12 (slivers under 0.15 m2 left out). Ground that is higher than a sill
    cannot be mended by laying something on it, so those doors are listed, not failed, unless it is a ramp that is too high."""
    n, deep = 0, []; T = ramps.triangles(J); N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); A = abs(N[:, 2]) / 2; s = np.hypot(N[:, 0], N[:, 1]) / np.maximum(abs(N[:, 2]), 1e-9)
    for k in np.flatnonzero((A > .15) & (s > 1 / 12 + .001)): fail('a ramp steeper than 1 in 12', f'({T[k, 0, 0]:.1f}, {T[k, 0, 1]:.1f}) 1 in {1 / s[k]:.1f}')
    for d in json.load(open(dt.HERE + '/out/doors.json'))['doors']:
        if d['kind'] != 'door' or 'z' not in d or d['b'] not in REC or not (CORE[0] < d['x'] < CORE[2] and CORE[1] < d['y'] < CORE[3]): continue
        n += 1; P = ramps.walk_out(d, ramps.triangles(J, d['b'])); H = [d['z']] + [p[3] for p in P]; w = f"{d['b']} at ({d['x']:.1f}, {d['y']:.1f})"
        for a, b, p in zip(H, H[1:], P):
            if a - b > ramps.STEP: fail('a step down from a door', w, f'{a - b:.2f} m, {p[0]:.1f} m out'); break
            if b - a > ramps.STEP:
                if p[4] == 'ramp': fail('a ramp above a door', w, f'{b - a:.2f} m')
                else: deep.append(f'{w} {b - a:.2f} m')
                break
    note['doors with a known sill'] = [f'{n}, {len(J.get("ramps", []))} ramps']; note['bare terrain higher than the sill (to be cut in the terrain, not here)'] = deep
if __name__ == '__main__': __name__ = '__main__'; exec(compile("if True:" + tail.replace("empty, edges, bays", "trees, sills, empty, edges, bays"), 'check', "exec"))
