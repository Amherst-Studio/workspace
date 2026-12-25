"""The plan being drawn on the campus: what may stand where, and the file it is saved to. The class follows town/downtown/dt.py
(same calls, same output), with the clean shapes of shape.py in place of the map's cells."""
import random, zlib
from shape import *
INDEX = json.load(open(D + '/out/models/index.json')); OWN = set(INDEX)
def downtown():
    """Folder of the finished downtown kit; taken from its branch while that is not merged."""
    for d in (T + '/downtown', D + '/out/dt/town/downtown'):
        if os.path.exists(d + '/out/models/index.json'): return d
    os.makedirs(D + '/out/dt', exist_ok=True); subprocess.run(f'git -C {ROOT} archive origin/claude/dazzling-goodall-nzfp37 town/downtown | tar x -C {D}/out/dt', shell=True, check=True); return D + '/out/dt/town/downtown'
DT = downtown(); INDEX.update({k: v for k, v in json.load(open(DT + '/out/models/index.json')).items() if k not in INDEX})
GAME = dict(hydrant=(.4, .4, .8), collection_box=(.6, .6, 1.3), wheeled_bin=(.6, .7, 1.1), crate=(.6, .45, .4), bench=(1.8, .6, .85), litter_bin=(.55, .55, 1.0), bike_rack=(1.6, .5, .85), bollard=(.2, .2, 1.0), planter=(.9, .9, .9), news_boxes=(1.3, .5, 1.2), cabinet=(.9, .5, 1.3), cafe_set=(1.5, 1.5, .8), a_frame=(.6, .6, 1.0))
def meta(m):
    if m[:5] == 'game/': w, d, h = GAME[m[5:]]; return dict(kind='prop', size=[w, d, h], lo=[-w / 2, -d / 2, 0], hi=[w / 2, d / 2, h], solid=[[-w / 2, w / 2, -d / 2, d / 2]], skirt=.05, lie=False, tris=[400, 60])
    return INDEX[m]
def outline(m, x, y, h, scale=1.): return [Polygon([turn(x, y, h, -u * scale, -v * scale) for u, v in ((a, c), (b, c), (b, d), (a, d))]) for a, b, c, d in meta(m)['solid']]
def base(m, x, y, h, scale=1.):                                                                                     # (dt)
    M = meta(m); q = []
    for a, b, c, d in (M['solid'] or [[M['lo'][0], M['hi'][0], M['lo'][1], M['hi'][1]]]): q += [turn(x, y, h, -u * scale, -v * scale) for u, v in ((a, c), (b, c), (b, d), (a, d), ((a + b) / 2, c), ((a + b) / 2, d))]
    q = np.array(q); g = ground(q[:, 0], q[:, 1]) - ground(x, y)
    if M['lie']: sx, sy = slope(x, y, .6); g = g - (q[:, 0] - x) * sx - (q[:, 1] - y) * sy
    return float(g.min()), float(g.max())
# ---- things of the finished models that stand outside their outline: steps, canopy posts, terraces, benches
R4 = 4                                                                                                              # cells per metre
def model_mask():
    """Quarter-metre cells: 1 where a finished model has something between ankle and head height outside its outline, 2 where it has a floor of its own at the ground."""
    sys.path.insert(0, G + '/lib'); from mesh import load; M = np.zeros((KIND.shape[0] * 2, KIND.shape[1] * 2), np.uint8); rng = np.random.default_rng(1)
    for B in ALL:
        f = B.model or (G + '/out/landmarks/extra-isenberg-hub.npz' if B is HUB else None)
        if not f: continue
        _, L = load(f); P = L[0]['pos'].reshape(-1, 3, 3).astype(float); ox, oy = B.r['origin']; P = P * [1, -1, 1] + [ox, oy, B.z]; b = B.poly.bounds; lo = P[:, :, 2].min(1); g = ground(P[:, :, 0].mean(1), P[:, :, 1].mean(1)); P = P[(lo < g + 2.3)]
        e1, e2 = P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]; c = np.cross(e1, e2); A = np.linalg.norm(c, axis=1) / 2; up = np.abs(c[:, 2]) / np.maximum(2 * A, 1e-9) > .8; n = np.minimum(np.ceil(A * 40 + np.maximum(np.linalg.norm(e1, axis=1), np.linalg.norm(e2, axis=1)) * 6 + 1), 60000).astype(int)
        i = np.repeat(np.arange(len(P)), n); u, v = rng.random((2, len(i))); f_ = u + v > 1; u[f_], v[f_] = 1 - u[f_], 1 - v[f_]; q = P[i, 0] + e1[i] * u[:, None] + e2[i] * v[:, None]; z = q[:, 2] - ground(q[:, 0], q[:, 1]); out = ~shapely.contains_xy(B.poly.buffer(.06), q[:, 0], q[:, 1])
        for m, val in ((out & up[i] & (z > -.25) & (z < .16), 2), (out & (z > .16) & (z < 2.1), 1)):
            j, k = ((q[m, 1] - Y0) * R4).astype(int), ((q[m, 0] - X0) * R4).astype(int); w = (j >= 0) & (k >= 0) & (j < M.shape[0]) & (k < M.shape[1]); M[j[w], k[w]] = val
    return M
