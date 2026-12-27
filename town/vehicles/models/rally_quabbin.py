"""Rally raid pickup: a compact four-wheel-drive extended-cab truck of about 2001, raised on all-terrain tyres, with black flares, a cap over the bed and lamps on the rack."""
from _car import *
import _car, mesh
import shapely
from shapely.geometry import Point
NAME = 'rally_quabbin'; COLORS = [('silver', '#b6bbbf', '#b6bbbf'), ('forest green', '#24432f', '#24432f'), ('red', '#8e2420', '#8e2420'), ('white', '#dcddd8', '#dcddd8')]
CLAIM = dict(like='a compact extended-cab four-wheel-drive pickup of about 2001, raised for rally raid, with a bed cap and roof rack', length=(4.90, 5.20), width=(1.90, 2.12), height=(1.94, 2.08), wheelbase=(3.05, 3.13), source='compact extended-cab 4x4 pickups of 1995 to 2004: 5.05 m long, 1.78 m wide without mirrors and flares, 1.80 m to the cab roof, 3.09 m wheelbase')
CARD = ('#4b4e52', '#34363a', '#666b70')
CHR2 = '#8f959b'
RAIL, BLK, MATT, CHR, CAP, TINT = 1.30, '#17181a', '#202224', '#d9dcde', '#1d2023', '#10161a'
NUMBER = '00-R03'
BEDY = -.635                                                                                                          # front of the bed; the cab ends at -.575
capy = lambda z: float(np.interp(z, [RAIL, 1.76, 1.80], [-.612, -.580, -.578]))                                     # front wall of the cap, leaning with the cab back
def spec():
    return dict(step=(.23, .125), cabstep=(.30, .22), half=.89, track=1.56, wheel=(.40, .265), axles=(1.545, -1.545), arch=.485, archup=.035, z0=.53, sill=.63, bumper=.79, drive='fr', lock=34, tub=.47,
        plan=[(0, 2.355), (.45, 2.34), (.70, 2.30), (.82, 2.21), (.872, 2.02), (.89, 1.5), (.89, -2.15), (.885, -2.36), (.865, -2.45), (.78, -2.495), (.4, -2.505), (0, -2.505)],
        side=[(.50, .055), (.58, .022), (.68, .007), (.84, .0), (.99, .002), (1.045, .003), (1.068, .020), (1.086, .002), (1.11, .003), (1.21, .012), (1.32, .034)],
        front=[(.45, .06), (.55, .01), (.66, .0), (.77, .004), (.81, .026), (.90, .028), (1.0, .034), (1.04, .046), (1.09, .085), (1.15, .15)], rear=[(.45, .05), (.55, .01), (.75, .0), (.86, .025), (1.32, .045)],
        top=[(2.45, 1.045), (2.2, 1.085), (1.7, 1.14), (1.2, 1.195), (.80, 1.265), (.55, RAIL), (0, RAIL), (-3, RAIL)], crown=[(-2.6, .003), (-.6, .006), (.9, .045), (1.7, .055), (2.4, .025)], roll=.055,
        belt=[(0, 1.16, 1.275), (.46, 1.11, 1.275), (.74, .99, 1.275), (.835, .80, 1.285), (.85, .35, 1.29), (.85, -.50, 1.29), (.815, -.558, 1.29), (.55, -.573, 1.29), (0, -.575, 1.29)], bulge=.008, kind='truck', dash_accent='#3b3d41',
        roof=[(0, .50, 1.75), (.40, .475, 1.75), (.60, .41, 1.745), (.695, .28, 1.748), (.725, .05, 1.752), (.72, -.47, 1.75), (.69, -.527, 1.747), (.45, -.543, 1.742), (0, -.545, 1.74)], H=.47, kA=2, roofcrown=.05, roofroll=.04, back=dict(w=.57, b0=.07, top=.07), pillar=.05,
        hood_w=[(.77, .5), (.77, 1.7), (.73, 2.2), (.66, 2.6)], prepare=prepare, cowl_w=.73, floor=.67, firewall=1.10, cabin_back=-.55, dash=(.71, 1.265), drive_x=-.38, wheel_at=(-.38, .50, 1.18), tilt=28, dash_deep=.30, wheel_r=.185, console=(-.22, .55, .67, .86), screen=False, inside=('#3c3d40', '#47484b', '#585d64', '#9a9a94'), posts=[],
        doors=[(('f', 1.015, -.11, .63, [(.85, 1.325), (.43, 1.695), (-.05, 1.70), (-.05, 1.325)], 'front', CARD), dict(zb=1.165, r=.05))],
        bumper_skin=('plastic', MATT), rbumper_skin=('plastic', MATT), nose_split=.775, handlec=BLK, lip=('plastic', MATT), lipout=.01,
        seats=[('driver', -.38, .02, .93, .50, 'single', 14), ('front', .38, .02, .93, .50, 'single', 14)], seatback=.56, door_of=[('driver', 'door_fl'), ('front', 'door_fr')], exhaust=[dict(point=[.60, -2.50, .46], dir=[.2, -1, -.2])], pose='truck',
        deckcut=lambda S: box(-.79, -2.45, .79, BEDY), sidecut=lambda S: box(S.ua(-.585), 0, S.ua(BEDY), 9).union(box(S.L - .72, .72, S.L + .01, .82)), trim_from=-.34, boxes=BOXES,
        parts=dict(hood=((0, 1.12, 1.25), (1, 0, 0), dict(lim=[0, 55])), tailgate=((0, -2.47, .84), (1, 0, 0), dict(lim=[0, 90]))))
