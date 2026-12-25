"""Goes over the whole core once more and puts something believable wherever ground or a back wall is still bare."""
from fill import *
def spot(P, x, y):
    R = P.R; k = int(kind(x, y)); n0 = len(P.lost); a = R.uniform(0, 360); near = min(((B.poly.exterior.distance(Point(x, y)), B) for B in LOCAL if B.poly.distance(Point(x, y)) < 40), default=(99, None), key=lambda t: t[0])
    r = min(ROADS, key=lambda q: LineString(list(zip(q[3][::2], q[3][1::2]))).distance(Point(x, y))); l = LineString(list(zip(r[3][::2], r[3][1::2]))); s = l.project(Point(x, y)); u, v = l.interpolate(max(0, s - 1)), l.interpolate(min(l.length, s + 1)); h = heading(u.x, u.y, v.x, v.y) + R.choice((90, 270))
    def tryput(m, u_, v_, t=0, **f): return P.put(m, *turn(x, y, h, u_, v_), h + t, **f)
    if k == WALK:
        o = R.choice(('seat', 'trees', 'racks', 'seat', 'pots'))
        if o == 'seat': ok = tryput('game/bench', 0, 0, 0) + tryput('game/planter', 1.6, 0) + tryput('game/litter_bin', -1.5, 0)
        elif o == 'trees': ok = sum(tryput('young_tree', d, 0, R.uniform(0, 360), tree=True) and tryput('tree_grate', d, 0, clear=False, tight=-.95) for d in (-3.2, 3.2)) + tryput('game/bench', 0, 0)
        elif o == 'racks': ok = tryput('game/bike_rack', -1.1, 0) + tryput('game/bike_rack', 1.1, 0) + tryput('bicycle', 1.1, -.6, 3, accent='#2f6f8f') + tryput('lamp_path', 3.0, 0)
        else: ok = tryput('planter_long', -1.4, 0) + tryput('planter_long', 1.4, 0) + tryput('lamp_path', 0, 0)
        if not ok: ok = tryput('game/planter', 0, 0, front=True) + tryput('game/bench', 1.6, 0, front=True) + tryput('manhole', -1, 1.5, clear=False)
        if not ok: P.put('handhole', x, y, h, clear=False); P.rect('concrete_new', x, y, h, 1.5, 3.0, .0021)
    else:
        aisle = P.zone.hit(Point(x, y).buffer(1)); o = R.choice(('patch', 'hatch', 'tree', 'cones', 'patch'))
        d = ND.distance_transform_edt(np.isin(KIND[int((y - Y0) * 2) - 16:int((y - Y0) * 2) + 17, int((x - X0) * 2) - 16:int((x - X0) * 2) + 17], (PAVED, STREET)))[16, 16] / 2 if 16 < (y - Y0) * 2 < KIND.shape[0] - 17 else 1
        if d < 2.6 or aisle:                                                    # a way for cars or feet: only what lies in the ground, and bins or lamps along the edge
            P.patch(x, y, h, R.uniform(1.0, 1.7), R.uniform(2.2, 4.8), R.choice(('asphalt_patch', 'asphalt_new'))); R.random() < .5 and P.put('manhole' if d > 2 else 'drain', *turn(x, y, h, 0, 3.4), h, clear=False)
            for t in (h, h + 180, h + 90, h + 270):
                g = next((e for e in np.arange(.5, 7, .25) if int(kind(*turn(x, y, t, 0, e))) == OPEN), None)
                if g and P.put(R.choice(('lamp_path', 'game/litter_bin', 'game/wheeled_bin', 'bollard_pipe', 'snow_stake')), *turn(x, y, t, 0, g + .45), t + 180): break
        elif o == 'hatch' or o == 'cones': P.hatch([turn(x, y, h, u_, v_) for u_, v_ in ((-1.6, -2.2), (1.6, -2.2), (1.6, 2.2), (-1.6, 2.2))], wear=R.uniform(.4, .75)); o == 'cones' and (tryput('cone', -1.2, 1.6, a), tryput('barricade', .3, 1.8), tryput('cone', 1.3, .4, a))
        elif o == 'tree': at0 = P.here(); q = [turn(x, y, h, u_, v_) for u_, v_ in ((-1.2, -1.9), (-.8, -2.3), (.8, -2.3), (1.2, -1.9), (1.2, 1.9), (.8, 2.3), (-.8, 2.3), (-1.2, 1.9))]; P.cuts([Polygon(q)]) or (P.island(q, tree=[(x, y)], grow=[turn(x, y, h, .4, 1.4)]), P.solid.add(Polygon(q), 'an island'))
        else: P.patch(x, y, h, R.uniform(1.6, 2.6), R.uniform(3, 6)); P.symbol('arrow', *turn(x, y, h, 0, -4), h, 1.0, wear=.6) if dkind(*turn(x, y, h, 0, -4)) == PAVED else P.put('drain', *turn(x, y, h, 1.8, 1), h, clear=False)
    del P.lost[n0:]
