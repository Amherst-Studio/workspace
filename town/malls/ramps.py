"""Paving that rises to a door whose sill stands above the ground: the list `ramps` of out/malls.json. lay.py calls apply() last; alone: town/geo/run.sh py ../malls/ramps.py
The finished models stand level and the ground does not, so some sills, and the raised walks a model brings with it, end above the ground. The models stay as they are: the paving in front
comes up to them, at most 1 in 12. Ground that is too HIGH at a door cannot be mended from here; check.py counts those doors."""
import os, sys, json, math; os.environ['SITE'] = 'malls'; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)) + '/../downtown', os.path.dirname(os.path.abspath(__file__)) + '/../geo/lib']
from dt import *; import numpy as np, shapely.ops
from mesh import load
STEP, SLOPE, CURB = .15, 1 / 17, .11                                            # metres, rise over run (1 in 12 at most, some to spare for the corners), the edge a ramp may end in
_M = {}; polys = lambda g: [p for p in (getattr(g, 'geoms', None) or [g]) if p.geom_type == 'Polygon' and p.area > 1e-4] if not g.is_empty else []
def datum(r):
    """The height of z = 0 of a model, as town/geo/engine/terrain.py datum() gives it."""
    R = [(r['origin'][0] + a, r['origin'][1] - b) for a, b in r['ring']]; h = [float(ground(*q)) for q in R] + [float(ground((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)) for a, b in zip(R, R[1:] + R[:1])]; m = sum(h) / len(h); return min(m + (max(h) - m) * .6, min(h) + 1.35)
def level(i):
    """The level faces of a finished model that somebody could stand on, near the ground: triangles in map metres and terrain heights."""
    if i not in _M:
        p = f'{G}/out/landmarks/{i}.npz'; r = REC[i]; meta, L = load(p); P = L[0]['pos'].reshape(-1, 3, 3); z = datum(r) + (meta.get('seat') or 0); n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); k = (np.abs(n[:, 2]) > .95 * (np.linalg.norm(n, axis=1) + 1e-12)) & (np.ptp(P[:, :, 2], axis=1) < .05)
        T = np.stack([r['origin'][0] + P[:, :, 0], r['origin'][1] - P[:, :, 1], z + P[:, :, 2]], 2)[k]; _M[i] = T, T[:, :, 0].min(1), T[:, :, 0].max(1), T[:, :, 1].min(1), T[:, :, 1].max(1)
    return _M[i]
def over(T, x, y):
    """Heights of the triangles above and below a point."""
    a, b, c = T[:, 0], T[:, 1], T[:, 2]; d = (b[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 1] - c[:, 1]); d = np.where(abs(d) < 1e-9, 1e-9, d)
    u = ((b[:, 1] - c[:, 1]) * (x - c[:, 0]) + (c[:, 0] - b[:, 0]) * (y - c[:, 1])) / d; v = ((c[:, 1] - a[:, 1]) * (x - c[:, 0]) + (a[:, 0] - c[:, 0]) * (y - c[:, 1])) / d; k = (u >= -1e-4) & (v >= -1e-4) & (u + v <= 1.0001); return (u * a[:, 2] + v * b[:, 2] + (1 - u - v) * c[:, 2])[k]
def near(i, x, y, r):
    T, a, b, c, d = level(i); return T[(a < x + r) & (b > x - r) & (c < y + r) & (d > y - r)]
def walk_out(d, R=None, far=14.):
    """Straight out from a door in steps of 10 cm: [(metres, x, y, height underfoot, on what)], up to the first street or another building. R: the ramps as one array of triangles."""
    T = near(d['b'], d['x'], d['y'], far + 2); h = d['z']; out = []
    for k in range(1, int(far * 10)):
        x, y = turn(d['x'], d['y'], d['h'], 0, .1 + k * .1); c = int(kind(x, y))
        if c == STREET or c == BUILDING and k > 12: break
        g = float(ground(x, y)); L = [(g, 'ground')] + [(float(z), 'model') for z in over(T, x, y) if g - .02 < z < h + .32] + ([(float(z), 'ramp') for z in over(R, x, y)] if R is not None and len(R) else []); h, on = max(L); out.append((.1 + k * .1, x, y, h, on))
    return out