BOXES = [dict(name='front', lo=[-.90, 1.10, .46], hi=[.90, 2.41, 1.16]), dict(name='cab', lo=[-.89, -.63, .53], hi=[.89, 1.10, 1.30]), dict(name='roof', lo=[-.72, -.50, 1.30], hi=[.72, .72, 1.80]), dict(name='bed', lo=[-.89, -2.63, .50], hi=[.89, -.63, 1.30]), dict(name='cap', lo=[-.86, -2.50, 1.30], hi=[.86, -.60, 1.83])]
def prepare(S, C):
    ua = S.ua; q = lambda *p, r=.018: poly(*p, r=r, k=3); L = S.L; a1 = float(ua(2.11))
    S.body.lb = np.array([.53, .60, .68, .76, .84, .92, .99, 1.045, 1.068, 1.086, 1.11, 1.16, 1.215, 1.26, 1.32, 1.40])     # rows fine enough for the crease
    a1 = float(ua(2.035)); lamp = q((.522, .818), (a1, .818), (a1, 1.022), (.522, 1.022), r=.042); amb = lamp.intersection(box(float(ua(2.175)), 0, 9, 9)).buffer(-.012)
    bowl = q((.545, .842), (float(ua(2.19)), .842), (float(ua(2.19)), 1.0), (.545, 1.0), r=.04)
    C['front_end'] = dict(lamp_y=2.0, lamps=[(lamp, 'head', dict(parts=[(amb, 'turn', .012), (bowl.difference(Point(.655, .921).buffer(.078)), 'head', .036)], bulbs=[(.655, .921, .068, 'head')], depth=.048, bucket='#3a3d41'))],
        grilles=[(q((-.478, .808), (.478, .808), (.497, 1.030), (-.497, 1.030), r=.028), dict(kind='slats', n=2, t=.030, slot='chrome', color='#b9bdc0'))])
    t = q((L - .90, .90), (L - .90, 1.265), (L - .755, 1.265), (L - .755, .90), r=.03); part = lambda z0, z1: t.intersection(box(-9, z0, 99, z1)).buffer(-.008)
    C['rear_end'] = dict(bumper=.72, part='tailgate', thick=.055, inside='#3a3d40', lamps=[(t, 'tail', dict(parts=[(part(1.13, 9), 'brake', .018), (part(1.02, 1.125), 'turn', .02), (part(0, 1.015), 'reverse', .02)], depth=.045))], lid=lambda S: S.wrap(L - .72, L + .72, .82), deck=lambda S: box(-.77, -9, .77, -2.45))

def six(R): return [_car._sector(R, 2 * math.pi * i / 6, .50, .66, .46, .86, .014) for i in range(6)]

def bent(m, pts, z0, z1, out, slot, color, chamfer=.012, mirror=True, sect=None):
    """A bar that follows the outline: pts (x, y) from the middle to the side; it stands `out` proud of them."""
    P = np.array(pts, float); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.c_[-d[:, 1], d[:, 0]]; n[0] = (0, np.sign(P[0, 1]))
    n = np.array([q if q @ np.r_[p[0] * .2, p[1]] > 0 else -q for p, q in zip(P, n)]); c = chamfer
    O = np.broadcast_to(np.asarray(out, float), (len(P),))
    L = [[v(p[0] + q[0] * e, p[1] + q[1] * e, z) for e, z in (sect or ((-.04, z0), (o - c, z0), (o, z0 + c), (o, z1 - c), (o - c, z1), (-.04, z1)))] for p, q, o in zip(P, n, O)]
    full = [[r * [-1, 1, 1] for r in l] for l in L[::-1]][:-1] + L if mirror else L
    loft(m, full, slot, color, smooth=bool(sect))

