"""The walk network: surveyed centre lines -> a graph of nodes pushed clear of streets and walls, doors tied in, traffic, widths.
   from net import network; N = network()  (kept in out/cache/net.pkl; delete it or run  town/geo/run.sh py ../campus/net.py  after a change)"""
from cm import *
import heapq
from collections import defaultdict
STEP = 2.5; WIDE = dict(main=4.2, walk=3.0, side=2.1, trail=2.0)
PONDSIDE = POND.buffer(34).intersection(box(-1015, -70, -855, 175))
WOOD = Polygon([(-690, -560), (-560, -560), (-560, -165), (-640, -150), (-668, -275), (-700, -330), (-706, -420)])                   # the wooded hill above the east street
class Field:
    """Signed distance to a shape on a 0.5 m grid (positive outside) and its gradient."""
    def __init__(s, m): s.d = (ND.distance_transform_edt(~m) - ND.distance_transform_edt(m)) / 2; s.gy, s.gx = np.gradient(ND.gaussian_filter(s.d, 1.2), .5)
    def at(s, x, y):
        c = np.array([(np.asarray(y) - Y0) * 2 - .5, (np.asarray(x) - X0) * 2 - .5]); g = lambda a: ND.map_coordinates(a, c, order=1, mode='nearest'); a, b = g(s.gx), g(s.gy); n = np.hypot(a, b) + 1e-6; return g(s.d), a / n, b / n
class Net:
    def __init__(s): s.p = []; s.e = {}; s.key = {}; s.tag = defaultdict(set)
    def node(s, x, y, tol=.35):
        k = (round(x / .7), round(y / .7))
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                for n in s.key.get((k[0] + a, k[1] + b), ()):
                    if math.hypot(s.p[n][0] - x, s.p[n][1] - y) < tol: return n
        s.p.append([x, y]); s.key.setdefault(k, []).append(len(s.p) - 1); return len(s.p) - 1
    def edge(s, a, b, **k):
        if a != b: s.e.setdefault((min(a, b), max(a, b)), dict(k)).update(k)
    def adj(s):
        A = defaultdict(list); [(A[a].append(b), A[b].append(a)) for a, b in s.e]; return A
    def path(s, pts, **k):
        q = []
        for (a, b), (c, d) in zip(pts, pts[1:]):
            L = math.hypot(c - a, d - b); n = max(1, round(L / STEP)); q += [(a + (c - a) * i / n, b + (d - b) * i / n) for i in range(n)]
        ids = [s.node(*v) for v in q + [pts[-1]]]; [s.edge(a, b, **k) for a, b in zip(ids, ids[1:])]; return ids
    def drop(s, edges): [s.e.pop((min(a, b), max(a, b)), None) for a, b in edges]
    def chains(s, stop=()):
        """Runs of nodes between junctions, ends and the nodes in stop."""
        A = s.adj(); hard = {n for n in A if len(A[n]) != 2} | set(stop); seen = set(); out = []
        def go(a, b):
            c = [a, b]; seen.add((min(a, b), max(a, b)))
            while c[-1] not in hard:
                n = [v for v in A[c[-1]] if v != c[-2]]
                if not n or (min(c[-1], n[0]), max(c[-1], n[0])) in seen: break
                seen.add((min(c[-1], n[0]), max(c[-1], n[0]))); c.append(n[0])
            return c
        for a in sorted(hard & set(A)): out += [go(a, b) for b in A[a] if (min(a, b), max(a, b)) not in seen]
        out += [go(a, b) for a, b in list(s.e) if (a, b) not in seen]; return out
    def length(s, c): return sum(math.dist(s.p[a], s.p[b]) for a, b in zip(c, c[1:]))