MODEL = cached('model', model_mask)
def tiles(g, s=48):
    """Hole-free pieces of a shape on a grid of s metres, kept small so that they follow the slope."""
    out = []
    for p in parts(g):
        b = p.bounds
        for i in range(int(b[0] // s), int(b[2] // s) + 1):
            for j in range(int(b[1] // s), int(b[3] // s) + 1):
                for q in parts(p.intersection(box(i * s, j * s, (i + 1) * s, (j + 1) * s))): out += solid_pieces(q)
    return out
def solid_pieces(q):
    if q.area < .02: return []
    if not q.interiors: return [q]
    r = Polygon(q.interiors[0]); x = r.representative_point().x; b = q.bounds; return [w for h in (box(b[0] - 1, b[1] - 1, x, b[3] + 1), box(x, b[1] - 1, b[2] + 1, b[3] + 1)) for p in parts(q.intersection(h)) for w in solid_pieces(p)]
def dense(p, step=4.):
    """The outline with a point at least every step metres, so that it can follow the terrain."""
    q = list(shapely.segmentize(p, step).exterior.coords)[:-1]; return q if Polygon(q).exterior.is_ccw else q[::-1]
class Near:
    """A large shape cut into tiles, for quick tests."""
    def __init__(s, g): s.p = tiles(g, 24); s.t = shapely.STRtree(s.p)
    def area(s, g): return sum(s.p[i].intersection(g).area for i in s.t.query(g))
    def hit(s, g): return len(s.t.query(g, 'intersects')) > 0
    def dist(s, g): i = s.t.query_nearest(g); return s.p[i[0]].distance(g) if len(i) else 1e9
CAR = unary_union([SH['lot'], SH['drive'], STREETS]).buffer(.02); FOOT = SH['foot']
class Lazy(dict):
    def __missing__(s, k): s[k] = Near(dict(foot=FOOT, lane=STREETS, car=CAR, lot=unary_union([SH['lot'], SH['drive']]), plaza=SH['plaza'], pond=POND)[k]); return s[k]
NR = Lazy()
PROT = [B for B in ALL if B.protected]
def front_zone(B):                                                                                                  # (dt)
    (ax, ay), (bx, by) = B.front; L = math.hypot(bx - ax, by - ay); u = ((bx - ax) / L, (by - ay) / L); n = (-u[1], u[0]); mx, my = (ax + bx) / 2, (ay + by) / 2
    if B.poly.contains(Point(mx + n[0] * .5, my + n[1] * .5)): n = (-n[0], -n[1])
    d = 14; return Polygon([(ax, ay), (bx, by), (bx + n[0] * d, by + n[1] * d), (ax + n[0] * d, ay + n[1] * d)])
FRONTS = [front_zone(B) for B in PROT]
def model_at(g, val=1):
    b = g.bounds; j0, j1, i0, i1 = int((b[1] - Y0) * R4), int((b[3] - Y0) * R4) + 1, int((b[0] - X0) * R4), int((b[2] - X0) * R4) + 1; m = MODEL[max(0, j0):j1, max(0, i0):i1]
    if not (m == val).any(): return False
    X, Y = np.meshgrid(X0 + (np.arange(max(0, i0), max(0, i0) + m.shape[1]) + .5) / R4, Y0 + (np.arange(max(0, j0), max(0, j0) + m.shape[0]) + .5) / R4); return bool(((m == val) & shapely.contains_xy(g.buffer(.12), X, Y)).any())
class Grid:                                                                                                         # (dt)
    def __init__(s): s.c = {}; s.items = []
    def cells(s, b, d=0): return [(u, v) for u in range(int((b[0] - d) // 8), int((b[2] + d) // 8) + 1) for v in range(int((b[1] - d) // 8), int((b[3] + d) // 8) + 1)]
    def add(s, g, tag=None): i = len(s.items); s.items.append((g, tag)); [s.c.setdefault(k, []).append(i) for k in s.cells(g.bounds)]
    def near(s, g, d=0): return [s.items[i] for i in {i for k in s.cells(g.bounds, d) for i in s.c.get(k, ())}]
    def hit(s, g, d=0.):
        for o, t in s.near(g, d):
            if (o.distance(g) < d if d > 0 else o.intersection(g).area > .002): return t or 'something'
        return None
def passage(x, y, h, solids, need=1.8, foot=None):
    """Widest free stretch of walk across the line through (x, y) at right angles to h, and what it was without the solids."""
    l = LineString([turn(x, y, h, -9, 0), turn(x, y, h, 9, 0)]); f = foot or NR['foot']; w = unary_union([f.p[i].intersection(l) for i in f.t.query(l)]); w = [q for q in parts(linemerge(w) if w.geom_type == 'MultiLineString' else w, 'LineString') if q.distance(Point(x, y)) < .3]
    if not w: return 9., 9.
    was = max(q.length for q in w); free = [q for v in w for q in parts(v.difference(unary_union(solids)), 'LineString')]; return max([q.length for q in free] or [0.]), was
SEG = [k for k in N.e]; SEGT = shapely.STRtree([LineString([N.p[a], N.p[b]]) for a, b in SEG])
class Plan:
    def __init__(s, seed=1863):
        s.seed = seed; s.items = []; s.flats = []; s.bays = []; s.doors = []; s.areas = []; s.wires = []; s.mouths = []; s.trees = []; s.shrubs = []; s.walks = []; s.lawn = []; s.lost = []; s.block = ''; s.tri = np.zeros((int((Y1 - Y0) // 25) + 2, int((X1 - X0) // 25) + 2), int)
        s.solid = Grid(); s.zone = Grid(); s.bayg = Grid(); s.trunk = Grid(); s.bed = Grid(); s.R = random.Random(seed)
    def begin(s, name): s.block = name; s.R = random.Random(zlib.crc32(name.encode()) ^ s.seed)
    def why(s, m, x, y, h, scale=1., tight=.03, clear=True, onwalk=False, oncar=False, wall=None, free=False):
        """Reason why this may not stand here, or None."""
        M = meta(m); P = outline(m, x, y, h, scale); tall = M['hi'][2] > .12
        if not (X0 + 3 < x < X1 - 3 and Y0 + 3 < y < Y1 - 3): return 'off the map'
        for g in P or [Point(x, y).buffer(.15)]:
            for i in BTREE.query(g.buffer(1.02)):
                B = ALL[i]; d = B.poly.distance(g)
                if B.protected and d < 1.0: return f'{d:.2f} m from hand-made {B.id}'
                if B.poly.intersection(g).area > .01 or d < .04 and wall != B.id: return f'inside {B.id}'
            if tall and any(f.intersection(g).area > .02 for f in FRONTS): return 'in front of a hand-made building'
            if tall and model_at(g): return 'on part of a finished model'
            if NR['pond'].hit(g): return 'in the pond'
            if tall and NR['lane'].area(g) > .003: return 'in a street lane'
            if tall and not oncar and NR['lot'].area(g) > .003: return 'on a lot or drive'
            t = s.solid.hit(g.buffer(tight) if tight >= 0 else affinity.scale(g, 1 + tight, 1 + tight))
            if t and P and not free: return 'on ' + t
            if any(q.distance(g) < .42 for q, _ in s.trunk.near(g, 1)): return 'on a trunk'
            if clear and P:
                t = s.zone.hit(g)
                if t: return 'blocks ' + t
                if s.bayg.hit(g): return 'in a parking bay'
            if tall and P and NR['foot'].area(g) > .004:
                if not onwalk: return 'on a walk'
                sol = [q for q, _ in s.solid.near(g, 3)] + [g]
                for i in SEGT.query(g.buffer(2.2)):
                    a, b = (N.p[v] for v in SEG[i]); l = LineString([a, b]); k = l.project(g.centroid); hd = heading(*a, *b)
                    for e in (-.6, 0, .6):
                        c = l.interpolate(min(l.length, max(0, k + e))); f, w = passage(c.x, c.y, hd, sol)
                        if f < min(1.85, w - .02): return 'cuts a walk'
        lo, hi = base(m, x, y, h, scale); sk = M['skirt'] * scale + (.04 if not M['lie'] else .05)
        if lo < -sk: return f'floats {-lo:.2f} m'
        if hi > (.16 if M['kind'] == 'large' else .13 if not M['lie'] else .1): return f'buried {hi:.2f} m'
        return None
    def load(s, x, y):
        """Near triangles in the fullest 100 m square round this point, on the 25 m steps the check uses."""
        i, j = int((x - X0) // 25), int((y - Y0) // 25); return max(s.tri[max(0, b):b + 4, max(0, a):a + 4].sum() for a in range(i - 3, i + 1) for b in range(j - 3, j + 1))
    def afford(s, x, y, t):
        if s.load(x, y) + t > 117000: return False
        s.tri[int((y - Y0) // 25), int((x - X0) // 25)] += t; return True
    def put(s, m, x, y, h=180., z=0., scale=1., jit=0., turn_=0., **f):
        if jit: x += s.R.uniform(-jit, jit); y += s.R.uniform(-jit, jit)
        if turn_: h += s.R.uniform(-turn_, turn_)
        opt = {k: f.pop(k) for k in ('clear', 'tight', 'onwalk', 'oncar', 'free') if k in f}; w = s.why(m, x, y, h, scale, wall=f.get('wall'), **opt)
        if w: s.lost.append((s.block, m, round(x, 1), round(y, 1), w)); return False
        if not s.afford(x, y, meta(m)['tris'][0]): s.lost.append((s.block, m, round(x, 1), round(y, 1), 'over the triangle budget')); return False
        for g in outline(m, x, y, h, scale): s.solid.add(g, m)
        if meta(m)['lie']: f['lie'] = True
        s.items.append([m, round(x, 2), round(y, 2), round(h % 360, 1), round(z, 3), round(scale, 3), s.R.randrange(1 << 20), dict(f, block=s.block)]); return True
    def line(s, m, x0, y0, x1, y1, step=2.4, side=0, skip=(), **f):
        L = math.hypot(x1 - x0, y1 - y0); n = max(1, round(L / step)); hd = heading(x0, y0, x1, y1); k = L / n / step; c = 0
        for i in range(n):
            if i not in skip: t = (i + .5) / n; c += s.put(m, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, hd + 90 + side, scale=1 if abs(k - 1) < .012 else round(min(k, 1.0), 3), tight=-.12, **f)
        return c
    def poly(s, mat, pts, h=.004, **f): s.flats.append(dict(m=mat, h=round(h, 4), p=[round(float(c), 2) for p in pts for c in p[:2]], b=s.block, **f))
    def shape(s, mat, g, h=.004, **f): [s.poly(mat, dense(p), h, **f) for p in tiles(g)]
    def strip(s, mat, pts, w, h=.004, **f): s.flats.append(dict(m=mat, h=round(h, 4), w=round(w, 3), p=[round(float(c), 2) for p in pts for c in p[:2]], b=s.block, **f))
    def rect(s, mat, x, y, hd, w, l, h=.004, **f): s.poly(mat, [turn(x, y, hd, u * w / 2, v * l / 2) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))], h, **f)
    def blot(s, mat, x, y, r, sq=.7, hd=None, h=.0035, n=14, **f):
        hd = s.R.uniform(0, 180) if hd is None else hd; a = [s.R.uniform(.72, 1.15) for _ in range(n)]; a = [(a[i - 1] + 2 * a[i] + a[(i + 1) % n]) / 4 for i in range(n)]
        s.poly(mat, [turn(x, y, hd, r * sq * a[i] * math.cos(6.2832 * i / n), r * a[i] * math.sin(6.2832 * i / n)) for i in range(n)], h, **f)
    def curb(s, pts, h=.08, w=.15, mat='granite', **f): s.strip(mat, pts, w, h, curb=True, **f)
    def keep(s, g, what): s.zone.add(g if isinstance(g, Polygon) else Polygon(g), what)
    def door(s, d):
        w = d['w']; q = Polygon([turn(d['x'], d['y'], d['h'], u, v) for u, v in ((-w / 2 - .35, .02), (w / 2 + .35, .02), (w / 2 + .35, 3.2 if d['main'] else 1.9), (-w / 2 - .35, 3.2 if d['main'] else 1.9))]); s.zone.add(q, 'a door')
        s.doors.append(dict(x=round(d['x'], 2), y=round(d['y'], 2), heading=round(d['h'] % 360, 1), kind='main' if d['main'] else 'service', width=round(w, 2), building=d['b'], block='doors'))
    def bay(s, x, y, h, l=5.2, w=2.6, kind='car', car=.6, lot=''):
        q = Polygon([turn(x, y, h, u * w / 2, v * l / 2) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); s.bayg.add(q, 'bay'); s.bays.append(dict(x=round(x, 2), y=round(y, 2), heading=round(h % 360, 1), length=round(l, 2), width=round(w, 2), kind=kind, car=bool(s.R.random() < car), seed=s.R.randrange(1 << 20), lot=lot, block=s.block)); return q
    # ---- planting
    def treewhy(s, x, y, r, wall=3.0, gap=None, walk=.75, onwalk=False):
        p = Point(x, y)
        if not (X0 + 3 < x < X1 - 3 and Y0 + 3 < y < Y1 - 3): return 'off the map'
        for i in BTREE.query(p.buffer(max(wall, 3.05))):
            if ALL[i].poly.distance(p) < max(wall, 3.05): return 'too near a wall'
        if any(f.distance(p) < 1 for f in FRONTS): return 'in front of a hand-made building'
        if model_at(p.buffer(1.5)): return 'on part of a finished model'
        if NR['pond'].dist(p) < 1.6: return 'in the pond'
        if NR['car'].dist(p) < 1.0: return 'on a drive'
        if not onwalk and NR['foot'].dist(p) < walk: return 'on a walk'
        if s.solid.hit(p.buffer(.5)) or s.zone.hit(p.buffer(.5)): return 'on something'
        for q, t in s.trunk.near(p, 13):
            if q.distance(p) < (gap if gap else .72 * (r + t[1])): return 'too near a tree'
        return None
    def tree(s, name, x, y, k=1., force_gap=None, wall=None, walk=.75, onwalk=False, ring=True):
        """A tree; k: its size against the grown one. Keeps its crown off the walls unless told otherwise."""
        T_ = FLORA[name]; r = T_['crown_radius'] * k
        if s.treewhy(x, y, r, wall if wall else min(5.5, .75 * r), force_gap, walk, onwalk): return False
        s.trunk.add(Point(x, y), (name, r)); s.trees.append([name, round(x, 2), round(y, 2), round(s.R.uniform(0, 360), 1), round(T_['height'] * k, 2), s.R.randrange(1 << 20)])
        if ring: s.blot('mulch', x, y, max(.55, min(1.5, .22 * r + .3)), .95, h=.012, n=12)
        return True
    def shrub(s, name, x, y, h=None, k=1., solid=True):
        if not (X0 + 3 < x < X1 - 3 and Y0 + 3 < y < Y1 - 3): return False
        T_ = FLORA[name]; g = Point(x, y).buffer(.42 if name != 'shrub_hedge_1' else .36, quad_segs=2)
        if s.solid.hit(g) or s.zone.hit(g) or model_at(g) or NR['foot'].area(g) > .03 or NR['car'].area(g) > .01 or BUILT_NEAR(g) or any(q.distance(g) < .5 for q, _ in s.trunk.near(g, 1)): return False
        if T_['height'] * k > .9 and any(f.intersects(g) for f in FRONTS): return False
        if not s.afford(x, y, T_['tris'][0]): return False
        s.solid.add(g, name); s.shrubs.append([name, round(x, 2), round(y, 2), round((s.R.uniform(0, 360) if h is None else h) % 360, 1), round(T_['height'] * k, 2), s.R.randrange(1 << 20)]); return True
    def hedge(s, pts, k=1., skip=0.):
        """Clipped hedge along the line, a section every 2 m, every second one turned round."""
        l = LineString(pts); n = int(l.length / 2.0 / k); c = 0
        for i in range(n):
            q = l.interpolate((i + .5) * l.length / n); a = l.interpolate(i * l.length / n); b = l.interpolate((i + 1) * l.length / n); hd = heading(a.x, a.y, b.x, b.y) + 90
            if s.R.random() >= skip: c += s.shrub('shrub_hedge_1', q.x, q.y, hd + 180 * (i % 2), k)
        return c
    def sound(s):
        """Outlines rounded to the centimetre can touch themselves: made whole again."""
        out = []; lost = 0.
        for w in s.walks:
            g = Polygon(pairs(w['p']))
            if g.is_valid: out.append(w); continue
            for q in parts(shapely.set_precision(shapely.make_valid(g), .01)):
                for h in solid_pieces(q):
                    h = shapely.set_precision(h, .01)
                    for z in parts(h):
                        r = [round(float(c), 2) for c in flat([v[:2] for v in z.exterior.coords[:-1]])]
                        if z.area > .02: out.append(dict(w, p=r)); lost -= Polygon(pairs(r)).buffer(0).area
            lost += shapely.make_valid(g).area
        if lost > 5: print('PAVING LOST in the repair of outlines', round(lost), 'm2')
        s.walks = out
    def save(s, path):
        s.sound()
        used = sorted({i[0] for i in s.items}); M = {}
        for m in used: k = meta(m); M[m] = dict(file=None if m[:5] == 'game/' else f'town/{"campus" if m in OWN else "downtown"}/out/models/{m}.npz', size=[round(v, 2) for v in k['size']], tris=k['tris'], solid=k['solid'], skirt=k['skirt'], lie=k['lie'], kind=k['kind'])
        J = dict(about=dict(format='as town/downtown/out/downtown.json, with walks, paths, lawn, trees and shrubs added', units='metres; x grows east, y grows SOUTH, as in town/map/MAP.md', heading='compass degrees the front (-Y side) of a model faces; for a bay, where the nose of the car points', height='above the terrain at (x, y)', placement='[model, x, y, heading, height, scale, seed, flags]', flags='lie: tilt it with the terrain, everything else stands upright; block: which part of the work it belongs to; accent: colour for the role accent',
                 flat='{m: material, h: height above ground, w: strip width (missing for a filled polygon), p: [x, y, x, y, ...], wear: share of the paint worn away, curb: a solid edge h high, street: the edge of a street of the map (leave it out where the game has its own curb), step: riser of a flight of steps}; draped on the terrain, higher h on top',
                 walks='{m: surface, h: height of the surface above the terrain, edge: what borders it, p: outline without holes, cut on a 48 m grid}; draped; together they are the whole paved ground outside the streets of the map', paths='{w: width, m: surface, c: class, p: centre line}: the lines the walks were made from, for people to walk along', lawn='old paved ground of the map that is grass now', trees='[name in town/flora/out3, x, y, heading, height in metres, seed]: scale the model to that height', shrubs='the same',
                 credit='Walk lines, pond and lots after OpenStreetMap, (c) OpenStreetMap contributors, ODbL 1.0', seed=s.seed), models=M, placements=s.items, flats=s.flats, bays=s.bays, doors=s.doors, areas=s.areas, mouths=s.mouths, wires=s.wires, walks=s.walks, paths=s.paths, lawn=s.lawn, trees=s.trees, shrubs=s.shrubs)
        with open(path, 'w') as f:
            f.write('{\n'); K = list(J)
            for k in K:
                v = J[k]; f.write(json.dumps(k) + ': ')
                f.write('[\n' + ',\n'.join(json.dumps(r, separators=(',', ':')) for r in v) + '\n]' if isinstance(v, list) else json.dumps(v, indent=0)); f.write(',\n' if k != K[-1] else '\n')
            f.write('}\n')
FLORA = {}
for _n in sorted(os.listdir(T + '/flora/out3')):
    if os.path.exists(f'{T}/flora/out3/{_n}/tree.json'): _j = json.load(open(f'{T}/flora/out3/{_n}/tree.json')); FLORA[_n] = dict(height=_j['height'], crown_radius=_j.get('crown_radius', _j.get('radius', 1)), tris=[t['total'] for t in _j['triangles']])
def BUILT_NEAR(g, d=.12):
    for i in BTREE.query(g.buffer(1.0)):
        if ALL[i].poly.distance(g) < (1.0 if ALL[i].protected else d): return True
    return False