def flare(K, lod, y):
    """Wide matt black flare round one arch, on both sides: a smooth outer face, with a flat piece at the top."""
    C, S = K.C, K.S; b = K.m('body', lod); zc = K.zs + C['archup']; A = C['arch']
    for sx in (1, -1):
        T = np.linspace(math.radians(9), math.radians(171), (24, 10, 4)[lod]); L = []
        for t in T:
            at = lambda r, x: v(sx * x, y + r * math.cos(t), zc + r * math.sin(t)); yy, zz = y + (A + .07) * math.cos(t), zc + (A + .07) * math.sin(t); xi = float(S.body.P(S.ua(yy), zz)[0, 0]) - .012; xo = .968 - .012 * abs(math.cos(t)) ** 4
            L.append([at(A - .012, xi - .02), at(A - .012, xo - .006), at(A + .016, xo), at(A + .072, xo - .014), at(A + .115, xi - .004)] if lod < 2 else [at(A, .80), at(A, .966), at(A + .11, .966), at(A + .115, .80)])
        for i in range(len(T) - 1):
            r = v(0, math.cos((T[i] + T[i + 1]) / 2), math.sin((T[i] + T[i + 1]) / 2)); o = [-r, X * sx, X * sx + r * .5, r + X * sx * .15] if lod < 2 else [-r, X * sx, r]
            for k, d in enumerate(o): face(b, [L[i][k], L[i + 1][k], L[i + 1][k + 1], L[i][k + 1]], d, 'plastic', MATT, lod < 2)
        for i in (0, -1): face(b, L[i], -Z, 'plastic', MATT)

def flaps(K, lod):
    if lod == 2: return
    b = K.m('body', lod); C = K.C
    for y in C['axles']:
        yy = y - C['arch'] - .045
        for sx in (1, -1):
            b.box(*sorted((sx * .66, sx * .935)), yy - .012, yy + .012, .20 if y > 0 else .23, .60, 'rubber', '#151617', 'du' if lod else '')

def tread(K, lod):
    """Shoulder blocks, a six-lug hub and silver nuts on each wheel."""
    if lod: return
    C = K.C; r, w = C['wheel']; h = w / 2
    for i, y in enumerate(C['axles']):
        for sx, q in ((1, 'r'), (-1, 'l')):
            m = K.m('wheel_' + 'fr'[i] + q, 0); c = v(sx * C['track'] / 2, y, r); n = 20
            for side in (1, -1):
                for k in range(n):
                    a = 2 * math.pi * (k + (.5 if side < 0 else 0)) / n; L = []
                    for x, ro, ri, half in ((h * .50, r + .004, r - .014, .036), (h * 1.02, r - .022, r - .062, .034)):
                        L.append([c + v(side * x, rr * math.cos(a) - t * math.sin(a), rr * math.sin(a) + t * math.cos(a)) for rr, t in ((ri, -half), (ro, -half), (ro, half), (ri, half))])
                    loft(m, L, 'rubber', '#2a2a2b', caps=(False, True), smooth=False)
            for k in range(30):                                                                                # staggered cuts across the middle of the tread
                for q, off, slant in ((-.22, 0, .022), (.22, .5, -.022)):
                    a = 2 * math.pi * (k + off) / 30; at = lambda x, t: c + v(x, (r + .0015) * math.cos(a + t / r), (r + .0015) * math.sin(a + t / r))
                    pts = [at((q - .17) * h, -slant - .006), at((q + .17) * h, slant - .006), at((q + .17) * h, slant + .006), at((q - .17) * h, -slant + .006)]
                    face(m, pts, v(0, math.cos(a), math.sin(a)), 'rubber', '#070708')
            face_x = h * .72 - .035; q0 = c + X * sx * face_x
            turned(m, q0, [(-.01 * sx, .095), (sx * .022, .088), (sx * .028, .062), (sx * .03, 0)], 12, 'metal', '#141516', inside=(0, 0))
            turned(m, q0, [(sx * .028, .042), (sx * .055, .038), (sx * .062, .022), (sx * .064, 0)], 10, 'metal', '#232527', inside=(0, 0))
            for k in range(6):
                a = 2 * math.pi * k / 6 + .5; e = q0 + v(0, .067 * math.cos(a), .067 * math.sin(a))
                rod(m, e + X * sx * .02, e + X * sx * .046, .0115, 5, 'chrome', '#d0d3d5')

