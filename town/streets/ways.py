"""A driveway and a front walk for every home.   -> out/cache/ways.pkl       town/geo/run.sh py ../streets/ways.py
Amherst: the surfaces of the 2009 survey, with a clean edge, wherever one serves the house. Else a route is looked for: from the garage door (or a place beside the
house) to the street, round walls, water, other drives and protected sites. Squares of 500 m that do not touch are worked at the same time, so that each drive knows its neighbours."""
import time
from concurrent.futures import ProcessPoolExecutor
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from lay import *
ROWS, SW = cached('street', None)
def tidy():
    """The sidewalks as they are laid: out to the curb where they touch the road, cut back from walls, water and protected ground, none laid twice; and the ones that are joined to a street."""
    o = []; t = shapely.STRtree([p[0] for p in SW]); C = {}
    for a, r in enumerate(SW):
        g = r[0]
        if RD.near(g, .5): r_ = RD.union(g, 1.5); g = g.union(unary_union([g, r_]).buffer(.3).buffer(-.3).difference(r_).intersection(g.buffer(.62)))
        cut = [p.buffer(.03) for p in BL.near(g, .03) + WA.near(g, .03) + RD.near(g, .03) + [DN]] + [p.buffer(1.06) for p in PROT.near(g, 1.1)] + [C[j].buffer(.01) for j in t.query(g, 'dwithin', .7) if j < a]; q = SITE.union(g)
        if not q.is_empty: cut.append(q if r[2] == 'inferred' else q.difference(RD.union(g, 7).buffer(6)))                 # a recorded sidewalk goes on in the street land in front of a protected house, never deeper
        g = g.difference(unary_union(cut)); C[a] = unary_union([p for p in parts(g.buffer(-.05).buffer(.05, join_style=2, mitre_limit=2).intersection(g)) if p.area > .3]); o += [(p, *r[1:]) for p in parts(C[a])]
    t = shapely.STRtree([p[0] for p in o]); a, b = t.query([p[0] for p in o], 'dwithin', .3); from scipy.sparse.csgraph import connected_components; n, lab = connected_components(coo_matrix((np.ones(len(a)), (a, b)), shape=(len(o),) * 2)); on = {lab[i] for i, p in enumerate(o) if RD.near(p[0], .3)}
    return o, [i for i in range(len(o)) if lab[i] in on]
SW, on_ = cached('sidewalks', tidy); SWT = Tree([p[0] for p in SW]); SWS = Tree([SW[i][0] for i in on_]); on_ = set(on_); STUB = Tree([p[0] for i, p in enumerate(SW) if i not in on_] or [Point(9e6, 0).buffer(.1)])
LT = Tree(B['lots']); PORCH = [[poly(p) for k in ('steps', 'porch', 'decks') for p in h.get(k, [])] for h in H]; PO = Tree([p for v in PORCH for p in v if p.area > .01])
RECS = json.load(open(G + '/records/buildings.json')); OUT = [r for r in RECS if r['kind'] == 'outbuilding' and not r.get('protected') and 26 < r['area'] < 110]; OUTG = [Polygon([(r['origin'][0] + a, r['origin'][1] - b) for a, b in r['ring']]) for r in OUT]; OUTT = shapely.STRtree(OUTG); del RECS
STATE = dict(drive=[], walk=[])                                                                                       # what stands so far: (surface, home, ...)
class Field:
    """Cells of a piece of ground with the price of crossing them; the cheapest way from one point to many."""
    def __init__(s, b, res, closed, price):
        s.x, s.y, s.r = b[0], b[1], res; s.n, s.m = int((b[2] - b[0]) / res) + 1, int((b[3] - b[1]) / res) + 1; X, Y = np.meshgrid(s.x + np.arange(s.n) * res, s.y + np.arange(s.m) * res); s.X, s.Y = X.ravel(), Y.ravel(); shapely.prepare(closed); s.free = ~shapely.contains_xy(closed, s.X, s.Y); s.c = np.ones(len(s.X), np.float32)
        for g, p in price:
            if not g.is_empty: shapely.prepare(g); k = shapely.contains_xy(g, s.X, s.Y); s.c[k] *= p
    def cell(s, x, y): return int(round((y - s.y) / s.r)) * s.n + int(round((x - s.x) / s.r)) if s.x <= x <= s.x + (s.n - 1) * s.r and s.y <= y <= s.y + (s.m - 1) * s.r else -1
    def open(s, x, y, d=1.6):
        k = s.cell(x, y)
        if k >= 0 and s.free[k]: return k
        q = np.hypot(s.X - x, s.Y - y); q[~s.free] = 99; k = int(q.argmin()); return k if q[k] < d else -1
    def run(s, a):
        I = np.arange(s.n * s.m).reshape(s.m, s.n); E = []
        for dx, dy, l in ((1, 0, 1.), (0, 1, 1.), (1, 1, 1.4142), (-1, 1, 1.4142), (2, 1, 2.236), (1, 2, 2.236), (-2, 1, 2.236), (-1, 2, 2.236)):
            u = I[:s.m - dy, max(0, -dx):s.n - max(0, dx)].ravel(); v = I[dy:, max(0, dx):s.n + min(0, dx)].ravel(); k = s.free[u] & s.free[v]
            if l > 2: w = (u + v) // 2; k &= s.free[w] & s.free[np.minimum(w + 1, len(s.free) - 1)]
            u, v = u[k], v[k]; E.append((u, v, (s.c[u] + s.c[v]) / 2 * l * s.r))
        u, v, w = (np.concatenate(q) for q in zip(*E)); s.d, s.p = dijkstra(coo_matrix((w, (u, v)), shape=(len(s.X),) * 2).tocsr(), directed=False, indices=a, return_predecessors=True); return s.d
    def way(s, b):
        o = [b]
        while s.p[o[-1]] >= 0: o.append(int(s.p[o[-1]]))
        return [(float(s.X[k]), float(s.Y[k])) for k in o[::-1]]
