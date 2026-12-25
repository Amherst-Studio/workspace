"""Sidewalks: curb line, paving joints, brick bands, crossings with ramps, drive mouths, covers and patches, for the whole core at once."""
from dt import *
import shapely
r0, c0 = int((CORE[1] - 12 - Y0) * 2), int((CORE[0] - 12 - X0) * 2); r1, c1 = int((CORE[3] + 12 - Y0) * 2), int((CORE[2] + 12 - X0) * 2); K = KIND[r0:r1, c0:c1]
NAMED = [(r[0], r[1], np.array(r[3], float).reshape(-1, 2)) for r in ROADS if r[1] >= 1]
SHOPS = Polygon([(-420, 1400), (-300, 1400), (-265, 1470), (-262, 1600), (-420, 1700)])          # where the walks have a brick band
def polys_near(g, q): return [p for p in g.geoms if p.intersects(q)]
def stations(p, step=1.):
    l = LineString(p); n = max(1, int(l.length / step)); out = []
    for i in range(n + 1):
        s = min(l.length, i * step); a, b = l.interpolate(max(0, s - .7)), l.interpolate(min(l.length, s + .7)); c = l.interpolate(s); out.append((c.x, c.y, heading(a.x, a.y, b.x, b.y)))
    return out
def side_scan(x, y, h, side, half):
    """Going out sideways from the road's middle: (where the carriageway ends, where the walk begins, where it ends)."""
    d = np.arange(half - 1.5, 16, .25); u, v = turn(x, y, h, side * d, 0); k = kind(u, v); w = np.flatnonzero(k == WALK)
    if not len(w) or d[w[0]] > half + 9 or (k[:w[0]] == BUILDING).any(): return None
    i = w[0]; j = i
    while j < len(k) and k[j] == WALK: j += 1
    e = i
    while e > 0 and k[e - 1] == OPEN: e -= 1
    return d[e], d[i], d[min(j, len(d) - 1)]
def crossings(P):
    """Crosswalks on the arms of the junctions of the streets, where both sides have a walk, with a ramp and a plate at each end."""
    ends = {}; done = []; CW = []
    pts = [(tuple(np.round(q, 0)), i, k) for i, (n, t, p) in enumerate(NAMED) for k, q in enumerate(p)]
    for q, i, k in pts: ends.setdefault(q, []).append((i, k))
    for q, L in ends.items():
        arms = []
        for i, k in L:
            n, t, p = NAMED[i]
            if k > 0: arms.append((n, t, p[:k + 1][::-1]))
            if k < len(p) - 1: arms.append((n, t, p[k:]))
        if len(arms) < 3 or not (CORE[0] < q[0] < CORE[2] and CORE[1] < q[1] < CORE[3]): continue
        wide = max(t for _, t, _ in arms)
        for n, t, p in arms:
            # follow the road across its joins so that the crossing may lie on the next piece
            l = LineString(p)
            if l.length < 14: continue
            other = max([tt for nn, tt, pp in arms if nn != n] or [wide]); found = None
            for s in np.arange(HALF[other] + 2.2, min(l.length - 1, HALF[other] + 11), .5):
                a, b, c = l.interpolate(s), l.interpolate(max(0, s - 1)), l.interpolate(min(l.length, s + 1)); h = heading(b.x, b.y, c.x, c.y); A, B = side_scan(a.x, a.y, h, 1, HALF[t]), side_scan(a.x, a.y, h, -1, HALF[t])
                if A and B and A[2] - A[1] > 1 and B[2] - B[1] > 1 and A[1] - A[0] < 4.5 and B[1] - B[0] < 4.5: found = (a.x, a.y, h, A, B); break
            if found and not any(math.dist(found[:2], d) < 9 for d in done): done.append(found[:2]); CW.append((*found, n, t))
    for x, y, h, A, B, name, t in CW: crosswalk(P, x, y, h, A, B, t)
    return CW