def worst(d, path):
    """The highest step on the way: (rise, metres from the door)."""
    H = [d['z']] + [p[3] for p in path]; return max(((b - a, p[0]) for a, b, p in zip(H, H[1:], path)), key=lambda q: abs(q[0]), default=(0, 0))
def falls(d, path):
    H = [d['z']] + [p[3] for p in path]; return any(a - b > STEP for a, b in zip(H, H[1:]))
def seat(d):
    """What a ramp has to reach: (area, height), the outermost level face of the model on the way out, or the sill itself."""
    P = walk_out(d); H = [d['z']] + [p[3] for p in P]; n = next(i for i, (a, b) in enumerate(zip(H, H[1:])) if a - b > STEP)
    if n and P[n - 1][4] == 'model':
        _, x, y, z, _ = P[n - 1]; T = near(d['b'], x, y, 20); T = T[(abs(T[:, :, 2] - z) < .03).all(1)]; g = shapely.union_all(shapely.polygons(T[:, :, :2])).buffer(.02, join_style=2); g = next((p for p in polys(g) if p.buffer(.1).contains(Point(x, y))), None)
        if g is not None: return Polygon(g.exterior), z
    w = d['w'] / 2 + .3; return Polygon([turn(d['x'], d['y'], d['h'], u, v) for u, v in ((-w, -.05), (w, -.05), (w, 1.3), (-w, 1.3))]), d['z'] - .02
def flight(d, z):
    """A landing and steps straight out from a door, down to the ground."""
    P = walk_out(d); H = [d['z']] + [p[3] for p in P]; n = next(i for i, (a, b) in enumerate(zip(H, H[1:])) if a - b > STEP); v = P[n - 1][0] if n else 0; w = min(d['w'] / 2 + .25, 1.6); tri, edge = [], []; v0, v1, h = v - .05, v + 1.25 if not n else v + .3, z - .02
    for k in range(20):
        c = [turn(d['x'], d['y'], d['h'], a, b) for a, b in ((-w, v0), (w, v0), (w, v1), (-w, v1))]; g = [float(ground(*q)) for q in c]; T = [(*q, h) for q in c]; tri += [[T[0], T[1], T[2]], [T[0], T[2], T[3]]]
        for i, j in ((1, 2), (2, 3), (3, 0)): edge += [[T[i], T[j], (*c[j], min(g) - .3)], [T[i], (*c[j], min(g) - .3), (*c[i], min(g) - .3)]]
        if h - min(g[2:]) < STEP - .01: break
        v0, v1, h = v1, v1 + .34, h - .14
    return row(d['b'], tri, edge)
def lane_steps(d, room, street, top, tri, edge):
    """Where the paving is still well above a lane when it gets there: a few steps cut into its edge straight before the door. Beside them it runs down along the wall as a ramp."""
    ray = LineString([(d['x'], d['y']), turn(d['x'], d['y'], d['h'], 0, 14)]).intersection(street)
    if ray.is_empty: return room
    v = ray.distance(Point(d['x'], d['y'])); foot = turn(d['x'], d['y'], d['h'], 0, v + .05); w = min(d['w'] / 2, 1.8); g = float(ground(*foot))
    if not room.buffer(.1).contains(Point(turn(d['x'], d['y'], d['h'], 0, v - .1))): return room
    for n in range(6):
        E = top(*turn(d['x'], d['y'], d['h'], 0, v - n * .34)) - g
        if E / (n + 1) <= STEP - .01: break
    for k in range(n):
        c = [turn(d['x'], d['y'], d['h'], a, b) for a, b in ((-w, v - (n - k) * .34), (w, v - (n - k) * .34), (w, v - (n - k - 1) * .34 + (.0 if k < n - 1 else .02)), (-w, v - (n - k - 1) * .34 + (.0 if k < n - 1 else .02)))]; h = g + E * (n - k) / (n + 1); T = [(*q, h) for q in c]; tri += [[T[0], T[1], T[2]], [T[0], T[2], T[3]]]; edge += [[T[2], T[3], (*c[3], g - .3)], [T[2], (*c[3], g - .3), (*c[2], g - .3)]]
    if not n: return room
    cut = room.difference(Polygon([turn(d['x'], d['y'], d['h'], a, b) for a, b in ((-w, v - n * .34), (w, v - n * .34), (w, v + .5), (-w, v + .5))])); return max(polys(cut), key=lambda p: p.area)