def pull(c, closed):
    """The way made taut: as few corners as the walls allow."""
    o = [c[0]]; i = 0
    while i < len(c) - 1:
        j = len(c) - 1
        while j > i + 1 and closed.intersects(LineString([c[i], c[j]])): j -= max(1, (j - i) // 8)
        o.append(c[j]); i = j
    return o
def dyn(k, g, d=0.): return [v for v in STATE[k] if v[0].distance(g) <= d] if len(STATE[k]) < 40 else [STATE[k][i] for i in STATE['t' + k].query(g, 'dwithin', d + 1e-6)]
def reindex():
    for k in ('drive', 'walk'): STATE['t' + k] = shapely.STRtree([v[0] for v in STATE[k]])
def mouth(e, inward):
    return e
def frontage(g, reach, r=2.):
    """Points on the edge of the streets round here with the direction off the road."""
    o = []; big = RD.union(g, reach)
    if big.is_empty: return o, big
    zone = g.buffer(reach); big = big.buffer(.02).buffer(-.02)
    for p in parts(big):
        for ring in (p.exterior, *p.interiors):
            for l in lines(LineString(ring.coords).intersection(zone)):
                for k in np.arange(.5, l.length, r):
                    q = l.interpolate(k); a, b = l.interpolate(max(0, k - .8)), l.interpolate(min(l.length, k + .8)); h = heading(a.x, a.y, b.x, b.y) + 90
                    if big.contains(Point(turn(q.x, q.y, h, 0, .4))): h += 180
                    if not big.intersects(Point(turn(q.x, q.y, h, 0, .4))) and abs(math.dist((a.x, a.y), (b.x, b.y)) - 1.6) < .15: o.append((q.x, q.y, h % 360))
    return o, big
def closed_for(z, me, clear, own=()):
    """What a way may not touch here: walls, porches, water, protected sites, the finished parts."""
    por = [q for q in PO.near(z) if not any(q is o or q.equals(o) for o in own)]; return unary_union([BL.union(z).buffer(clear + .3, quad_segs=3), unary_union(por).buffer(clear + .1, quad_segs=3), WA.union(z).buffer(clear + .6, quad_segs=3), SITE.union(z).buffer(clear + .1, quad_segs=2), DN.intersection(z)])
def garages(h):
    """Garage doors of this home: its own, or the front of a garage behind it on the lot."""
    o = [(x, y, a, w, 'own') for x, y, a, w in h.get('garage', [])]
    if not o and h['lot'] is not None and not h['flat']:
        for i in OUTT.query(h['g'], 'dwithin', 28):
            g = OUTG[i]; r = OUT[i]
            if h['yard'].contains(g.centroid): c = list(g.exterior.coords)[:-1]; ring = [(r['origin'][0] + a, r['origin'][1] - b) for a, b in r['ring']]; n = len(ring); f = r.get('front') or 0; a, b = ring[f % n], ring[(f + 1) % n]; m = mid(a, b); hd = heading(*a, *b) + 90; hd += 180 if g.contains(Point(turn(*m, hd, 0, .3))) else 0; o.append((*m, hd % 360, math.dist(a, b), 'shed'))
    return o
def material(h, R, dist, src=None):
    if src == 'unp': return 'gravel'
    old = 0 < h['year'] < 1930
    if dist > 90 and R.random() < .55 or old and h['town'] == 'hadley' and R.random() < .4 or old and R.random() < .12: return 'gravel'
    if h['year'] > 1985 and h['area'] > 200 and R.random() < .14: return 'brick'
    if h['year'] > 1950 and R.random() < .05: return 'concrete'
    return 'asphalt'
def band(l, w): return l.buffer(w / 2, cap_style=2, join_style=1, quad_segs=8)
def joinable(i, z):
    """Drives a new one may branch off: of the same lot, or the shared ones."""
    l = H[i]['lot']; return [v for v in dyn('drive', z) if v[1] != i and (v[1] < 0 and v[3] != 'recorded lot' or l is not None and v[1] >= 0 and H[v[1]]['lot'] == l or H[i]['flat'] or v[1] < 0 and v[0].distance(H[i]['g']) < 30)]
def lead(h, i, starts, w, goal=None, limit=1.):
    """The best drive from one of the starts (x, y, heading, width there) to a street, or to a drive that is there already."""
    x, y = h['g'].centroid.x, h['g'].centroid.y; best = None
    for reach in (45, 110, 260, 560):
        if RD.dist(h['g']) > reach - 8 and not joinable(i, h['g'].buffer(min(reach, 260) - 10)): continue
        F, big = frontage(h['g'], reach - 4 if reach < 200 else RD.dist(h['g']) + 40, 1.5 if reach < 100 else 3.); JO = joinable(i, h['g'].buffer(reach - 4))
        for v in JO:
            for l in lines(v[0].exterior.intersection(h['g'].buffer(reach - 4))):
                for k in np.arange(.8, l.length - .5, 1.5 if reach < 100 else 3.):
                    q = l.interpolate(k); a, b = l.interpolate(k - .5), l.interpolate(k + .5); e = heading(a.x, a.y, b.x, b.y) + 90; e += 180 if v[0].contains(Point(turn(q.x, q.y, e, 0, .3))) else 0
                    if abs(a.distance(b) - 1) < .05: F.append((q.x, q.y, e % 360))
        if not F: continue
        xs = [p[0] for p in F] + [s[0] for s in starts]; ys = [p[1] for p in F] + [s[1] for s in starts]; b = (min(xs) - 6, min(ys) - 6, max(xs) + 6, max(ys) + 6)
        if reach < 100: b = (max(b[0], x - 75), max(b[1], y - 75), min(b[2], x + 75), min(b[3], y + 75))
        z = box(*b); res = max(.7, math.sqrt((b[2] - b[0]) * (b[3] - b[1]) / 42000)); others = [v for v in dyn('drive', z) if v[1] != i]; clear = w / 2 + .15
        cl = unary_union([closed_for(z, i, clear), unary_union([v[0] for v in others if not any(v is o for o in JO)]).buffer(clear + .7, quad_segs=3), unary_union([RD.union(z)] + [v[0] for v in JO]).buffer(w / 2 + .3, quad_segs=3)]); lots = LT.near(z); lots = [q for k, q in enumerate(lots) if not q.intersects(h['g'])]
        f = Field(b, res, cl, [(unary_union(lots).buffer(.6), 5.), (h['g'].buffer(3.2), 1.8)]); shapely.prepare(cl)
        for s in starts:
            sx, sy, sh, sw, pad = s[:5]; a1 = turn(sx, sy, sh, 0, pad); k = f.open(*a1, d=2.2)
            if k < 0: continue
            f.run(k)
            for ex, ey, eh in F:
                for off in (3.2, 1.8):
                    q = turn(ex, ey, eh, 0, w / 2 + off)
                    if not (b[0] < q[0] < b[2] and b[1] < q[1] < b[3]): continue
                    c = f.cell(*q)
                    if c < 0 or not f.free[c] or not np.isfinite(f.d[c]): continue
                    cost = f.d[c] + s[5] + off * .3
                    if best is None or cost < best[0]: best = (cost, s, f, k, c, (ex, ey, eh), q, cl, a1)
                    break
        if best: break
    if not best: return None
    cost, s, f, k, c, e, q, cl, a1 = best; f.run(k); way = pull(f.way(c), cl); start = turn(s[0], s[1], s[2], 0, .05); pts = [start, a1] + way[1:-1] + [q, (e[0], e[1])]; pts = [p for j, p in enumerate(pts) if j == 0 or math.dist(p, pts[j - 1]) > .25]
    JB = joinable(i, LineString(pts).buffer(9))
    for r in (6., 3.5, 2., .8):
        l = bend(LineString(pts), r); g = band(l, w); hit = BL.near(g.buffer(-.02)); own = [o for o in hit if o.distance(Point(start)) < .4]
        if not [o for o in hit if o not in own] and all(o.intersection(g).area < .4 for o in own) and not WA.hit(g) and not SITE.hit(g) and not any(v[0].intersects(g) for v in dyn('drive', g) if v[1] != i and not any(v is o for o in JB)): break
    else: return None
    return l, g, s, e
def one_drive(i):
    """Drive surfaces of home i that are not in the survey: list of (surface, home, material, src, centre line, mouth)"""
    h = H[i]; R = rnd('drive', h['id'])
    if h['flat']: return []
    gs = garages(h); w = 3.0 if h['area'] < 140 else 3.3 if h['area'] < 230 else 3.6; st = []; c = h['g'].centroid
    have = [v for v in dyn('drive', h['g'], 40) if v[1] == i]
    for x, y, a, l, k in gs:
        d = min([v[0].distance(Point(turn(x, y, a, 0, 1.2))) for v in have] or [99])
        if d < .6: return []
        st.append((x, y, a, min(l - .3, 5.4) if l > 4.6 else max(2.7, min(3.2, l - .2)), 5.2 if l > 4.6 else 3.5, 0 if k == 'own' else 6))
    if have and not st: return []
    if not st:                                                                                                        # no garage: a place for a car beside the house, on the side that costs less
        m = h['g'].minimum_rotated_rectangle.exterior.coords; e = [(m[k], m[k + 1]) for k in range(4)]; F = h['door'][2]
        for a, b in e:
            hd = heading(*a, *b) + 90; hd += 180 if h['g'].contains(Point(turn(*mid(a, b), hd, 0, .4))) else 0; fr = abs((hd - F + 180) % 360 - 180)
            if fr < 45: continue
            for t, sg in ((.5, 1), (.25, 1), (.75, 1)):
                p = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t); q = turn(*p, hd, 0, .9 + w / 2)
                for dr in (hd + 90, hd - 90):
                    if abs((dr - F + 180) % 360 - 180) < 60 or fr > 135: st.append((*turn(*q, dr, 0, -1.8), dr, w, 3.0, (12 if fr > 135 else 0) + R.uniform(0, 3)))
        st = [s for s in st if not BL.hit(Polygon([turn(s[0], s[1], s[2], u, v) for u, v in ((-w / 2, 0), (w / 2, 0), (w / 2, 5), (-w / 2, 5))]).buffer(.3)) and not SITE.hit(Point(s[:2]).buffer(2)) and not PO.hit(Point(s[:2]).buffer(1.6))][:8]
    if not st: return []
    if have:                                                                                                          # the survey's drive stops short of the garage: join them
        x, y, a, l, pad, _ = min(st, key=lambda s: min(v[0].distance(Point(s[:2])) for v in have)); t = min(have, key=lambda v: v[0].distance(Point(x, y))); p = turn(x, y, a, 0, 2.5); q = nearest_points(Point(p), t[0].buffer(-min(1.2, .3 * math.sqrt(t[0].area))) if not t[0].buffer(-1.2).is_empty else t[0])[1]
        for pts in ([turn(x, y, a, 0, .03), p, (q.x, q.y)], [turn(x, y, a, 0, .03), (q.x, q.y)]):
            ln = bend(LineString(pts), 2.) if len(pts) > 2 else LineString(pts); g = ln.buffer(l / 2, cap_style=2, join_style=1)
            bad = [o for o in BL.near(g) if o.intersection(g).area > .05 and o.distance(Point(x, y)) > .4]
            if ln.length < 22 and not bad and not WA.hit(g) and not SITE.hit(g) and not any(v[0].intersects(g) and v[1] != i for v in dyn('drive', g)): g = g.difference(unary_union([t[0]] + BL.near(g) + RD.near(g))); g = max(parts(g), key=lambda u: u.area, default=None); return [(g, i, t[2], 'inferred', ln, None)] if g is not None and g.area > 1 else []
        return []
    r = lead(h, i, st, w)
    if r is None and w > 2.8: r = lead(h, i, st, 2.7); w = 2.7
    if r is None: return []
    l, g, s, e = r; pad = Polygon([turn(s[0], s[1], s[2], u, v) for u, v in ((-s[3] / 2, .03), (s[3] / 2, .03), (s[3] / 2, s[4] - .3), (w / 2, s[4] + 2.6), (-w / 2, s[4] + 2.6), (-s[3] / 2, s[4] - .3))])
    if s[3] > w + .3 and not [o for o in BL.near(pad) if o.intersection(pad).area > .05] and not WA.hit(pad) and not SITE.hit(pad) and not PO.hit(pad.buffer(.1)) and not any(v[0].intersects(pad) and v[1] != i for v in dyn('drive', pad)): g = g.union(pad)
    ex, ey, eh = e; fl = Polygon([turn(ex, ey, eh, u, v) for u, v in ((-w / 2 - .7, -.4), (w / 2 + .7, -.4), (w / 2, 1.7), (-w / 2, 1.7))]); JB = joinable(i, g.buffer(6)); isj = lambda v: any(v is o for o in JB); fl = fl if not BL.hit(fl) and not any(v[0].intersects(fl) and v[1] != i and not isj(v) for v in dyn('drive', fl)) and not SITE.hit(fl) else Polygon()
    g = g.union(fl).difference(unary_union([RD.union(g.buffer(1)), BL.union(g).buffer(.02)] + [v[0] for v in JB])).buffer(0); g = max(parts(g), key=lambda u: u.area, default=None)
    if g is None or g.area < 6: return []
    n = nearest_points(Point(ex, ey), g)[1]; return [(g, i, material(h, R, l.length), 'inferred' if gs else 'invented', l, (ex, ey, eh, w))]
