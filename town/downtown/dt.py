"""The map, the plan being drawn on it, and the tests that decide whether something may stand where it is put.
Map metres: x east, y SOUTH. Heading: compass degrees the front of a thing (its -Y side) faces: 0 north, 90 east, 180 south, 270 west.
For a car the heading is where its nose points."""
import json, math, os, random, sys, zlib
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point, box
from shapely import affinity
from scipy import ndimage as ND
D = os.path.dirname(os.path.abspath(__file__)); G = D + '/../geo'
SITE = os.environ.get('SITE', 'downtown'); HERE = D if SITE == 'downtown' else os.path.abspath(f'{D}/../{SITE}')         # the same tools lay out downtown and the malls
CORE = dict(downtown=(-620, 1280, -120, 1830), malls=(-3500, 3200, -2400, 4350))[SITE]; HALF = [2.85, 4.3, 5, 5.9, 7]
Z = np.load(f'{D}/../map/{SITE}.npz'); KIND, BLD, IDS, HGT = Z['kind'], Z['bld'], [str(i) for i in Z['ids']], Z['height']; X0, Y0 = float(Z['x0']), float(Z['y0']); ROADS = json.loads(str(Z['roads']))
REC = {r['id']: r for r in json.load(open(G + '/records/buildings.json'))}
OPEN, BUILDING, STREET, PAVED, WALK = range(5)
RAW = KIND                                                                        # the cells as surveyed; KIND is the same with the clean edges of ground.py inside the core
if os.path.exists(HERE + '/out/ground.npz') and not os.environ.get('RAW_GROUND'): _z = np.load(HERE + '/out/ground.npz'); KIND = _z['kind']; SURF = {k: shapely.from_wkb(_z[k].tobytes()) for k in ('walk', 'paved', 'lawn', 'street')}      # and the clean areas themselves

def ground(x, y):
    """Terrain height, straight lines between the 4 m samples."""
    x, y = np.asarray(x, float), np.asarray(y, float); u = np.clip((x - X0) / 4, 0, HGT.shape[1] - 1.001); v = np.clip((y - Y0) / 4, 0, HGT.shape[0] - 1.001); i, j = u.astype(int), v.astype(int); a, b = u - i, v - j
    return (HGT[j, i] * (1 - a) + HGT[j, i + 1] * a) * (1 - b) + (HGT[j + 1, i] * (1 - a) + HGT[j + 1, i + 1] * a) * b
def cell(x, y): return np.clip(((np.asarray(y, float) - Y0) * 2).astype(int), 0, KIND.shape[0] - 1), np.clip(((np.asarray(x, float) - X0) * 2).astype(int), 0, KIND.shape[1] - 1)
def kind(x, y): return KIND[cell(x, y)]
DRV = KIND.copy()                                                                 # the same map with the entrances added that cross a walk or a verge
def dkind(x, y): return DRV[cell(x, y)]
def open_mouth(p):
    """Makes the ground under an entrance drivable. p: its outline."""
    g = Polygon(p); b = g.bounds; u, v = np.meshgrid(np.arange(b[0], b[2] + .25, .25), np.arange(b[1], b[3] + .25, .25)); m = shapely.contains_xy(g.buffer(.1), u, v); j, i = cell(u[m], v[m]); q = np.isin(DRV[j, i], (OPEN, WALK)); DRV[j[q], i[q]] = PAVED
def vec(h): a = math.radians(h); return math.sin(a), -math.cos(a)                 # heading -> (dx, dy) on the map
def turn(x, y, h, u, v):
    """A point u to the right and v ahead of (x, y) for someone looking along heading h."""
    f = vec(h); r = vec(h + 90); return x + r[0] * u + f[0] * v, y + r[1] * u + f[1] * v
def heading(x0, y0, x1, y1): return math.degrees(math.atan2(x1 - x0, -(y1 - y0))) % 360

class Building:
    def __init__(s, r):
        s.id = r['id']; s.r = r; s.name = r.get('name'); s.use = r.get('use') or ''; s.protected = bool(r.get('protected')); s.kind = r['kind']; s.floors = r.get('stories'); s.h = r.get('height')
        ox, oy = r['origin']; s.ring = [(ox + a, oy - b) for a, b in r['ring']]; s.poly = Polygon(s.ring).buffer(0)
        if s.poly.geom_type != 'Polygon': s.poly = max(s.poly.geoms, key=lambda g: g.area)
        n = len(s.ring); f = r.get('front') or 0; s.front = (s.ring[f % n], s.ring[(f + 1) % n]); c = s.poly.centroid; s.x, s.y = c.x, c.y
BUILD = {i: Building(REC[i]) for i in IDS if i in REC}
def near_buildings(b):
    return [B for B in BUILD.values() if B.poly.bounds[0] < b[2] and B.poly.bounds[2] > b[0] and B.poly.bounds[1] < b[3] and B.poly.bounds[3] > b[1]]
