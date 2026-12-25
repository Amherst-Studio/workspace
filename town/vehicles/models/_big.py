"""Buses and fire engines: big boxes with rounded corners, laid out with the same panels as the cars."""
from _car import *
YEL = '#d8b02a'
def boxplan(w, y0, y1, r0=.22, r1=.12, bow=.10, tail=.03):
    """Outline of a big box from the middle of its nose y0 to the middle of its tail y1. w: half width; r0, r1: corners; bow, tail: how far the ends bulge."""
    P = [(0, y0), (w * .35, y0 - bow * .12), (w - r0 * 1.3, y0 - bow * .75), (w - r0 * .45, y0 - bow - r0 * .30), (w - r0 * .06, y0 - bow - r0 * 1.0), (w, y0 - bow - r0 * 1.9)]; n = max(2, int((y0 - y1) / .8)); a, b = y0 - bow - r0 * 1.9 - .15, y1 + tail + r1 * 1.9 + .15; P += [(w, y) for y in np.linspace(a, b, n)]
    return P + [(w, y1 + tail + r1 * 1.9), (w - r1 * .06, y1 + tail + r1), (w - r1 * .45, y1 + tail + r1 * .30), (w - r1 * 1.3, y1 + tail * .75), (w * .35, y1 + tail * .12), (0, y1)]
def boxshell(half, y0, y1, z0, zt, front, rear, side, roll=.16, crown=.05, r0=.22, r1=.12, bow=.10, tail=.03, seg=1.6, C=None, deckround=.30, top=None, lb=None, crowns=None):
    """Shell of a box; its lines are dense at the corners and wide apart on the flat."""
    c = dict(C or {}, plan=boxplan(half, y0, y1, r0, r1, bow, tail), side=side, front=front, rear=rear, top=top or [(y0, zt), (y1, zt)], crown=crowns or [(y0, crown), (y1, crown)], roll=roll, deckround=deckround); S = Shell(c); ym, zm = (y0 + y1) / 2, z0 + (zt - z0) * .4; S.body.away = v(0, ym, zm); S.body.orient(float(S.ua(ym)), zm); S.deck.orient(.1, ym); w = half; L = S.L; k0, k1 = float(S.ua(y0 - bow - r0 * 2)), float(S.ua(y1 + tail + r1 * 2))
    a = np.r_[np.linspace(0, w * .75, 4)[:-1], np.linspace(w * .75, k0, 9), np.linspace(k0, k1, max(2, int((k1 - k0) / seg)))[1:-1], np.linspace(k1, L - w * .8, 7), np.linspace(L - w * .8, L, 4)[1:]]; S.body.la = np.r_[-a[:0:-1], a, (2 * L - a[::-1])[1:]]; S.body.lb = np.asarray(lb, float) if lb is not None else np.r_[np.arange(z0, zt - roll, .55)[1:], zt - roll + roll * np.array([0, .25, .45, .62, .76, .88, .96])]
    e = np.array([-1, -.9, -.8, -.68, -.5, 0, .5, .68, .8, .9, 1]) * half; S.deck.la = e; S.deck.lb = np.r_[y1 + np.array([.0, .06, .13, .24, .4]), np.arange(y1 + .4, y0 - .5, 2.2)[1:], y0 - np.array([.5, .32, .2, .1, .04])]; return S
