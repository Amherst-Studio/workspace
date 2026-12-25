"""The campus map and the small helpers every tool here uses. Same conventions as town/downtown/dt.py, from which the
helpers marked (dt) are copied: x east, y SOUTH, heading = compass degrees the front (-Y side) of a thing faces."""
import json, math, os, sys, subprocess
import numpy as np, shapely
from shapely.geometry import Polygon, MultiPolygon, LineString, MultiLineString, Point, box
from shapely import affinity
from shapely.ops import unary_union, linemerge
from scipy import ndimage as ND
D = os.path.dirname(os.path.abspath(__file__)); T = os.path.dirname(D); G = T + '/geo'; ROOT = os.path.dirname(T)
Z = np.load(T + '/map/umass-core.npz'); KIND, BLD, IDS, HGT = Z['kind'], Z['bld'], [str(i) for i in Z['ids']], Z['height']
X0, Y0 = float(Z['x0']), float(Z['y0']); X1, Y1 = X0 + KIND.shape[1] / 2, Y0 + KIND.shape[0] / 2
ROADS = json.loads(str(Z['roads'])); HALF = [2.85, 4.3, 5, 5.9, 7]; OPEN, BUILDING, STREET, PAVED, WALK = range(5)
REC = {r['id']: r for r in json.load(open(G + '/records/buildings.json'))}
AREA = box(X0 + 2, Y0 + 2, X1 - 2, Y1 - 2)

def ground(x, y):                                                                                                   # (dt)
    x, y = np.asarray(x, float), np.asarray(y, float); u = np.clip((x - X0) / 4, 0, HGT.shape[1] - 1.001); v = np.clip((y - Y0) / 4, 0, HGT.shape[0] - 1.001); i, j = u.astype(int), v.astype(int); a, b = u - i, v - j
    return (HGT[j, i] * (1 - a) + HGT[j, i + 1] * a) * (1 - b) + (HGT[j + 1, i] * (1 - a) + HGT[j + 1, i + 1] * a) * b
def slope(x, y, e=1.):
    """(rise per metre east, rise per metre south)"""
    return float(ground(x + e, y) - ground(x - e, y)) / (2 * e), float(ground(x, y + e) - ground(x, y - e)) / (2 * e)
def cell(x, y): return np.clip(((np.asarray(y, float) - Y0) * 2).astype(int), 0, KIND.shape[0] - 1), np.clip(((np.asarray(x, float) - X0) * 2).astype(int), 0, KIND.shape[1] - 1)
def kind(x, y): return KIND[cell(x, y)]
def vec(h): a = math.radians(h); return math.sin(a), -math.cos(a)
def turn(x, y, h, u, v):                                                                                            # (dt)
    f = vec(h); r = vec(h + 90); return x + r[0] * u + f[0] * v, y + r[1] * u + f[1] * v
def heading(x0, y0, x1, y1): return math.degrees(math.atan2(x1 - x0, -(y1 - y0))) % 360
def parts(g, t='Polygon'):
    if g is None or g.is_empty: return []
    if g.geom_type == t: return [g]
    return [q for a in getattr(g, 'geoms', []) for q in parts(a, t)]
def flat(p): return [round(float(c), 3) for q in p for c in q[:2]]
def pairs(p): return list(zip(p[::2], p[1::2]))