LOCAL = near_buildings((CORE[0] - 90, CORE[1] - 90, CORE[2] + 90, CORE[3] + 90)); BTREE = shapely.STRtree([B.poly for B in LOCAL]); PROT = [B for B in LOCAL if B.protected]
def front_zone(B):
    """Ground between a hand-made building's front wall and its street."""
    (ax, ay), (bx, by) = B.front; L = math.hypot(bx - ax, by - ay); u = ((bx - ax) / L, (by - ay) / L); n = (-u[1], u[0]); mx, my = (ax + bx) / 2, (ay + by) / 2
    if B.poly.contains(Point(mx + n[0] * .5, my + n[1] * .5)): n = (-n[0], -n[1])
    d = min(14, (B.r.get('street') or 8) + 1); return Polygon([(ax, ay), (bx, by), (bx + n[0] * d, by + n[1] * d), (ax + n[0] * d, ay + n[1] * d)])
MAIN = shapely.union_all([LineString(list(zip(r[3][::2], r[3][1::2]))).buffer(HALF[r[1]]) for r in ROADS if r[1] >= 3])
def street_fronts(B):
    """Further walls of a hand-made building that look straight onto a main street."""
    out = []; ring = B.ring
    for (ax, ay), (bx, by) in zip(ring, ring[1:] + ring[:1]):
        L = math.hypot(bx - ax, by - ay)
        if L < 3: continue
        n = (-(by - ay) / L, (bx - ax) / L); mx, my = (ax + bx) / 2, (ay + by) / 2
        if B.poly.contains(Point(mx + n[0] * .3, my + n[1] * .3)): n = (-n[0], -n[1])
        ray = LineString([(mx + n[0] * .3, my + n[1] * .3), (mx + n[0] * 14, my + n[1] * 14)])
        if B.poly.intersects(ray) or not MAIN.intersects(ray): continue
        d = MAIN.distance(Point(mx, my)); out.append(Polygon([(ax, ay), (bx, by), (bx + n[0] * d, by + n[1] * d), (ax + n[0] * d, ay + n[1] * d)]))
    return out
_f = [(z, B) for B in PROT for z in [front_zone(B)] + street_fronts(B)]; FRONTS = [z for z, _ in _f]; FOWN = [B for _, B in _f]; FTREE = shapely.STRtree(FRONTS)
def region(mask, r0=0, c0=0, smooth=.6, tol=.35):
    """Cells -> smooth polygons on the map."""
    B = []
    for j in range(mask.shape[0]):
        d = np.flatnonzero(np.diff(np.concatenate([[0], mask[j].astype(np.int8), [0]])))
        for a, b in zip(d[::2], d[1::2]): B.append(box(X0 + (c0 + a) / 2, Y0 + (r0 + j) / 2, X0 + (c0 + b) / 2, Y0 + (r0 + j + 1) / 2))
    g = shapely.union_all(B); g = g.buffer(-.02).buffer(.02 + smooth, join_style=1).buffer(-2 * smooth, join_style=1).buffer(smooth, join_style=1).simplify(tol)
    return [p for p in (g.geoms if hasattr(g, 'geoms') else [g]) if p.area > .5]

INDEX = json.load(open(D + '/out/models/index.json')); OWN = {}                     # OWN: models of another folder -> that folder
for _d in ('campus', 'malls') if SITE == 'malls' else ():
    if os.path.exists(f'{D}/../{_d}/out/models/index.json'): _i = {k: v for k, v in json.load(open(f'{D}/../{_d}/out/models/index.json')).items() if k not in INDEX}; INDEX.update(_i); OWN.update({k: _d for k in _i})
# What the game already has: outline (width, depth, height). Named 'game/...' in the file.
GAME = dict(hydrant=(.4, .4, .8), mailbox=(.3, .5, 1.2), collection_box=(.6, .6, 1.3), wheeled_bin=(.6, .7, 1.1), crate=(.6, .45, .4), bench=(1.8, .6, .85), litter_bin=(.55, .55, 1.0), meter=(.2, .2, 1.4), bike_rack=(1.6, .5, .85),
            bollard=(.2, .2, 1.0), planter=(.9, .9, .9), news_boxes=(1.3, .5, 1.2), cabinet=(.9, .5, 1.3), cafe_set=(1.5, 1.5, .8), a_frame=(.6, .6, 1.0))