WMAT = lambda h, R: ('brick' if R.random() < .35 else 'flag' if R.random() < .3 else 'concrete') if 0 < h['year'] < 1945 else ('asphalt' if R.random() < .3 else 'brick' if R.random() < .16 else 'concrete')
def one_walk(i, door=None, bare=False):
    """The front walk of home i: [(surface, home, material, src, centre line)]; and whether the door is served."""
    h = dict(H[i], door=door) if door else H[i]; R = rnd('walk', h['id']); x, y, hd = door if bare else foot(h); w = 1.2 if not h['flat'] else 1.6; own = PORCH[i]; m = WMAT(h, R); me = [v for v in dyn('walk', h['g'], 30)]; dr = dyn('drive', h['g'], 30); F = Point(turn(x, y, hd, 0, .35)); joined = [v[0] for v in me if v[1] == i or h['flat']]; roadd = RD.dist(h['g'])
    street = 0 < h['year'] < 1948 and roadd < 22 and not h['flat']                                                     # an old house near the street has its walk straight to it
    for reach in (32, 70, 140, 300, 620):
        b = h['g'].buffer(reach).bounds; z = box(*b); road = RD.union(z); sw = SWS.union(z); stub = STUB.union(z); drv = unary_union([v[0] for v in dyn('drive', z) if v[1] in (i, -1) or h['flat'] or v[0].distance(h['g']) < 3 or reach > 100 or h['lot'] is not None and v[1] >= 0 and H[v[1]]['lot'] == h['lot']]); wk = unary_union(([v[0] for v in me if v[0].intersects(z)] if reach < 40 else [v[0] for v in dyn('walk', z)]) + [stub]); st = unary_union([road, sw]); good = [st, drv, wk]
        net = unary_union([g.buffer(.3) for g in good if not g.is_empty]); 
        if net.is_empty: continue
        comp = [p for p in parts(net) if p.intersects(st)] if not st.is_empty else []
        if any(p.distance(F) < .4 for p in comp): return [], True
        goal = unary_union([p.buffer(-.3) for p in comp])
        if goal.is_empty: continue
        clear = w / 2 + .1; far = [v[0] for v in dyn('drive', z) if v[0].distance(drv) > .05] if not drv.is_empty else [v[0] for v in dyn('drive', z)]
        for tight in (clear + .15, .5, .3):
            cl = unary_union([closed_for(z, i, tight - .15, own), unary_union(own).buffer(tight - .1, quad_segs=3).difference(Point(turn(x, y, hd, 0, .9)).buffer(1.0)), unary_union(far).buffer(.3)]); res = max(.45, math.sqrt((b[2] - b[0]) * (b[3] - b[1]) / 30000)); lots = [q for q in LT.near(z) if not q.intersects(h['g'])]; f = Field(b, res, cl.difference(goal.buffer(.2)), [(unary_union(lots), 4.), (goal, .4)]); k = f.open(*turn(x, y, hd, 0, 1.1), d=1.5)
            if k < 0: continue
            f.run(k); shapely.prepare(goal); inside = shapely.contains_xy(goal, f.X, f.Y); cost = np.where(inside, f.d, np.inf)
            if street and not st.is_empty: g2 = st.buffer(.3); shapely.prepare(g2); s2 = shapely.contains_xy(g2, f.X, f.Y); cost = np.where(s2, f.d - 14, cost)
            c = int(np.argmin(cost))
            if not np.isfinite(cost[c]): continue
            cl2 = cl.difference(goal.buffer(.2)); shapely.prepare(cl2); way = pull(f.way(c), cl2); pts = [turn(x, y, hd, 0, -.05), turn(x, y, hd, 0, 1.1)] + way[1:]; pts = [p for j, p in enumerate(pts) if j == 0 or math.dist(p, pts[j - 1]) > .2]
            if len(pts) < 2: pts = [pts[0], turn(x, y, hd, 0, 1.1)]
            for r in (2.4, 1.2, .4):
                l = bend(LineString(pts), r); ln = l.difference(goal) if not goal.contains(l) else l; ln = [q for q in lines(ln) if q.distance(Point(pts[0])) < .3] or [l]; g = band(ln[0], w if tight > .5 else 1.0 if tight > .4 else .8).union(Point(pts[0]).buffer(.3))
                e = Point(ln[0].coords[-1]).buffer(w / 2 + .15, quad_segs=6); g = g.union(e); bad = unary_union([o for o in BL.near(g)] + WA.near(g) + SITE.near(g) + [q for q in PO.near(g)])
                if bad.intersection(g).area < .35: break
            g = g.difference(unary_union([BL.union(g, .1).buffer(.03), RD.union(g, .1), drv, WA.union(g), SITE.union(g), unary_union(PO.near(g)).buffer(.01), sw, wk])).buffer(-.05).buffer(.05); g = unary_union([p for p in parts(g) if p.area > .15]); lnk = unary_union([g.buffer(.3), net]); ok = any(p.distance(F) < .4 and p.intersects(st) for p in parts(lnk))
            if g.is_empty: return [], ok
            return [(p, i, m, 'inferred', ln[0]) for p in parts(g)], ok
    return [], False