class Building:                                                                                                     # (dt)
    def __init__(s, r):
        s.id = r['id']; s.r = r; s.name = r.get('name') or ''; s.use = r.get('use') or ''; s.protected = bool(r.get('protected')); s.kind = r['kind']; s.h = r.get('height')
        ox, oy = r['origin']; s.ring = [(ox + a, oy - b) for a, b in r['ring']]; s.poly = max(parts(Polygon(s.ring).buffer(0)), key=lambda g: g.area)
        n = len(s.ring); f = r.get('front') or 0; s.front = (s.ring[f % n], s.ring[(f + 1) % n]); c = s.poly.centroid; s.x, s.y = c.x, c.y; s.model = f'{G}/out/landmarks/{s.id}.npz'
        s.model = s.model if os.path.exists(s.model) else None; s._z = None
    @property
    def z(s):
        """Height of the model's z = 0, as town/geo/engine/terrain.py datum() gives it, with the seat of the model."""
        if s._z is None:
            h = [float(ground(*q)) for q in s.ring] + [float(ground((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)) for a, b in zip(s.ring, s.ring[1:] + s.ring[:1])]; m = sum(h) / len(h); s._z = min(m + (max(h) - m) * .6, min(h) + 1.35) + (s.meta().get('seat') or 0)
        return s._z
    def meta(s):
        if not s.model: return {}
        sys.path.insert(0, G + '/lib'); from mesh import load; return load(s.model)[0]
    def wall(s, x, y):
        """Nearest outer wall: (point on it, outward heading)."""
        p = Point(x, y); best = None
        for a, b in zip(s.poly.exterior.coords, s.poly.exterior.coords[1:]):
            l = LineString([a, b])
            if l.length < .6: continue
            d = l.distance(p) - min(.5, l.length * .02)
            if best is None or d < best[0]: best = (d, l)
        l = best[1]; q = l.interpolate(l.project(p)); (ax, ay), (bx, by) = l.coords; h = (heading(ax, ay, bx, by) + 90) % 360; t = turn(q.x, q.y, h, 0, .3)
        return (q.x, q.y), (h + 180) % 360 if s.poly.contains(Point(t)) else h
BUILD = {i: Building(REC[i]) for i in IDS if i in REC}
# The Isenberg hub stands on ground the map still shows as paved
_h = json.load(open(T + '/review/umass-south/extra-isenberg-hub-outline.json')); HUB = Building(dict(id='extra-isenberg-hub', origin=_h['origin'], ring=_h['outline'], kind='large', front=0, name='Isenberg School, new hub', height=_h['roof']))
HUB._z = float(BUILD['toa-10618'].z); BUILD[HUB.id] = HUB
ALL = list(BUILD.values()); BTREE = shapely.STRtree([b.poly for b in ALL]); BUILT = unary_union([b.poly for b in ALL])

# Public map data already in this repository: (c) OpenStreetMap contributors, ODbL 1.0 (src/map.json)
_m = json.load(open(ROOT + '/src/map.json')); _in = lambda p: any(X0 < a < X1 and Y0 < b < Y1 for a, b in pairs(p))
OSM = dict(paths=[pairs(r[2]) for r in _m['roads'] if r[1] == -2 and _in(r[2])], tracks=[pairs(r[2]) for r in _m['roads'] if r[1] == -1 and _in(r[2])], lots=[Polygon(pairs(a[1])).buffer(0) for a in _m['areas'] if a[0] == 'lot' and _in(a[1])],
           fields=[Polygon(pairs(a[1])).buffer(0) for a in _m['areas'] if a[0] == 'field' and _in(a[1])], lawns=[Polygon(pairs(a[1])).buffer(0) for a in _m['areas'] if a[0] == 'park' and _in(a[1])])
POND = [Polygon(pairs(a[1])).buffer(0) for a in _m['areas'] if a[0] == 'lake' and _in(a[1])][0]
STREETS = unary_union([LineString(pairs(r[3])).buffer(HALF[r[1]], cap_style=1) for r in ROADS]); LANES = unary_union([LineString(pairs(r[3])).buffer(HALF[r[1]], cap_style=1) for r in ROADS if r[1] >= 1])

def region(mask, r0=0, c0=0, smooth=.6, tol=.35, least=.5):                                                          # (dt)
    B = []
    for j in range(mask.shape[0]):
        d = np.flatnonzero(np.diff(np.concatenate([[0], mask[j].astype(np.int8), [0]])))
        for a, b in zip(d[::2], d[1::2]): B.append(box(X0 + (c0 + a) / 2, Y0 + (r0 + j) / 2, X0 + (c0 + b) / 2, Y0 + (r0 + j + 1) / 2))
    if not B: return []
    g = shapely.union_all(B).buffer(-.02).buffer(.02 + smooth, join_style=1).buffer(-2 * smooth, join_style=1).buffer(smooth, join_style=1).simplify(tol); return [p for p in parts(g) if p.area > least]
_X, _Y = np.meshgrid(X0 + (np.arange(KIND.shape[1]) + .5) / 2, Y0 + (np.arange(KIND.shape[0]) + .5) / 2)
def raster(g, res=.5):
    """Mask of a geometry on the 0.5 m cells of the map."""
    m = np.zeros(KIND.shape, bool)
    for p in parts(g):
        b = p.bounds; j0, j1 = max(0, int((b[1] - Y0) * 2) - 1), int((b[3] - Y0) * 2) + 2; i0, i1 = max(0, int((b[0] - X0) * 2) - 1), int((b[2] - X0) * 2) + 2; w = np.s_[j0:j1, i0:i1]
        if m[w].size: m[w] |= shapely.contains_xy(p, _X[w], _Y[w])
    return m
def cached(name, make):
    """Slow steps are kept in out/cache (not committed)."""
    import pickle; f = f'{D}/out/cache/{name}.pkl'
    if os.path.exists(f): return pickle.load(open(f, 'rb'))
    v = make(); os.makedirs(os.path.dirname(f), exist_ok=True); pickle.dump(v, open(f, 'wb')); return v
