"""Part one: walks, plazas, lots and drives with their edges, joints, crossings, steps, parking bays, worn corners, and what turns to lawn."""
from plan import *
def merged(g): return linemerge(g) if g.geom_type == 'MultiLineString' else g
def thin(p):
    """The outline to the centimetre, without points that say nothing."""
    q = [(round(float(x), 2), round(float(y), 2)) for x, y, *_ in dense(p.simplify(.012))]; q = [v for i, v in enumerate(q) if v != q[i - 1]]; return [c for v in q for c in v]
def surfaces(P):
    P.begin('walks'); s = SH['walk']
    for m, g, e in (('concrete', s['concrete'], 'plain'), ('asphalt', s['asphalt'], 'plain'), ('gravel', s['gravel'], 'steel'), ('brick', s['brick'], 'soldier course'), ('brick', SH['plaza'].difference(FAC.buffer(.5)), 'soldier course'), ('concrete', SH['plaza'].intersection(FAC.buffer(.5)), 'brick band'), ('asphalt', unary_union([SH['lot'], SH['drive']]), 'curb')):
        for p in tiles(g):
            if p.area > .05: P.walks.append(dict(m=m, h=0 if e == 'curb' else .03, edge=e, use='drive' if e == 'curb' else 'walk', p=thin(p)))
    P.paths = []
    for c in N.chains():
        e = N.e.get((c[0], c[1])) or N.e.get((c[1], c[0])); P.paths.append(dict(w=WIDE[e['cls']], m=e['mat'], c=e['cls'], p=[round(float(v), 2) for n in c for v in N.p[n]]))
    for a, b in N.cross: P.paths.append(dict(w=2.6, m='paint', c='crossing', p=[round(float(v), 2) for n in (a, b) for v in N.p[n]]))
    P.lawn = [thin(p) for g in SH['lawn'] for p in tiles(g)]
def joints(P):
    """Scoring: squares about as wide as half the walk, a wider joint every sixth line."""
    P.begin('joints'); A = N.adj(); half = {n: max(WIDE[N.e[tuple(sorted((n, v)))]['cls']] if tuple(sorted((n, v))) in N.e else 2 for v in A[n]) / 2 for n in A}; con = Near(SH['walk']['concrete']); CH = N.chains(); LN = [LineString([N.p[n] for n in c]) for c in CH]; LW = [WIDE[(N.e.get((c[0], c[1])) or N.e.get((c[1], c[0])))['cls']] / 2 for c in CH]; LT = shapely.STRtree(LN)
    for ci, c in enumerate(CH):
        e = N.e.get((c[0], c[1])) or N.e.get((c[1], c[0])); w = WIDE[e['cls']]
        if e['mat'] != 'concrete': continue
        l = LineString([N.p[n] for n in c]); s0, s1 = (half[c[0]] * 1.05 if len(A[c[0]]) > 2 else .2), l.length - (half[c[-1]] * 1.05 if len(A[c[-1]]) > 2 else .2)
        if s1 - s0 < 1: continue
        step = 1.5 if w < 3.5 else 2.1; n = max(1, round((s1 - s0) / step)); mid = []
        for i in range(n + 1):
            k = s0 + (s1 - s0) * i / n; q = l.interpolate(k); a, b = l.interpolate(max(0, k - .4)), l.interpolate(min(l.length, k + .4)); h = heading(a.x, a.y, b.x, b.y)
            if any(j != ci and LN[j].distance(q) < LW[j] + .38 * w for j in LT.query(q.buffer(5), 'intersects')): mid.append(None); continue                              # the slab of a junction is left whole
            mid.append((q.x, q.y)); f = LineString([turn(q.x, q.y, h, -w / 2 - .7, 0), turn(q.x, q.y, h, w / 2 + .7, 0)])
            g = [v for t in con.t.query(f) for v in parts(con.p[t].intersection(f), 'LineString')]; g = parts(linemerge(unary_union(g)) if len(g) > 1 else unary_union(g), 'LineString') if g else []
            for v in g:
                if v.length > .8 and v.distance(q) < .4: P.strip('joint', v.coords, .035 if i % 6 == 0 else .018, .031)
        runs = [[]]
        for v in mid: runs.append([]) if v is None else runs[-1].append(v)
        for r in runs:
            if w > 2.5 and len(r) > 1: P.strip('joint', list(LineString(r).simplify(.03).coords), .018, .031)
    for p in parts(SH['plaza']):                                                                                      # plazas: a band of darker brick inside the edge, and a field line every 6 m
        big = p.intersection(FAC).area > .5 * p.area; r = p.buffer(-.45); lay = [(6., .75, 'brick', .032), (1.5, .018, 'joint', .0315)] if big else [(3., .22, 'brick_dark', .0325)]
        for q in parts(r): P.strip('brick' if big else 'brick_dark', list(q.exterior.coords), .8 if big else .3, .032)
        m = p.minimum_rotated_rectangle.exterior.coords; h = 343. if big else heading(*m[0], *m[1]); c = p.centroid; R_ = 70; k_ = 0
        for step, w, mat, z in lay:
            for sgn in (0, 90):
                for i in range(-int(R_ / step), int(R_ / step) + 1):
                    if big and mat == 'joint' and i % 4 == 0: continue
                    f = LineString([turn(c.x, c.y, h + sgn, i * step, -R_), turn(c.x, c.y, h + sgn, i * step, R_)])
                    for v in parts(r.intersection(f), 'LineString'):
                        if v.length > 2: P.strip(mat, v.coords, w, z)