def other_ways_in(h):
    """The other entrances of a home: its other doors, the feet of its other steps, the middle of its free walls, the nearest to the front door first."""
    x, y, hd = foot(h); o = [tuple(foot(dict(h, door=d))) for d in h.get('doors', [])]; q = []
    for p in h.get('steps', []):
        c = pairs(p)
        if len(c) >= 4 and math.dist(mid(c[0], c[3]), mid(c[1], c[2])) > .1: q.append((*mid(c[1], c[2]), heading(*mid(c[0], c[3]), *mid(c[1], c[2]))))
    c = list(h['g'].exterior.coords); w = []
    for a, b in zip(c, c[1:]):
        if math.dist(a, b) > 1.8: m = mid(a, b); k = heading(*a, *b) + 90; k += 180 if h['g'].contains(Point(turn(*m, k, 0, .3))) else 0; w.append((*m, k % 360))
    free = lambda v: not PO.hit(Point(turn(*v, 0, .35)).buffer(.3)) and not BL.hit(Point(turn(*v, 0, .8)).buffer(.45)) and not WA.hit(Point(turn(*v, 0, .8)).buffer(.5)) and not SITE.hit(Point(turn(*v, 0, .8)).buffer(.6)); near = lambda v: math.dist(v[:2], (x, y))
    return [v for k in (o, q, w) for v in sorted(k, key=near) if free(v) and near(v) > .3]