def cap(K, lod):
    """The shell over the bed: rounded shoulders, one long tinted window a side, a window at the back."""
    b = K.m('body', lod); ztop = 1.792
    prof_ = [(.892, RAIL), (.882, 1.45), (.862, 1.62), (.846, 1.71), (.826, 1.755), (.792, 1.782), (.745, ztop)]
    B = np.r_[0, np.cumsum([math.dist(p, q) for p, q in zip(prof_, prof_[1:])])]; X_ = lambda s: np.interp(s, B, [p[0] for p in prof_]); Z_ = lambda s: np.interp(s, B, [p[1] for p in prof_])
    KZ = [RAIL, 1.45, 1.62, 1.72, ztop]; yr = lambda z: np.interp(z, KZ, [-2.462, -2.458, -2.432, -2.395, -2.315]); La = 1.83
    yf = lambda z: np.interp(z, [RAIL, 1.76, 1.80], [-.612, -.580, -.578])
    side = Surf(lambda a, s: np.c_[X_(s), yf(Z_(s)) + (yr(Z_(s)) - yf(Z_(s))) * a / La, Z_(s)], (0, -1.5, 1.4), (.6, .10)).orient(.9, .2)
    if lod == 2:
        for sx in (1, -1):
            for p, q in ((0, 3), (3, 6)):
                (x0, z0), (x1, z1) = prof_[p], prof_[q]; face(b, [v(sx * x0, capy(z0), z0), v(sx * x0, yr(z0), z0), v(sx * x1, yr(z1), z1), v(sx * x1, capy(z1), z1)], X * sx, 'plastic', CAP)
            face(b, [v(sx * .884, -.75, 1.40), v(sx * .884, -2.33, 1.40), v(sx * .866, -2.29, 1.66), v(sx * .866, -.75, 1.66)], X * sx, *FARGLASS)
    else:
        outline = box(0, 0, La, B[-1]); win = poly((.11, .085), (1.72, .085), (1.72, .41), (.11, .41), r=.085, k=(4, 2)[lod])
        side.panel(b, outline.difference(win), 'plastic', CAP, lod, gap=0, edge=0, mirror=True)
        side.panel(b, win, 'carpaint', TINT, lod, gap=0, edge=0, off=-.007, mirror=True)
        if lod == 0:
            side.panel(b, win.buffer(.018).difference(win), 'rubber', '#0b0c0d', 0, gap=0, edge=.012, off=.004, mirror=True)
            side.panel(b, box(.93, .085, .955, .41), 'rubber', '#0b0c0d', 0, gap=0, edge=.006, off=-.002, mirror=True)
            side.panel(b, box(0, 0, La, .028), 'rubber', '#0b0c0d', 0, gap=0, edge=.012, off=.008, mirror=True)
    # roof, a little crowned
    xs = [-.745, -.40, 0, .40, .745]; zz = lambda x: ztop + .024 * (1 - (x / .745) ** 2)
    for x0, x1 in zip(xs, xs[1:]): face(b, [v(x0, capy(ztop), zz(x0)), v(x1, capy(ztop), zz(x1)), v(x1, yr(ztop), zz(x1)), v(x0, yr(ztop), zz(x0))], Z, 'plastic', CAP, True)
    face(b, [v(x, capy(ztop), zz(x)) for x in xs] + [v(.745, capy(ztop), ztop - .001), v(-.745, capy(ztop), ztop - .001)], Y, 'plastic', CAP)
    face(b, [v(x, capy(ztop), zz(x)) for x in xs] + [v(.745, capy(ztop), ztop - .001), v(-.745, capy(ztop), ztop - .001)], -Y, 'plastic', CAP)
    for (x0, z0), (x1, z1) in zip(prof_, prof_[1:]):
        face(b, [v(-x0, capy(z0), z0), v(x0, capy(z0), z0), v(x1, capy(z1), z1), v(-x1, capy(z1), z1)], Y, 'plastic', CAP)
        face(b, [v(-x0, yr(z0), z0), v(x0, yr(z0), z0), v(x1, yr(z1), z1), v(-x1, yr(z1), z1)], -Y, 'plastic', CAP)
    face(b, [v(-.745, yr(ztop), ztop), v(.745, yr(ztop), ztop)] + [v(x, yr(ztop), zz(x)) for x in xs[::-1][1:-1]], -Y, 'plastic', CAP)
    # the back window, corners rounded as at the sides, laid on the bends of the wall
    win = poly((-.69, 1.385), (.69, 1.385), (.67, 1.695), (-.67, 1.695), r=.085, k=(4, 2)[lod] if lod < 2 else 1)
    def on(g, off, slot, color):
        for z0, z1 in zip(KZ, KZ[1:]):
            q = g.intersection(box(-9, z0, 9, z1))
            for q in getattr(q, 'geoms', [q]):
                if q.geom_type == 'Polygon' and q.area > 1e-5: face(b, [v(a, yr(z) - off, z) for a, z in shapely.geometry.polygon.orient(q).exterior.coords[:-1]], -Y, slot, color)
    on(win, .006, 'carpaint', TINT)
    if lod == 0: on(win.buffer(.018).difference(win).difference(box(-.006, 0, .006, 1.5)), .009, 'rubber', '#0b0c0d')