def ramp(P, x, y, h, w=1.5, run=1.2, plate=True):
    """Curb ramp at the point (x, y) of the curb; h looks from the street into the walk."""
    q = [turn(x, y, h, u, v) for u, v in ((-w / 2, -.1), (w / 2, -.1), (w / 2, run), (-w / 2, run))]; P.poly('concrete_new', q, .006, ramp=True)
    for s in (-1, 1): P.poly('concrete_new', [turn(x, y, h, *c) for c in ((s * w / 2, -.1), (s * (w / 2 + .75), .05), (s * w / 2, run))], .0055, ramp=True); P.strip('joint', [turn(x, y, h, s * w / 2, -.1), turn(x, y, h, s * w / 2, run)], .02, .0065)
    P.strip('joint', [turn(x, y, h, -w / 2, run), turn(x, y, h, w / 2, run)], .02, .0065)
    if plate: P.put('tactile', *turn(x, y, h, 0, .42), h + 180, clear=False, front=True)
    P.keep([turn(x, y, h, u, v) for u, v in ((-w / 2 - .2, .05), (w / 2 + .2, .05), (w / 2 + .2, run + .3), (-w / 2 - .2, run + .3))], 'a curb ramp'); CUTS.append((x, y, w / 2 + .15))
CUTS = []
def crosswalk(P, x, y, h, A, B, t):
    a, b = turn(x, y, h, A[0], 0), turn(x, y, h, -B[0], 0); L = A[0] + B[0]; n = max(3, int(L / 1.2)); g = L / n
    for i in range(n): P.rect('paint_white', *turn(x, y, h, -B[0] + (i + .5) * g, 0), h, .55, 2.7, .004, wear=round(P.R.uniform(.15, .55), 2), crosswalk=True)
    if t >= 3:
        for s in (-1, 1): m = (A[0] if s < 0 else -B[0]); c = (0 + m) / 2; P.rect('paint_white', *turn(x, y, h, -c if s > 0 else -c, 3.0 * s), h, abs(m) - .6, .4, .004, wear=.35, crosswalk=True)
    for (px, py), sd, S in ((a, 90, A), (b, -90, B)):
        if S[1] - S[0] > .6:       # a strip of grass between curb and walk: the ramp gets a paved landing
            P.poly('concrete_new', [turn(px, py, h + sd, u, v) for u, v in ((-.95, 0), (.95, 0), (.95, S[1] - S[0] + .3), (-.95, S[1] - S[0] + .3))], .004)
        ramp(P, px, py, h + sd)
def drives(P):
    """Mouths where a drive or lot crosses the walk: apron, flush curb, a plate either side on the busy streets."""
    out = []
    for name, t, p in NAMED:
        st = stations(p, .5)
        for side in (1, -1):
            sc = [side_scan(x, y, h, side, HALF[t]) for x, y, h in st]; ok = [s is not None and s[2] - s[1] > .9 for s in sc]; i = 0
            while i < len(st):
                if ok[i]: last = i; i += 1; continue
                j = i
                while j < len(st) and not ok[j]: j += 1
                if i > 0 and j < len(st) and 4 <= j - i <= 28:
                    a, b = sc[i - 1], sc[j]; m = (i + j) // 2; d = (a[1] + a[2] + b[1] + b[2]) / 4; mid = turn(*st[m], side * d, 0)
                    if kind(*mid) == PAVED and CORE[0] < mid[0] < CORE[2] and CORE[1] < mid[1] < CORE[3] and not any(math.dist(mid, o[0]) < 4 for o in out):
                        q0, q1 = turn(*st[i - 1], side * a[1], 0), turn(*st[j], side * b[1], 0); r0_, r1_ = turn(*st[i - 1], side * a[2], 0), turn(*st[j], side * b[2], 0); w = (j - i + 1) * .5
                        out.append((mid, st[m][2] + 90 * side, w, t)); P.poly('concrete', [q0, q1, r1_, r0_], .003, apron=True); P.strip('joint', [q0, r0_], .02, .004); P.strip('joint', [q1, r1_], .02, .004)
                        P.keep([q0, q1, r1_, r0_], 'a drive mouth'); n = max(1, round(w / 2.4))
                        for k in range(1, n): f = k / n; P.strip('joint', [(q0[0] + (q1[0] - q0[0]) * f, q0[1] + (q1[1] - q0[1]) * f), (r0_[0] + (r1_[0] - r0_[0]) * f, r0_[1] + (r1_[1] - r0_[1]) * f)], .02, .004)
                        CUTS.append(((q0[0] + r0_[0]) / 2, (q0[1] + r0_[1]) / 2, .9)); CUTS.append(((q1[0] + r1_[0]) / 2, (q1[1] + r1_[1]) / 2, .9))
                i = j
    return out