def mend(ok):
    """Homes whose front door no walk can reach (a deck round it, a neighbour's wall, a protected site): the next entrance that can be reached. -> {home: (x, y, heading)}"""
    alt = {}
    for i in [i for i, v in ok.items() if not v]:
        for v in other_ways_in(H[i])[:14]:
            r, k = one_walk(i, list(v), bare=True)
            if k: alt[i] = v; ok[i] = True; STATE['walk'] = [w for w in STATE['walk'] if w[1] != i or w[3] == 'recorded'] + r; reindex_one('walk'); r, k = one_walk(i, list(v), bare=True); STATE['walk'] += r; reindex_one('walk'); ok[i] = k; break
    print('served by another entrance', len(alt), 'not at all', sum(not v for v in ok.values())); return alt
def survey_ways():
    """The drives, lots of flats and private walks of the 2009 survey, with clean edges. Home -1: serves more than one."""
    S = load('survey'); D0 = [(poly(k[1]), 'unp' if 'UNP' in k[0] else 'pav', 'drive') for k in S['drive']]; fl = Tree([h['g'] for h in H if h['flat']]); D0 += [(poly(k[1], k[2]), 'pav', 'lot') for k in S['parking'] if 'PAV' in k[0] and fl.hit(poly(k[1]), 45)]; W0 = [poly(k[1]) for k in S['walk'] if k[0] in ('PWALK', 'CONC_PAD', 'STONE', 'OPWALK') and len(k[1]) > 5]
    YT = shapely.STRtree([h['yard'] for h in H]); D_, W_ = [], []; taken = []
    def cut(g, src, more=()): return g.difference(unary_union([BL.union(g, .2).buffer(.03), RD.union(g, .2), WA.union(g, .5), SITE.union(g, .2).buffer(.02), DN, *more]))
    def whose(g):
        o = [(H[j]['yard'].intersection(g).area / g.area, -H[j]['g'].distance(g), int(j)) for j in YT.query(g, 'intersects')]; o = [q for q in o if q[0] > .12 or -q[1] < 1.5]
        return [q[2] for q in sorted(o, reverse=True)]
    for g, k, t in sorted(D0, key=lambda v: -v[0].area):
        if g.area < 8 or DN.contains(g) or SITE.area(g) > .3 * g.area or RD.area(g) > .75 * g.area: continue
        who = whose(g); near = [int(j) for j in HT.query(g, 'dwithin', 12)]
        if not who and not near or t == 'lot' and not any(H[j]['flat'] for j in who + [int(j) for j in HT.query(g, 'dwithin', 45)]): continue
        q = calm(g, .45 if t == 'drive' else .3, .08); rd = RD.near(q, 1.6)                                               # led to the edge of the road
        if rd and RD.dist(q) > 0: r_ = unary_union(rd); q = q.union(unary_union([q, r_.intersection(q.buffer(4))]).buffer(.9).buffer(-.9).difference(r_).intersection(q.buffer(2)))
        q = cut(q, k, [v[0] for v in D_ if v[0].distance(q) < .05]).buffer(-.25, join_style=2).buffer(.25, join_style=2, mitre_limit=2)
        for p in parts(q):
            if p.area > 6: D_.append((p, who[0] if len(who) == 1 or who and t == 'drive' else -1 if t == 'lot' or not near else near[0], k if t == 'drive' else 'lot', who, near))
    DT = shapely.STRtree([v[0] for v in D_])
    for g in W0:
        if g.area < 1.2 or DN.contains(g) or SITE.area(g) > .2 * g.area: continue
        who = whose(g) or [int(j) for j in HT.query(g, 'dwithin', 6)]
        if not who: continue
        q = cut(calm(g, .22, .04), 'walk', [D_[j][0] for j in DT.query(g, 'dwithin', .1)] + SWT.near(g, .1)).buffer(-.2, join_style=2).buffer(.2, join_style=2, mitre_limit=2); hit = PO.union(q)
        for p in parts(q.difference(hit.buffer(.01)) if not hit.is_empty else q):
            if p.area > 1.: W_.append((p, who[0], who))
    # walks that touch one another in the survey must not overlap
    WT_ = shapely.STRtree([v[0] for v in W_]); W2 = []
    for a, v in enumerate(W_):
        o = [W_[j][0] for j in WT_.query(v[0], 'intersects') if j < a]; g = v[0].difference(unary_union(o)) if o else v[0]; W2 += [(p, v[1], v[2]) for p in parts(g) if p.area > .4]
    return D_, W2