def rack(K, lod):
    """Two cross bars on low towers on the cap, four lamps on the front one."""
    b = K.m('body', lod); zb = 1.955
    if lod == 2:
        for y in (-.80, -2.05): b.box(-.84, .84, y - .03, y + .03, zb - .025, zb + .025, 'plastic', BLK, 'dr' if y > -1 else 'drb')
        face(b, [v(x, -.70, z) for x, z in ((-.56, 1.90), (.56, 1.90), (.56, 1.985), (-.56, 1.985))], Y, 'lamp', LAMP['roof'])
        return
    for y in (-.80, -2.05):
        rod(b, v(-.86, y, zb), v(.86, y, zb), .025, (10, 5)[lod], 'plastic', BLK)
        for sx in (1, -1):
            loft(b, [[v(sx * x + a, y + c, z) for a, c in ((-d, -e), (d, -e), (d, e), (-d, e))] for x, z, d, e in ((.74, 1.793, .045, .085), (.755, 1.93, .028, .045), (.755, 1.992, .022, .035))], 'plastic', BLK, smooth=False)
    for x in (-.51, -.17, .17, .51):
        c = v(x, -.735, 1.935); n = (14, 8)[lod]
        turned(b, c, [(-.075, 0), (-.06, .045), (-.02, .075), (.028, .072)], n, 'plastic', BLK, axis=Y, inside=(0, 0))
        disc(b, c + Y * .022, .066, Y, n, 'lamp', LAMP['roof'])
        if lod == 0:
            turned(b, c, [(.022, .066), (.034, .070), (.028, .074)], n, 'chrome', CHR, axis=Y, inside=(0, .02))
            b.box(x - .012, x + .012, -.80, -.74, 1.90, 1.95, 'metal', BLK)
            K.lamps.append(dict(kind='roof', point=[x, -.707, 1.935], dir=[0, 1, 0], part='body'))