def lots():
    """Parking lots and yards: the surveyed outlines, and the wide asphalt of the map that is no path."""
    P = np.isin(KIND, (PAVED, WALK)); disk = lambda r: np.hypot(*np.mgrid[-r:r + 1, -r:r + 1]) <= r
    known = [a.intersection(AREA) for a in OSM['lots'] if a.area > 160]; m = raster(unary_union([a.buffer(1.5) for a in known])) & np.isin(KIND, (PAVED, OPEN))
    wide = ND.binary_dilation(ND.binary_opening(P & (KIND == PAVED), disk(11)), disk(3)) & (KIND == PAVED); lines = raster(unary_union([LineString(p) for p in OSM['paths'] if len(p) > 1]).buffer(1.0)); l, n = ND.label(wide | m)
    for i, q in enumerate(ND.find_objects(l), 1):
        a = l[q] == i; k = a.sum() / 4
        if (m[q] & a).any() and k > 160: continue
        if k < 420 or (lines[q] & a).sum() / a.sum() > .055: l[q][a] = 0
    g = unary_union(region(ND.binary_opening(l > 0, disk(4)), smooth=1.2, tol=.5)).difference(BUILT.buffer(1.4)).difference(STREETS.buffer(.02)).difference(PLAZAS.buffer(.3)); g = g.buffer(-1.5).buffer(1.5, join_style=1)
    out = []; k_ = unary_union(known).buffer(0)
    for p in parts(g):                                                                                                # a surveyed lot takes its surveyed outline, the others lose the bumps of the map's cells
        s = unary_union([k for k in parts(k_) if k.intersection(p).area > .3 * k.area]) if known else Polygon()
        if s.area and s.intersection(p).area > .6 * p.area: q = s.simplify(.3)
        else: q = p.buffer(-3).buffer(6, join_style=2, mitre_limit=1.6).buffer(-3, join_style=2).simplify(1.3); q = q if q.area > .7 * p.area else p.simplify(.8)
        out.append(q)
    g = unary_union(out).difference(BUILT.buffer(1.4)).difference(STREETS.buffer(.02)).difference(PLAZAS.buffer(.3)).difference(POND.buffer(2)).buffer(-1.6).buffer(1.6, quad_segs=5)
    g = unary_union([p.difference(STREETS.buffer(2.4)) if p.area > 700 else p for p in parts(g)])
    return [p.simplify(.3) for p in parts(g) if p.area > 120]
FAC = Polygon([(-925.5, 243.6), (-868.5, 226.6), (-856, 264.5), (-841.5, 268.5), (-842, 272.5), (-876, 283), (-896, 288.5), (-915, 297.5), (-938, 305.5), (-952.5, 303)])
PITS = [(-877.2, 236.8), (-875.2, 242.6), (-873.2, 248.6), (-871.2, 254.6), (-869.2, 260.6), (-867.4, 266.4), (-865.8, 232.6), (-863.8, 238.4), (-861.8, 244.2), (-859.8, 250), (-857.8, 255.8)]      # the trees of the plaza grid, on the pits of the map
FAC_BED = Polygon([(-893.2, 234.6), (-888.6, 233.2), (-876.4, 274.2), (-880.6, 275.6)])
LIBRARY = Polygon([(-1095.4, 49.2), (-1067.2, 41.2), (-1059.2, 69.4), (-1087.2, 77.4)])                             # paved garden south of the library, four planted squares
def regular(p):
    """The map's plazas have ragged edges: a round one becomes a circle, a squarish one a rectangle, the rest a plain outline."""
    c = p.centroid; q = 4 * math.pi * p.area / p.length ** 2; m = p.minimum_rotated_rectangle
    if q > .8: return c.buffer(math.sqrt(p.area / math.pi), quad_segs=12)
    if p.area / m.area > .62: k = math.sqrt(p.area / m.area) * 1.03; return affinity.scale(m, k, k)
    return p.convex_hull.simplify(1.2).buffer(-.6).buffer(.6) if p.area / p.convex_hull.area > .74 else p.simplify(.9)
def plazas():
    disk = lambda r: np.hypot(*np.mgrid[-r:r + 1, -r:r + 1]) <= r; w = ND.binary_opening(KIND == WALK, disk(7)); w = ND.binary_dilation(w, disk(4)) & (KIND == WALK)
    hand = [FAC, LIBRARY]; g = [p for p in region(w, smooth=.8, tol=.45) if p.area > 60 and not any(h.buffer(4).intersects(p) for h in hand)]
    g = unary_union([regular(p) for p in g] + hand).difference(STREETS.buffer(.3)).difference(BUILT.buffer(.05)).difference(POND.buffer(1.0)); return unary_union([p for p in parts(g) if p.area > 40])
PLAZAS = cached('plazas', plazas); LOTS = cached('lots', lots)
def folded(p):
    """Out and back: the two halves of the line lie within a walk's width of each other."""
    L = sum(math.dist(a, b) for a, b in zip(p, p[1:])); g = Polygon(p) if len(p) > 3 else None; return g is not None and L > 5 and math.dist(p[0], p[-1]) < .5 * L and shapely.make_valid(g).area < 1.3 * L / 2