def entrance(P, i, p, q, w, deep=5.5):
    h = heading(*p, *q); L = math.dist(p, q); g = [turn(*p, h, u, v) for u, v in ((-w / 2, -2.2), (w / 2, -2.2), (w / 2, L + 1.2), (-w / 2, L + 1.2))]
    open_mouth(g); P.mouths.append([[round(a, 2) for a in c] for c in g]); P.gates.append((p, w, h)); core_ = Polygon([turn(*p, h, u, v) for u, v in ((-w / 2, -.4), (w / 2, -.4), (w / 2, L + .3), (-w / 2, L + .3))]); P.poly('asphalt', list(core_.exterior.coords)[:-1], .002)
    for a in np.arange(.2, L, .8): s_ = turn(*p, h, 0, a); CUTS.append((*s_, w / 2 + .1))
    P.keep(Polygon([turn(*p, h, u, v) for u, v in ((-w / 2, -deep), (w / 2, -deep), (w / 2, L + .3), (-w / 2, L + .3))]), 'a lot entrance')
    for wk in polys_near(SURF['walk'], core_):
        t = wk.intersection(core_)
        for u in (t.geoms if hasattr(t, 'geoms') else [t]):
            if u.geom_type == 'Polygon' and u.area > 1.5: P.poly('concrete', list(u.exterior.coords)[:-1], .005, apron=True)
    for sd in (-1, 1): P.curb([turn(*p, h, sd * (w / 2 + .05), .3), turn(*p, h, sd * (w / 2 + .05), L - .1)], .015, .15)
    return 1
def mouths(P):
    """Lots that the map shows cut off by a walk or a verge get an entrance at the narrowest place."""
    P.gates = []; dr = DRV[r0:r1, c0:c1]; lots, n = ND.label(ND.binary_opening(KIND[r0:r1, c0:c1] == PAVED, np.hypot(*np.mgrid[-3:4, -3:4]) <= 3.2)); size = ND.sum_labels(np.ones_like(lots), lots, range(n + 1)) / 4; made = 0; from scipy.spatial import cKDTree
    pt = lambda q: (X0 + (c0 + q[1] + .5) / 2, Y0 + (r0 + q[0] + .5) / 2); tried = set()
    for p, q, w in (((-487.4, 1588.0), (-487.4, 1580.2), 6.0),): made += entrance(P, None, p, q, w, 13)
    while True:
        dr = DRV[r0:r1, c0:c1]; ok = np.isin(dr, (STREET, PAVED)); lb, k = ND.label(ND.distance_transform_edt(ok) > 2.3); live = np.isin(lb, np.unique(lb[(dr == STREET) & (lb > 0)])) & (lb > 0); have = set(np.unique(lots[live])); todo = [i for i in range(1, n + 1) if size[i] > 58 and i not in have and i not in tried]
        if not todo: return made
        T = np.argwhere(live); tree = cKDTree(T); best = None
        for i in todo:
            e = np.argwhere((lots == i) & ~ND.binary_erosion(lots == i)); d, j = tree.query(e); o = np.argsort(d)[:260:3]
            for a in o:
                L = d[a] / 2
                if L > 17: break
                p, q = pt(e[a]), pt(T[j[a]]); h = heading(*p, *q)
                for w in (5.6, 4.6, 3.4):
                    g = [turn(*p, h, u, v) for u, v in ((-w / 2, -2.2), (w / 2, -2.2), (w / 2, L + 1.2), (-w / 2, L + 1.2))]; G_ = Polygon(g); b = G_.bounds; u, v = np.meshgrid(np.arange(b[0], b[2], .4), np.arange(b[1], b[3], .4)); m = shapely.contains_xy(G_.buffer(.3), u, v)
                    if (kind(u, v)[m] == BUILDING).any(): continue
                    c = L - 1.6 * w
                    if best is None or c < best[0]: best = (c, i, p, q, h, w, L, g)
                    break
        if best is None: return made
        _, i, p, q, h, w, L, g = best; tried.add(i); made += entrance(P, i, p, q, w)