def extra(K, lod):
    C, S = K.C, K.S; b = K.m('body', lod); P = ('carpaint', 'accent')
    K.mirror(lod, .80, 1.29, size=(.065, .105), stalk=.035, color=BLK)
    for y in C['axles']: flare(K, lod, y)
    flaps(K, lod); tread(K, lod); cap(K, lod); rack(K, lod)
    front_face(K, lod)
    if lod == 2: far_trim(K)
    if lod == 0: visors(K)
    # bumpers: chrome blade over black plastic
    nose = [(0, 2.355), (.25, 2.348), (.45, 2.34), (.60, 2.322), (.71, 2.297), (.79, 2.245), (.84, 2.17), (.865, 2.08)]
    tail = [(0, -2.505), (.4, -2.505), (.65, -2.50), (.78, -2.495), (.865, -2.45), (.885, -2.36)]
    blade = lambda o: ((-.04, .662), (o - .022, .666), (o - .004, .680), (o, .696), (o - .014, .714), (o - .022, .729), (o - .012, .746), (o, .764), (o - .014, .784), (o - .036, .792), (-.04, .794))
    wrap = nose[:-1] + [(.882, 2.05), (.893, 1.99)]
    if lod == 2:
        few = [nose[0], nose[4], (.882, 2.05)]
        for pts, z0, z1, o, slot, col in ((few, .665, .79, .06, 'chrome', CHR2), (few, .46, .665, .04, 'plastic', MATT), ([(0, -2.505), (.78, -2.495), (.885, -2.36)], .55, .70, .10, 'plastic', MATT)):
            Q = [(-x, y) for x, y in pts[::-1]][:-1] + list(pts); d = o * np.sign(Q[2][1])
            for (x0, y0), (x1, y1) in zip(Q, Q[1:]):
                face(b, [v(x0, y0 + d, z0), v(x1, y1 + d, z0), v(x1, y1 + d, z1), v(x0, y0 + d, z1)], Y * np.sign(d), slot, col); face(b, [v(x0, y0 + d, z1), v(x1, y1 + d, z1), v(x1, y1 - d * .5, z1), v(x0, y0 - d * .5, z1)], Z, slot, col)
    else:
        q = wrap if lod == 0 else wrap[:-1:2] + wrap[-1:]
        if lod == 0: bent(b, q, .793, .806, .030, 'plastic', BLK, .003)
        bent(b, q, .66, .792, .06, 'chrome', CHR2, sect=blade(.068) if lod == 0 else ((-.04, .662), (.05, .668), (.068, .70), (.052, .728), (.068, .764), (.03, .794), (-.04, .794)))
        yn = lambda x: float(np.interp(x, *zip(*wrap)))
        if lod == 0:
            xs = [0, .25, .45, .48, .495, .58, .68, .695, .73, .79, .84, .865, .882, .893]; q2 = [(x, yn(x)) for x in xs]; deep = [.006 if .49 < x < .69 else .052 for x in xs]
            bent(b, q2, .455, .525, .052, 'plastic', MATT, .014); bent(b, q2, .525, .615, deep, 'plastic', MATT, .001); bent(b, q2, .615, .662, .052, 'plastic', MATT, .001)
        else: bent(b, q, .455, .662, .045, 'plastic', MATT, .02)
        bent(b, tail if lod == 0 else tail[::2] + tail[-1:], .56, .70, .085, 'plastic', MATT, .02)
        rbox(b, -.55, .55, -2.645, -2.52, .60, .705, .02, 'chrome', CHR2, k=1)
        for sx in (1, -1):                                                                                            # fog lamps, set back in their openings
            yy = yn(.587) + (.016 if lod == 0 else .048)
            face(b, [v(sx * x, yy + (.004 if x < .587 else -.004), z) for x, z in ((.515, .540), (.660, .540), (.660, .600), (.515, .600))], Y, 'lamp', '#dfe2da')
            if lod == 0:
                pipe(b, [v(sx * x, yy + (.005 if x < .587 else -.003), z) for x, z in ((.515, .540), (.660, .540), (.660, .600), (.515, .600))], .007, 5, 'chrome', '#7d8285', close=True)
                for x in (.55, .587, .624): b.box(sx * x - .002, sx * x + .002, yy, yy + .006, .545, .595, 'chrome', '#9ea2a5')
    if lod < 2:
        # sump guard, frame, axles and springs under the truck
        loft(b, [[v(x, y, z + dz) for x, dz in ((-w, .02), (-w * .7, 0), (w * .7, 0), (w, .02))] for y, z, w in ((2.34, .47, .52), (2.02, .39, .50), (1.55, .36, .46), (1.20, .42, .40))], 'metal', '#8b9093', caps=(False, False), smooth=False)
        for sx in (1, -1):
            b.box(*sorted((sx * .36, sx * .46)), -2.42, 2.15, .46, .60, 'metal', '#1b1d1f')
            rbox(b, *sorted((sx * .50, sx * .62)), -2.05, -1.04, .38, .415, .008, 'metal', '#26282a', along='y', k=1)
        rod(b, (0, 1.2, .44), (0, -1.45, .42), .038, (8, 4)[lod], 'metal', '#26282a'); turned(b, v(0, -1.545, .40), [(-.17, .06), (-.09, .15), (.09, .15), (.17, .06)], (14, 6)[lod], 'metal', '#222426', inside=(0, 0))
        rod(b, (.60, -1.9, .50), (.60, -2.52, .465), .038, (12, 6)[lod], 'metal', '#56504a')
    # bed under the cap
    x, y0, y1, z = .79, -2.45, BEDY, .88
    if lod < 2:
        face(b, [v(-x, y0, z), v(x, y0, z), v(x, y1, z), v(-x, y1, z)], Z, 'plastic', MATT); face(b, [v(-x, y1, z), v(x, y1, z), v(x, y1, RAIL), v(-x, y1, RAIL)], -Y, *P)
        face(b, [v(-x, y1 - .002, z), v(x, y1 - .002, z), v(x, y1 - .002, RAIL), v(-x, y1 - .002, RAIL)], Y, *P)
        for sx in (1, -1):
            face(b, [v(sx * x, y0, z), v(sx * x, y1, z), v(sx * x, y1, RAIL + .004), v(sx * x, y0, RAIL + .004)], -X * sx, *P)
            face(b, [v(sx * .78, y1, RAIL), v(sx * .862, y1, RAIL), v(sx * .862, y0, RAIL), v(sx * .78, y0, RAIL)], Z, 'plastic', BLK)
    face(b, [v(-.84, -.571, .60), v(.84, -.571, .60), v(.84, -.571, RAIL), v(-.84, -.571, RAIL)], -Y, *P)
    if lod < 2:                                                                                                      # closed dark wall in the gap between cab and bed
        for yy, d in ((-.592, Y * -1), (-.622, Y)): face(b, [v(-.855, yy, .55), v(.855, yy, .55), v(.855, yy, RAIL - .012), v(-.855, yy, RAIL - .012)], d, 'rubber', '#101112')
        S.body.panel(b, S.wrap(S.ua(-.584), S.ua(BEDY - .001), .63, RAIL - .012), 'rubber', '#101112', lod, gap=0, edge=0, off=-.006, mirror=True)
    # the painted strip under the tailgate, in one piece
    S.body.panel(b, S.wrap(S.L - .72, S.L + .72, .72, .82), *P, lod, gap=0, edge=.02 if lod == 0 else 0)
    if lod == 0:                                                                                                     # recessed tailgate handle
        g = K.m('tailgate', 0); S.body.panel(g, poly((S.L - .105, 1.115), (S.L + .105, 1.115), (S.L + .105, 1.205), (S.L - .105, 1.205), r=.025), 'plastic', '#0c0d0e', 0, gap=0, edge=.006, off=.0025)
        yy = float(S.body.P(S.L, 1.165)[0, 1]); rbox(g, -.07, .07, yy - .008, yy + .004, 1.150, 1.185, .006, 'plastic', '#2c2e30', along='x', k=1)
    else: S.body.panel(K.m('tailgate', lod), poly((S.L - .105, 1.115), (S.L + .105, 1.115), (S.L + .105, 1.205), (S.L - .105, 1.205)), 'plastic', '#0c0d0e', lod, gap=0, edge=0, off=.006) if lod == 1 else None
    # start numbers on the doors: an orange band over a white field, the digits in the middle of the field
    if lod < 2:
        off = (.004, .012)[lod]
        for z0, z1, colr, o in ((.73, 1.04, '#ecece6', off), (1.0, 1.04, '#c2551c', off + .0025)):
            S.body.panel(K.m('door_fr', lod), S.wrap(S.ua(.63), S.ua(.21), z0, z1), 'paint', colr, lod, gap=0, edge=0, off=o, mirror=True, twin=K.m('door_fl', lod))
        for sx, q in ((1, 'r'), (-1, 'l')):
            F = v(sx, 1, 1); a = float(S.ua(.42)); p, n = S.body.P(a, .765)[0] * F, S.body.N(a, .865)[0] * F; r = unit(np.cross(Z, n))
            label(K.m('door_f' + q, lod), '27', p + n * (off + .006), r, np.cross(n, r), .20, '#17181a', 'paint', 'sans', gap=0)
    # dark film behind the fixed side window
    for w in C['sideglass']:
        S.cab.panel(b, w, 'carpaint', TINT, lod, gap=0, edge=0, off=-.012, mirror=True)
    K.plate(b, v(0, -2.652, .652), (0, -1, 0), lod, NUMBER); K.plate(b, v(0, 2.417, .60), (0, 1, 0), lod, NUMBER)
    if lod == 0:
        b.box(-.34, .34, 2.34, 2.409, .49, .535, 'plastic', '#08090a')
        rod(b, (.815, 1.02, 1.21), (.835, .93, 1.99), .0035, 5, 'metal', DARK); turned(b, v(.815, 1.02, 1.215), [(-.03, .016), (.015, .009), (.02, 0)], 8, 'plastic', BLK, axis=Z, inside=(0, 0))
        # roll cage
        for sx in (1, -1):
            pipe(b, curve([v(sx * .66, -.22, .68), v(sx * .66, -.23, 1.45), v(sx * .60, -.24, 1.665), v(sx * .45, -.24, 1.70)], 4), .022, 8, 'metal', '#c9cbc8')
            pipe(b, curve([v(sx * .60, -.24, 1.665), v(sx * .61, .15, 1.69), v(sx * .625, .40, 1.635), v(sx * .665, .64, 1.465), v(sx * .70, .86, 1.29)], 4), .022, 8, 'metal', '#c9cbc8')
            rbox(b, *sorted((sx * .655, sx * .745)), .815, .905, 1.262, 1.292, .012, 'metal', '#3c4043', along='y', k=1)
        rod(b, (-.45, -.24, 1.70), (.45, -.24, 1.70), .022, 8, 'metal', '#c9cbc8'); rod(b, (-.66, -.23, .72), (.60, -.24, 1.66), .018, 8, 'metal', '#c9cbc8')