def work(a):
    kind, ids = a; out = []; ok = {}
    for i in ids:
        try:
            if kind == 'drive':
                for v in one_drive(i): out.append(v); STATE['drive'].append(v); reindex_one('drive')
            else:
                for n, door in enumerate([None] + H[i].get('doors', [])[:9]):                                           # the front door, then the other entrances of a house of several homes
                    r, k = one_walk(i, door); ok[i] = k if n == 0 else ok[i]
                    for v in r: out.append(v); STATE['walk'].append(v); reindex_one('walk')
        except Exception as e: import traceback; ok[i] = False; print('home', H[i]['id'], kind, repr(e)[:200], traceback.format_exc()[-300:], flush=True)
    return out, ok
def reindex_one(k):
    """The tree is rebuilt from what is near this square only."""
    STATE['t' + k] = shapely.STRtree([v[0] for v in STATE[k]])
def tour(kind, ids, only=None):
    """Squares in four colours, so that no two at work are neighbours."""
    sq = {}; res = {}
    for i in ids: c = H[i]['g'].centroid; sq.setdefault((int(c.x // 500), int(c.y // 500)), []).append(i)
    for col in range(4):
        jobs = [(kind, sorted(v, key=lambda i: RD.dist(H[i]['g']))) for k, v in sq.items() if k[0] % 2 + 2 * (k[1] % 2) == col]; reindex(); jobs.sort(key=lambda j: -len(j[1])); new = []
        with ProcessPoolExecutor(4) as X:
            for out, ok in X.map(local, jobs, chunksize=1): new += out; res.update(ok)
        STATE[kind] += new; print(kind, 'colour', col, len(jobs), 'squares', len(new), 'new', time.strftime('%X'), flush=True)
    reindex(); return res
def local(a):
    """Only the ways within reach of the square are kept in the tree of a worker."""
    c = unary_union([H[i]['g'].centroid for i in a[1]]).buffer(330); keep = {k: STATE[k] for k in ('drive', 'walk')}
    for k in keep: STATE[k] = [keep[k][j] for j in STATE['t' + k].query(c, 'intersects')] if keep[k] else []
    reindex_none(); r = work(a); STATE.update(keep); reindex(); return r
def reindex_none(): reindex()
def make_ways(sel=None):
    SV, SWK = cached('surveyways', survey_ways)
    ids = range(len(H)) if sel is None else sel
    for p, i, k, who, near in SV:
        R = rnd('drive', H[i]['id'] if i >= 0 else 'shared'); m = 'asphalt' if k == 'lot' or i < 0 else 'gravel' if k == 'unp' else 'asphalt' if R.random() < .93 else 'concrete'; STATE['drive'].append((p, i, m, 'recorded' if k != 'lot' else 'recorded lot', None, None))
    # a home without a drive of its own beside a drive of the survey uses that one: shared
    for p, i, who in SWK: STATE['walk'].append((p, i, WMAT(H[i], rnd('walk', H[i]['id'])), 'recorded', None))
    print('from the survey', len(SV), 'drives', len(SWK), 'walks'); reindex()
    tour('drive', ids); new = shapely.STRtree([v[0] for v in STATE['drive']]); W_ = []                                 # an old walk gives way to a drive
    for v in STATE['walk']:
        o = [STATE['drive'][j][0] for j in new.query(v[0], 'intersects')]; g = v[0].difference(unary_union(o)).buffer(-.05).buffer(.05) if o else v[0]; W_ += [(p, *v[1:]) for p in parts(g) if p.area > .5]
    STATE['walk'] = W_; reindex(); ok = tour('walk', ids); alt = mend(ok); return dict(drive=STATE['drive'], walk=STATE['walk'], ok=ok, alt=alt)
if __name__ == '__main__':
    t = time.time(); sel = None
    if len(sys.argv) > 3: x, y, r = map(float, sys.argv[1:4]); sel = [i for i, h in enumerate(H) if h['g'].centroid.distance(Point(x, y)) < r]
    W = make_ways(sel); pickle.dump(W, open(D + f'/out/cache/ways{"" if sel is None else "_test"}.pkl', 'wb'), 5); ids = sel or range(len(H)); has = {v[1] for v in W['drive']}
    dt = shapely.STRtree([v[0] for v in W['drive']]); print(len(W['drive']), 'drives', len(W['walk']), 'walks; homes', len(ids), 'without a drive beside them', sum(1 for i in ids if i not in has and not H[i]['flat'] and not len(dt.query(H[i]['g'], 'dwithin', 8))), 'doors not served', sum(not v for v in W['ok'].values()), f'{time.time() - t:.0f} s')
