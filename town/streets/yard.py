"""What stands and grows between the street and the houses, home by home, each from its own fixed seed.   square(k) -> dict of rows   (called by place.py, one process a square)
The rules of what may stand where are those of town/campus/plan.py, with 57,000 near triangles in 100 m instead of 117,000."""
import time
from ways import *
import world
LIMIT = 57000; MARG = 100
FOREST = dict(old=('sugar_maple_1', 'sugar_maple_2', 'elm_1', 'red_oak_1', 'white_pine_1'), mid=('red_maple_1', 'sugar_maple_1', 'red_oak_1', 'white_pine_1', 'hemlock_1', 'paper_birch_1'), new=('red_maple_1', 'paper_birch_1', 'sugar_maple_1', 'white_pine_1'))
def era(h): y = h['year']; return 'old' if 0 < y < 1945 else 'mid' if y < 1976 else 'sub' if y < 2000 else 'new'
def age(h): return {'old': 'old', 'mid': 'mid', 'sub': 'new', 'new': 'new'}[era(h)]
def make_plan(k, W, SV):
    b = (k[0] * SQ - MARG, k[1] * SQ - MARG, (k[0] + 1) * SQ + MARG, (k[1] + 1) * SQ + MARG); z = box(*b); recs = {r['id']: r for r in json.load(open(G + '/records/buildings.json')) if b[0] < r['origin'][0] < b[2] and b[1] < r['origin'][1] < b[3]}; inn = lambda g: g.intersects(z)
    walks = [(p[0], 'concrete' if p[1] == 'concrete' else 'asphalt' if p[1] == 'asphalt' else 'brick') for p in SW if inn(p[0])] + [(v[0], v[2] if v[2] in ('concrete', 'asphalt', 'gravel', 'brick') else 'flag') for v in W['walk'] if inn(v[0])]; drives = [v[0] for v in W['drive'] if inn(v[0])]
    ln = [(p[3], p[4]) for p in SW if inn(p[3])] + [(v[4], 1.2) for v in W['walk'] if v[4] is not None and inn(v[4])]; ln = [(l, w) for g, w in ln for l in lines(g)]
    pl = world.use(b, Z, walks, drives, [p.intersection(z) for p in RD.near(z)], [p.intersection(z) for p in WA.near(z)], ln, recs, [r for r in B['rec'] if inn(r[1])])
    class Yard(pl.Plan):
        def afford(s, x, y, t):
            if s.load(x, y) + t > LIMIT: return False
            s.tri[int((y - pl.Y0) // 25), int((x - pl.X0) // 25)] += t; return True
        def tryput(s, m, spots, **f):
            for q in spots:
                if s.put(m, q[0], q[1], q[2], **f): return q
            return None
    P = Yard(); P.X0 = b; [P.keep(p, 'a protected site') for p in SITE.near(z)]
    for i in HT.query(z, 'intersects'): [P.keep(q.buffer(.05), 'the steps or the porch') for q in PORCH[i] if q.area > .05]; x, y, hd = foot(H[i]); P.keep([turn(x, y, hd, u, v) for u, v in ((-.75, 0), (.75, 0), (.75, 1.6), (-.75, 1.6))], 'a door'); [P.keep([turn(x, y, a, u, v) for u, v in ((-l / 2, .02), (l / 2, .02), (l / 2, 4.5), (-l / 2, 4.5))], 'a garage door') for x, y, a, l, _ in garages(H[i])]
    [P.keep(p, 'the finished ground') for p in parts(DN.intersection(z))]; return pl, P
def edge_at(p):
    """The nearest point of the street edge and the heading from it into the yard."""
    r = RD.near(p, 90)
    if not r: return None
    q = nearest_points(unary_union(r), p)[0]; return (q.x, q.y, heading(q.x, q.y, p.x, p.y)) if q.distance(p) > .05 else None
def mouths(W):
    """Where every drive meets the street: (x, y, heading off the road, width, index of the drive)."""
    o = []
    for n, v in enumerate(W['drive']):
        g = v[0]; r = RD.near(g, .25)
        if not r: continue
        c = unary_union(r).boundary.intersection(g.buffer(.3))
        for l in lines(c):
            if 1.8 < l.length < 14: q = l.interpolate(.5, normalized=True); a, b = l.coords[0], l.coords[-1]; h = heading(*a, *b) + 90; h += 180 if not g.buffer(.2).contains(Point(turn(q.x, q.y, h, 0, .8))) else 0; o.append((q.x, q.y, h % 360, math.dist(a, b), n)) if g.buffer(.3).contains(Point(turn(q.x, q.y, h, 0, .8))) else None
    return o
def dress(P, i, W, MT, MO, TREES, TT, LINES, LT_, WD):
    h = H[i]; g = h['g']; R = P.R = rnd('yard', h['id']); P.block = 'yard'; e = era(h); c = g.centroid; dist = math.dist((c.x, c.y), CENTRE); x, y, hd = foot(h); dx, dy, dh = h['door']; yard = h['yard']; rd = edge_at(Point(dx, dy)); rural = dist > 2600 and yard.area > 2200; farm = h['town'] == 'hadley' and yard.area > 5000 and e in ('old', 'mid') or e == 'old' and yard.area > 6500; ng = SWT.near(g, 60); put = P.put
    paved = unary_union(ng + [W['drive'][j][0] for j in WD[0].query(g, 'dwithin', 60)] + [W['walk'][j][0] for j in WD[1].query(g, 'dwithin', 60)]); por = unary_union(PORCH[i]); gar = garages(h); mo = [MO[j] for j in MT.query(yard.union(g), 'dwithin', 2.5)] ; mo = [m for m in mo if W['drive'][m[4]][1] == i] or mo[:1]; C = list(g.exterior.coords); C = C if g.exterior.is_ccw else C[::-1]
    street = g.distance(Point(rd[:2])) if rd else 99
    # ---- beds along the front
    walls = []
    for a, b in zip(C, C[1:]):
        L = math.dist(a, b)
        if L < 2.2: continue
        m = mid(a, b); w = heading(*a, *b) + 90; w += 180 if g.contains(Point(turn(*m, w, 0, .3))) else 0; off = abs((w - dh + 180) % 360 - 180)
        if off < 35: walls.append((L, a, b, w % 360))
        elif off < 100 and L > 5: walls.append((L * .3, a, b, w % 360))
    walls.sort(key=lambda v: -v[0]); kinds = [('shrub_evergreen_1', .85, 1.7), ('shrub_rhododendron_1', .7, 2.1), ('shrub_hydrangea_1', .9, 1.7), ('shrub_burning_bush_1', .6, 2.3)]; kind = kinds[R.choices(range(4), {'old': (2, 3, 4, 1), 'mid': (4, 4, 1, 2), 'sub': (4, 3, 2, 3), 'new': (4, 1, 3, 2)}[e])[0]]; most = (3 if not h['flat'] else 6) + (R.random() < .4); n = 0; block = unary_union([paved.buffer(.15), por.buffer(.25)] + [Polygon([turn(X, Y, a, u, v) for u, v in ((-l / 2 - .2, 0), (l / 2 + .2, 0), (l / 2 + .2, 4), (-l / 2 - .2, 4))]) for X, Y, a, l, _ in gar] + [Point(dx, dy).buffer(1.1)])
    if R.random() < .88:
        for L, a, b, w in walls[:4 if h['flat'] else 3]:
            l = math.dist(a, b); s = 1 if math.dist(turn(*a, w, 1, 0), b) < l else -1; F = lambda u, v: turn(*a, w, s * u, v); deep = R.uniform(1.25, 1.7)
            q = Polygon([F(.2, .02), F(l - .2, .02), F(l - .2, deep), F(.2, deep)]).difference(unary_union([block, unary_union([o for o in BL.near(Polygon([F(0, 0), F(l, 0), F(l, 3), F(0, 3)])) if not o.equals(g)]).buffer(.3), g, RD.union(g, 6), SITE.union(g, 6)])).buffer(-.3).buffer(.3, quad_segs=4)
            for p in parts(q):
                if p.area < 1.8: continue
                P.shape('mulch', p.simplify(.04), .02, bed=True); ln = LineString([F(.2, .72), F(l - .2, .72)]).intersection(p)
                for v in lines(ln):
                    k = int((v.length + .6) / kind[2]); t0 = (v.length - (k - 1) * kind[2]) / 2
                    for j in range(k):
                        u = v.interpolate(t0 + j * kind[2]); r = R.random()
                        if n < most and r < .66: n += P.shrub(kind[0], u.x, u.y, None, kind[1] * R.uniform(.88, 1.12))
                        elif r < .88 and P.tri is not None: put('cover_low', u.x, u.y, w, scale=round(R.uniform(.7, .95), 2))
    # ---- the season, by the door
    if R.random() < (.34 if not h['flat'] else .15): P.tryput('pumpkins', [(*turn(x, y, hd, s * u, v), hd + R.uniform(-30, 30)) for s in R.sample((1, -1), 2) for u in (.95, 1.25) for v in (.35, .8)], clear=True, onwalk=True)
    if R.random() < .16: P.tryput('mums', [(*turn(x, y, hd, s * 1.45, .45), hd) for s in R.sample((1, -1), 2)])
    if e in ('sub', 'old') and R.random() < .13 and street > 9: P.tryput('lamp_yard', [(*turn(x, y, hd, s * 1.35, v), hd) for v in (3.2, 2.4, 4.2) for s in R.sample((1, -1), 2)])
    # ---- at the road
    byroad = not any(q.distance(Point(rd[:2])) < 6 for q in ng) if rd else False; town = dist < 1900 and not byroad
    m = max(mo, key=lambda m: m[3] < 9, default=None); box_ = m is not None and not town and not h['flat']
    if box_: s = R.choice((1, -1)); P.tryput('mailbox_post', [(*turn(m[0], m[1], m[2], q * (m[3] / 2 + u), v), m[2] + 180) for v in (.75, 1.0) for q in (s, -s) for u in (1.0, 1.5, 2.2)])
    if m is not None and not h['flat']:
        if R.random() < .16: s = R.choice((1, -1)); q = P.tryput('game/wheeled_bin', [(*turn(m[0], m[1], m[2], q * (m[3] / 2 + u), .75), m[2] + 180) for q in (s, -s) for u in (2.6, 3.1)]); q and P.tryput('game/wheeled_bin', [(*turn(q[0], q[1], q[2], u, 0), q[2] + R.uniform(-8, 8)) for u in (.85, -.85)])
        else:
            spots = []
            for X, Y, a, l, _ in gar: spots += [(*turn(X, Y, a, s * (l / 2 + .55), -.9 - t), a + s * 90) for s in (1, -1) for t in (0, 1)] + [(*turn(X, Y, a, s * (l / 2 - .1), .5), a) for s in (1, -1)]
            for L, a, b, w in walls: spots += [(*turn(*b, w, t, .55), w) for t in (-.8, .8, -1.8, 1.8)] if L < 6 else []
            q = P.tryput('game/wheeled_bin', spots[:10]); q and P.tryput('game/wheeled_bin', [(*turn(q[0], q[1], q[2], u, 0), q[2]) for u in (.78, -.78)])
    along = lambda u, v: (*turn(rd[0], rd[1], rd[2], u, v), rd[2] + 180)
    if rd and street > 5:
        r = R.random(); u0 = [R.uniform(-8, 8) for _ in range(5)]
        if r < .13: P.tryput('leaf_pile', [along(u, 1.7) for u in u0]) or None
        elif r < .22: P.tryput('leaf_bags', [along(u, .8) for u in u0])
        elif r < .29: P.tryput('leaf_pile', [along(u, R.uniform(4, max(4.1, street - 4))) for u in u0]) and R.random() < .5 and P.tryput('wheelbarrow', [(P.items[-1][1] + a, P.items[-1][2] + b, R.uniform(0, 360)) for a, b in ((2.2, .4), (-2.1, .8), (.5, 2.3))])
    # ---- rarer things, by the kind of home
    side = [(turn(*mid(a, b), w, t, v), w) for L, a, b, w in walls for t in (0, 2, -2) for v in (6., 8.5)]; bb = g.minimum_rotated_rectangle.exterior.coords; back = []
    for a, b in zip(list(bb), list(bb)[1:]):
        w = heading(*a, *b) + 90; w += 180 if g.contains(Point(turn(*mid(a, b), w, 0, .5))) else 0
        if abs((w - dh + 180) % 360 - 180) > 50: back += [(turn(*mid(a, b), w, t, v), w) for v in (5.5, 8, 11) for t in (0, 3, -3)]
    R.shuffle(back); iny = lambda L_, d=1.2: [(*q, w + t) for q, w in L_ if yard.buffer(-d).contains(Point(q)) for t in (0,)][:8]
    if not h['flat']:
        if R.random() < (.2 if rural or farm else .05): P.tryput('wood_stack', [(*turn(*mid(a, b), w, t, .75), w) for L, a, b, w in [q for q in walls if q[0] < 7] for t in (0, 1.5, -1.5)] + iny(back)[:4])
        if gar and e != 'old' and R.random() < .11: X, Y, a, l, _ = gar[0]; P.tryput('hoop_drive', [(*turn(X, Y, a, s * (l / 2 + v), u), a - 90 * s + 180) for s in R.sample((1, -1), 2) for u in (4.5, 5.5, 3.6, 7) for v in (1.3, .9, 1.8)])
        if R.random() < .085 and yard.area > 700: P.tryput('swing_set', iny(back, 2.4)) and P.blot('grass_worn', P.items[-1][1], P.items[-1][2], 1.5, .6, P.items[-1][3], h=.003)
        if R.random() < .1: P.tryput('bird_feeder', iny(side + back, .6))
        if R.random() < (.14 if farm else .05) and yard.area > 600: P.tryput('raised_bed', iny(back, 1.8))
        if farm and m is not None and R.random() < .22: P.tryput('hay_bale', [(*turn(m[0], m[1], m[2], s * (m[3] / 2 + 2.2), 2.4), m[2] + 180) for s in (1, -1)])
        if R.random() < .06 and e != 'new': q = P.tryput('chair_adirondack', iny(side, 1)); q and P.tryput('chair_adirondack', [(*turn(q[0], q[1], q[2], s * 1.1, 0), q[2] + 12 * s) for s in (1, -1)])
        if R.random() < .03: P.tryput('picnic_table', iny(back, 1.5))
    else:
        P.tryput('mailbox_cluster', [(*turn(x, y, hd, s * u, v), hd + 180 - 90 * s if 0 else hd) for s in R.sample((1, -1), 2) for u in (1.7, 2.4, 3.4) for v in (2.2, 3.2, 1.2)], clear=True)
        if R.random() < .5: P.tryput('bench_walk', [(*turn(x, y, hd, s * u, v), hd) for s in (1, -1) for u in (2.8, 4.2) for v in (1.4, 2.6)])
        if R.random() < .35: P.tryput('dumpster_small', iny(back, 1.4))
    # ---- fences, walls and hedges: the lines of the survey round this home, else invented for old farm lots
    pan = {'picket': 'fence_picket', 'board': 'fence_board', 'rail': 'fence_rail', 'link': 'fence_link_low'}; sort = R.choices(('picket', 'board', 'rail', 'link'), {'old': (5, 2, 4, 1), 'mid': (1, 4, 4, 2), 'sub': (1, 4, 4, 0), 'new': (1, 5, 3, 0)}[e])[0]; near = [j for j in LT_.query(yard, 'intersects') if LINES[j][2] is None]; run = 0
    FRONT = Polygon([turn(x, y, hd, u, v) for u, v in ((-3.4, -.5), (3.4, -.5), (3.4, 7), (-3.4, 7))])                    # no fence straight in front of the steps
    for j in near:
        t, l, _ = LINES[j]; q = l.intersection(yard.buffer(1.))
        if q.length < .55 * l.length and not farm: continue
        fence = not (t == 'HEDGE' or 'WALL' in t or t == 'GUARDRAIL')
        if fence and h['year'] > 2009: continue                                                                        # the survey is older than the house
        LINES[j][2] = i; l = l.simplify(.35)
        if fence and l.intersects(FRONT): l = max(lines(l.difference(FRONT)), key=lambda k: k.length, default=None)
        if l is None or fence and l.length < 4: continue
        for a, b in zip(l.coords, list(l.coords)[1:]):
            L = math.dist(a, b)
            if L < 1.1 or run > 90: continue
            run += L
            if t == 'HEDGE':
                if L > 1.6 and run < 26: P.hedge([a, b], R.uniform(.85, 1.1))
            else:
                mm = 'stone_wall' if t == 'STONEWALL' else 'wall_low' if t in ('WALL', 'RETWALL', 'SITTINGWALL') else 'guardrail' if t == 'GUARDRAIL' else pan[sort]
                if mm == 'stone_wall' and P.load(*a) > 30000: continue
                P.line(mm, *a, *b, step={'stone_wall': 2.4, 'wall_low': 2., 'fence_rail': 2.6}.get(mm, 2.4), clear=True)
    if run < 5 and farm and rd and R.random() < .5 and street > 9:                                                    # along the front of the lot, open at the drive and the walk
        w = R.random(); mm = 'stone_wall' if e == 'old' and h['town'] == 'amherst' and w < .7 else 'fence_rail'; off = 3.2 if mm == 'fence_rail' else 3.6; base_ = RD.union(yard, 30).buffer(off + (2.6 if ng else 0)).boundary.intersection(yard.buffer(-1.2)).intersection(Point(rd[:2]).buffer(32)); gap = unary_union([paved.buffer(1.1), Point(rd[:2]).buffer(1.4)])
        for l in lines(base_.difference(gap)):
            l = l.simplify(.5); [P.line(mm, *a, *b, step=2.4 if mm == 'stone_wall' else 2.6, clear=True) for a, b in zip(l.coords, list(l.coords)[1:]) if math.dist(a, b) > 1.9]
    # ---- trees: where the survey has one, else where there is room
    A = FOREST[age(h)]; got = 0; want = 2 + (yard.area > 900) + (yard.area > 2500) + R.randrange(2); T_ = [TREES[j] for j in TT.query(yard, 'intersects')]; T_.sort(key=lambda p: (0 if rd is None else math.dist(p, rd[:2])) + g.distance(Point(p)) * .3)
    size = lambda: R.uniform(.72, 1.05) if e == 'old' else R.uniform(.6, .92) if e == 'mid' else R.uniform(.42, .7) if e == 'sub' else R.uniform(.3, .45)
    sp = R.choice(A)
    def grow(X, Y, src):
        n_ = sp if R.random() < .55 else R.choice(A); k = size()
        for f in (1, .75, .55):
            if RD.dist(Point(X, Y)) > 1.6 and P.tree(n_, X, Y, max(.28, k * f), walk=.9, ring=False): return True
        return False
    for p in T_[:14]:
        if got < want: got += grow(*p, 'survey')
    if got == 0 and not T_:
        for _ in range(26):
            a = R.uniform(0, 6.283); d = R.uniform(5.5, 16); q = (c.x + (d + 4) * math.cos(a), c.y + (d + 4) * math.sin(a))
            if not yard.buffer(-1.5).contains(Point(q)): continue
            got += grow(*q, 'invented')
            if got >= min(2, want): break
VERGE = []                                                                                                              # street land that has its home already, in this square
def zones(P, i, W, WD):
    """Colour areas of one lot: mown, meadow, worn, shade."""
    h = H[i]; g = h['g']; R = rnd('zone', h['id']); yard = h['yard']; o = []; near = g.buffer(R.uniform(20, 30) if yard.area > 1800 else 45, quad_segs=5).intersection(yard); cut = unary_union([RD.union(yard, 1).buffer(.05), WA.union(yard, 1).buffer(.8), SITE.union(yard, 1), DN.intersection(yard)]); n = near.difference(cut).buffer(-.6).buffer(.8, quad_segs=3).simplify(.3).difference(cut); land = RD.union(near, 9)
    if not land.is_empty: n = unary_union([n, near.buffer(9.5, quad_segs=4).intersection(land.buffer(10)).difference(unary_union([cut, land.buffer(.05), *LT.near(near, 12), *VERGE, *[p.buffer(.8) for p in WA.near(near, 11)], *SITE.near(near, 11), DN])).buffer(-.3).buffer(.4)]); VERGE.append(n.difference(yard).buffer(.05)) if not n.is_empty else None; n = n.difference(land)      # the street land in front is mown with it
    far = yard.difference(near.buffer(.2)).difference(cut).buffer(-2).buffer(2, quad_segs=3).simplify(.6)
    [o.append(('mown', p)) for p in parts(n) if p.area > 12]; [o.append(('meadow', p)) for p in parts(far) if p.area > 60]
    x, y, hd = foot(h); pv = unary_union([W['walk'][j][0] for j in WD[1].query(g, 'dwithin', 25)]); dv = unary_union([W['drive'][j][0] for j in WD[0].query(g, 'dwithin', 8)])
    for a in lines(pv.boundary.intersection(dv.buffer(.4)).buffer(.1).boundary if not pv.is_empty and not dv.is_empty else LineString())[:3]:                                          # where a walk leaves the drive people cut the corner
        q = a.centroid; o.append(('worn', q.buffer(R.uniform(.7, 1.2), quad_segs=3).difference(unary_union([pv, dv]))))
    q = turn(x, y, hd, R.choice((-1, 1)) * 1.1, 1.3); o.append(('worn', Point(q).buffer(.8, quad_segs=3).difference(unary_union([pv, dv, g])))) if R.random() < .5 else None
    return o
def square(k):
    t = time.time(); W = pickle.load(open(D + '/out/cache/ways.pkl', 'rb')); pl, P = make_plan(k, W, None); S = load('survey'); inn = box(k[0] * SQ, k[1] * SQ, (k[0] + 1) * SQ, (k[1] + 1) * SQ); zz = inn.buffer(MARG)
    TREES = [p for p in pairs(S['tree']) if zz.contains(Point(p))]; TT = shapely.STRtree([Point(p) for p in TREES]); LINES = [[a, LineString(pairs(b)), None] for q in ('fence', 'wall') for a, b in S[q] if zz.contains(Point(b[:2]))]; LT_ = shapely.STRtree([l[1] for l in LINES]); MO = [m for m in cached('mouths', lambda: mouths(W)) if zz.contains(Point(m[:2]))]; MT = shapely.STRtree([Point(m[:2]) for m in MO]); WD = (shapely.STRtree([v[0] for v in W['drive']]), shapely.STRtree([v[0] for v in W['walk']]))
    ids = [i for i, h in enumerate(H) if inn.contains(h['g'].centroid)]; ids.sort(key=lambda i: RD.dist(H[i]['g'])); Zn = []; VERGE.clear()
    for i in ids:
        try: dress(P, i, W, MT, MO, TREES, TT, LINES, LT_, WD); Zn += zones(P, i, W, WD)
        except Exception as e: import traceback; print('yard', H[i]['id'], repr(e)[:160], traceback.format_exc()[-400:], flush=True)
    R = random.Random(k[0] * 1000 + k[1])
    for n, x, y, hd, ht, sd in P.trees:
        r = pl.FLORA[n]['crown_radius'] * ht / pl.FLORA[n]['height']; a = [R.uniform(.8, 1.1) for _ in range(9)]; Zn.append(('shade', Polygon([(x + r * a[j] * math.cos(j * .698), y + r * a[j] * math.sin(j * .698)) for j in range(9)])))
        if n[:5] not in ('white', 'hemlo') and R.random() < .5: P.R = R; P.block = 'yard'; P.blot('leaves', x + R.uniform(-1, 1), y + R.uniform(-1, 1), r * R.uniform(.7, 1.0), .85, h=.0032, n=10)
    hg = [q for q in P.shrubs if 'hedge' in q[0]]; lone = {id(q) for q in hg if sum(math.dist(q[1:3], o[1:3]) < 2.6 for o in hg) < 3}; P.shrubs = [q for q in P.shrubs if id(q) not in lone]                      # one or two sections are no hedge
    from collections import Counter
    return dict(k=k, homes=len(ids), items=P.items, flats=P.flats, trees=P.trees, shrubs=P.shrubs, zones=[(a, [p]) for a, g in Zn for p in parts(g)], lost=Counter((m, w.split(' toa')[0].split(' had')[0][:28]) for _, m, _, _, w in P.lost).most_common(12), t=round(time.time() - t))
if __name__ == '__main__':
    k = tuple(map(int, sys.argv[1:3])); r = square(k); from collections import Counter; print(r['homes'], 'homes', r['t'], 's; items', Counter(i[0] for i in r['items']).most_common(), 'trees', len(r['trees']), 'shrubs', len(r['shrubs']), 'flats', len(r['flats']), 'zones', len(r['zones'])); print(r['lost'])