def row(b, tri, edge, m='concrete'): return dict(m=m, b=b, p=[[round(float(v), 3) for c in t for v in c] for t in tri], side=[[round(float(v), 3) for c in t for v in c] for t in edge])
def build(J):
    doors = [d for d in json.load(open(HERE + '/out/doors.json'))['doors'] if d['kind'] == 'door' and 'z' in d and d['b'] in REC and CORE[0] < d['x'] < CORE[2] and CORE[1] < d['y'] < CORE[3]]; out = []
    low = [d for d in doors if falls(d, walk_out(d))]; bays = shapely.union_all([Polygon([turn(b['x'], b['y'], b['heading'], u * 1.3, v * 2.6) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]) for b in J['bays']]); walls = shapely.union_all([b.poly for b in LOCAL]); street = SURF['street']; groups = {}
    for d in low:
        g, z = seat(d); groups.setdefault((d['b'], tuple(round(c, 1) for c in g.bounds), round(z, 2)), (g, z, []))[2].append(d)
    for (b, *_), (g, z, D_) in groups.items():
        drop = z - min(float(ground(x, y)) for x, y in g.exterior.coords); most = drop / SLOPE + 6
        ways = shapely.union_all([Polygon([turn(d['x'], d['y'], d['h'], u, v) for u, v in ((-w, 0), (w, 0), (w, 12 + most), (-w, 12 + most))]) for d in D_ for w in [d['w'] / 2 + .6]])
        others = shapely.union_all([Polygon([turn(d['x'], d['y'], d['h'], u, v) for u, v in ((-w, -.2), (w, -.2), (w, 1.6), (-w, 1.6))]) for d in doors if d not in D_ and g.distance(Point(d['x'], d['y'])) > .5 for w in [d['w'] / 2 + .5]])
        keep = shapely.union_all([walls.intersection(g.buffer(most + 2)), street, bays.buffer(.1), others]); green = SURF['lawn'].intersection(g.buffer(most)) if g.area > 8 else Polygon(); room = shapely.union(shapely.union_all([SURF['walk'].intersection(g.buffer(most)), ways, green]).intersection(g.buffer(most)).difference(keep), g.difference(walls)); room = next((p for p in sorted(polys(room), key=lambda p: -p.area) if p.distance(g) < .05), None)
        if room is None: print('no room for a ramp at', b, D_[0]['x'], D_[0]['y']); continue
        top = lambda x, y: z - .02 - max(0., g.distance(Point(x, y)) - .05) * SLOPE       # down from the seat on all sides
        def rest(m):
            """How far the paving still is above the ground m metres out: at most, or before a whole store front along most of its line."""
            Z = [top(p.x, p.y) - float(ground(p.x, p.y)) for q in polys(room.intersection(g.buffer(m))) if q.distance(g) < .05 for l in lines(q.exterior.difference(shapely.union(g.buffer(m - .08), keep.buffer(.08)))) for p in [l.interpolate(t) for t in np.arange(0, l.length + .3, .3)]]; return (float(np.quantile(Z, .7)) if g.area > 8 else max(Z)) if Z else 9.
        R_ = [(m, rest(m)) for m in np.arange(1.2, most, .4)]; far = next((m for m, r in R_ if r < .01), None) or next((m for m, r in R_ if r < CURB), None)
        if far is None:                                                            # the ground falls away faster than a ramp may
            for d in D_: out.append(flight(d, z))
            continue
        room = next(p for p in sorted(polys(room.intersection(g.buffer(far))), key=lambda p: -p.area) if p.distance(g) < .05)
        tri, edge, soft = [], [], []; hard = shapely.union_all([SURF['walk'].intersection(g.buffer(most)), ways, g])
        for d in D_: room = lane_steps(d, room, street, top, tri, edge)
        for i in range(math.floor(room.bounds[0]), math.ceil(room.bounds[2])):
            for j in range(math.floor(room.bounds[1]), math.ceil(room.bounds[3])):
                cell = room.intersection(box(i, j, i + 1, j + 1))
                for q, on in [(q, k) for k, c in ((1, cell.intersection(g)), (0, cell.difference(g).intersection(hard)), (2, cell.difference(shapely.union(g, hard)))) for q in polys(c)]:
                    for t in shapely.constrained_delaunay_triangles(q).geoms:
                        c = [(x, y, z - .02 if on == 1 else top(x, y)) for x, y in list(t.exterior.coords)[:3]]
                        if t.area > 1e-4 and any(h > float(ground(x, y)) + .004 for x, y, h in c): (soft if on == 2 else tri).append(c)
        if not tri: continue
        for l in [room.exterior, *room.interiors]:
            l = list(LineString(l.coords).segmentize(1.).coords)
            for p, q in zip(l, l[1:]):
                a, e = (*p, top(*p)), (*q, top(*q)); low_ = [float(ground(*p)) - .3, float(ground(*q)) - .3]
                if max(a[2] - low_[0], e[2] - low_[1]) > .31: edge += [[a, e, (*q, low_[1])], [a, (*q, low_[1]), (*p, low_[0])]]
        if g.area < 8 and any(falls(d, walk_out(d, np.array(tri, float))) for d in D_): out += [flight(d, z) for d in D_]; continue     # it ends in the air after all
        out.append(row(b, tri, edge))
        if soft: out.append(row(b, soft, [], 'grass'))
    return out, low