def lows():
    """Where a walk runs onto a drive or street: the curb is lowered there."""
    B = CAR.boundary; bt = [LineString(c) for r in parts(CAR) for ring in (r.exterior, *r.interiors) for c in zip(ring.coords, ring.coords[1:])]; T_ = shapely.STRtree(bt); out = []
    for (a, b), k in list(N.e.items()) + [(c, dict(cls='cross')) for c in N.cross]:
        l = LineString([N.p[a], N.p[b]]); w = 2.6 if k['cls'] == 'cross' else WIDE[k['cls']]
        for i in T_.query(l.buffer(.4)):
            q = shapely.ops.nearest_points(bt[i], l)
            if bt[i].distance(l) < .4: h = abs((heading(*bt[i].coords[0], *bt[i].coords[1]) - heading(*l.coords[0], *l.coords[1]) + 90) % 180 - 90) if l.length > .05 else 90; h > 22 and out.append((q[0].x, q[0].y, w / 2 + .15, k['cls']))
    return out
def edges(P):
    P.begin('edges'); low = lows(); P.low = low; gap = unary_union([Point(x, y).buffer(r) for x, y, r, _ in low] + [d.buffer(-.4) for d in DRIVES]); st = STREETS.buffer(.12)
    for c in parts(CAR.buffer(.4).buffer(-.4)):
        for ring in (c.exterior, *c.interiors):
            l = LineString(ring.coords)
            if l.length < 6: continue
            for q in parts(merged(l.difference(gap)) if l.intersects(gap) else l, 'LineString'):
                for street, v in ((True, q.intersection(st)), (False, q.difference(st))):
                    for u in parts(linemerge(v) if v.geom_type == 'MultiLineString' else v, 'LineString'):
                        if u.length > .5 and X0 + 1 < u.centroid.x < X1 - 1: 
                            for k in range(max(1, math.ceil(u.length / 60))): n = max(1, math.ceil(u.length / 60)); P.curb(list(shapely.segmentize(shapely.ops.substring(u, u.length * k / n, u.length * (k + 1) / n), 4).simplify(.02).coords), .13, .15, **(dict(street=True) if street else {}))
            for q in parts(l.intersection(gap), 'LineString'):
                if q.length > .4: P.curb(list(q.coords), .02, .15)
    for m, g in (('brick', SH['plaza']),):
        for p in parts(g): [P.curb(list(LineString(r.coords).coords), .035, .12, 'granite', flush=True) for r in (p.exterior, *p.interiors)]
def ramp(P, x, y, h, w=1.8, run=1.3):                                                                                # (dt)
    P.poly('concrete_new', [turn(x, y, h, u, v) for u, v in ((-w / 2, -.08), (w / 2, -.08), (w / 2, run), (-w / 2, run))], .034, ramp=True)
    for s in (-1, 1): P.poly('concrete_new', [turn(x, y, h, *c) for c in ((s * w / 2, -.08), (s * (w / 2 + .6), .05), (s * w / 2, run))], .0335, ramp=True); P.strip('joint', [turn(x, y, h, s * w / 2, -.05), turn(x, y, h, s * w / 2, run)], .02, .0345)
    P.put('tactile', *turn(x, y, h, 0, .42), h + 180, .03, clear=False); P.keep([turn(x, y, h, u, v) for u, v in ((-w / 2 - .2, .02), (w / 2 + .2, .02), (w / 2 + .2, run + .4), (-w / 2 - .2, run + .4))], 'a curb ramp')