def lanes(P):
    """Marked parking along the curb of the main streets, with meters, away from corners, crossings and entrances."""
    lines = [(n, t, LineString(p)) for n, t, p in NAMED]; stop = [Point(c[0], c[1]) for c in P.CW]; gates = [Point(d[0]) for d in P.DRIVES] + [Point(*g[0]).buffer(6) for g in P.gates]; n = 0; done = Grid()
    for name, t, p in NAMED:
        if t < 2: continue
        st = stations(p, .5); half = HALF[t]
        for side in (1, -1):
            run = []
            for x, y, h in st + [(None, 0, 0)]:
                good = False
                if x is not None and CORE[0] < x < CORE[2] and CORE[1] < y < CORE[3]:
                    d = np.arange(half - 1, half + 4.5, .25); u, v = turn(x, y, h, side * d, 0); k = kind(u, v); a = np.flatnonzero(k == PAVED); c = turn(x, y, h, side * (half + 1.1), 0); q = Point(*c)
                    if len(a) and len(a) * .25 >= 2.0 and d[a[0]] < half + 1.2 and not (k == BUILDING).any(): good = not any(q.distance(s) < 9 + half * .5 for s in stop) and not any(q.distance(s) < 5 for s in gates) and not any(nn != name and l.distance(q) < HALF[tt] + 6 for nn, tt, l in lines); e = d[a[0]]
                if good: run.append((x, y, h, max(e, half) + 1.15)); continue
                i = 0
                while i + 13 < len(run):
                    x_, y_, h_, o = run[i + 6]; c = turn(x_, y_, h_, side * o, 0); hd = (h_ + (0 if side > 0 else 180)) % 360; g = Polygon([turn(*c, hd, a * 1.1, b * 3.2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
                    if done.hit(g) or P.zone.hit(g): i += 2; continue
                    done.add(g); P.bay(*c, hd, 6.4, 2.2, 'parallel', car=P.R.random() < .72, lot='street'); n += 1; wr = round(P.R.uniform(.25, .6), 2)
                    for s in (-3.2, 3.2): P.strip('paint_white', [turn(*c, hd, -1.1, s), turn(*c, hd, 1.1, s)], .1, .004, wear=wr); P.strip('paint_white', [turn(*c, hd, -1.1, s - .4), turn(*c, hd, -1.1, s + .4)], .1, .0043, wear=wr)
                    P.put('game/meter', *turn(*c, hd, 1.1 + .62, 2.5), hd - 90, front=True) or P.put('game/meter', *turn(*c, hd, 1.1 + 1.0, 2.5), hd - 90, front=True); i += 13
                run = []
    return n
def furniture(P):
    """What stands between curb and walk: trees, lamps, benches, bins, hydrants, racks by the shops; trees, hydrants and pole lines in the side streets."""
    R = P.R; n = 0; spans = 0; near = Grid(); hyd = []; n0 = len(P.lost); BU = shapely.union_all([B.poly for B in LOCAL]); shapely.prepare(BU)
    for name, t, p in NAMED:
        l = LineString(p)
        if l.length < 18: continue
        st = stations(p, 1.); poleside = R.choice((1, -1)); last = None; since = R.uniform(0, 20)
        if t < 4:                                                                  # the line of poles first
            for x, y, h in st:
                since += 1
                if since < 36 or not (CORE[0] < x < CORE[2] and CORE[1] < y < CORE[3]) or SHOPS.contains(Point(x, y)): continue
                for o in (.75, 1.3, 2.2, 3.4, 4.6):
                    c = turn(x, y, h, poleside * (HALF[t] + o), 0)
                    if int(kind(*c)) != OPEN: continue
                    A = P.pole(*c, h if poleside > 0 else h + 180, 'pole_utility' if R.random() < .4 else 'pole_plain')
                    if A:
                        near.add(Point(*c).buffer(.3)); n += 1
                        if last and math.dist(last[0][:2], A[0][:2]) < 62 and not BU.intersects(LineString([last[1][:2], A[1][:2]]).buffer(1.2)): P.span(last, A, R.uniform(.6, 1.1)); spans += 1
                        last = A; since = 0; R.random() < .3 and P.put('poster_wrap', *c, h + R.choice((90, 270)), scale=1.9, clear=False, tight=-.9); break
        for side in (1, -1):
            s = R.uniform(3, 9); bag = []
            for x, y, h in st:
                s -= 1
                if s > 0 or not (CORE[0] < x < CORE[2] and CORE[1] < y < CORE[3]): continue
                S = side_scan(x, y, h, side, HALF[t])
                if not S: continue
                shop = SHOPS.contains(Point(x, y)); verge = S[1] - S[0]; face = h + 90 * side + 180                                     # face: towards the street
                off = S[0] + verge / 2 if verge > 1.1 else S[1] + .55; room = S[2] - S[1] - (0 if verge > 1.1 else .95); c = turn(x, y, h, side * off, 0)
                if room < 1.9: s = 2; continue
                if not bag: bag = ['tree', 'lamp', 'tree', 'bench', 'bin', 'tree', 'rack', 'planter', 'lamp', 'news', 'tree', 'rack', 'bench', 'letter', 'tree', 'lamp', 'bin', 'planter'] if shop else ['tree', 'tree', 'lamp', 'tree', 'bin', 'tree', 'bench', 'tree']; R.shuffle(bag)
                if near.hit(Point(*c).buffer(.3), 3.4): s = 2; continue
                if all(math.dist(c, q) > 85 for q in hyd): w = 'hydrant'
                else: w = bag.pop()
                j = R.uniform(-3, 3); ok = False
                if w == 'hydrant': ok = P.put('game/hydrant', *c, face, front=True); ok and hyd.append(c)
                elif w == 'tree':
                    if verge > 1.1: ok = P.put('young_tree', *c, R.uniform(0, 360), scale=R.uniform(.82, 1.15), tree=True)
                    elif S[2] - S[1] > 3.4:
                        d = turn(x, y, h, side * (S[1] + .95), 0); ok = P.put('young_tree', *d, R.uniform(0, 360), scale=R.uniform(.82, 1.1), tree=True) and P.put('tree_grate', *d, h, clear=False, tight=-.95)
                    if not ok and shop: ok = P.put('game/planter', *c, face, front=True)
                elif w == 'lamp': ok = P.put('lamp_path', *c, face)
                elif w == 'bench': ok = P.put('game/bench', *c, face + (180 if verge < 1.1 else 0), front=True)
                elif w == 'news': ok = P.put('game/news_boxes', *c, face + 180, front=True, turn_=3)
                elif w == 'letter': ok = P.put('game/collection_box', *c, face + 180, front=True) and P.put('game/news_boxes', *turn(*c, h, 0, 1.6), face + 180, front=True)
                else: ok = P.put({'bin': 'game/litter_bin', 'rack': 'game/bike_rack', 'planter': 'game/planter'}[w], *c, face, front=True)
                if ok and w == 'rack' and R.random() < .7: P.put('bicycle', *turn(*c, face, 0, -.56), face + R.choice((2, 182)), front=True, tight=0, accent=R.choice(('#b23a2f', '#2f6f8f', '#3b5b3f', '#222222', '#c9a227')))
                if ok: n += 1; near.add(Point(*c).buffer(.3))
                s = R.uniform(5.5, 9.5) if ok else 1.5
    del P.lost[n0:]; return n, spans
def pieces(line, ok, step=.5):
    """The parts of a line where ok(x, y, dx, dy) holds."""
    cur = []; out = []; c = list(line.coords); P_ = [Point(p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n) for p, q in zip(c, c[1:]) for n in [max(1, int(math.dist(p, q) / step))] for i in range(n)] + [Point(c[-1])]
    for a, b in zip(P_, P_[1:]):
        L = math.hypot(b.x - a.x, b.y - a.y) or 1
        if ok((a.x + b.x) / 2, (a.y + b.y) / 2, (b.x - a.x) / L, (b.y - a.y) / L): cur = cur + [(b.x, b.y)] if cur else [(a.x, a.y), (b.x, b.y)]
        else:
            if len(cur) > 2: out.append(cur)
            cur = []
    if len(cur) > 2: out.append(cur)
    return [list(LineString(c).simplify(.012).coords) for c in out]
def curb_run(P, c, hi=.08, lo=.012):
    """A raised curb that comes down to the ground at open ends, as poured or cut stone does at a ramp."""
    l = LineString(c); L = l.length
    if L < 1.2: return 0
    if math.dist(c[0], c[-1]) < .8 or L < 2.6: P.curb(c, hi if L >= 2.6 else .04, .15); return L
    e = .8; from shapely.ops import substring; P.curb(list(substring(l, 0, e).coords), lo, .15, h1=hi); P.curb(list(substring(l, e, L - e).coords), hi, .15); P.curb(list(substring(l, L - e, L).coords), hi, .15, h1=lo); return L
def curbs(P):
    road = shapely.union(SURF['street'], SURF['paved'], grid_size=.001); road = [p for p in (road.geoms if hasattr(road, 'geoms') else [road]) if p.area > 5]; nearst = ND.distance_transform_edt(K != STREET) / 2; tot = 0
    def test(x, y, dx, dy):
        i, o = [], []
        for s in (1, -1): k = int(kind(x - dy * .8 * s, y + dx * .8 * s)); (i if k in (STREET, PAVED) else o).append(k)
        if not o or BUILDING in o: return False
        q = nearst[min(max(int((y - Y0) * 2) - r0, 0), K.shape[0] - 1), min(max(int((x - X0) * 2) - c0, 0), K.shape[1] - 1)]
        if q > (9 if WALK in o else 1.6): return False
        return not any((x - a) ** 2 + (y - b) ** 2 < r * r for a, b, r in CUTS)
    def low(x, y, dx, dy): return any((x - a) ** 2 + (y - b) ** 2 < r * r for a, b, r in CUTS) and not BUILDING in (int(kind(x, y)),)
    for g in road:
        for ring in [g.exterior, *g.interiors]:
            if ring.length < 6: continue
            for c in pieces(LineString(ring.coords), test): 
                tot += curb_run(P, c)
            for c in pieces(LineString(ring.coords), low, .3): P.curb(c, .012, .15)
    return tot
def joints(P):
    """Contraction joints across every walk each 1.5 m, and a long joint down the middle of the wide ones; brick band along the curb by the shops."""
    walk = [p for p in SURF['walk'].geoms if p.area > .5]; tot = 0; mids = Grid(); plaza = []
    for g in walk:
        core_ = g.buffer(-2.7)
        if core_.area > 6: plaza.append((g, core_.buffer(2.7).intersection(g)))
        shapely.prepare(g)
        for ring in [g.exterior, *g.interiors]:
            if ring.length < 4: continue
            n = max(2, round(ring.length / 1.5))
            for i in range(n):
                a, b, c = ring.interpolate(((i + .5) * ring.length / n - .4) % ring.length), ring.interpolate((i + .5) * ring.length / n), ring.interpolate(((i + .5) * ring.length / n + .4) % ring.length); L = math.hypot(c.x - a.x, c.y - a.y)
                if L < .5: continue
                nx, ny = -(c.y - a.y) / L, (c.x - a.x) / L
                if not g.contains(Point(b.x + nx * .3, b.y + ny * .3)): nx, ny = -nx, -ny
                r = LineString([(b.x + nx * .05, b.y + ny * .05), (b.x + nx * 9, b.y + ny * 9)]).intersection(g)
                if r.is_empty: continue
                r = min(r.geoms, key=lambda q: q.distance(b)) if hasattr(r, 'geoms') else r
                if r.geom_type != 'LineString' or not .8 < r.length < 5.6: continue
                m = r.interpolate(.5, normalized=True)
                if mids.hit(m.buffer(.05), .85): continue
                mids.add(m.buffer(.05)); P.strip('joint', list(r.coords), .015, .0025); tot += 1
    return walk, plaza, tot
def paving(P, plaza):
    """The broad paved places: brick field in a concrete frame, laid square to the longest side."""
    for g, core_ in plaza:
        for q in (core_.geoms if hasattr(core_, 'geoms') else [core_]):
            if q.area < 60: continue
            q = q.buffer(-.02).simplify(.2); q = max(q.geoms, key=lambda t: t.area) if hasattr(q, 'geoms') else q
            if q.is_empty or q.area < 60: continue
            r = list(q.minimum_rotated_rectangle.exterior.coords); a = max(zip(r, r[1:]), key=lambda e: math.dist(*e)); hd = heading(*a[0], *a[1]); inner = q.buffer(-.45); P.PLAZA.append(q)
            for t in (inner.geoms if hasattr(inner, 'geoms') else [inner]):
                if t.area < 20: continue
                for e in _simple(t): P.poly('brick', e, .002)
                c = t.centroid; b = t.bounds; D_ = math.hypot(b[2] - b[0], b[3] - b[1]) / 2 + 1
                for ang, step, w, m in ((hd, .4, .012, 'brick_joint'), (hd + 90, .2, .01, 'brick_joint'), (hd, 4.8, .4, 'brick_dark'), (hd + 90, 4.8, .4, 'brick_dark')):
                    if step < 1: continue
                    for i in range(int(-D_ / step), int(D_ / step) + 1):
                        l = LineString([turn(c.x, c.y, ang, i * step, -D_), turn(c.x, c.y, ang, i * step, D_)]).intersection(t)
                        for u in (l.geoms if hasattr(l, 'geoms') else [l]):
                            if u.geom_type == 'LineString' and u.length > .5: P.strip(m, list(u.coords), w, .003 if step < 1 else .0032)
def _simple(t):
    """A polygon with holes as polygons without."""
    if not t.interiors: return [list(t.exterior.coords)[:-1]]
    x = t.interiors[0].centroid.x; b = t.bounds; out = []
    for q in (box(b[0] - 1, b[1] - 1, x, b[3] + 1), box(x, b[1] - 1, b[2] + 1, b[3] + 1)):
        k = t.intersection(q)
        for u in (k.geoms if hasattr(k, 'geoms') else [k]):
            if u.geom_type == 'Polygon' and u.area > .05: out += _simple(u)
    return out
def band(P):
    """Brick strip behind the curb in front of the shops."""
    n = 0
    for name, t, p in NAMED:
        if t < 3: continue
        st = stations(p, 1.)
        for side in (1, -1):
            run = []
            for x, y, h in st + [(0, 0, 0)]:
                s = side_scan(x, y, h, side, HALF[t]) if x else None; c = turn(x, y, h, side * s[1], 0) if s else None
                if s and s[2] - s[1] > 3 and SHOPS.contains(Point(*c)): run.append((turn(x, y, h, side * (s[1] + .2), 0), turn(x, y, h, side * (s[1] + 1.05), 0))); continue
                if len(run) > 4:
                    A, B = LineString([r[0] for r in run]).simplify(.2), LineString([r[1] for r in run]).simplify(.2); P.poly('brick', list(A.coords) + list(B.coords)[::-1], .0028, band=True); n += len(run)
                    for i, (a, b) in enumerate(run):
                        if i % 6 == 0: P.strip('concrete', [a, b], .16, .0031)
                run = []
    return n
def covers(P, walk):
    """Covers, patches and repairs of the walks; manholes and drains in the streets."""
    R = P.R; n = 0
    for g in walk:
        for i in range(int(g.area / 38 + R.random())):
            b = g.bounds; x, y = R.uniform(b[0], b[2]), R.uniform(b[1], b[3])
            if not g.buffer(-.5).contains(Point(x, y)) or P.zone.hit(Point(x, y).buffer(.6)): continue
            h = R.choice((0, 90)) + R.uniform(-3, 3); w = R.random()
            if w < .22: P.put('handhole', x, y, h, front=True, clear=False)
            elif w < .42: P.put('valve_box', x, y, h, front=True, clear=False); P.blot('paint_blue' if R.random() < .6 else 'paint_yellow', x + .1, y, .16, .8, wear=.62)
            elif w < .62: P.rect('concrete_new', x, y, h, R.uniform(1.0, 1.5), R.uniform(1.1, 1.5), .0021)
            elif w < .74: P.rect('asphalt_patch', x, y, h, R.uniform(.4, .9), R.uniform(.5, 1.4), .0022)
            elif w < .9: [P.blot('gum', x + R.gauss(0, .7), y + R.gauss(0, .7), R.uniform(.015, .035), 1, h=.0024, n=7) for _ in range(9)]
            else: P.crack([(x - .8, y - R.uniform(0, .6)), (x + .8, y + R.uniform(0, .6))], .012, 'joint', .1)
            n += 1
    for name, t, p in NAMED:
        st = stations(p, 1.); k = R.randrange(20, 40)
        while k < len(st):
            x, y, h = st[k]
            if CORE[0] < x < CORE[2] and CORE[1] < y < CORE[3]:
                P.put('manhole', *turn(x, y, h, R.uniform(-1.4, 1.4), 0), h, front=True, clear=False); P.rect('asphalt_patch', *turn(x, y, h, 0, 0), h, 1.7, 1.7, .0015) if R.random() < .3 else None
                for s in (1, -1):
                    S = side_scan(x, y, h, s, HALF[t])
                    if S: P.put('drain', *turn(x, y, h, s * (S[0] - .5), 4), h, front=True, clear=False)
            k += R.randrange(38, 60)
    return n
def run(P):
    P.begin('sidewalks'); P.PLAZA = []; CUTS.clear(); cw = crossings(P); dr = drives(P); mo = mouths(P); P.CW, P.DRIVES = cw, dr; nl = lanes(P); nf = furniture(P); walk, plaza, nj = joints(P); paving(P, plaza); nb = band(P); L = curbs(P); nc = covers(P, walk); P.CW, P.DRIVES, P.WALKS = cw, dr, walk
    print(f'walks: {len(cw)} crosswalks, {len(dr)} drive mouths, {mo} entrances added across walks and verges, {nl} places along the curb, {nf[0]} pieces of street furniture, {nf[1]} pole spans, {nj} joints, {L:.0f} m of raised curb, {nb} m of brick band, {len(P.PLAZA)} paved places, {nc} covers and repairs')