def lines(g): return [l for l in (getattr(g, 'geoms', None) or [g]) if l.geom_type == 'LineString' and l.length > .01]
def triangles(J, b=None): return np.array([t for r in J.get('ramps', []) if b in (None, r['b']) for t in r['p']], float).reshape(-1, 3, 3)
def apply(J):
    """Adds `ramps` to the finished file and lifts what stands on them."""
    J['ramps'], low = build(J); R = triangles(J); J['about']['ramps'] = '{m: surface, b: the building they lead to, p: triangles [x, y, z, x, y, z, x, y, z] to walk on, side: the same for the upright edges}. z is in the heights of the terrain, NOT above it. Cars and people stand on them: use p as the collider. Things on a ramp already have their height above the terrain raised to it'
    area = shapely.union_all([Polygon(t[:, :2]) for t in R]).buffer(.01); shapely.prepare(area); lifted = 0
    def lift(x, y): return max([0.] + [float(h) - float(ground(x, y)) for h in over(R, x, y)])
    def astride(i):
        """Half on a ramp, half beside it."""
        if 'wall' in i[7]: return False
        M = meta(i[0])['size']; Q = [q for g in outline(i[0], *i[1:4], i[5]) for q in g.exterior.coords] or [turn(*i[1:4], u * M[0] * i[5] / 2, v * M[1] * i[5] / 2) for u in (-.9, .9) for v in (-.9, .9)]
        L = [lift(x, y) for x, y in Q] + [lift(i[1], i[2])]; return min(L) < .02 and max(L) > .07
    gone = [i for i in J['placements'] if astride(i)]; J['placements'] = [i for i in J['placements'] if i not in gone]
    for i in J['placements']:
        if 'wall' not in i[7] and area.contains(Point(i[1], i[2])) and (h := lift(i[1], i[2])) > .02: i[4] = round(i[4] + h, 3); lifted += 1
    n = len(J['flats']); J['flats'] = [f for f in J['flats'] if not (Point(f['p'][0], f['p'][1]).within(area) and all(lift(x, y) > .01 for x, y in zip(f['p'][::2], f['p'][1::2])))]
    print(len(low), 'doors above the ground,', len(J['ramps']), 'ramps,', len(R), 'triangles;', lifted, 'things lifted,', len(gone), 'astride an edge taken away:', *sorted({i[0] for i in gone}), ';', n - len(J['flats']), 'flats under them left out'); return J
def write(J, path):
    with open(path, 'w') as f: f.write('{\n' + ',\n'.join(json.dumps(k) + ': ' + ('[\n' + ',\n'.join(json.dumps(r, separators=(',', ':')) for r in v) + '\n]' if isinstance(v, list) else json.dumps(v, separators=(',', ':'))) for k, v in J.items()) + '\n}\n')
if __name__ == '__main__':
    J = json.load(open(HERE + '/out/malls.json'))
    if 'ramps' in J: sys.exit('the ramps are in the file already: run lay.py first')
    write(apply(J), HERE + '/out/malls.json')