def meta(m):
    if m[:5] == 'game/': w, d, h = GAME[m[5:]]; return dict(kind='prop', size=[w, d, h], lo=[-w / 2, -d / 2, 0], hi=[w / 2, d / 2, h], solid=[[-w / 2, w / 2, -d / 2, d / 2]], skirt=.05, lie=False, tris=[400, 60])
    if m[:4] == 'kit/':
        if m not in INDEX:
            sys.path.insert(0, G + '/lib'); from mesh import load; k, L = load(f'{G}/out/kit/{m[4:]}.npz'); p = L[0]['pos']; lo, hi = p.min(0), p.max(0); wall = k['kind'] not in ('unit', 'rail', 'column', 'stair') or m[4:] in ('electric_meter', 'gas_meter', 'oil_fill', 'planter_box')
            INDEX[m] = dict(kind='wall' if wall else 'prop', size=[float(v) for v in hi - lo], lo=[float(v) for v in lo], hi=[float(v) for v in hi], solid=[] if k['kind'] in ('trim', 'door', 'window') or m[4:] in ('electric_meter', 'planter_box') else [[float(lo[0]), float(hi[0]), float(lo[1]), min(0., float(hi[1])) if wall else float(hi[1])]], skirt=.1, lie=False, tris=[len(a['pos']) // 3 for a in L])
        return INDEX[m]
    return INDEX[m]
def outline(m, x, y, h, scale=1.):
    """The solid parts of a model on the map."""
    P = []
    for a, b, c, d in meta(m)['solid']: P.append(Polygon([turn(x, y, h, -u * scale, -v * scale) for u, v in ((a, c), (b, c), (b, d), (a, d))]))      # model +X is to the LEFT of someone looking along its front (-Y)
    return P
def base(m, x, y, h, scale=1.):
    """(lowest, highest) terrain under the solid parts, against the terrain at the middle; for things that lie on the slope, against the sloping plane."""
    M = meta(m); q = []
    for a, b, c, d in (M['solid'] or [[M['lo'][0], M['hi'][0], M['lo'][1], M['hi'][1]]]): q += [turn(x, y, h, -u * scale, -v * scale) for u, v in ((a, c), (b, c), (b, d), (a, d), ((a + b) / 2, c), ((a + b) / 2, d))]
    q = np.array(q); g = ground(q[:, 0], q[:, 1]) - ground(x, y)
    if M['lie']:
        e = .6; sx, sy = (ground(x + e, y) - ground(x - e, y)) / (2 * e), (ground(x, y + e) - ground(x, y - e)) / (2 * e); g = g - (q[:, 0] - x) * sx - (q[:, 1] - y) * sy
    return float(g.min()), float(g.max())

class Grid:
    """Shapes by 8 m cell, for quick neighbours."""
    def __init__(s): s.c = {}; s.items = []
    def add(s, g, tag=None):
        i = len(s.items); s.items.append((g, tag)); b = g.bounds
        for u in range(int(b[0] // 8), int(b[2] // 8) + 1):
            for v in range(int(b[1] // 8), int(b[3] // 8) + 1): s.c.setdefault((u, v), []).append(i)
    def trunc(s, n):
        for k in s.c: s.c[k] = [i for i in s.c[k] if i < n]
        del s.items[n:]
    def near(s, g):
        b = g.bounds; return [s.items[i][0] for i in {i for u in range(int(b[0] // 8), int(b[2] // 8) + 1) for v in range(int(b[1] // 8), int(b[3] // 8) + 1) for i in s.c.get((u, v), ())} if s.items[i][0].intersects(g)]
    def hit(s, g, d=0., skip=None):
        b = g.bounds; seen = set()
        for u in range(int((b[0] - d) // 8), int((b[2] + d) // 8) + 1):
            for v in range(int((b[1] - d) // 8), int((b[3] + d) // 8) + 1): seen.update(s.c.get((u, v), ()))
        for i in sorted(seen):
            o, t = s.items[i]
            if (o.distance(g) < d if d > 0 else o.intersection(g).area > .002) and not (skip and skip(t)): return t if t is not None else 'something'
        return None

def bare_spots(items, flats, bays, least=25):
    """Paved ground more than 4.2 m from anything placed, drawn or parked: [(m2, x, y)]. Cracks, weeds and the plain sidewalk pattern do not count."""
    r0, c0 = int((CORE[1] - Y0) * 2), int((CORE[0] - X0) * 2); r1, c1 = int((CORE[3] - Y0) * 2), int((CORE[2] - X0) * 2); k = KIND[r0:r1, c0:c1]
    lots = ND.binary_opening(k == PAVED, np.hypot(*np.mgrid[-3:4, -3:4]) <= 3.2) | ND.binary_opening(k == WALK, np.hypot(*np.mgrid[-5:6, -5:6]) <= 5.2); used = np.zeros_like(lots)
    def mark(x, y):
        a, b = int((y - CORE[1]) * 2), int((x - CORE[0]) * 2)
        if 0 <= a < used.shape[0] and 0 <= b < used.shape[1]: used[a, b] = True
    for i in items:
        if i[7].get('block') != 'wear' and i[0] != 'valve_box': mark(i[1], i[2])
    for f in flats:
        if f.get('b') == 'wear' or f['m'] in ('joint', 'brick_joint', 'gum') or f.get('curb') or f.get('b') == 'sidewalks' and not (f.get('crosswalk') or f.get('band') or f.get('apron')): continue
        p = f['p']; [mark(p[a] + (p[a + 2] - p[a]) * t, p[a + 1] + (p[a + 3] - p[a + 1]) * t) for a in range(0, len(p) - 2, 2) for t in (0, .5, 1)]
    for b in bays: [mark(*turn(b['x'], b['y'], b['heading'], u, v)) for u in (-1, 0, 1) for v in (-2.4, -1.2, 0, 1.2, 2.4)]
    d = ND.distance_transform_edt(~used) / 2; e = lots & (d > 4.2); l, n = ND.label(e); L = []
    for i, s in enumerate(ND.find_objects(l), 1):
        q = l[s] == i; a = q.sum() / 4
        if a > least: g = (d[s] * q).argmax(); j, h = np.unravel_index(g, q.shape); L.append((a, CORE[0] + (s[1].start + h + .5) / 2, CORE[1] + (s[0].start + j + .5) / 2))
    return L
def bare_backs(items, bays, doors_):
    """Buildings whose back (over 6 m, not facing the street) has little within 4.5 m of it: [(building, metres, share dressed, first bare point)]."""
    pts = np.array([(i[1], i[2]) for i in items if i[7].get('block') not in ('wear', 'sidewalks')] + [(b['x'], b['y']) for b in bays] + [(d['x'], d['y']) for d in doors_]); out = []
    for B in LOCAL:
        if not (CORE[0] < B.x < CORE[2] and CORE[1] < B.y < CORE[3]) or B.poly.area < 45: continue
        (ax, ay), (bx, by) = B.front; L = math.hypot(bx - ax, by - ay); n0 = np.array([-(by - ay) / L, (bx - ax) / L]); mx, my = (ax + bx) / 2, (ay + by) / 2
        if B.poly.contains(Point(mx + n0[0] * .3, my + n0[1] * .3)): n0 = -n0
        ring = list(B.poly.exterior.coords); far = []
        for (ax, ay), (bx, by) in zip(ring, ring[1:]):
            q = math.hypot(bx - ax, by - ay)
            if q < 1: continue
            n1 = np.array([-(by - ay) / q, (bx - ax) / q])
            if B.poly.contains(Point((ax + bx) / 2 + n1[0] * .2, (ay + by) / 2 + n1[1] * .2)): n1 = -n1
            if n1 @ n0 < -.7: far += [(ax + (bx - ax) * t / q + n1[0] * 1.5, ay + (by - ay) * t / q + n1[1] * 1.5) for t in np.arange(.5, q, 1)]
        far = [p for p in far if not any(LOCAL[q].poly.contains(Point(p)) for q in BTREE.query(Point(p)))]
        if len(far) < 6: continue
        dd = np.sqrt(((np.array(far)[:, None] - pts[None]) ** 2).sum(2)).min(1); k = (dd < 4.5).mean()
        if k < .4: out.append((B, len(far), k, [p for p, d in zip(far, dd) if d >= 4.5]))
    return out
class Plan:
    def __init__(s, seed=1824):
        s.seed = seed; s.items = []; s.flats = []; s.bays = []; s.doors = []; s.areas = []; s.wires = []; s.mouths = []; s.lost = []; s.block = ''; s.lib = 'invented'
        s.solid = Grid(); s.zone = Grid(); s.bayg = Grid(); s.R = random.Random(seed)
    def begin(s, name): s.block = name; s.R = random.Random(zlib.crc32(name.encode()) ^ s.seed)
    def here(s): return [len(q) for q in (s.items, s.flats, s.bays, s.doors, s.wires, s.lost, s.solid.items, s.zone.items, s.bayg.items)]
    def back_to(s, n):
        for q, k in zip((s.items, s.flats, s.bays, s.doors, s.wires, s.lost), n): del q[k:]
        for q, k in zip((s.solid, s.zone, s.bayg), n[6:]): q.trunc(k)
    def cuts(s, P):
        """Would these shapes leave less than 1.5 m of walk, or less than 2.7 m of drive, where there was more?"""
        for g in P:
            c = g.centroid; b = g.bounds; u, v = np.meshgrid(np.arange(b[0], b[2] + .2, .2), np.arange(b[1], b[3] + .2, .2)); k = dkind(u, v); rd = max(b[2] - b[0], b[3] - b[1]) / 2
            for kinds, need, R in (((WALK,), .78, 6.4), ((PAVED, STREET), 1.36, 9.6)):
                if not np.isin(k, kinds).any(): continue
                R += rd / 2; h = .1 if R < 9 else .2; n = int(2 * R / h); x0, y0 = c.x - R, c.y - R; X, Y = np.meshgrid(x0 + (np.arange(n) + .5) * h, y0 + (np.arange(n) + .5) * h); W = np.isin(KIND[cell(X, Y)] if kinds == (WALK,) else dkind(X, Y), kinds); W = ND.binary_closing(np.pad(W, 8, 'edge'), iterations=2)[8:-8, 8:-8]
                near = s.solid.near(box(x0, y0, x0 + n * h, y0 + n * h)); e = lambda m: ND.distance_transform_edt(np.pad(m, 1, 'edge'))[1:-1, 1:-1] * h > need; O = np.zeros_like(W); new = np.zeros_like(W)
                for q, M in [(q, O) for q in near] + [(g, new)]:
                    b = q.buffer(h * .5).bounds; w = np.s_[max(0, int((b[1] - y0) / h)):int((b[3] - y0) / h) + 1, max(0, int((b[0] - x0) / h)):int((b[2] - x0) / h) + 1]
                    if M[w].size: M[w] |= shapely.contains_xy(q.buffer(h * .5), X[w], Y[w])
                lb, nb = ND.label(e(W) if kinds == (WALK,) else e(W & ~O)); la, _ = ND.label(e(W & ~O & ~new)); edge = np.zeros_like(W); edge[:3] = edge[-3:] = True; edge[:, :3] = edge[:, -3:] = True; close = ND.binary_dilation(new, iterations=int((need + .3) / h))
                for i in range(1, nb + 1):
                    m = lb == i
                    if not (m & close).any(): continue
                    got = [j for j in np.unique(la[m & (la > 0)]) if (la == j).sum() * h * h > 3 and ((la == j) & edge).sum() > 8]
                    if len(got) > 1 or not got and (m & edge).sum() > 20 or kinds != (WALK,) and (m & (la == 0) & ~close).sum() * h * h > 6: return 'cuts a walk' if kinds == (WALK,) else 'cuts a drive'
        return None
    # ---- things
    def why(s, m, x, y, h, scale=1., front=False, onwall=None, tight=.02, clear=True):
        """Reason why this may not stand here, or None."""
        M = meta(m); P = outline(m, x, y, h, scale)
        for g in P:
            for i in BTREE.query(g.buffer(1.02)):
                B = LOCAL[i]
                if onwall == B.id and not B.protected: continue
                d = B.poly.distance(g)
                if B.protected and d < 1.0: return f'{d:.2f} m from hand-made {B.id}'
                if B.poly.intersection(g).area > .01 or d < .03 and not onwall: return f'inside {B.id}'
            b = g.bounds; u, v = np.meshgrid(np.arange(b[0], b[2] + .25, .25), np.arange(b[1], b[3] + .25, .25)); k = kind(u, v)
            if ((k == STREET) & shapely.contains_xy(g.buffer(.05), u, v)).any(): return 'in a street lane'
            if not front and M['hi'][2] > .25:
                for i in FTREE.query(g):
                    if FRONTS[i].intersection(g).area > .02: return f'in front of hand-made {FOWN[i].id}'
            t = s.solid.hit(g.buffer(tight) if tight >= 0 else affinity.scale(g, 1 + tight, 1 + tight))
            if t: return 'on ' + str(t)
            if clear:
                t = s.zone.hit(g)
                if t: return 'blocks ' + str(t)
                t = s.bayg.hit(g)
                if t: return 'in a parking bay'
        if clear and P and M['hi'][2] > .1:
            t = s.cuts(P)
            if t: return t
        if M['kind'] != 'wall' and not (onwall and M['kind'] == 'wall'):
            lo, hi = base(m, x, y, h, scale); sk = M['skirt'] * scale + (.04 if not M['lie'] else .05)
            if lo < -sk: return f'floats {-lo:.2f} m'
            if hi > (.16 if M['kind'] == 'large' else .13 if not M['lie'] else .1): return f'buried {hi:.2f} m'
        return None
    def put(s, m, x, y, h=180., z=0., scale=1., jit=0., turn_=0., **f):
        """Place a model. jit: metres and turn_: degrees of seeded disorder."""
        if jit: x += s.R.uniform(-jit, jit); y += s.R.uniform(-jit, jit)
        if turn_: h += s.R.uniform(-turn_, turn_)
        opt = {k: f.pop(k) for k in ('onwall', 'clear', 'tight') if k in f}; w = s.why(m, x, y, h, scale, front=f.get('front', False), **opt)
        if w: s.lost.append((s.block, m, round(x, 1), round(y, 1), w)); return False
        for g in outline(m, x, y, h, scale): s.solid.add(g, m)
        if opt.get('onwall'): f['wall'] = opt['onwall']
        if meta(m)['lie']: f['lie'] = True
        s.items.append([m, round(x, 3), round(y, 3), round(h % 360, 1), round(z, 3), round(scale, 3), s.R.randrange(1 << 20), dict(f, block=s.block)]); return True
    def line(s, m, x0, y0, x1, y1, step=2.4, side=0, swap=None, skip=(), **f):
        """Fence-like run of panels from one point to the other; the front faces the right-hand side of the run when side=0."""
        L = math.hypot(x1 - x0, y1 - y0); n = max(1, round(L / step)); hd = heading(x0, y0, x1, y1); k = L / n / step
        for i in range(n):
            if i in skip: continue
            t = (i + .5) / n; mm = (swap or {}).get(i, m); s.put(mm, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, hd + 90 + side, scale=1 if abs(k - 1) < .012 else round(min(k, 1.0), 3), tight=-.12, **f)
    # ---- flat shapes
    def poly(s, mat, pts, h=.004, **f): s.flats.append(dict(m=mat, h=round(h, 4), p=[round(float(c), 3) for p in pts for c in p], b=s.block, **f))
    def strip(s, mat, pts, w, h=.004, **f): s.flats.append(dict(m=mat, h=round(h, 4), w=round(w, 3), p=[round(float(c), 3) for p in pts for c in p], b=s.block, **f))
    def rect(s, mat, x, y, hd, w, l, h=.004, **f): s.poly(mat, [turn(x, y, hd, u * w / 2, v * l / 2) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))], h, **f)
    def blot(s, mat, x, y, r, sq=.7, hd=None, h=.0035, n=14, **f):
        """An irregular stain, puddle or worn spot."""
        hd = s.R.uniform(0, 180) if hd is None else hd; a = [s.R.uniform(.72, 1.15) for _ in range(n)]; a = [(a[i - 1] + 2 * a[i] + a[(i + 1) % n]) / 4 for i in range(n)]
        s.poly(mat, [turn(x, y, hd, r * sq * a[i] * math.cos(6.2832 * i / n), r * a[i] * math.sin(6.2832 * i / n)) for i in range(n)], h, **f)
    def crack(s, pts, w=.025, mat='tar_seal', wob=.18, **f):
        """A crack, usually sealed with tar, that wanders between the points."""
        P = []
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            n = max(2, int(math.hypot(bx - ax, by - ay) / .8))
            for i in range(n): t = i / n; j = wob if i else wob * .3; P.append((ax + (bx - ax) * t + s.R.uniform(-j, j), ay + (by - ay) * t + s.R.uniform(-j, j)))
        s.strip(mat, P + [pts[-1]], min(w, .04), .003, **f)
    def patch(s, x, y, hd, w, l, mat='asphalt_patch', seal=True):
        s.rect(mat, x, y, hd, w, l, .003)
        if seal: q = [turn(x, y, hd, u * w / 2, v * l / 2) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))]; s.strip('tar_seal', q, .06, .0035)
    # ---- rules about space
    def keep(s, pts, what): s.zone.add(Polygon(pts) if not isinstance(pts, Polygon) else pts, what)
    def door(s, x, y, h, kind='service', w=1.1, deep=1.6, b=None):
        """A door that must stay reachable, on the wall at (x, y), opening towards heading h."""
        q = [turn(x, y, h, u, v) for u, v in ((-w / 2 - .1, .02), (w / 2 + .1, .02), (w / 2 + .1, deep), (-w / 2 - .1, deep))]; s.zone.add(Polygon(q), f'{kind} door'); s.doors.append(dict(x=round(x, 2), y=round(y, 2), heading=round(h % 360, 1), kind=kind, width=w, building=b, block=s.block))
    def area(s, name, use, **k): s.areas.append(dict(name=name, use=use, block=s.block, **k))
    # ---- parking
    def bay(s, x, y, h, l=5.2, w=2.6, kind='car', car=None, lot='', **k):
        """One parking bay; the car's nose points along h. Returns its outline."""
        q = Polygon([turn(x, y, h, u * w / 2, v * l / 2) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); s.bayg.add(q, 'bay')
        s.bays.append(dict(x=round(x, 2), y=round(y, 2), heading=round(h % 360, 1), length=round(l, 2), width=round(w, 2), kind=kind, car=bool(s.R.random() < .6 if car is None else car), seed=s.R.randrange(1 << 20), lot=lot, block=s.block, **k)); return q
    def row(s, x0, y0, x1, y1, n=None, w=2.6, l=5.2, slant=0, special=None, skip=(), stops=True, wear=.3, park=.6, lot='', paint='paint_white', back_line=False, reverse=False, flags=None):
        """Bays side by side along the line where the noses stop; the bays lie on its RIGHT-hand side. special {i: 'accessible'|'aisle'|'permit'|'ev'|'none'}."""
        L = math.hypot(x1 - x0, y1 - y0); hd = heading(x0, y0, x1, y1); n = n or int((L + .05) / (w / math.cos(math.radians(slant)))); pitch = w / math.cos(math.radians(slant)); special = special or {}; nose = hd - 90 + slant; off = (L - n * pitch) / 2; out = []
        F = lambda i, v: turn(*turn(x0, y0, hd, 0, off + i * pitch), nose, 0, -v); lines = set()
        for i in range(n):
            k = special.get(i, 'car')
            if i in skip: continue
            c = turn(*turn(x0, y0, hd, 0, off + (i + .5) * pitch), nose, 0, -l / 2 - math.tan(math.radians(abs(slant))) * w / 2); lines |= {i, i + 1}
            if k == 'aisle':
                p = 'paint_blue' if 'accessible' in (special.get(i - 1), special.get(i + 1)) else paint
                for j in range(6): t0 = .15 + j * l / 6.2; a = F(i, t0); b = F(i + 1, t0 + .75); s.strip(p, [a, b], .1, .0045, wear=wear)
                s.zone.add(Polygon([F(i, .1), F(i + 1, .1), F(i + 1, l), F(i, l)]), 'access aisle'); continue
            if k == 'none': continue
            s.bay(*c, nose + (180 if reverse else 0), l, w, k, car=s.R.random() < (park if k == 'car' else park * .45), lot=lot, **(flags or {}))
            if k == 'accessible': s.symbol('accessible', *turn(*c, nose, 0, -l * .22), nose, 1.25, wear=wear * .6)
            if k == 'ev': s.rect('paint_green', *turn(*c, nose, 0, -l * .2), nose, w - .5, 1.6, .004, wear=wear + .1)
            if stops is True or (isinstance(stops, (set, list, tuple)) and i in stops):
                if s.R.random() > .06: p = turn(*c, nose, 0, l / 2 - .55); s.put('wheel_stop', *p, nose + 180, turn_=2.2, jit=.04, clear=False)
        for i in sorted(lines): s.strip('paint_blue' if 'accessible' in (special.get(i - 1), special.get(i)) else paint, [F(i, .05), F(i, l)], .1, .004, wear=round(min(.9, wear * s.R.uniform(.7, 1.4)), 2))
        if back_line: s.strip(paint, [F(0, .05), F(n, .05)], .1, .004, wear=wear)
        return hd, nose
    def curbside(s, x0, y0, x1, y1, n=None, l=6.4, w=2.3, park=.7, lot='street', wear=.3, tee=True, special=None):
        """Parallel bays from one point to the other, cars nose towards the second, the line is their middle."""
        L = math.hypot(x1 - x0, y1 - y0); hd = heading(x0, y0, x1, y1); n = n or int(L / l); l = L / n; special = special or {}
        for i in range(n):
            if special.get(i) == 'none': continue
            s.bay(*turn(x0, y0, hd, 0, (i + .5) * l), hd, l, w, 'parallel' if i not in special else special[i], car=s.R.random() < park, lot=lot)
        if tee:
            for i in range(n + 1): a = turn(x0, y0, hd, 0, i * l); s.strip('paint_white', [turn(*a, hd, -w / 2, 0), turn(*a, hd, w / 2, 0)], .1, .004, wear=wear); s.strip('paint_white', [turn(*a, hd, -w / 2, -.5), turn(*a, hd, -w / 2, .5)], .1, .0042, wear=wear)
    def symbol(s, what, x, y, h, size=1., mat=None, wear=.3):
        """Painted marks. They are read by someone looking along heading h."""
        P = lambda q: [turn(x, y, h, a * size, b * size) for a, b in q]
        if what == 'accessible':
            m = mat or 'paint_white'; s.poly('paint_blue', P([(-.62, -.62), (.62, -.62), (.62, .62), (-.62, .62)]), .0042, wear=wear); s.poly(m, P([(-.12 + .09 * math.cos(k * .785), .46 + .09 * math.sin(k * .785)) for k in range(8)]), .0048, wear=wear)
            for q in ([(-.12, .34), (-.12, .0), (.18, .0), (.28, -.32), (.4, -.28)], [(-.12, .2), (.12, .2)]): s.strip(m, P(q), .1 * size, .0048, wear=wear)
            s.strip(m, P([(-.04 + .3 * math.cos(1.9 + k * .42), -.12 + .3 * math.sin(1.9 + k * .42)) for k in range(11)]), .085 * size, .0049, wear=wear)
        elif what == 'arrow': s.poly(mat or 'paint_white', P([(-.1, -1.2), (.1, -1.2), (.1, .3), (.38, .3), (0, 1.25), (-.38, .3), (-.1, .3)]), .0042, wear=wear)
        elif what in ('arrow_left', 'arrow_right'):
            f = 1 if what == 'arrow_right' else -1; q = [(-.1, -1.2), (.1, -1.2), (.1, .25), (.45, .25), (.45, -.02), (1.0, .37), (.45, .78), (.45, .47), (-.1, .47)]; q = [(a * f, b) for a, b in q]; s.poly(mat or 'paint_white', P(q if f > 0 else q[::-1]), .0042, wear=wear)
        elif what == 'stop_bar': s.rect(mat or 'paint_white', x, y, h, size, .4, .0042, wear=wear)
    def words(s, t, x, y, h, size=.6, mat='paint_white', wear=.35, stretch=1.5):
        """Stencilled ground lettering, read by someone looking along h."""
        sys.path.insert(0, G + '/lib'); import letters; W, pos, _ = letters._layout(t, 'sans')
        for ch, at in pos:
            for tri in letters.glyph(ch, 'sans')[1]: s.poly(mat, [turn(x, y, h, (at + px - W / 2) * size, (pz - .5) * size * stretch) for px, pz in tri], .0042, wear=wear)
    def hatch(s, pts, mat='paint_yellow', step=.9, w=.12, ang=45, wear=.35, edge=True):
        """Diagonal hatching inside a polygon (no parking, turning clearance)."""
        g = Polygon(pts); c = g.centroid; b = g.bounds; R_ = math.hypot(b[2] - b[0], b[3] - b[1])
        for i in range(int(-R_ / step), int(R_ / step) + 1):
            l = LineString([turn(c.x, c.y, ang, i * step, -R_), turn(c.x, c.y, ang, i * step, R_)]).intersection(g)
            for q in (l.geoms if hasattr(l, 'geoms') else [l]):
                if q.length > .3: s.strip(mat, list(q.coords), w, .004, wear=wear)
        if edge: s.strip(mat, list(g.exterior.coords), w, .0042, wear=wear)
    def curb(s, pts, h=.08, w=.15, mat='granite', **f): s.strip(mat, pts, w, h, curb=True, **f)
    def island(s, pts, mat='mulch', curb='concrete_curb', tree=None, grow=()):
        """Raised planted island with its curb, optional trees at the given points."""
        s.poly(mat, pts, .05, raised=True); s.curb(list(pts) + [pts[0]], .13, .15, curb)
        for p in tree or (): s.put('young_tree', *p, s.R.uniform(0, 360), scale=s.R.uniform(.8, 1.12), tree=True)
        for p in grow: s.put('weeds', *p, s.R.uniform(0, 180))
    def wire(s, a, b, sag=.5, r=.012): s.wires.append([*[round(v, 2) for v in a], *[round(v, 2) for v in b], round(sag, 2), r])       # each end (x, y, metres above the ground there)
    def pole(s, x, y, h, kind='pole_utility', posters=False, **f):
        ok = s.put(kind, x, y, h, **f)
        return [(*turn(x, y, h, -u, -v), z) for u, v, z in ((-1.05, .17, 10.42), (0, 0, 11.12), (1.05, .17, 10.42), (0, -.18, 8.3), (0, -.2, 7.0))] if ok else None
    def span(s, A, B, sag=.7, which=(0, 1, 2, 3, 4)):
        if A and B:
            a, b = [A[i] for i in which], [B[i] for i in which]
            if 0 in which and 2 in which and math.dist(a[0][:2], b[0][:2]) + math.dist(a[2][:2], b[2][:2]) > math.dist(a[0][:2], b[2][:2]) + math.dist(a[2][:2], b[0][:2]): b[0], b[2] = b[2], b[0]
            for i, (p, q) in enumerate(zip(a, b)): s.wire(p, q, sag * (1 + .15 * i), .008 if i < 3 else .02)
    def data(s):
        for k, m in enumerate(s.mouths):                                        # an entrance ends at the wall
            g = Polygon(m); near = [LOCAL[q].poly for q in BTREE.query(g) if LOCAL[q].poly.intersection(g).area > .005]
            if near: g = max(getattr(q := g.difference(shapely.union_all(near).buffer(.03)), 'geoms', [q]), key=lambda t: t.area); s.mouths[k] = [[round(a, 2) for a in c] for c in list(g.exterior.coords)[:-1]]
        return dict(placements=s.items, flats=s.flats, bays=s.bays, doors=s.doors, mouths=s.mouths, models={i[0]: dict(tris=meta(i[0])['tris']) for i in s.items})
    def save(s, path):
        used = sorted({i[0] for i in s.items}); M = {}
        for m in used: k = meta(m); M[m] = dict(file=None if m[:5] == 'game/' else ('town/geo/out/kit/' + m[4:] if m[:4] == 'kit/' else f'town/{OWN.get(m, "downtown")}/out/models/' + m) + '.npz', size=[round(v, 2) for v in k['size']], tris=k['tris'], solid=k['solid'], skirt=k['skirt'], lie=k['lie'], kind=k['kind'])
        
        if SITE == 'downtown': import ground as clean; clean.fields(s)
        J = dict(about=dict(units='metres; x grows east, y grows SOUTH, as in town/map/MAP.md', heading='compass degrees the front (-Y side) of a model faces; for a bay, where the nose of the car points', height='above the terrain at (x, y)', placement='[model, x, y, heading, height, scale, seed, flags]',
                 flags='front: stands before a shop, drop it where the game places its own; wall: record id of the building it hangs on; lie: tilt it with the terrain, everything else stands upright; accent: colour for the role accent; tree: may be swapped for one of the game\'s trees; block: which block it belongs to',
                 flat='{m: material, h: height above ground, w: strip width (missing for a filled polygon), p: [x, y, x, y, ...], wear: share of the paint worn away, curb: a solid edge h high (h1: its height at the far end), raised: planted bed}; draped on the terrain, higher h on top', wires='[x, y, h, x, y, h, sag, radius]', mouths='outlines of lot entrances that cross a walk or verge of the map: drivable, and the game\'s own curb is to be left out there; `walks` has them cut in already',
                 walks='{m: surface, h: height of the surface above the terrain, edge: curb or plain, eh: height of the curb above the surface, use: walk or drive (lots, alleys, service drives), p: outline without holes, cut on a 48 m grid}, as in town/campus: all paving behind the curb line of the streets, inside the box, with clean edges. It takes the place of the walk and asphalt cells of the map. The curb itself is already in `flats` (curb), do not build it twice. Where two outlines of one surface touch, the line between them is a seam, not an edge',
                 lawn='outlines: old paved ground of the map that is green now', beds='the outlines of `lawn` that are narrow strips along a wall: a planted bed rather than grass', fill='{m: surface, p: outline}: open cells of the map that are paved now (or, at rounded street corners, street); inside `walks`, except for the street ones', seed=s.seed), models=M, placements=s.items, flats=s.flats, bays=s.bays, doors=s.doors, areas=s.areas, mouths=s.mouths, wires=s.wires, walks=s.walks, lawn=s.lawn, beds=s.beds, fill=s.fill)
        write_layout(J, path)


def write_layout(J, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w') as f:
        f.write('{\n'); K = list(J)
        for k in K:
            v = J[k]; f.write(json.dumps(k) + ': ');
            if isinstance(v, list): f.write('[\n' + ',\n'.join(json.dumps(r, separators=(',', ':')) for r in v) + '\n]')
            else: f.write(json.dumps(v, indent=0))
            f.write(',\n' if k != K[-1] else '\n')
        f.write('}\n')