def crossings(P):
    P.begin('crossings'); P.cw = []
    for a, b in N.cross:
        l = LineString([N.p[a], N.p[b]]); q = max(parts(l.intersection(STREETS), 'LineString'), key=lambda v: v.length, default=None)
        if q is None or q.length < 3: continue
        (ax, ay), (bx, by) = q.coords[0], q.coords[-1]; h = heading(ax, ay, bx, by); L = q.length; main = LANES.intersection(q).length > .6 * L; n = max(3, int(L / 1.2)); g = L / n
        if any(math.dist((ax, ay), c[0]) < 3 and math.dist((bx, by), c[1]) < 3 for c in P.cw): continue
        P.cw.append(((ax, ay), (bx, by)))
        if main:
            for i in range(n): P.rect('paint_white', *turn(ax, ay, h, 0, (i + .5) * g), h, 2.7, .55, .004, wear=round(P.R.uniform(.12, .5), 2), crosswalk=True)
        else:
            for s in (-1, 1): P.strip('paint_white', [turn(ax, ay, h, s * 1.3, .2), turn(ax, ay, h, s * 1.3, L - .2)], .2, .004, wear=round(P.R.uniform(.25, .6), 2), crosswalk=True)
        for (x, y), hd in (((ax, ay), h + 180), ((bx, by), h)):
            if NR['foot'].dist(Point(turn(x, y, hd, 0, .8))) < .3: ramp(P, x, y, hd)
