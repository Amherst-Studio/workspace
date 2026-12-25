"""One square of the towns dressed as the campus map, so that town/campus/plan.py (what may stand where, the triangle budget, the saved form) and
paving.py / planting.py work on it as they are.      use(square) puts the modules 'cm' and 'shape' in place; then import plan."""
import subprocess, types
from scipy import ndimage as ND
from shapely import affinity
from base import *
import base
SCAN = None
class Building:
    def __init__(s, i, g, k, p, r):
        s.id, s.poly, s.kind, s.protected = i, g, k, p; s.r = r or {}; s.name = ''; s.use = ''; s.h = s.r.get('height'); s.x, s.y = g.centroid.x, g.centroid.y; s.model = None; s._z = None
        if r: ox, oy = r['origin']; s.ring = [(ox + a, oy - b) for a, b in r['ring']]; n = len(s.ring); f = r.get('front') or 0; s.front = (s.ring[f % n], s.ring[(f + 1) % n]); m = f'{G}/out/landmarks/{i}.npz'; s.model = m if os.path.exists(m) else None
        else: c = list(g.exterior.coords); s.ring = c[:-1]; s.front = (c[0], c[1])
    @property
    def z(s):
        if s._z is None: h = SCAN(*np.array(s.ring + [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(s.ring, s.ring[1:] + s.ring[:1])]).T); s._z = float(min(h.mean() + (h.max() - h.mean()) * .6, h.min() + 1.35)) + ((s.meta().get('seat') or 0) if s.model else 0)
        return s._z
    def meta(s): sys.path.insert(0, G + '/lib'); from mesh import load; return load(s.model)[0]
def flat(p): return [round(float(c), 3) for q in p for c in q[:2]]
def use(b, ground_=None, walks=(), drives=(), roads=(), water=(), lines_=(), recs=None, half=()):
    """b: the piece of map (x0, y0, x1, y1); walks: (surface, material); drives: surfaces; lines_: centre lines with width for people."""
    global SCAN
    SCAN = ground_ or SCAN or Scan(); X0, Y0, X1, Y1 = b; cm = types.ModuleType('cm'); sh = types.ModuleType('shape'); z = box(*b); g = {k: getattr(base, k) for k in ('gzip', 'json', 'math', 'os', 'random', 'sys', 'zlib', 'np', 'shapely', 'Polygon', 'MultiPolygon', 'LineString', 'Point', 'box', 'unary_union', 'linemerge', 'parts', 'vec', 'turn', 'heading', 'pairs', 'T', 'G', 'ROOT', 'HALF')}
    def slope(x, y, e=1.): return float(SCAN(x + e, y) - SCAN(x - e, y)) / (2 * e), float(SCAN(x, y + e) - SCAN(x, y - e)) / (2 * e)
    cached_ = lambda n, f: f(); ALL = [Building(*r[:4], recs.get(r[0]) if recs else None) for r in half]; W = unary_union(list(water)); W = W if not W.is_empty else Point(-99999, 0).buffer(.1); S = unary_union(list(roads)); 
    by = {k: unary_union([a for a, m in walks if m == k]) for k in ('concrete', 'asphalt', 'gravel', 'brick', 'flag')}; foot = unary_union([a for a, m in walks]); dr = unary_union(list(drives)); SH = dict(walk=by, plaza=Polygon(), lot=Polygon(), drive=dr, lawn=[], foot=foot, all=unary_union([foot, dr]))
    N = types.SimpleNamespace(p={}, e={}); n = 0
    for l, w in lines_:
        c = list(l.coords); [N.p.__setitem__(n + i, q[:2]) for i, q in enumerate(c)]; [N.e.__setitem__((n + i, n + i + 1), dict(cls='walk', w=w)) for i in range(len(c) - 1)]; n += len(c)
    if not N.e: N.p.update({-1: (X0 - 900, Y0 - 900), -2: (X0 - 901, Y0 - 900)}); N.e[(-2, -1)] = dict(cls='walk', w=1)
    g.update(D=T + '/campus', X0=X0, Y0=Y0, X1=X1, Y1=Y1, KIND=np.zeros((int((Y1 - Y0) * 2), int((X1 - X0) * 2)), np.uint8), ground=SCAN, slope=slope, flat=flat, subprocess=subprocess, ND=ND, affinity=affinity, ALL=ALL, BTREE=shapely.STRtree([q.poly for q in ALL]), BUILT=unary_union([q.poly for q in ALL]), BUILD={q.id: q for q in ALL}, HUB=None, STREETS=S, LANES=S, POND=W, AREA=box(X0 + 2, Y0 + 2, X1 - 2, Y1 - 2), OSM={}, REC=recs or {}, cached=cached_, LOTS=[], DRIVES=[], PLAZAS=Polygon(), WIDE=dict(walk=1.5), FAC=Polygon(), LIBRARY=Polygon(), WOOD=Polygon())
    for m in (cm, sh): m.__dict__.update(g)
    sh.SH, sh.N = SH, N; sys.modules['cm'], sys.modules['shape'] = cm, sh
    if T + '/campus' not in sys.path: sys.path.append(T + '/campus')
    for k in ('plan', 'paving', 'planting'): sys.modules.pop(k, None)
    import plan; own = json.load(open(D + '/out/models/index.json')); plan.INDEX.update(own); plan.STREET_OWN = set(own); return plan