def front_face(K, lod):
    """Chrome surround of the grille with a heavy top bar, black gasket round each headlamp, amber on the far shapes."""
    C, S = K.C, K.S; b = K.m('body', lod); g = C['front_end']['grilles'][0][0]; lamp = C['front_end']['lamps'][0]; lg = lamp[0]; amb = lamp[2]['parts'][0][0]
    inner = g.buffer(-.022).intersection(box(-9, 0, 9, 1.030 - .050)); ring = g.buffer(.012).difference(inner)
    if lod < 2:
        S.body.panel(b, ring, 'chrome', CHR, lod, gap=0, edge=.03 if lod == 0 else 0, off=.014)
        if lod == 0:                                                                                                 # a black line sets the surround off from the paint; a heavy rolled top bar
            S.body.panel(b, g.buffer(.022).difference(g.buffer(.012)), 'rubber', '#0a0a0b', 0, gap=0, edge=.006, off=.003)
            pipe(b, [S.body.P(a, 1.012)[0] + S.body.N(a, 1.012)[0] * .012 for a in np.linspace(-.49, .49, 11)], .020, 8, 'chrome', '#c4c9ce')
        if lod == 0: S.body.panel(b, lg.buffer(.013).difference(lg), 'rubber', '#0a0a0b', 0, gap=0, edge=.014, off=.005, mirror=True)
        else:
            S.body.panel(b, lg.difference(amb), 'lamp', LAMP['head'], 1, gap=0, edge=0, off=.007, mirror=True, step=(.07, .11))
            S.body.panel(b, amb, 'lamp', LAMP['turn'], 1, gap=0, edge=0, off=.010, mirror=True, step=(.07, .11))
            S.body.panel(b, box(g.bounds[0] + .03, .905, g.bounds[2] - .03, .930), 'chrome', CHR, 1, gap=0, edge=0, off=.004)
            # dark strip behind the shoulder, so that no light shows where the hood meets the nose and fenders
            A = np.linspace(0, float(S.ua(1.05)), 14)
            for sx in (1, -1):
                P = []
                for a in A:
                    zt = float(S.zt(a)); p = S.body.P(a, zt - .09)[0]; q = S.body.P(a, zt - .004)[0]; n = S.body.N(a, zt - .09)[0]; n[2] = 0; n = unit(n); P.append(((p - n * .045) * [sx, 1, 1], (q - n * .035) * [sx, 1, 1], n * [sx, 1, 1]))
                for (p0, q0, n), (p1, q1, _) in zip(P, P[1:]): face(b, [p0, p1, q1, q0], n, 'carpaint', 'accent')
            for y in (1.015, -.11):                                                                                    # and behind the door edges
                S.body.panel(b, S.wrap(S.ua(y + .03), S.ua(y - .03), .63), 'rubber', '#101112', 1, gap=0, edge=0, off=-.02, mirror=True)