def pull(route, bad):
    """String-pull a cell route: keep only the corners that are needed."""
    out = [route[0]]; i = 0
    while i < len(route) - 1:
        j = len(route) - 1
        while j > i + 1 and bad.intersects(LineString([route[i], route[j]])): j -= max(1, (j - i) // 6)
        out.append(route[j]); i = j
    return out
def drives():
    """Every lot reaches a street: the shortest way over what the map shows as paved, 5.6 m wide."""
    import heapq; st = raster(STREETS); wall = ND.binary_dilation(KIND == BUILDING, iterations=5) | raster(POND.buffer(3)); cost = np.where(np.isin(KIND, (PAVED, WALK, STREET)), 1., 3.5); cost[wall] = np.inf; out = []; done = []
    for p in sorted(LOTS, key=lambda p: p.distance(STREETS)):
        if p.distance(STREETS) < .6 or any(p.distance(q) < .6 for q in done): done.append(p); continue
        far = p.distance(STREETS) > 30
        core = raster(p.buffer(-3.2) if p.area > 250 else p.buffer(-1.5)); goal = st | raster(unary_union(done)) if done else st; near = raster(p.buffer(1.5)); D0 = {tuple(c): 0. for c in np.argwhere(core)}; h = [(0., *c) for c in D0]; heapq.heapify(h); back = {}
        while h:
            c, j, i = heapq.heappop(h)
            if c > D0[(j, i)]: continue
            if goal[j, i]: break
            for a, b, w in ((1, 0, .5), (-1, 0, .5), (0, 1, .5), (0, -1, .5), (1, 1, .707), (1, -1, .707), (-1, 1, .707), (-1, -1, .707)):
                u, v = j + a, i + b
                if 0 <= u < KIND.shape[0] and 0 <= v < KIND.shape[1] and np.isfinite(cost[u, v]) and c + w * cost[u, v] < D0.get((u, v), 220): D0[(u, v)] = c + w * cost[u, v]; back[(u, v)] = (j, i); heapq.heappush(h, (D0[(u, v)], u, v))
        else: print('no way out of the lot at', p.centroid.coords[0], round(p.area)); continue
        q = [(j, i)]
        while q[-1] in back: q.append(back[q[-1]])
        r = pull([(X0 + (b + .5) / 2, Y0 + (a + .5) / 2) for a, b in q], BUILT.buffer(3.4)) if len(q) > 1 else None
        if r: (x0, y0), (x1, y1) = r[1], r[0]; L = math.hypot(x1 - x0, y1 - y0); r[0] = (x1 + (x1 - x0) / L * 1.5, y1 + (y1 - y0) / L * 1.5); out.append(LineString(r).buffer(2.8, cap_style=2, join_style=1)); done.append(p)
    g = unary_union(out + LOTS + [STREETS]); g = g.buffer(2.2).buffer(-2.2).difference(unary_union(LOTS + [STREETS, BUILT.buffer(.6)])); return [p for p in parts(g.intersection(unary_union(out).buffer(4)).buffer(-.1).buffer(.1)) if p.area > 2]
DRIVES = cached('drives', drives)
def build():
    N = Net(); L = unary_union([LineString(p) for p in OSM['paths'] + OSM['tracks'] if len(p) > 1 and LineString(p).length > 1.5]); L = L.intersection(AREA).difference(BUILT.buffer(.05)).difference(POND.buffer(-1.5))
    lotu = unary_union(LOTS + DRIVES); inner = unary_union(LOTS).buffer(-2.2); L = unary_union([l for l in parts(L, 'LineString')]).difference(inner)      # a car park needs no walk drawn through it
    for l in parts(L, 'LineString'):
        if l.length > .8: N.path(list(l.coords))
    SF, BF, WF = Field(raster(STREETS)), Field(KIND == BUILDING), Field(raster(POND)); centre = unary_union([LineString(pairs(r[3])) for r in ROADS])
    # ---- runs in the street: across it, or drawn along its edge
    P = np.array(N.p); d = SF.at(P[:, 0], P[:, 1])[0]; inside = set(np.flatnonzero(d < -.3)); A = N.adj(); seen = set(); N.cross = []; loose = set()
    for a in list(inside):
        if a in seen or a not in A: continue
        comp, st = {a}, [a]
        while st: [(comp.add(v), st.append(v)) for v in A[st.pop()] if v in inside and v not in comp]
        seen |= comp; doors_ = [(v, u) for v in comp for u in A[v] if u not in inside]; E = [e for e in N.e if e[0] in comp and e[1] in comp]
        for i in range(len(doors_)):
            for j in range(i):
                (a1, o1), (b1, o2) = doors_[i], doors_[j]; s = LineString([N.p[o1], N.p[o2]])
                if o1 != o2 and s.length < 26 and s.intersects(centre) and s.intersection(STREETS).length < 22: N.cross.append((o1, o2))
        if len(comp) > 5 and not any(math.dist(N.p[c], N.p[e]) < 9 for c in comp for e in comp if False): loose |= comp
        else: N.drop([(v, u) for v in comp for u in A[v]])
    N.cross.sort(key=lambda c: math.dist(N.p[c[0]], N.p[c[1]])); X_ = []
    for c in N.cross:
        if not any(set(c) & set(o) for o in X_): X_.append(c)
    N.cross = [c for k, c in enumerate(X_) if not any(math.dist(N.p[c[0]], N.p[o[0]]) + math.dist(N.p[c[1]], N.p[o[1]]) < 5 or math.dist(N.p[c[0]], N.p[o[1]]) + math.dist(N.p[c[1]], N.p[o[0]]) < 5 for o in X_[:k])]
    # ---- push clear of streets, walls and water; smooth
    fixed = set(); sharp = {}
    def corner(A):
        """Nodes where a walk turns a real corner: they stay, the outline is rounded later."""
        if len(sharp.get('p', ())) != len(N.p):
            P = np.array(N.p); sharp['p'] = P; s = set()
            for n in A:
                if len(A[n]) != 2: continue
                a, b = P[A[n][0]] - P[n], P[A[n][1]] - P[n]; c = a @ b / (np.hypot(*a) * np.hypot(*b) + 1e-9)
                if c > -.8 and all(len(A[v]) != 2 or abs((lambda q, r: q @ r / (np.hypot(*q) * np.hypot(*r) + 1e-9))(P[A[v][0]] - P[v], P[A[v][1]] - P[v])) > .97 for v in A[n]): s.add(n)
            sharp['s'] = s
        return sharp['s']
    def settle(rounds, half):
        P = np.array(N.p); A = N.adj(); ix = np.array(sorted(A)); mid = [n for n in ix if len(A[n]) == 2 and n not in fixed and n not in corner(A)]; m0 = np.array([A[n] for n in mid]) if mid else None; mv = np.array([n not in fixed for n in ix]); start = P.copy()
        for r in range(rounds):
            x = P[ix]; push = np.zeros_like(x)
            for F, need in ((SF, half + .5), (BF, half + 1.1), (WF, half + 1.2)):
                d, gx, gy = F.at(x[:, 0], x[:, 1]); q = np.clip(need - d, 0, 1.2)[:, None] * np.stack([gx, gy], 1); push += np.where(((d < need) & (d > -4.5))[:, None], q, 0)
            P[ix[mv]] += push[mv] * .6
            if m0 is not None: P[mid] = P[mid] * .5 + (P[m0[:, 0]] + P[m0[:, 1]]) * .25
        N.p = P.tolist()
    settle(40, 1.5)
    # ---- doors
    DOORS = json.load(open(D + '/out/doors.json')); N.doors = []
    wallm = ND.binary_dilation(KIND == BUILDING, iterations=2); wet = raster(POND.buffer(1.5)); st = raster(STREETS.buffer(.2)); lotm = raster(unary_union(LOTS)); pl = raster(PLAZAS); cost = np.where(KIND == OPEN, 1.7, 1.0); cost[ND.distance_transform_edt(KIND != BUILDING) < 5] *= 1.5; cost[lotm] = 2.5; cost[wallm | wet | st] = np.inf; lanes = raster(LANES)
    def goalmap():
        g = np.zeros(KIND.shape, bool)
        for a, b in N.e:
            (x0, y0), (x1, y1) = N.p[a], N.p[b]
            for t in np.linspace(0, 1, 8): g[cell(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t)] = True
        return (g & ~st & ~lotm) | pl
    goal = goalmap(); rim = ND.binary_dilation(st | lotm, iterations=2) & ~st
    def route(x, y, limit=70):
        j, i = map(int, cell(x, y)); D0 = {(j, i): 0.}; back = {}; h = [(0., j, i)]
        while h:
            c, j, i = heapq.heappop(h)
            if c > D0[(j, i)]: continue
            if goal[j, i] or (rim[j, i] and not lanes[max(0, j - 3):j + 4, max(0, i - 3):i + 4].any()):
                q = [(j, i)]
                while q[-1] in back: q.append(back[q[-1]])
                return [(X0 + (b + .5) / 2, Y0 + (a + .5) / 2) for a, b in q[::-1]], bool(goal[j, i])
            for a, b, w in ((1, 0, .5), (-1, 0, .5), (0, 1, .5), (0, -1, .5), (1, 1, .707), (1, -1, .707), (-1, 1, .707), (-1, -1, .707)):
                u, v = j + a, i + b
                if 0 <= u < KIND.shape[0] and 0 <= v < KIND.shape[1] and np.isfinite(cost[u, v]) and c + w * cost[u, v] < D0.get((u, v), limit): D0[(u, v)] = c + w * cost[u, v]; back[(u, v)] = (j, i); heapq.heappush(h, (D0[(u, v)], u, v))
        return None, False
    hard = unary_union([BUILT.buffer(.9), POND.buffer(1.5), STREETS.buffer(.1)])
    for d in sorted(DOORS, key=lambda d: (not d['main'], -d['w'])):
        o = turn(d['x'], d['y'], d['h'], 0, 1.8); b = BUILD[d['b']]; 
        if not AREA.contains(Point(o)) or b.poly.area < 90 and d['src'] == 'front': continue
        if (st | pl | lotm)[cell(*o)] or STREETS.distance(Point(o)) < 1.2: d['walk'] = 'street' if st[cell(*o)] or STREETS.distance(Point(o)) < 1.2 else 'plaza' if pl[cell(*o)] else 'lot'; N.doors.append(d); continue
        r, onwalk = route(*o)
        if r is None and d['main']: k_ = np.isinf(cost) & (KIND != BUILDING) & ~wet & ~st; cost[k_] = 3; r, onwalk = route(*o); cost[k_] = np.inf
        if r is None: d['walk'] = None; N.doors.append(d); continue
        q = pull(r, hard); end = q[-1]
        if onwalk and not pl[cell(*end)]:                                    # tie into the nearest edge there
            e = min(N.e, key=lambda e: LineString([N.p[e[0]], N.p[e[1]]]).distance(Point(end))); l = LineString([N.p[e[0]], N.p[e[1]]]); t = l.project(Point(end)); n = e[0] if t < .8 else e[1] if t > l.length - .8 else None
            if n is None: z = l.interpolate(t); k = N.e.pop(e); n = N.node(z.x, z.y, .05); N.edge(e[0], n, **k); N.edge(n, e[1], **k)
            q[-1] = tuple(N.p[n])
        ids = N.path([(d['x'], d['y']), o] + q[1:] if len(q) > 1 else [(d['x'], d['y']), o], door=True); fixed.update(ids[:2]); d['walk'] = 'walk'; d['node'] = ids[0]; N.doors.append(d)
        for a, b_ in zip(ids, ids[1:]):
            for t in np.linspace(0, 1, 8): goal[cell(N.p[a][0] * (1 - t) + N.p[b_][0] * t, N.p[a][1] * (1 - t) + N.p[b_][1] * t)] = True
    # ---- loose ends: tie to a walk, street, lot or plaza close by, or take them away
    solid = unary_union([PLAZAS, lotu, STREETS]); N.gone = 0.
    for rounds in range(4):
        A = N.adj(); have = {d.get('node') for d in N.doors} | {v for c in N.cross for v in c}
        for n in [n for n in A if len(A[n]) == 1]:
            if n in have or len(A.get(n, ())) != 1: continue
            p = Point(N.p[n]); (x, y) = N.p[n]
            if x < X0 + 6 or x > X1 - 6 or y < Y0 + 6 or y > Y1 - 6 or solid.distance(p) < 1.0: continue
            c = [n, A[n][0]]
            while len(A[c[-1]]) == 2 and c[-1] not in have: c.append(next(v for v in A[c[-1]] if v != c[-2]))
            own = {(min(a, b), max(a, b)) for a, b in zip(c, c[1:])}; best = None
            for e in N.e:
                if e in own or abs(N.p[e[0]][0] - x) > 14 or abs(N.p[e[0]][1] - y) > 14: continue
                l = LineString([N.p[e[0]], N.p[e[1]]]); k = l.distance(p)
                if k < 9 and (best is None or k < best[0]) and not hard.intersects(LineString([p, l.interpolate(l.project(p))])): best = (k, e, l.interpolate(l.project(p)))
            q = shapely.ops.nearest_points(solid, p)[0]
            if solid.distance(p) < 9 and (best is None or solid.distance(p) < best[0]) and not BUILT.intersects(LineString([p, q])): N.path([N.p[n], (q.x, q.y)]); A = N.adj(); continue
            if best and (N.length(c) > 7 or c[-1] in have):
                _, e, z = best; k = N.e.pop(e); m = N.node(z.x, z.y, .05); N.edge(e[0], m, **k); N.edge(m, e[1], **k); N.path([N.p[n], N.p[m]]); A = N.adj(); continue
            if c[-1] in have: continue
            N.gone += N.length(c); N.drop(own); A = N.adj()
    for rounds in range(6):                                                                                         # whatever still ends nowhere: short stubs go, long walks are led to the street or lot beside them
        A = N.adj(); have = {d.get('node') for d in N.doors} | {v for c in N.cross for v in c}; n_ = 0
        for n in [n for n in A if len(A[n]) == 1]:
            if n in have or len(A.get(n, ())) != 1 or not (X0 + 6 < N.p[n][0] < X1 - 6 and Y0 + 6 < N.p[n][1] < Y1 - 6) or solid.distance(Point(N.p[n])) < 2.7: continue
            c = [n, A[n][0]]
            while len(A[c[-1]]) == 2 and c[-1] not in have: c.append(next(v for v in A[c[-1]] if v != c[-2]))
            p = Point(N.p[n]); q = shapely.ops.nearest_points(solid, p)[0]; n_ += 1
            if N.length(c) > 14 and solid.distance(p) < 12 and not BUILT.intersects(LineString([p, q])): i = N.path([N.p[n], (q.x, q.y)]); fixed.add(i[-1])
            elif c[-1] in have: n_ -= 1
            elif N.length(c) < 40: N.gone += N.length(c); N.drop(list(zip(c, c[1:])))
            A = N.adj()
        if not n_: break
    # ---- every piece of the net that holds a door must hang together with a street: a loose piece gets a walk of its own to the rest
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    base = parts(unary_union([PLAZAS, lotu, STREETS] + DRIVES).buffer(.1)); bt = shapely.STRtree(base); main_ = {i for i, p in enumerate(base) if p.intersection(STREETS).area > 200}
    def pieces():
        n0 = len(N.p); A = N.adj(); E = list(N.e) + list(N.cross)
        for v in A:
            for i in bt.query(Point(N.p[v]).buffer(1.2), 'intersects'): E.append((v, n0 + int(i)))
        for i in list(main_)[1:]: E.append((n0 + min(main_), n0 + i))
        k, lab = connected_components(coo_matrix((np.ones(len(E)), ([e[0] for e in E], [e[1] for e in E])), shape=(n0 + len(base),) * 2), directed=False)
        return A, lab, lab[n0 + min(main_)], lab[n0:]
    def tie(got, d, good):
        if got:
            v, r, onwalk = got; q = pull(r, hard); end = Point(q[-1]); near = [e for e in good if e in N.e and abs(N.p[e[0]][0] - end.x) < 9 and abs(N.p[e[0]][1] - end.y) < 9]; q[0] = tuple(N.p[v])
            if onwalk and near:
                e = min(near, key=lambda e: LineString([N.p[e[0]], N.p[e[1]]]).distance(end)); l = LineString([N.p[e[0]], N.p[e[1]]])
                if l.distance(end) < 2:
                    z = l.interpolate(l.project(end)); k = N.e.pop(e); good.discard(e); m = N.node(z.x, z.y, .05); m != e[0] and N.edge(e[0], m, **k); m != e[1] and N.edge(m, e[1], **k); good.update(f for f in ((min(e[0], m), max(e[0], m)), (min(e[1], m), max(e[1], m))) if f in N.e); q.append(tuple(N.p[m]))
            s_ = shapely.ops.nearest_points(solid, Point(q[-1]))[0]
            if solid.distance(Point(q[-1])) < 2.5 and not (onwalk and near): q.append((s_.x, s_.y))
            N.path(q); N.led_doors += 1
        else: stuck.add(d['node']); print('no way out for', d['b'], round(d['x'], 1), round(d['y'], 1))
    N.led_doors = 0; stuck = set(); keep_ = goal.copy(); rb = {}
    for rounds in range(6):
        A, lab, home, blab = pieces(); bad = {}
        for d in N.doors:
            if d.get('node') is not None and A.get(d['node']) and lab[d['node']] != home and d['node'] not in stuck: bad.setdefault(lab[d['node']], d)
        if not bad: break
        goal[:] = False; good = {e for e in N.e if lab[e[0]] == home}
        for a, b in good:
            (x0, y0), (x1, y1) = N.p[a], N.p[b]
            for t in np.linspace(0, 1, 8): goal[cell(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t)] = True
        for i, p in enumerate(base):
            if blab[i] == home and i not in main_:
                if i not in rb: rb[i] = raster(p.buffer(-.6)) & ~st
                goal |= rb[i]
        for l_, d in bad.items():
            mine = [v for v in A if lab[v] == l_]; ends_ = sorted([v for v in mine if len(A[v]) == 1 and v != d['node']], key=lambda v: solid.distance(Point(N.p[v])))[:3] or [A[d['node']][0]]; got = None
            for far in (25, 70, 170):
                for v in ends_ if far < 170 else ends_[:1]:
                    r, onwalk = route(*N.p[v], far)
                    if r and (got is None or len(r) < len(got[1])): got = (v, r, onwalk)
                if got: break
            if not got:                                                                                              # nothing paved leads out: over the lawn
                k_ = np.isinf(cost) & (KIND != BUILDING) & ~wet & ~st; cost[k_] = 3
                for v in ends_[:1] + [A[d['node']][0]]:
                    r, onwalk = route(*N.p[v], 300)
                    if r and (got is None or len(r) < len(got[1])): got = (v, r, onwalk)
                cost[k_] = np.inf
            tie(got, d, good)
    goal[:] = keep_
    settle(14, 1.4)
    # ---- traffic between all doors and the rim of the map -> class
    from scipy.sparse import csr_matrix; from scipy.sparse.csgraph import dijkstra
    n0 = len(N.p); E = [(a, b, math.dist(N.p[a], N.p[b])) for a, b in N.e] + [(a, b, math.dist(N.p[a], N.p[b]) + 4) for a, b in N.cross]
    # streets, lots and plazas join what ends at them
    A = N.adj(); ends = [n for n in A if solid.distance(Point(N.p[n])) < 2.5]; Q = np.array([N.p[n] for n in ends])
    for i, n in enumerate(ends): d2 = np.hypot(*(Q - Q[i]).T); [E.append((n, ends[j], d2[j] * 1.25 + 3)) for j in np.flatnonzero((d2 < 45) & (d2 > .1)) if j > i]
    M = csr_matrix(([e[2] + .01 for e in E], ([e[0] for e in E], [e[1] for e in E])), shape=(n0, n0)); src = [d['node'] for d in N.doors if d.get('node') is not None and d['main']]; wt = {d['node']: min(6, math.sqrt(BUILD[d['b']].poly.area) / 12) for d in N.doors if d.get('node') is not None}; dist, pred = dijkstra(M, directed=False, indices=src, return_predecessors=True); flow = defaultdict(float)
    for i, s in enumerate(src):
        for t in src:
            if t <= s or not np.isfinite(dist[i, t]) or dist[i, t] > 650: continue
            w = wt[s] * wt[t] * math.exp(-dist[i, t] / 260); v = t
            while v != s: u = pred[i, v]; flow[(min(u, v), max(u, v))] += w; v = u
    grey = ND.distance_transform_edt(np.isin(KIND, (PAVED, WALK, STREET))) / 2; N.flow = {}
    f = np.array([flow.get(e, 0) for e in N.e]); hi, lo = np.quantile(f, .84), np.quantile(f, .5)
    for c in N.chains():
        ed = [(min(a, b), max(a, b)) for a, b in zip(c, c[1:])]; q = float(np.median([flow.get(e, 0) for e in ed])); near_door = all(N.e[e].get('door') for e in ed); wood = np.mean([kind(*N.p[v]) == OPEN for v in c]) > .8 and not near_door
        k = 'main' if q > hi else 'walk' if q > lo else 'side'
        if wood and N.p[c[0]][0] > -720 and N.p[c[0]][1] < -200: k = 'trail'
        pond = k != 'main' and np.mean([PONDSIDE.contains(Point(N.p[v])) for v in c]) > .5
        wood = np.mean([WOOD.contains(Point(N.p[v])) for v in c]) > .5; k = 'trail' if wood else k
        for e in ed: N.e[e].update(cls=k, mat='gravel' if k == 'trail' else 'asphalt' if pond else 'concrete')
    settle(6, 1.5)
    lots_ = shapely.STRtree(parts(unary_union(LOTS).buffer(.35))); inlot = lambda a, b: len(lots_.query(LineString([N.p[a], N.p[b]]), 'within')) > 0
    N.drop([e for e in N.e if inlot(*e)])                                                                              # a car park is walked on as it is
    # ---- a walk that goes out and comes back beside itself is no walk
    for rounds in range(3):
        have = {d.get('node') for d in N.doors}; cut = 0
        for c in N.chains():
            if len(c) > 3 and N.length(c) < 60 and not have & set(c[1:-1]) and folded([N.p[v] for v in c]): N.cross = [x for x in N.cross if not set(x) & set(c[1:-1])]; N.drop(list(zip(c, c[1:]))); N.gone += N.length(c); cut += 1
        if not cut: break
    # ---- crossings land on a walk, or are not there
    for c in list(N.cross):
        A = N.adj(); own = []
        for v in c:
            q = [v]
            if len(A.get(v, ())) == 1:
                q.append(A[v][0])
                while len(A[q[-1]]) == 2: q.append(next(w for w in A[q[-1]] if w != q[-2]))
            if len(A.get(v, ())) > 1 or len(q) > 1 and len(A[q[-1]]) > 2: continue
            e_ = Point(N.p[q[-1]])
            if q[-1] in {d.get('node') for d in N.doors} or unary_union([PLAZAS] + LOTS).distance(e_) < 2.8 or len(q) > 1 and STREETS.distance(e_) < 2.8 and N.length(q) > 12: continue
            mine = {(min(a, b), max(a, b)) for a, b in zip(q, q[1:])}; best = None
            for e in N.e:
                if e in mine or abs(N.p[e[0]][0] - e_.x) > 14 or abs(N.p[e[0]][1] - e_.y) > 14: continue
                l = LineString([N.p[e[0]], N.p[e[1]]]); z = l.interpolate(l.project(e_)); k = z.distance(e_)
                if k < 10 and (best is None or k < best[0]) and not unary_union([BUILT.buffer(.9), POND.buffer(1.5), STREETS]).intersects(LineString([e_, z]).segmentize(.5) if k < .6 else LineString([e_.x + (z.x - e_.x) * t, e_.y + (z.y - e_.y) * t] for t in (.3, 1))): best = (k, e, z)
            if best:
                _, e, z = best; k = N.e.pop(e); m = N.node(z.x, z.y, .05); m != e[0] and N.edge(e[0], m, **k); m != e[1] and N.edge(m, e[1], **k); ids = N.path([N.p[q[-1]], N.p[m]]); [N.e[(min(a, b), max(a, b))].update(cls='walk', mat='concrete') for a, b in zip(ids, ids[1:]) if a != b]; A = N.adj()
            else: own.append(q)
        if own: N.cross.remove(c); [N.drop(list(zip(q, q[1:]))) for q in own]; print('a crossing taken away at', [round(v) for v in N.p[c[0]]])
    # ---- nubs: a short end beside a street, lot or plaza that is reached next to it anyway, and any end that leads nowhere
    solid = unary_union([PLAZAS, unary_union(LOTS + DRIVES), STREETS])
    for rounds in range(8):
        A = N.adj(); have = {d.get('node') for d in N.doors} | {v for c in N.cross for v in c}; cut = 0
        for n in [n for n in A if len(A[n]) == 1 and n not in have]:
            x, y = N.p[n]
            if len(A.get(n, ())) != 1 or not (X0 + 8 < x < X1 - 8 and Y0 + 8 < y < Y1 - 8): continue
            c = [n, A[n][0]]
            while len(A[c[-1]]) == 2 and c[-1] not in have: c.append(next(v for v in A[c[-1]] if v != c[-2]))
            far = solid.distance(Point(x, y)); L_ = N.length(c)
            if c[-1] in have and len(A[c[-1]]) < 2: continue
            if far > 2.8 or L_ < 6 and solid.distance(Point(N.p[c[-1]])) < 3.6: N.drop(list(zip(c, c[1:]))); N.gone += L_; cut += 1; A = N.adj()
        if not cut: break
    A = N.adj(); seen = set()                                                                                        # scraps of a few metres that hang on nothing
    for v in list(A):
        if v in seen: continue
        q, own = [v], {v}
        while q: [(own.add(w), q.append(w)) for w in A[q.pop()] if w not in own]
        seen |= own; es = [e for e in N.e if e[0] in own]
        if sum(math.dist(N.p[a], N.p[b]) for a, b in es) < 8 and not own & {d.get('node') for d in N.doors}: N.drop(es); N.cross = [x for x in N.cross if not set(x) & own]
    return N
def network(): return cached('net', build)
if __name__ == '__main__':
    for f in ('net', 'plazas', 'lots', 'drives'):
        if '--all' in sys.argv or f == 'net': (os.path.exists(f'{D}/out/cache/{f}.pkl') and os.remove(f'{D}/out/cache/{f}.pkl'))
    import net; N = net.network(); from collections import Counter; C = Counter()
    for (a, b), k in N.e.items(): C[k['cls']] += math.dist(N.p[a], N.p[b])
    print({k: round(v) for k, v in C.items()}, 'm; crossings', len(N.cross), 'doors', Counter(d['walk'] for d in N.doors), 'loose ends taken away', round(N.gone), 'm; lots', len(net.LOTS), round(sum(l.area for l in net.LOTS)), 'plazas', round(net.PLAZAS.area))
    print('drives', len(net.DRIVES), round(sum(p.area for p in net.DRIVES))); print([(d['b'], d['x'], d['y'], d['main']) for d in N.doors if d['walk'] is None])