def signs(P):
    """No accessible bay without its sign, wherever there is room for the post."""
    n0 = len(P.lost); miss = 0
    for b in [b for b in P.bays if b['kind'] == 'accessible']:
        nose = turn(b['x'], b['y'], b['heading'], 0, 2.6)
        if any(i[0] == 'sign_access' and math.dist(nose, (i[1], i[2])) < 3.4 for i in P.items): continue
        for v, u in [(v, u) for v in (.15, .35, .6, .9, 1.3, 1.8) for u in (0, .5, -.5, 1.0, -1.0, 1.35, -1.35)] + [(v, u) for v in (.1, -.2, -.5) for u in (2.6, -2.6, 2.1, -2.1, 3.2, -3.2)]:
            at0 = P.here()
            if P.put('sign_access', *turn(b['x'], b['y'], b['heading'], u, b['length'] / 2 + v), b['heading'] + 180, tight=0):
                near = [k for k, q in enumerate(P.bays) if math.dist((q['x'], q['y']), nose) < 24 and q['lot'] != 'street']
                if reach(P, near): break
                P.back_to(at0)
        else: miss += 1; print('    no room for a sign at', b['x'], b['y'], b['lot'])
    del P.lost[n0:]
def run(P):
    P.begin('finish'); t = 0
    for _ in range(12):
        L = bare_spots(P.items, P.flats, P.bays, 22)
        for a, x, y in L:
            at0 = P.here(); lots = {(q['lot'], q['block']) for q in P.bays if math.dist((q['x'], q['y']), (x, y)) < 28 and q['lot'] != 'street'}; spot(P, x, y); t += 1
            if len(P.solid.items) > at0[6] and lots and not reach(P, [k for k, q in enumerate(P.bays) if (q['lot'], q['block']) in lots]): P.back_to(at0); P.rect('asphalt_patch', x, y, P.R.uniform(0, 180), 1.6, 3.4, .003); P.put('drain', x, y + 3, 0, clear=False)
        if not L: break
    b = 0
    for _ in range(7):
        for B, n, k, pts in bare_backs(P.items, P.bays, P.doors):
            n0 = len(P.lost); s = [q for q in SETS[trade(B)]] + [('pallets_lean', 'milk_crates'), ('trash_bags',), ('bollard_pipe', 'pedestal')]; P.R.shuffle(s)
            for px, py in pts[::4]:
                c = B.poly.exterior.interpolate(B.poly.exterior.project(Point(px, py))); o = heading(c.x, c.y, px, py)
                for m in (s.pop() if s else ('game/wheeled_bin',)):
                    M = meta(m); [P.put(m, *turn(c.x, c.y, o, P.R.uniform(-1.4, 1.4), (1.06 + P.R.choice((0, .3, .8)) if B.protected else .12) + M['hi'][1] + e), o, turn_=5) for e in (0,)] if M['kind'] != 'wall' else None
            b += 1; del P.lost[n0:]
    print(f'finish: {t} bare spots and {b} bare backs filled')
    signs(P)
    for i in list(P.items):                                                         # what is wheeled out every week wears the grass down to gravel
        if i[0] in ('dumpster', 'dumpster_small', 'dumpster_open', 'grease_bin', 'pallets', 'kegs') and int(kind(i[1], i[2])) == OPEN and not any(f['m'] == 'gravel' and Polygon(list(zip(f['p'][::2], f['p'][1::2]))).contains(Point(i[1], i[2])) for f in P.flats): P.blot('gravel', *turn(i[1], i[2], i[3], 0, .3), 1.7, .8, i[3] + 90, h=.001)
