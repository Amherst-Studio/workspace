"""What the ground of the two towns is made of, outside the parts already done: streets, buildings, water, lots, sites that stay as they are.
   from base import *        built once (about a minute), kept in out/cache/base_*.pkl (not committed)
Map metres: x east, y SOUTH; heading = compass degrees the front (-Y side) of a thing faces. Helpers with the same names as in town/campus/cm.py do the same."""
import gzip, json, math, os, pickle, random, sys, zlib
import numpy as np, shapely, shapely.affinity
from shapely.geometry import Polygon, LineString, Point, box, MultiPolygon
from shapely.ops import unary_union, linemerge, substring, nearest_points
D = os.path.dirname(os.path.abspath(__file__)); T = os.path.dirname(D); G = T + '/geo'; ROOT = os.path.dirname(T); sys.path[:0] = [D]
sys.path.append(G + '/engine')
from homes import Scan, HALF
import ground as GE                                                                                                  # how the game draws its roads: only the shapes are used
CENTRE = (-370., 1540.)                                                                                              # the crossing in the middle of Amherst
DONE = [box(-651, 1252, -98, 1858), box(-1517, -670, -514, 545)]                                                      # what downtown.json and campus.json reach, with their edges
def load(n): return json.load(gzip.open(f'{D}/data/{n}.json.gz'))
def pairs(p): return list(zip(p[::2], p[1::2]))
def parts(g, t='Polygon'):
    if g is None or g.is_empty: return []
    if g.geom_type == t: return [g]
    return [q for a in getattr(g, 'geoms', []) for q in parts(a, t)]
def lines(g): return parts(linemerge(g) if g.geom_type == 'MultiLineString' else g, 'LineString')
def vec(h): a = math.radians(h); return math.sin(a), -math.cos(a)
def turn(x, y, h, u, v): f = vec(h); r = vec(h + 90); return x + r[0] * u + f[0] * v, y + r[1] * u + f[1] * v
def heading(x0, y0, x1, y1): return math.degrees(math.atan2(x1 - x0, -(y1 - y0))) % 360
def rnd(*k): return random.Random(zlib.crc32('|'.join(map(str, k)).encode()) ^ 1759)                                 # 1759: the year Amherst became a town. The fixed seed of everything here.
def poly(p, holes=()): return max(parts(shapely.make_valid(Polygon(pairs(p), [pairs(h) for h in holes if len(h) > 5]))), key=lambda g: g.area, default=Polygon())
class Tree:
    """Shapes with quick questions."""
    def __init__(s, g): s.g = [q for p in g for q in (parts(p) or [p])] if not isinstance(g, np.ndarray) else list(g); s.t = shapely.STRtree(s.g)
    def near(s, q, d=0.): return [s.g[i] for i in (s.t.query(q, 'dwithin', d) if d else s.t.query(q, 'intersects'))]
    def hit(s, q, d=0.): return len(s.t.query(q, 'dwithin', d) if d else s.t.query(q, 'intersects')) > 0
    def area(s, q): return sum(s.g[i].intersection(q).area for i in s.t.query(q, 'intersects'))
    def dist(s, q): i = s.t.query_nearest(q); return s.g[i[0]].distance(q) if len(i) else 1e9
    def union(s, q, d=0.): return unary_union(s.near(q, d))