class Big(Car):
    """K.S is the main shell. ap(y): length along the outline on the right side; the left side is negative."""
    def __init__(s, name, what, C, S): s.C = C; s.V = Vehicle(name, what); s.V.mesh = KMesh; s.S = S; s.holes = []; s.lamps = []; s.zs = C['wheel'][0]; s.pp = []
    def part(s, name, *a, **k): s.pp.append((name, a, k)); s.V.parts.setdefault(name, {}); return name
    def rect(s, y0, y1, z0, z1, r=.05, S=None, k=3): S = S or s.S; a0, a1 = sorted((float(S.ua(y0)), float(S.ua(y1)))); g = box(a0, z0, a1, z1); return g.buffer(-r, join_style='mitre').buffer(r, quad_segs=k) if r else g
    @staticmethod
    def left(g): return shapely.affinity.scale(g, -1, 1, origin=(0, 0))
    def bands(s, lod, region, cols, inner=None, S=None, part='body', edge=.03, gap=0):
        """Paint the region in horizontal bands [(upper edge, slot, colour)]."""
        S = S or s.S; z = -9
        for z1, slot, color in cols: g = region.intersection(box(-99, z, 99, z1)); S.body.panel(s.m(part, lod), g, slot, color, lod, gap=gap, edge=edge if lod == 0 else 0, inner=inner if lod == 0 else None); z = z1
    def pane(s, lod, g, part='body', S=None, frame=True, split=None):
        """Glass in a rubber frame, with a slider bar when asked."""
        S = S or s.S; s.glass(lod, S.body, g, part, seal=.022 if frame else .012, off=-.012)
        if split and lod == 0: x0, z0, x1, z1 = g.bounds; S.body.panel(s.m(part, 0), g.intersection(box(-99, split - .012, 99, split + .012)), 'rubber', SEAL, 0, gap=0, edge=.02, off=-.004, inner=(.02, 'rubber', SEAL))
    def dual(s, lod, style, rimc, rim, cap=None, deep=.05, hubs=True):
        """Wheels; the rear ones are twins in one part. Rear rims are dished inwards."""
        r, w = s.C['wheel']; tr = s.C['track'] / 2
        for i, y in enumerate(s.C['axles']):
            for sx, q in ((1, 'r'), (-1, 'l')):
                n = 'fr'[i] + q; W = s.m('wheel_' + n, lod); xo = s.C['half'] - .03 - w / 2 if i else tr
                if lod == 2: road_wheel(W, v(sx * (s.C['half'] - w / 2 + .014), y, r), r, w, rim, style, 2, sx, rimc=rimc); continue
                road_wheel(W, v(sx * xo, y, r), r, w, rim, style, lod, sx, rimc=rimc, cap=cap, deep=deep if i == 0 else .14)
                if i:
                    x = xo - w * 1.12
                    if lod == 0: turned(W, v(sx * x, y, r), [(-w / 2, rim), (-w / 2, r - .02), (-w * .42, r - .004), (w * .42, r - .004), (w / 2, r - .02), (w / 2, rim)], 24, 'rubber', TYRE, inside=(0, rim)); disc(W, v(sx * (x - w * .3), y, r), rim, -X * sx, 20, 'metal', '#2b2d2f')
                    else: turned(W, v(sx * x, y, r), [(-w / 2, rim), (-w / 2, r - .006), (w / 2, r - .006)], 10, 'rubber', TYRE, inside=(0, rim))
                elif lod == 0:
                    brake(s.m('hub_' + n, 0), v(sx * tr, y, r), rim * .8, sx, 0)
                if lod == 0 and hubs:
                    f = r * .5; x = xo + (w * .36 - deep if i == 0 else w * .36 - .12)
                    turned(W, v(sx * x, y, r), [(0, .10), (sx * .05, .095), (sx * .075, .07), (sx * .08, 0)], 16, 'metal', '#8d9194', inside=(0, 0)); [rod(W, v(sx * (x - .004), y + rim * .62 * math.cos(t), r + rim * .62 * math.sin(t)), v(sx * (x + .035), y + rim * .62 * math.cos(t), r + rim * .62 * math.sin(t)), .014, 6, 'metal', '#a9adaf') for t in np.arange(10) * math.pi / 5]
            if lod == 0: rod(s.m('body', 0), (-tr + .1, y, r), (tr - .1, y, r), .07, 10, 'metal', '#232527'); turned(s.m('body', 0), v(.1, y, r), [(-.2, .06), (-.12, .18), (.12, .18), (.2, .06)], 14, 'metal', '#232527', inside=(0, 0)) if i else None
    def deckpanel(s, lod, slot='carpaint', color='accent', S=None, cut=None, inner=None):
        S = S or s.S; g = S.ringp if cut is None else S.ringp.difference(cut); S.deck.panel(s.m('body', lod), g, slot, color, lod, gap=0, edge=0, inner=inner if lod == 0 else None)
    def under(s, lod, z, y0, y1, w, holes):
        if lod == 2: return
        flat = Surf(lambda x, y: np.c_[x, y, np.full(len(x), z)], (0, 0, 9), (9, 9)).orient(.1, .1); flat.panel(s.m('body', lod), box(-w, y1, w, y0).difference(unary_union(holes)), 'plastic', UNDER, lod, gap=0, edge=0)
    def big_mirror(s, lod, p, arm, size=(.12, .20), color='#17181a', part='body', convex=True):
        """Box mirror hung on an arm; p: foot on the right side of the body, arm: from there to the mirror. Both sides."""
        m = s.m(part, lod)
        for sx in (1, -1):
            f = v(1, 1, 1) * [sx, 1, 1]; a, c = np.asarray(p, float) * f, (np.asarray(p, float) + arm) * f; w, h = size
            if lod == 2: loft(m, [[c + v(i * w, d, j * h) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for d in (0, .07)], 'plastic', color, smooth=False); continue
            pipe(m, curve([a, a + (c - a) * .5 + Z * .05 * np.sign(arm[2] or 1), c + v(0, .05, 0)], 4) if lod == 0 else [a, c], .014, (8, 4)[lod], 'plastic', color)
            rbox(m, c[0] - w, c[0] + w, c[1], c[1] + .075, c[2] - h, c[2] + h, .035, 'plastic', color, along='y', k=2 if lod == 0 else 1); q = .28 if convex else -1
            face(m, [v(c[0] + i * w * .86, c[1] - .001, c[2] + j * h) for i, j in ((-1, -.36), (1, -.36), (1, .92), (-1, .92))], -Y, 'chrome', '#cfd6da')
            if convex: face(m, [v(c[0] + i * w * .86, c[1] - .001, c[2] + j * h) for i, j in ((-1, -.92), (1, -.92), (1, -.44), (-1, -.44))], -Y, 'chrome', '#cfd6da')
    def wheelbox(s, lod, y, A, zf, x0, x1, top, color):
        """Box over a wheel inside the body, on both sides."""
        if lod == 2: return
        for sx in (1, -1): s.m('body', lod).box(*sorted((sx * x0, sx * x1)), y - A, y + A, zf - .02, top, 'plastic', color, 'd' + ('r' if sx > 0 else 'l'))
    def number(s, m, text, surf, a, z, h, color, sgn=1, slot='paint', style='sans', off=.004):
        """Letters on a side surface at (a, z); a < 0 on the left side."""
        p, n = surf.P(a, z)[0], surf.N(a, z)[0]; r = unit(np.cross(Z, n)); label(m, text, p + n * off, r, np.cross(n, r), h, color, slot, style, gap=0)
    def sign(s, lod, g, text, h=.16, color='#f0a02a', S=None, part='body'):
        """Lit sign behind glass."""
        S = S or s.S; m = s.m(part, lod); S.body.panel(m, g, 'plastic', '#0b0c0d', lod, gap=0, edge=0, off=-.035 if lod == 0 else 0, inner=(.03, 'plastic', '#8b8f92') if lod == 0 else None)
        if lod == 0: S.body.panel(m, g, 'plastic', '#141516', 0, gap=0, edge=.035, outer=False, flip=True); c = g.centroid; s.number(m, text, S.body, c.x, c.y - h * .02, h, color, slot='lamp', off=.0)
    def flap(s, lod, name, g, S=None, hinge='front', skin=('carpaint', 'accent'), win=None, card='#3a3d40', handle=None, th=.045, open_=80, left=False):
        """Hinged door or hatch cut from a side surface. g: outline on the right side (positive lengths); left: the same on the left. hinge: front, rear, top."""
        S = S or s.S; q = s.left(g) if left else g; sx = -1 if left else 1; a0, z0, a1, z1 = g.bounds; am = {'front': a0, 'rear': a1, 'top': (a0 + a1) / 2}[hinge]; zm = z1 if hinge == 'top' else (z0 + z1) / 2; p = S.body.P(am, zm)[0]; ax = {'front': Z * sx, 'rear': -Z * sx, 'top': Y * -sx}[hinge]
        n = s.part(name, (sx * (p[0] - .02), p[1], p[2]), ax, None, lim=[0, open_]); m = s.m(n, lod); f = q if win is None else q.difference(s.left(win) if left else win); S.body.panel(m, f, *skin, lod, gap=.005 if lod == 0 else 0, edge=th if lod == 0 else 0, inner=(th, 'plastic', card) if lod == 0 else None)
        if win is not None and lod < 2: s.pane(lod, s.left(win) if left else win, n, S)
        if handle and lod == 0:
            y, z = handle; e, k = S.body.P(sx * float(S.ua(y)), z)[0], S.body.N(sx * float(S.ua(y)), z)[0]; rbox(m, *sorted((e[0] + k[0] * .004, e[0] + k[0] * .034)), e[1] - .07, e[1] + .07, z - .016, z + .016, .01, 'metal', '#8d9194', along='y', k=1)
        return n
    def stripes(s, lod, g, S, slot, color, off=.003, part='body', both=True):
        off = (off, .008, .02)[lod]
        for q in ((g, s.left(g)) if both else (g,)): S.body.panel(s.m(part, lod), q, slot, color, lod, gap=0, edge=0, off=off)
    def finish(s, **kw):
        """Parts, seats and boxes from kw, everything else from the spec."""
        C, V = s.C, s.V; r, w = C['wheel']; tr = C['track'] / 2; R = lambda p: [round(float(q), 3) for q in p]; have = [n for n in V.parts]; V.parts = {'body': V.parts['body']}
        for q, sx in (('r', 1), ('l', -1)): V.part('hub_f' + q, (sx * tr, C['axles'][0], r), Z, lim=[-C.get('lock', 40), C.get('lock', 40)]); V.part('wheel_f' + q, (sx * tr, C['axles'][0], r), X, 'hub_f' + q, 'spin'); V.part('wheel_r' + q, (sx * (C['half'] - .03 - w * 1.06), C['axles'][1], r), X, None, 'spin')
        V.part('steering', C['wheel_at'], s.axis, lim=[-720, 720]); [V.part(n, *a, **k) for n, a, k in {p[0]: p for p in s.pp}.values()]; miss = [n for n in have if n not in V.parts]; assert not miss, miss
        wa = np.array(C['wheel_at']); up = np.cross(s.axis, X) * -1; up = up if up[2] > 0 else -up; up = up if up[1] > -.2 else -up; rr = C['wheel_r']; dx = C['drive_x']; seats = kw['seats']; ped = kw['pedals']; lo = np.min([m.arrays()['pos'].min(0) for m in V.lod[0].values()], 0); hi = np.max([m.arrays()['pos'].max(0) for m in V.lod[0].values()], 0)
        V.meta = dict(kind=C['kind'], wheels=[dict(part='wheel_' + n, centre=R(V.parts['wheel_' + n]['pivot']), radius=r, width=w if n[0] == 'f' else round(w * 2.12, 3), drive=n[0] == 'r', steer=n[0] == 'f', twin=n[0] == 'r') for n in ('fr', 'fl', 'rr', 'rl')], axles=[R((0, y, r)) for y in C['axles']], steering=dict(part='steering', pivot=R(wa), axis=R(s.axis), ratio=18, lock=C.get('lock', 40)), seats=[dict(q, point=R(q['point'])) for q in seats],
            handholds=[dict(name=n, seat='driver', point=R(wa + X * sx * rr * .94 - up * rr * .3), part='steering') for n, sx in (('left', -1), ('right', 1))] + kw.get('holds', []), footpoints=[dict(name='right', seat='driver', point=R(v(dx + .12, *ped)), part='body'), dict(name='left', seat='driver', point=R(v(dx - .17, ped[0] - .03, ped[1])), part='body')], door_side=kw.get('door_side', 'right'), doors=kw.get('doors', []), stand=kw['stand'], passengers=len(seats) - 1, standing=kw.get('standing', 0), lamps=s.lamps, plate=getattr(V, 'plate', None), exhaust=kw['exhaust'], collision=[dict(name=n, lo=R(np.maximum(a, lo)), hi=R(np.minimum(b, hi))) for n, a, b in kw['boxes']],
            crumple=[dict(name='front', lo=R((-C['half'], hi[1] - .7, C['z0'])), hi=R((C['half'], hi[1], 1.4)), depth=.35, parts=kw.get('front_parts', [])), dict(name='rear', lo=R((-C['half'], lo[1], C['z0'])), hi=R((C['half'], lo[1] + .6, 1.4)), depth=.25, parts=[])], **kw.get('more', {}))
        V.shape = dict(wheelbase=round(C['axles'][0] - C['axles'][1], 3), track=C['track'], wheel_radius=r, tyre_width=w, seats=len(seats), seat_height=R(seats[0]['point'])[2], ground_clearance=C['z0'], front_axle_y=C['axles'][0], rear_axle_y=C['axles'][1]); return V
def bench(m, x, y, z, w, lod, shell='#2f3a45', cloth='#3f5c78', back=.52, ang=8, high=False, rail=True, cush=None):
    """Bus seat for one or two: a shell on a leg with thin cushions. Hip point (x, y, z)."""
    h = w / 2; a = math.radians(ang); d, n = v(0, -math.sin(a), math.cos(a)), v(0, math.cos(a), math.sin(a)); o = v(x, y - .16, z - .02)
    if lod: m.box(x - h, x + h, y - .2, y + .24, z - .10, z - .01, 'fabric', cloth); loft(m, [[o + X * i * h + d * t + n * j for t, j in ((0, .0), (back, 0), (back, -.06), (0, -.06))] for i in (-1, 1)], 'fabric', cloth, smooth=False); return
    pr = [(-.21, -.055), (-.10, -.035), (.10, -.03), (.23, -.02), (.25, -.05), (.10, -.085), (-.20, -.10)]; loft(m, [[v(x + i * h, y + p, z + q) for p, q in pr] for i in (-1, 1)], 'plastic', shell, smooth=False)
    pr = [(0, 0), (.25, .018), (back - .05, .0), (back, -.03), (back - .02, -.055), (.2, -.045), (-.04, -.05)]; loft(m, [[o + X * i * h + d * p + n * q for p, q in pr] for i in (-1, 1)], 'plastic', shell, smooth=False)
    k = cush or (2 if w > .7 else 1)
    for i in range(k):
        c = x - h + (i + .5) * w / k; e = w / k / 2 - .025; loft(m, [[v(c + s * e, y + p, z + q) for s in (-1, 1)][::1] + [v(c + e * .9, y + p, z - .03), v(c - e * .9, y + p, z - .03)] for p, q in ((-.14, -.012), (-.1, 0), (.12, .002), (.215, -.018))], 'fabric', cloth, smooth=False)
        loft(m, [[o + X * (c - x + s * e) + d * p + n * q for s in (-1, 1)] + [o + X * (c - x + e * .9) + d * p, o + X * (c - x - e * .9) + d * p] for p, q in ((.08, .012), (.12, .026), (back - .12, .022), (back - .07, .006))], 'fabric', cloth, smooth=False)
    if rail: b = o + d * back - n * .02; pipe(m, [b + X * (-h + .03) - d * .05, b + X * (-h + .04) + d * .03, b + X * (h - .04) + d * .03, b + X * (h - .03) - d * .05], .013, 6, 'plastic', YEL)
def desk(K, lod, x0, x1, y0, y1, z, zf, color='#2c2e31'):
    """Driver's desk with gauges, switches and pedals; also the wheel."""
    C = K.C; b = K.m('body', lod); dx = C['drive_x']; pr = [(y1, z + .05), (y0 + .16, z + .06), (y0 + .03, z + .01), (y0, z - .05), (y0 + .05, z - .20), (y0 + .16, z - .42), (y1, z - .42)]; loft(b, [[v(x, y, q) for y, q in (pr if lod == 0 else pr[::2])] for x in (x0, x1)], 'plastic', color, smooth=False); C.setdefault('spokes_at', (0, 180, 270)); K.axis = steering(K.V, C, lod, C['wheel_at'], C['wheel_r'], C['tilt'])
    if lod: return
    wa = np.array(C['wheel_at']); rod(b, wa - K.axis * .05, wa - K.axis * .55, .045, 10, 'plastic', DARK); hood = [(-.26, 0), (-.24, .06), (-.12, .09), (.12, .09), (.24, .06), (.26, 0)]; loft(b, [[v(dx + a, yy, z - .0 + c * f) for a, c in hood] for yy, f in ((y0 + .26, .5), (y0 + .14, 1.), (y0 + .05, 1.))], 'plastic', color, (False, False)); face(b, [v(dx + a * .97, y0 + .09, z - .01 + c * .95) for a, c in hood], -Y, 'plastic', '#0c0d0e')
    for q, r in ((-.13, .045), (.0, .048), (.13, .045)):
        o = v(dx + q, y0 + .088, z + .035); disc(b, o, r * .9, -Y, 20, 'plastic', '#16181a'); [face(b, [o - Y * .001 + (X * math.cos(t) + Z * math.sin(t)) * rr + (X * math.sin(t) - Z * math.cos(t)) * h for rr, h in ((r * .66, -.001), (r * .84, -.001), (r * .84, .001), (r * .66, .001))], -Y, 'lamp', '#e9e9e2') for t in np.radians(np.arange(-45, 226, 30))]; t = math.radians(205); e = X * math.cos(t) + Z * math.sin(t); s_ = np.cross(e, Y) * .002; face(b, [o - Y * .002 - s_, o - Y * .002 + s_, o - Y * .002 + e * r * .75], -Y, 'lamp', '#d2441c')
    for i in range(12): q = v(dx + .34 + (i % 6) * .045, y0 - .003 + (.018 if i > 5 else 0), z - .075 - (i // 6) * .05); q = q if q[0] < x1 - .03 else None; b.box(q[0] - .015, q[0] + .015, q[1] - .004, q[1] + .01, q[2] - .012, q[2] + .012, 'plastic', '#121315' if i != 3 else '#a8322a') if q is not None else None
    for q, w, h in ((.12, .035, .12), (-.02, .05, .05)): p = v(dx + q, K.C['ped'][0] + .03, zf + .10); f = unit(v(0, .5, .87)); loft(b, [[p + X * w * i + f * h * j + v(0, .02, 0) * e for i, j in ((1, 1), (-1, 1), (-1, -1), (1, -1))] for e in (0, 1)], 'rubber', BLACK, smooth=False)