def steps(P):
    """Stretches of walk steeper than one in eleven get granite risers across the slope and a rail on both sides."""
    P.begin('steps'); P.flights = []
    for c in N.chains():
        l = LineString([N.p[n] for n in c]); e = N.e.get((c[0], c[1])) or N.e.get((c[1], c[0])); w = WIDE[e['cls']]
        if l.length < 5 or e['cls'] == 'trail': continue
        s = np.arange(0, l.length, .5); q = [l.interpolate(v) for v in s]; z = ground([v.x for v in q], [v.y for v in q]); k = np.gradient(ND.uniform_filter1d(z, 5, mode='nearest'), .5); on = np.abs(k) > .1; on = ND.binary_closing(np.pad(on, 4), iterations=3)[4:-4]; lb, n = ND.label(on)
        for i in range(1, n + 1):
            m = np.flatnonzero(lb == i); a, b = max(m[0], 3), min(m[-1], len(s) - 4)
            if b - a < 5 or abs(z[b] - z[a]) < .45: continue
            rise = abs(z[b] - z[a]); g = unary_union(q[a:b + 1]); 
            if NR['car'].hit(LineString(q[a:b + 1])): continue
            nr = max(3, round(rise / .15)); P.flights.append((round(q[(a + b) // 2].x, 1), round(q[(a + b) // 2].y, 1), round(rise, 2), round((b - a) / 2, 1), nr)); t = np.interp(np.linspace(0, 1, nr), np.abs(z[a:b + 1] - z[a]) / rise if (np.diff(z[a:b + 1]) * np.sign(z[b] - z[a]) >= -1e-6).all() else np.linspace(0, 1, b - a + 1), s[a:b + 1])
            for v in t: u = l.interpolate(v); a_, b_ = l.interpolate(v - .4), l.interpolate(v + .4); h = heading(a_.x, a_.y, b_.x, b_.y); P.strip('granite', [turn(u.x, u.y, h, -w / 2, 0), turn(u.x, u.y, h, w / 2, 0)], .34, .12, curb=True, step=True)
            L = s[b] - s[a]; r = max(1, round(L / 2.0))
            for j in range(r):
                v = s[a] + (j + .5) * L / r; u = l.interpolate(v); a_, b_ = l.interpolate(v - .8), l.interpolate(v + .8); h = heading(a_.x, a_.y, b_.x, b_.y); [P.put('rail_hand', *turn(u.x, u.y, h, sd * (w / 2 + .12), 0), h + 90, scale=round(min(1., L / r / 2.0), 3), tight=-.2, onwalk=True, clear=False) for sd in (-1, 1)]
def lots(P):
    """Bays in rows along the long side of each lot, kept where a car can come in from a street."""
    P.begin('parking'); P.lots = []; car = raster(CAR.union(unary_union(DRIVES))); start = raster(STREETS) | raster(unary_union(DRIVES)); n = 0
    for k, p in enumerate(sorted(LOTS, key=lambda p: -p.area)):
        name = f'lot {k + 1}'; P.lots.append(p); mouth = unary_union([STREETS, unary_union(DRIVES)]).buffer(.3).intersection(p.buffer(.4)); inner = p.buffer(-.35)
        if p.area < 180: continue
        m = list(p.minimum_rotated_rectangle.exterior.coords); a, b = (m[0], m[1]) if math.dist(m[0], m[1]) > math.dist(m[1], m[2]) else (m[1], m[2]); best = None; cand = []
        for hd in ((heading(*a, *b)), heading(*a, *b) + 90):
            c = p.centroid; R_ = 110; pr = [((x - c.x) * vec(hd + 90)[0] + (y - c.y) * vec(hd + 90)[1]) for x, y in p.exterior.coords]; u0, u1 = min(pr), max(pr)
            for off in np.arange(.4, 11.6, 1.6):
                rows = []; u = u0 + off
                # nose to nose rows with a 6.6 m lane between: bay, bay, lane
                for mod in range(12):
                    v = u + mod * 17.; rows += [(v + 2.6, hd - 90), (v + 5.2 + 6.6 + 2.6, hd + 90)] if v < u1 else []
                B = []; us = sorted(u_ for u_, _ in rows)
                for uu, nose in rows:
                    run = []; runs = [run]
                    for i in range(-int(R_ / 2.6), int(R_ / 2.6)):
                        x, y = turn(c.x, c.y, hd, uu, i * 2.6); q = Polygon([turn(x, y, nose, s_ * 1.3, t_ * 2.6) for s_, t_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))]) if p.contains(Point(x, y)) else None
                        if q is not None and inner.contains(q): run.append((x, y, nose, q))
                        elif run: run = []; runs.append(run)
                    for r in runs:                                                                                  # rows in the middle stop short of the edge, so that cars get round their ends
                        if not r: continue
                        back = turn(*r[len(r) // 2][:3], 0, 5.6); mid = p.contains(Point(back)); e0, e1 = (int(p.exterior.distance(Point(r[j][:2])) < 7.5) * 2 if mid else 0 for j in (0, -1)); B += [b for b in r[e0:len(r) - e1] if b[3].distance(mouth) > 5.8]
                cand.append(B)
                B2 = [b for b in B if b[3].distance(mouth) > 11]; cand.append(B2)
        # a car needs 2.9 m of free asphalt that joins the street: of the fullest layouts, the one that keeps the most bays
        def reach(best):
            while best:
                b = p.bounds; w = np.s_[max(0, int((b[1] - Y0) * 2) - 90):int((b[3] - Y0) * 2) + 90, max(0, int((b[0] - X0) * 2) - 90):int((b[2] - X0) * 2) + 90]; f = car[w] & ~raster(MultiPolygon([q for *_, q in best]).buffer(0))[w] if len(best) < 2 else car[w] & ~raster(unary_union([q for *_, q in best]))[w]; e = ND.distance_transform_edt(f) / 2 > 1.4; l, _ = ND.label(e); st = np.unique(l[start[w] & (l > 0)]) if P.lots else []; ok = ND.binary_dilation(np.isin(l, st) & (l > 0), iterations=4); keep = []
                for t in best:
                    x, y = turn(*t[:3], 0, -3.6); j, i = int((y - Y0) * 2) - w[0].start, int((x - X0) * 2) - w[1].start
                    if 0 <= j < ok.shape[0] and 0 <= i < ok.shape[1] and ok[j, i]: keep.append(t)
                if len(keep) == len(best): break
                best = keep
            return best or []
        cand = [c for c in cand if c]; cand.sort(key=lambda c: -len(c)); best = []; n0 = len(cand[0]) if cand else 0
        for c in cand[:8] + cand[8::5]:
            if len(c) > len(best): best = max(best, reach(c), key=len)
        if n0 > 8 and len(best or []) < 4: print('no bays in', name, [round(v) for v in p.centroid.coords[0]], round(p.area))
        if not best or len(best) < 4: continue
        acc = max(2, len(best) // 30); best.sort(key=lambda t: min([Point(t[0], t[1]).distance(Point(d['x'], d['y'])) for d in N.doors if d['main'] and abs(d['x'] - t[0]) < 150 and abs(d['y'] - t[1]) < 150] or [999])); wear = P.R.uniform(.2, .55); fill = P.R.uniform(.45, .85); done = set()
        for i, (x, y, nose, q) in enumerate(best):
            kind = 'accessible' if i < acc else 'car'; P.bay(x, y, nose, 5.2, 2.6, kind, fill if kind == 'car' else .3, name); n += 1
            for s_ in (-1, 1):
                a_, b_ = turn(x, y, nose, s_ * 1.3, -2.6), turn(x, y, nose, s_ * 1.3, 2.55); key = (round(a_[0] + b_[0], 0), round(a_[1] + b_[1], 0))
                if key in done: continue
                done.add(key); P.strip('paint_blue' if kind == 'accessible' else 'paint_white', [a_, b_], .1, .004, wear=round(min(.9, wear * P.R.uniform(.7, 1.4)), 2))
            if kind == 'accessible': P.rect('paint_blue', *turn(x, y, nose, 0, -1.1), nose, 1.3, 1.3, .0042, wear=.3); P.put('sign_access', *turn(x, y, nose, 0, 3.0), nose + 180, oncar=True, clear=False)
            if P.R.random() < .22: P.blot('stain_oil', *turn(x, y, nose, 0, .9), P.R.uniform(.25, .5))
    print('bays', n)
def worn(P):
    """Short cuts: a track of thin grass across the corner where two walks meet, and a few long ones that people have trodden."""
    P.begin('worn'); A = N.adj(); n = 0
    for v, nb in A.items():
        if len(nb) < 2: continue
        hd = sorted((heading(*N.p[v], *N.p[u]), u) for u in nb); w = {u: WIDE[N.e.get((v, u), N.e.get((u, v)))['cls']] for u in nb if (v, u) in N.e or (u, v) in N.e}
        for (h0, a), (h1, b) in zip(hd, hd[1:] + [(hd[0][0] + 360, hd[0][1])]):
            t = h1 - h0
            if not 55 < t < 115 or a not in w or b not in w or P.R.random() > .42 * (w[a] + w[b]) / 5: continue
            r0, r1 = P.R.uniform(3.2, 5.5), P.R.uniform(3.2, 5.5); x0, y0 = turn(*N.p[v], h0, w[a] / 2 - .05, r0 + w[b] / 2); x1, y1 = turn(*N.p[v], h1, -w[b] / 2 + .05, r1 + w[a] / 2); l = LineString([(x0, y0), (x1, y1)])
            if NR['foot'].dist(Point(x0, y0)) > .15 or NR['foot'].dist(Point(x1, y1)) > .15 or l.length < 3 or NR['car'].hit(l) or any(ALL[i].poly.distance(l) < .8 for i in BTREE.query(l.buffer(1))) or sum(NR['foot'].p[i].intersection(l).length for i in NR['foot'].t.query(l)) > .35 * l.length: continue
            m = l.interpolate(.5, True); h = heading(x0, y0, x1, y1); s = -1 if Point(turn(m.x, m.y, h, -1, 0)).distance(Point(N.p[v])) > Point(turn(m.x, m.y, h, 1, 0)).distance(Point(N.p[v])) else 1; c = turn(m.x, m.y, h, s * .5, 0)
            curve = [((1 - k) ** 2 * x0 + 2 * k * (1 - k) * c[0] + k * k * x1, (1 - k) ** 2 * y0 + 2 * k * (1 - k) * c[1] + k * k * y1) for k in np.linspace(0, 1, 7)]; P.strip('grass_worn', curve, .95, .006); P.strip('dirt', curve, .42, .008); n += 1
    print('short cuts', n)
def build(P):
    for d in N.doors: P.door(d)
    for f in (surfaces, joints, edges, crossings, steps, lots, worn): f(P)
    print('flights of steps', len(P.flights)); return P