SQ = 1000.
def split(g, size=125.): return list(GE.split(np.array(parts(g) if not isinstance(g, list) else g, dtype=object), size))
FLATS = ('apt', 'apart', 'condo', 'hsg', 'housing', 'dorm', 'frat', 'soror', 'rooming', 'three', 'four', 'multi', 'town', 'resid', 'nursing', 'elder')
def make():
    m = json.load(open(ROOT + '/src/map.json')); S = load('survey'); R = json.load(open(G + '/records/buildings.json')); B = {}
    # ---- streets, the way town/geo/engine/ground.py draws them: survey surface + smoothed bands held inside it + rounded corners
    X = [poly(k[1], k[2]) for k in S['road'] if k[0] == 'RD-PAV']; sv = Tree(split(X)); edge = shapely.STRtree([LineString(c) for g in X for r in (g.exterior, *g.interiors) for c in zip(r.coords, r.coords[1:])])
    inside = lambda p: sv.t.query(p, 'intersects'); reach = box(-8800, -5700, 4600, 11800); roads = []; use = {}; big = {}
    for n, t, c in m['roads']:
        if t < 0: continue
        for v in {(round(a, 1), round(b, 1)) for a, b in pairs(c)}: use[v] = use.get(v, 0) + 1; big[v] = max(big.get(v, 0), t)
    for n, t, c in m['roads']:
        l = LineString(pairs(c))
        if t < 0 or l.length < 1 or not l.intersects(reach): continue
        a = np.array(pairs(c), float); keep = [i for i, v in enumerate(pairs(c)) if use[round(v[0], 1), round(v[1], 1)] > 1]; q, pin, ts, at = GE.resample(a, 1., keep); q = GE.smooth_line(q, pin, [2, 3, 4, 5, 6][t], .5 if n else 1.); w = np.full(len(q), HALF[t]); P = shapely.points(q); i = np.unique(inside(P)[0])
        if len(i): k, d = edge.query_nearest(P[i], return_distance=True, all_matches=False); c_ = np.full(len(q), 99.); c_[i[k[0]]] = d; w = np.minimum(w, np.maximum(np.minimum(2.4, w), c_ + .1))
        if len(q) > 9: w = np.convolve(np.pad(w, 4, 'edge'), np.ones(9) / 9, 'valid')
        roads.append(dict(name=n, type=t, line=LineString(q), w=w, keep=[tuple(a[i]) for i in keep]))
    H = np.concatenate([GE.hulls(np.array(r['line'].coords), r['w']) for r in roads]); node = [(x, y, 5. if big[x, y] <= 1 else 6. if big[x, y] == 2 else 7.) for (x, y), k in use.items() if k > 1 and big[x, y] >= 0 and reach.contains(Point(x, y))]
    raw = Tree(list(H) + sv.g); road = {}; x0, y0, x1, y1 = reach.bounds; s = 250.
    N = shapely.STRtree([Point(x, y) for x, y, _ in node])
    for i in range(int(x0 // s), int(x1 // s) + 1):
        for j in range(int(y0 // s), int(y1 // s) + 1):
            b = box(i * s, j * s, (i + 1) * s, (j + 1) * s); g = raw.union(b.buffer(16))
            if g.is_empty: continue
            f = [g]
            for k in N.query(b.buffer(14)):                                                                            # fillets at the junctions
                x, y, r = node[k]; d = g.intersection(Point(x, y).buffer(r + 11)); f.append(d.buffer(r, quad_segs=8).buffer(-r, quad_segs=8).intersection(Point(x, y).buffer(r + 9)))
            g = unary_union(f).buffer(.15).buffer(-.3).buffer(.15).simplify(.004).intersection(b); road[i, j] = parts(g)
    B['road'] = [q for v in road.values() for q in v]; B['roads'] = roads; B['unpaved'] = [poly(k[1]) for k in S['road'] if k[0] != 'RD-PAV']
    # ---- buildings
    rec = []; prot = []; site = []; done = unary_union(DONE)
    for r in R:
        ox, oy = r['origin']; g = shapely.make_valid(Polygon([(ox + a, oy - b) for a, b in r['ring']])); g = max(parts(g), key=lambda q: q.area, default=None)
        if g is None: continue
        rec.append((r['id'], g, r['kind'], bool(r.get('protected'))))
    ids = {r[0] for r in rec}; known = shapely.STRtree([r[1] for r in rec])
    for b in m['buildings']:                                                                                           # footprints of the map that have no record: the outlying ones
        c = b[7] if len(b) > 7 else None
        if c and len(c) >= 6 and reach.contains(Point(c[0], c[1])):
            g = poly(c)
            if g.area > 4 and not any(rec[i][1].intersection(g).area > .3 * g.area for i in known.query(g, 'intersects')): rec.append(('map', g, 'map', False))
    B['rec'] = rec
    # ---- lots: outlines only; the ones where several homes stand are shared out by the nearest wall
    L = [q for t, c in load('lots') for q in [poly(c)] if q.area > 60]; B['lots'] = L; LT = shapely.STRtree(L); homes = []; H_ = load('homes'); kinds = {r['id']: r for r in R}
    for i, g, k, p in rec:
        r = kinds.get(i)
        if p or r is None or done.intersects(g): continue
        u = ((r.get('use') or '') + ' ' + (r.get('style') or '')).lower().replace('chapter', ''); flat = k == 'large' and any(w in u for w in FLATS) and H_.get(i, {}).get('style') != 'barn'
        if k != 'house' and not flat: continue
        v = H_.setdefault(i, {})
        if not v.get('door'):                                                                                          # five homes the builder gives no door: the middle of the front
            ring = [(r['origin'][0] + a, r['origin'][1] - b) for a, b in r['ring']]; n = len(ring); f = r.get('front') or 0; a, b = ring[f % n], ring[(f + 1) % n]; m_ = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); hd = heading(*a, *b) + 90; v['door'] = [*m_, (hd + (180 if g.contains(Point(turn(*m_, hd, 0, .3))) else 0)) % 360]
        homes.append(dict(id=i, g=g, flat=flat, year=int(r.get('year') or 0), area=r.get('area') or g.area, town=r['town'], stories=r.get('stories') or 1, **{a: b for a, b in H_[i].items() if a != 'error'}))
    lot = {}
    for a, h in enumerate(homes):
        k = [j for j in LT.query(h['g'], 'intersects')]; j = max(k, key=lambda j: L[j].intersection(h['g']).area, default=None); h['lot'] = j; lot.setdefault(j, []).append(a)
    for j, v in lot.items():
        for a in v:
            h = homes[a]; q = L[j] if j is not None else h['g'].buffer(22); q = q.intersection(h['g'].buffer(70 if h['town'] == 'hadley' or q.area > 6000 else 45))
            for b in v:
                if b == a or len(v) == 1: continue
                o = homes[b]['g']
                if o.distance(h['g']) < 90:                                                                            # the half of the plane nearer to this house
                    p0, p1 = nearest_points(h['g'], o); dx, dy = p1.x - p0.x, p1.y - p0.y; d = math.hypot(dx, dy)
                    if d < .3: c0, c1 = h['g'].centroid, o.centroid; dx, dy = c1.x - c0.x, c1.y - c0.y; d = math.hypot(dx, dy) or 1
                    mx, my, ux, uy = (p0.x + p1.x) / 2, (p0.y + p1.y) / 2, dx / d, dy / d; q = q.difference(Polygon([(mx - uy * 300, my + ux * 300), (mx + uy * 300, my - ux * 300), (mx + uy * 300 + ux * 400, my - ux * 300 + uy * 400), (mx - uy * 300 + ux * 400, my + ux * 300 + uy * 400)]))
            h['yard'] = max(parts(q), key=lambda p: p.intersection(h['g'].buffer(2)).area, default=h['g'].buffer(8))
    B['homes'] = homes
    # ---- protected sites: the building with 1 m of air, the view of its front, its lot within 40 m
    for (i, g, k, p) in rec:
        if not p: continue
        prot.append(g); near = g.buffer(40); r = kinds[i]; v = [L[j] for j in LT.query(g, 'intersects') if L[j].intersection(g).area > .5 * g.area]; q = unary_union([a.intersection(near) for a in v] + [g.buffer(3)]); ox, oy = r['origin']; ring = [(ox + a, oy - b) for a, b in r['ring']]; n = len(ring); f = r.get('front') or 0; (ax, ay), (bx, by) = ring[f % n], ring[(f + 1) % n]; l = math.hypot(bx - ax, by - ay) or 1; nx, ny = -(by - ay) / l, (bx - ax) / l
        if g.contains(Point((ax + bx) / 2 + nx * .5, (ay + by) / 2 + ny * .5)): nx, ny = -nx, -ny
        site.append(unary_union([q, Polygon([(ax, ay), (bx, by), (bx + nx * 14, by + ny * 14), (ax + nx * 14, ay + ny * 14)]).buffer(.01)]))
    own = Tree([h['g'] for h in homes]); st = []                                                                       # on a lot shared with homes the site is only the part nearer to the protected building
    for g, q in zip(prot, site):
        for o in own.near(q):
            q = q.difference(o.buffer(max(2., min(12., o.distance(g) / 2)))) if o.distance(g) > 2.2 else q
        st.append(q)
    B['prot'] = prot; B['site'] = [p for q in st for p in parts(q)]
    # ---- water
    W = [poly(a[1]) for a in m['areas'] if a[0] == 'lake'] + [poly(k[1]) for k in S['water'] if k[0] in ('POND', 'WATER', 'RETENT')] + [LineString(pairs(k[1])).buffer(1.0 if k[0] == 'STREAM' else 3.) for k in S['stream']]
    B['water'] = split([q for g in W if g.intersects(reach) for q in parts(shapely.make_valid(g))])
    B['farm'] = [poly(a[1]) for a in m['areas'] if a[0] in ('farm',) and len(a[1]) >= 6]; B['green'] = [poly(a[1]) for a in m['areas'] if a[0] in ('park', 'field') and len(a[1]) >= 6]; B['lot'] = [poly(a[1]) for a in m['areas'] if a[0] == 'lot' and len(a[1]) >= 6]
    B['tracks'] = [(r[1], LineString(pairs(r[2]))) for r in m['roads'] if r[1] < 0 and len(r[2]) > 3 and LineString(pairs(r[2])).intersects(reach)]
    return sort_out(B)
def mid(a, b): return (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
def foot(h):
    """Where one stands at the bottom of the steps of the front door, and the way one looks from there."""
    x, y, hd = h['door']; best = None; p = Point(x, y); po = [poly(q) for q in h.get('porch', []) + h.get('decks', []) if poly(q).distance(p) < .8]; near = unary_union(po + [p.buffer(.4)])
    for q in h.get('steps', []):
        c = pairs(q)
        if len(c) < 4: continue
        a, b = mid(c[0], c[3]), mid(c[1], c[2]); d = near.distance(Point(a)) + .15 * p.distance(Point(a))
        if d < 2.6 and (best is None or d < best[0]): best = (d, b, heading(*a, *b) if math.dist(a, b) > .05 else hd)
    if best:                                                                                                          # a landing, then the flight that starts at its edge
        _, b, hd = best
        for _ in range(3):
            n = [(math.dist(b, mid(c[0], c[3])), mid(c[0], c[3]), mid(c[1], c[2])) for c in (pairs(q) for q in h.get('steps', [])) if len(c) >= 4]; n = [v for v in n if v[0] < .25 and math.dist(v[1], v[2]) > .1 and math.dist(v[2], b) > .1]
            if not n: break
            _, a, c = min(n); b, hd = c, heading(*a, *c)
        return (*b, hd)
    if po: l = LineString([turn(x, y, hd, 0, .1), turn(x, y, hd, 0, 9)]).intersection(unary_union(po)); d = max([math.dist((x, y), c) for v in lines(l) for c in v.coords] or [0]); return (*turn(x, y, hd, 0, d), hd)
    return x, y, hd
def sort_out(B):
    """Which of the records are homes to serve. The rest is counted in B['left'] and gets no drive and no walk."""
    H = B['homes']; RD = Tree(B['road']); ST = Tree(B['site']); GT = shapely.STRtree([r[1] for r in B['rec']]); lots = {}; left = {}
    def long_(g): c = g.minimum_rotated_rectangle.exterior.coords; a, b = sorted((math.dist(c[0], c[1]), math.dist(c[1], c[2]))); return b > 19 and b / max(a, .1) > 2.7
    for h in H: h['lot'] is not None and lots.setdefault(int(h['lot']), []).append(h)
    WT = Tree(B['water']); BG = [r[1] for r in B['rec']]
    for h in H:
        o = [q for q in lots.get(int(h['lot']), []) if q is not h] if h['lot'] is not None else []; why = None; d = RD.dist(h['g'])
        if h['year'] == 0 and not h['flat'] and h.get('style') != 'multi_unit' and long_(h['g']) and (any(not long_(q['g']) for q in o) or len(o) > 2): why = 'a long farm building (greenhouse, tobacco barn) on the lot of a home'
        elif WT.area(h['g']) > .6 * h['g'].area or any(B['rec'][j][0] != h['id'] and BG[j].intersection(h['g']).area > .6 * h['g'].area for j in GT.query(h['g'], 'intersects')): why = 'inside another building or in water: a fault of the records'
        elif d > 400: why = 'no street of the game within 400 m'
        elif ST.hit(h['g'], 14):                                                                                       # shut in by the ground of a protected building
            z = h['g'].buffer(d + 30); f = z.difference(unary_union([p.buffer(.8) for p in ST.near(z)])); me = [p for p in parts(f) if p.intersects(h['g'])]
            if not any(p.intersects(RD.union(z)) for p in me): why = 'inside the ground of a protected site'
        if why: left.setdefault(why, []).append(h['id'])
        else:                                                                                                          # a door that opens into a building next to it: another door, or the middle of a free wall
            x, y, hd = foot(h); bad = lambda x, y, hd: len(GT.query(Point(turn(x, y, hd, 0, .35)).buffer(.3), 'intersects')) > 0 or len(GT.query(Point(turn(x, y, hd, 0, 1.2)), 'intersects')) > 0
            if bad(x, y, hd):
                q = [d_ for d_ in h.get('doors', []) if not bad(*foot(dict(h, door=d_)))]; c = list(h['g'].exterior.coords); w = []
                for a, b in zip(c, c[1:]):
                    if math.dist(a, b) > 1.8: m = mid(a, b); k = heading(*a, *b) + 90; k += 180 if h['g'].contains(Point(turn(*m, k, 0, .3))) else 0; bad(*m, k) or w.append((RD.dist(Point(turn(*m, k, 0, 1))), [*m, k % 360]))
                if q: h['door'] = q[0]
                elif w: h['door'] = min(w)[1]; h['moved'] = True
    B['left'] = left; gone = {i for v in left.values() for i in v}; B['homes'] = [h for h in H if h['id'] not in gone]; return B
def cached(n, f):
    if n == 'base': n = 'base_%08x' % zlib.crc32(open(D + '/base.py', 'rb').read())                                   # a change of this file makes a new one: an old outline of the streets is never used again
    p = f'{D}/out/cache/{n}.pkl'
    if os.path.exists(p): return pickle.load(open(p, 'rb'))
    v = f(); os.makedirs(D + '/out/cache', exist_ok=True); pickle.dump(v, open(p + '.tmp', 'wb'), 5); os.replace(p + '.tmp', p); return v
if __name__ == '__main__':
    import time; t = time.time(); [os.remove(D + '/out/cache/' + f) for f in os.listdir(D + '/out/cache') if f.startswith('base')] if os.path.isdir(D + '/out/cache') else 0; B = cached('base', make); print({k: len(v) for k, v in B.items()}, {k: len(v) for k, v in B['left'].items()}, 'doors moved', sum(h.get('moved', False) for h in B['homes']), 'flats', sum(h['flat'] for h in B['homes']), 'no lot', sum(h['lot'] is None for h in B['homes']), f'{time.time() - t:.0f} s')