def far_trim(K):
    """Far level: the dark wheel wells follow the arch, and the rack stands on towers."""
    C = K.C; b = K.m('body', 2); A = C['arch'] - .01; zc = K.zs + C['archup']
    b.f = [f for f in b.f if f[2] != '#0e0f10']
    for y in C['axles']:
        for sx in (1, -1): face(b, [v(sx * .894, y + A * math.cos(t), max(.53, zc + A * math.sin(t))) for t in np.linspace(.08, math.pi - .08, 6)], X * sx, 'plastic', '#0e0f10')
    for y in (-.80, -2.05):
        for sx in (1, -1): face(b, [v(sx * a, y, z) for a, z in ((.69, 1.79), (.80, 1.79), (.77, 1.96), (.73, 1.96))], Y if y > -1 else -Y, 'plastic', BLK); face(b, [v(sx * .75, y + c, z) for c, z in ((-.06, 1.79), (.06, 1.79), (.03, 1.96), (-.03, 1.96))], X * sx, 'plastic', BLK)

def visors(K):
    """Thin sun visors in place of the kit's slabs."""
    C, S = K.C, K.S; b = K.m('body', 0); head = C['inside'][3]
    for sx in (1, -1):
        p = S.cab.P(sx * .33, S.H - .02)[0]; lo = p + [-.172, -.222, -.037]; hi = p + [.172, -.058, -.016]
        b.f = [f for f in b.f if not (f[1] == 'fabric' and f[2] == head and all((np.array(b.v[i]) >= lo).all() and (np.array(b.v[i]) <= hi).all() for i in f[0]))]
        rbox(b, p[0] - .16, p[0] + .16, p[1] - .20, p[1] - .075, p[2] - .026, p[2] - .018, .0035, 'fabric', '#8b8a84', along='x', k=1)

def clean_black(V):
    """The kit's road dirt turns black rubber brown even on a clean car; take most of it off the tyres, wheels and black parts."""
    save = V.save
    def out(path):
        m = save(path); d = dict(np.load(path, allow_pickle=False)); names = list(m['parts'])
        for i in range(3):
            slot, part, age = d[f'slot{i}'], d[f'part{i}'], d[f'age{i}'].astype(float); z = d[f'pos{i}'][:, 2]
            black = (slot == mesh.SLOTS.index('rubber')) | np.isin(part, [k for k, n in enumerate(names) if n.startswith('wheel_')]); age[black, 0] *= .12; age[(slot == mesh.SLOTS.index('plastic')) & (z < 1.3) & ~black, 0] *= .3
            d[f'age{i}'] = age.astype(np.uint8)
        np.savez_compressed(path, **d); return m
    V.save = out; return V

def vehicle():
    C = spec(); prep = C['prepare']
    def with_window(S, C):
        prep(S, C); C['sideglass'] = [S.side_poly([(-.158, 1.33), (-.468, 1.33), (-.468, 1.715), (-.158, 1.715)], .09)]
    C['prepare'] = with_window
    return clean_black(assemble(NAME, __doc__.strip(), C, six, '#141516', .235, extra, cap='#1b1c1e', deep=.035))
