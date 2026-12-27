"""Vetta rally car: a boxy five-door four-wheel-drive hatchback of about 1990 in gravel trim, with blistered arches, four round lamps and a tall wing. Invented name, stripes and sponsors."""
from _car import *
NAME = 'rally_vetta'; PLATES[NAME] = '00-R24'
# accent: the body; trim: the slanted bands, sill and door lines
COLORS = [('white with blue bands', '#e4e5e1', '#1b55c4'), ('white with orange and grey stripes', '#e4e5e1', '#e2661a'), ('dark red', '#6e1519', '#6e1519'), ('dark blue with yellow bands', '#17264f', '#e8b814')]
CLAIM = dict(like='a five-door four-wheel-drive rally hatchback of about 1990, boxed arches and roof wing', length=(3.85, 3.99), width=(1.77, 2.04), height=(1.37, 1.64), wheelbase=(2.45, 2.51), source='usual figures of the kind: 3.90 m long, 1.77 m wide without mirrors, 1.37 m high without wing and antenna, 2.48 m wheelbase')
CARD = ('#2c2e31', '#1f2023', '#8f1d1d')
XF, ZC, ARCH = .885, .325, .362                                                      # outer face of the blisters, centre and radius of the arches
RIM_WHITE, YELLOW, LINE_GREY, ORANGE = '#e8e8e3', '#f2bc14', '#4a4e54', '#ee7a18'
BLACKOUT = ('rubber', '#101113')                                                     # matt black of window frames and pillars
CUT = .034                                                                           # the doors stop this far outside a blister
SEAM = -.29                                                                          # between the two doors
LAMPBOX, LAMPX, GRILLE = (.372, .778, .574, .714), (.499, .653), (-.352, .352, .588, .704)
HOOD_HOLES = [(.425, .615, 1.07, 1.36), (-.615, -.425, 1.07, 1.36), (-.355, .355, 1.055, 1.175)]   # x0, x1, y0, y1
def spec():
    return dict(half=.825, track=1.52, wheel=(.315, .21), axles=(1.24, -1.24), arch=ARCH, archup=.01, z0=.19, sill=.30, bumper=.562, drive='fr', lock=34, tub=.50,
        plan=[(0, 1.995), (.45, 1.99), (.70, 1.972), (.80, 1.915), (.822, 1.70), (.825, 1.1), (.825, .2), (.825, -1.1), (.82, -1.62), (.795, -1.81), (.73, -1.875), (.40, -1.895), (0, -1.90)],
        side=[(.17, .05), (.25, .015), (.34, 0), (.48, 0), (.70, .004), (.80, .014), (.89, .035)], front=[(.17, .07), (.23, .02), (.30, 0), (.53, 0), (.556, .014), (.578, .042), (.73, .048), (.85, .08)], rear=[(.17, .09), (.26, .025), (.34, 0), (.54, 0), (.565, .006), (.60, .014), (.89, .048)],
        top=[(2.04, .722), (1.89, .748), (1.32, .81), (.9, .847), (.5, .858), (-1.0, .864), (-2.0, .86)], crown=[(-2.0, .004), (.7, .022), (1.4, .022), (2.04, .012)], roll=.025,
        belt=[(0, .965, .855), (.40, .94, .853), (.65, .85, .85), (.745, .64, .852), (.765, 0, .857), (.765, -1.0, .862), (.72, -1.62, .865), (.47, -1.775, .865), (0, -1.80, .865)],
        roof=[(0, .365, 1.344), (.36, .345, 1.342), (.55, .29, 1.336), (.625, .14, 1.348), (.645, -.3, 1.361), (.64, -.85, 1.358), (.60, -1.05, 1.348), (.40, -1.14, 1.338), (0, -1.16, 1.338)], H=.50, kA=2, roofcrown=.035, bulge=.008, back=dict(w=.55, b0=.04, top=.065), pillar=.035,
        hood_w=[(.70, .5), (.70, 1.4), (.69, 2.5)], prepare=prepare, cowl_w=.62, floor=.25, firewall=.90, cabin_back=-1.20, dash=(.50, .865), dash_deep=.36, drive_x=-.34, wheel_at=(-.34, .33, .785), tilt=22, wheel_r=.165, console=(-.36, .5, .25, .38), w=.09, screen=False, inside=('#26282b', '#2b2d30', '#a31f22', '#202225'), posts=[-.30], trim_from=-.70, dash_accent='#17181a',
        doors=[], sill_skin=('carpaint', 'trim'), handlec='#17181a', nose_split=.562, sideglass=[], pose='chair', lipout=.002, step=(.23, .135), cabstep=(.30, .25), k1=4.6,
        seats=[('driver', -.34, -.13, .43, .48, 'single', 20), ('front', .34, -.13, .43, .48, 'single', 20)], seatback=.56, door_of=[('driver', 'door_fl'), ('front', 'door_fr')], exhaust=[dict(point=[-.45, -1.945, .285], dir=[0, -1, -.1])],
        parts=dict(hood=((0, .99, .875), (1, 0, 0), dict(lim=[0, 55])), hatch=((0, -1.16, 1.337), (-1, 0, 0), dict(lim=[0, 75]))))
def rect(a0, a1, z0, z1, r=.012): return poly((a0, z0), (a1, z0), (a1, z1), (a0, z1), r=r, k=3)
def lighter(su):
    """The middle level lays outlines with fewer corners."""
    f = su.panel; su.panel = lambda m, g, slot, color, lod=0, *a, **k: f(m, g.simplify(.008) if lod == 1 else g, slot, color, lod, *a, **k)
def prepare(S, C):
    for su in (S.body, S.cab, S.deck, S.roof): lighter(su)
    ua = S.ua; L = S.L
    holes = unary_union([box(x0, y0, x1, y1) for x0, x1, y0, y1 in HOOD_HOLES])                        # the louvres are real openings in the hood
    f = S.deck.panel; S.deck.panel = lambda m, g, slot, color, lod=0, *a, **k: f(m, g.difference(holes) if lod == 0 and slot == 'carpaint' else g, slot, color, lod, *a, **k)
    turn = rect(.50, .735, .475, .537); hole = circle(.585, .37, .05, 16)
    C['front_end'] = dict(lamp_y=1.81,
        lamps=[(rect(*LAMPBOX), 'head', dict(bucket='#0d0e10', lens=False, depth=.012)), (turn, 'turn', dict(depth=.02, parts=[(turn.buffer(-.006), 'turn', .004)]))],
        grilles=[(rect(*GRILLE), dict(kind='slats', n=4, t=.008, color='#303336', depth=.04)), (poly((-.44, .26), (.44, .26), (.40, .50), (-.40, .50), r=.02), dict(kind='mesh', n=4, nx=10, t=.008, color='#2b2e31', depth=.06)), (hole, dict(kind='open', depth=.07))])
    t = rect(L - .815, L - .615, .62, .845); part = lambda z0, z1: t.intersection(box(-9, z0, 99, z1)).buffer(-.008)
    C['rear_end'] = dict(bumper=.565, part='hatch', cabpart='hatch', lamps=[(t, 'tail', dict(parts=[(part(.77, 9), 'brake', .012), (part(.695, .77), 'turn', .012), (part(0, .695), 'reverse', .012)], depth=.03))],
        lid=lambda S: S.wrap(L - .575, L + .575, .60), deck=lambda S: box(-.60, -9, .60, -1.60), hatch=lambda S: shapely.box(S.cu[-1] - .615, -.05, S.cu[-1] + .615, S.H - .02))
    # doors: the rear one reaches back to the pillar, follows the arch below and has the quarter pane inside it
    side = lambda y0, y1: S.side_poly([(y0, .78), (y1, .78), (y1, 1.46), (y0, 1.46)])
    under = lambda ya, front: S.body_poly(outline(ya, front).buffer(CUT).exterior.coords)
    C['doors'] = [(('f', .73, SEAM, .29, [(.64, .887), (.285, 1.285), (-.255, 1.292), (-.255, .887)], 'front', CARD), dict(seam=side(.82, SEAM - .003), cutout=under(1.24, True), frame=.035, zb=.805)),
                  (('r', SEAM, -1.25, .29, [(-.335, .887), (-.335, 1.292), (-.915, 1.285), (-1.20, .887)], 'front', CARD), dict(seam=side(SEAM + .003, -1.6), cutout=under(-1.24, False), frame=.035, zb=.805))]
def spokes(R): return [Polygon([(R * r * math.cos(2 * math.pi * i / 15 + t), R * r * math.sin(2 * math.pi * i / 15 + t)) for r, t in ((.34, -.10), (.87, -.145), (.87, .145), (.34, .10))]) for i in range(15)]
def slant(ya, yb, k, z0=.31, z1=.93):
    """Band leaning rearward going down: ya, yb its front and rear edge at z = .90, k metres back per metre down."""
    return Polygon([(ya + k * (z1 - .9), z1), (yb + k * (z1 - .9), z1), (yb - k * (.9 - z0), z0), (ya - k * (.9 - z0), z0)])
FRONT_BAND = slant(1.72, 1.41, .5)                                                                     # hood to front arch
MID_BAND = slant(1.00, .70, .55)                                                                       # windscreen base to sill
EDGE_LINE = slant(.695, .555, .55)                                                                     # the broad yellow beside it
REAR_BAND = Polygon([(-1.04, .93), (-1.44, .93), (-1.62, .35), (-1.22, .35)])                          # carries on from the rear pillar
def outline(ya, front):
    """Side view of a blister: flat top, rounded corners, running into the bumper."""
    if front: p = [(ya + .70, .08), (ya + .70, .50), (ya + .62, .63), (ya + .42, .725), (ya - .35, .73), (ya - .455, .62), (ya - .47, .08)]
    else: p = [(ya + .47, .08), (ya + .46, .575), (ya + .40, .725), (ya - .36, .73), (ya - .52, .64), (ya - .62, .53), (ya - .625, .08)]
    return Polygon(p).buffer(-.055, join_style='mitre').buffer(.055, quad_segs=5)
def painted(b, P, N, Q, sx):
    """One triangle of a blister, cut along the bands as they are seen from the side, so they run on from the body unbroken."""
    F = np.array([sx, 1, 1.]); tp = Polygon(Q)
    def emit(W, slot, col):
        p = (W @ P) * F; n = (W @ N) * F / np.maximum(np.linalg.norm(W @ N, axis=1), 1e-9)[:, None]; g = np.cross(p[1] - p[0], p[2] - p[0]); ln = np.linalg.norm(g)
        if ln > 1e-9:                                                                                  # a sliver on a corner takes its own normal
            g = g / ln; g = g if g @ n.sum(0) > 0 else -g
            if g @ unit(n.mean(0)) < .7: n = np.tile(g, (3, 1))
        b.tri(p, n, slot, col)
    bands = ((FRONT_BAND, 'carpaint', 'trim'), (MID_BAND, 'carpaint', 'trim'), (EDGE_LINE, 'paint', YELLOW), (REAR_BAND, 'carpaint', 'trim'))
    if tp.area < 2e-6 or not any(g.intersects(tp) and g.intersection(tp).area > 1e-6 for g, *_ in bands):
        c = Point(Q.mean(0)); emit(np.eye(3), *next(((s, q) for g, s, q in bands if g.contains(c)), ('carpaint', 'accent'))); return
    inv = np.linalg.inv(np.vstack([Q.T, [1, 1, 1]])); rest = tp; pieces = []
    for g, s, q in bands: pieces.append((tp.intersection(g), s, q)); rest = rest.difference(g)
    pieces.append((rest, 'carpaint', 'accent'))
    for g, s, q in pieces:
        for h in getattr(g, 'geoms', [g]):
            if h.geom_type != 'Polygon' or h.area < 1e-7: continue
            for t in shapely.constrained_delaunay_triangles(h).geoms:
                c = np.array(t.exterior.coords)[:3]; emit((inv @ np.vstack([c.T, [1, 1, 1]])).T, s, q)
def flare(K, lod, ya, front):
    """Blister that swells out of the panel: soft shoulder, flat face, running into the bumper."""
    b = K.m('body', lod); S = K.S; Pg = outline(ya, front); n = (23, 13, 7)[lod]; o = np.array([ya, ZC]); G = [[] for _ in range(7)]
    bx = lambda y, z: float(S.body.P(S.ua(min(y, 1.93) if y > 0 else max(y, -1.85)), min(z, float(S.top(y)) - .035))[0, 0])
    for t in np.linspace(-.2, math.pi + .2, n):
        d = np.array([math.cos(t), math.sin(t)]); hit = LineString([o, o + d * 2]).intersection(Pg.exterior); q = max((np.array(g.coords[0]) for g in getattr(hit, 'geoms', [hit])), key=lambda p: np.linalg.norm(p - o)); a = o + d * ARCH
        def xf(y):                                                                                    # the face comes down to the panel at both ends
            fwd, back = ((.42, .70), (.33, .47)) if front else ((.33, .47), (.40, .63))
            r = y - ya; lo, hi = fwd if r > 0 else back; w = float(smooth01((abs(r) - lo) / (hi - lo))); end = bx(y, .5) + (.016 if (r > 0) == front else .008)
            return XF * (1 - w) + end * w
        gap = lambda g: min(g, .42 * float(np.linalg.norm(q - a)))
        rows = [(q + d * .058, None), (q + d * .030, .40), (q + d * .006, .80), (q - d * gap(.026), 1.), (a + d * gap(.028), 1.), (a, -1), (a + d * .006, -2)]
        for k, (p, w) in enumerate(rows):
            y, z = p; z = max(z, .19); body = bx(y, z); face_ = max(xf(y), body + .006)
            x = body - .004 if w is None else face_ - .014 if w == -1 else .775 if w == -2 else body + (face_ - body) * w
            G[k].append((x, y, z))
    G = np.array(G); use = ((0, 1, 2, 3, 4, 5, 6), (0, 2, 3, 5), (0, 4))[lod]; G = G[list(use)]; K_ = len(G); NQ = np.zeros_like(G)
    for k in range(K_ - 1):
        for i in range(n - 1):
            w = np.cross(G[k, i + 1] - G[k + 1, i], G[k + 1, i + 1] - G[k, i]); w /= max(np.linalg.norm(w), 1e-12); NQ[k:k + 2, i:i + 2] += w
    NQ /= np.maximum(np.linalg.norm(NQ, axis=2), 1e-12)[..., None]
    if NQ[min(1, K_ - 1), n // 2] @ v(1, 0, 1) < 0: NQ = -NQ
    Q = np.stack([G[..., 1], G[..., 2] + .4 * np.maximum(0, XF - G[..., 0])], -1)                      # where each point lies in the side view of the paint
    for k in range(K_ - 1):
        lip = lod == 0 and use[k + 1] == 6
        for i in range(n - 1):
            for tri in (((k, i), (k, i + 1), (k + 1, i + 1)), ((k, i), (k + 1, i + 1), (k + 1, i))):
                ii = tuple(zip(*tri)); P = G[ii]; N = NQ[ii]
                if np.linalg.norm(np.cross(P[1] - P[0], P[2] - P[0])) < 1e-6: continue
                for sx in (1, -1):
                    if lip: face(b, list(P * [sx, 1, 1]), v(0, ya - P[:, 1].mean(), ZC - P[:, 2].mean()), 'plastic', '#141517')
                    else: painted(b, P, N, Q[ii], sx)
    if lod < 2:
        for i, j in ((0, 1), (n - 1, n - 2)):
            for sx in (1, -1): F = v(sx, 1, 1); face(b, list(G[:, i] * F), (G[2, i] - G[2, j]) * F - Z * .02, 'carpaint', 'accent')
def flap(b, lod, y, sx):
    if lod == 2: return
    x0, x1 = sorted((sx * .68, sx * .895)); b.box(x0, x1, y - .009, y + .009, .075, .37, 'rubber', '#c3141b')
def stripes(K, lod):
    S = K.S; T = ('carpaint', 'trim'); hid = unary_union([S.body_poly(outline(y, f).exterior.coords) for y, f in ((1.24, True), (-1.24, False))])
    on = lambda g: S.body_poly(g.exterior.coords).difference(hid).intersection(S.wrap(0, S.L, .30))
    for P in ([FRONT_BAND, MID_BAND, REAR_BAND] if lod < 2 else [MID_BAND, REAR_BAND]): band(K, lod, on(P), *T)
    if lod == 2: return
    band(K, lod, on(EDGE_LINE), 'paint', YELLOW)
    lo = lambda z0, z1: S.body_poly([(.27, z0), (-1.0, z0), (-1.0, z1), (.27, z1)]).difference(hid).difference(S.body_poly(REAR_BAND.exterior.coords))
    for z0, z1, col in ((.335, .395, T), (.405, .428, ('paint', LINE_GREY)), (.438, .448, T)): band(K, lod, lo(z0, z1), *col)      # low stripes on the doors
    g = Polygon([(.95, 1.70), (.40, 1.47), (.40, 1.18), (.95, 1.39)]).intersection(S.ringp.buffer(-.006))                          # the front band carries on to the hood
    for part, q in (('hood', g.intersection(K.hood)), ('body', g.difference(K.hood.buffer(.006)))):
        for h in getattr(q, 'geoms', [q]):
            if h.geom_type == 'Polygon' and h.area > 1e-4: S.deck.panel(K.m(part, lod), h, *T, lod, gap=0, edge=0, off=(.0025, .008)[lod], mirror=True)
def tyre(K, name, c, sx):
    """Gravel tyre: a carcass, a centre rib with two grooves and separate shoulder blocks."""
    W = K.m(name, 0); r, w = K.C['wheel']; h = w / 2; rim = .236; s = r - rim; col = '#141519'
    W.f = [f for f in W.f if f[1] != 'rubber']
    P = [(-h * .80, rim - .002), (-h * .99, rim + s * .35), (-h, r - s * .30), (-h * .80, r - .013), (-h * .50, r - .011), (-h * .46, r), (h * .46, r), (h * .50, r - .011), (h * .80, r - .013), (h, r - s * .30), (h * .99, rim + s * .35), (h * .80, rim - .002)]
    turned(W, c, P, 22, 'rubber', col, inside=(0, rim + s / 2))
    for q in (-.17, .17): turned(W, c, [(q * h - .005, r + .0006), (q * h + .005, r + .0006)], 22, 'rubber', '#050506', inside=(0, 0))
    for x0, x1, out in ((h * .54, h * .97, 1), (-h * .97, -h * .54, -1)):
        for i in range(18):
            a0 = 2 * math.pi * (i - .34) / 18 - math.pi / 2 + (out > 0) * .12; a1 = a0 + 2 * math.pi * .68 / 18
            pt = lambda x, a, rr: c + v(x, rr * math.cos(a), rr * math.sin(a)); xo, xi = (x1, x0) if out > 0 else (x0, x1)
            face(W, [pt(xi, a0, r), pt(xi, a1, r), pt(xo, a1, r - .006), pt(xo, a0, r - .006)], pt(0, (a0 + a1) / 2, 1) - c, 'rubber', col)
            face(W, [pt(xo, a0, r - .006), pt(xo, a1, r - .006), pt(xo, a1, r - .030), pt(xo, a0, r - .030)], X * out, 'rubber', col)
            for a, k in ((a0, -1), (a1, 1)): face(W, [pt(xi, a, r), pt(xo, a, r - .006), pt(xo, a, r - .025), pt(xi, a, r - .022)], v(0, -math.sin(a), math.cos(a)) * k, 'rubber', col)
def vents(K, lod, top, hd):
    """Louvred openings sunk into the hood."""
    for x0, x1, y0, y1 in HOOD_HOLES:
        n = 3 if x0 < -.3 and x1 > 0 else 5
        if lod: face(hd, [top(x0, y0, .006), top(x1, y0, .006), top(x1, y1, .006), top(x0, y1, .006)], Z, 'rubber', '#0c0c0e'); continue
        face(hd, [top(x0, y0, -.02), top(x1, y0, -.02), top(x1, y1, -.02), top(x0, y1, -.02)], Z, 'rubber', '#08080a')
        for i in range(n):
            y = y0 + (y1 - y0) * (i + .5) / n; dy = (y1 - y0) / n * .30
            face(hd, [top(x0, y - dy, -.015), top(x1, y - dy, -.015), top(x1, y + dy, -.001), top(x0, y + dy, -.001)], v(0, -.5, 1), 'plastic', '#2c2f33')
        g = box(x0, y0, x1, y1); K.S.deck.panel(hd, g.buffer(.012, join_style='mitre').difference(g), 'plastic', '#17181a', 0, gap=0, edge=0, off=.0018)
def bulge(hd, top):
    """Raised middle of the hood: smooth on top, one crisp crease down each side."""
    ys = [1.205, 1.33, 1.60, 1.84, 1.955]; rise = [.003, .036, .040, .024, .002]; xs = (-.385, -.315, -.17, 0, .17, .315, .385)
    R = np.array([[top(x, y, -.003 if abs(x) > .35 else r * (.86 if abs(x) > .3 else 1.) + (.004 if x == 0 else 0)) for x in xs] for y, r in zip(ys, rise)])
    for i, j in ((0, 1), (5, 6)):
        for k in range(len(ys) - 1): q = [R[k, i], R[k, j], R[k + 1, j], R[k + 1, i]]; out = v(np.sign(xs[i]), 0, 1); face(hd, q[:3], out, 'carpaint', 'accent'); face(hd, [q[0], q[2], q[3]], out, 'carpaint', 'accent')
    S_ = R[:, 1:6]; N = np.zeros_like(S_)
    for k in range(len(ys) - 1):
        for i in range(4):
            w = np.cross(S_[k + 1, i + 1] - S_[k, i], S_[k + 1, i] - S_[k, i + 1]); w = unit(w if w[2] > 0 else -w); N[k:k + 2, i:i + 2] += w
    N /= np.linalg.norm(N, axis=2)[..., None]
    for k in range(len(ys) - 1):
        for i in range(4):
            for t in (((k, i), (k, i + 1), (k + 1, i + 1)), ((k, i), (k + 1, i + 1), (k + 1, i))): ii = tuple(zip(*t)); hd.tri(S_[ii], N[ii], 'carpaint', 'accent')
    for k, out in ((0, -1), (-1, 1)): face(hd, list(R[k]), v(0, out, .3), 'carpaint', 'accent')
def extra(K, lod):
    b = K.m('body', lod); S = K.S; h = K.m('hatch', lod); hd = K.m('hood', lod); L = S.L; paint = ('carpaint', 'accent'); flat = Surf.panel; black = BLACKOUT
    for y, front in ((1.24, True), (-1.24, False)):
        flare(K, lod, y, front)
        for sx in (1, -1): flap(b, lod, y - (.50 if front else .47), sx)
    stripes(K, lod)
    for y, front in ((1.24, True), (-1.24, False)):                                                   # the body behind the blisters, where the doors were cut back
        uncut = S.wrap(S.ua(.73 if front else SEAM), S.ua(SEAM if front else -1.25), .29).difference(K.arches(.012))
        q = uncut.intersection(S.body_poly(outline(y, front).buffer(CUT + .006).exterior.coords))
        for g in getattr(q, 'geoms', [q]):
            if g.geom_type == 'Polygon' and g.area > 1e-4: flat(S.body, b, g, *paint, lod, gap=0, edge=0, off=-.002, mirror=True)
    # wing: a blade over the top edge of the hatch on two posts with feet on the window frame
    wy, wz = -1.285, 1.437
    rbox(h, -.56, .56, wy - .10, wy + .08, wz - .017, wz + .019, .014, *paint, along='x', k=1) if lod < 2 else h.box(-.56, .56, wy - .10, wy + .08, wz - .017, wz + .019, *paint)
    if lod < 2:
        lipq = [v(-.55, wy - .103, wz + .015), v(.55, wy - .103, wz + .015), v(.55, wy - .128, wz + .047), v(-.55, wy - .128, wz + .047)]
        for d in (-1, 1): face(h, lipq, v(0, d, d * .4), 'plastic', '#141517')
        for sx in (1, -1):
            h.box(*sorted((sx * .556, sx * .574)), wy - .115, wy + .075, wz - .028, wz + .05, 'plastic', '#17181a')
            x = sx * .43; a = S.cab.P(S.cu[-1] - .43, S.H - .052)[0] * [sx, 1, 1]; c = S.cab.P(S.cu[-1] - .43, S.H - .006)[0] * [sx, 1, 1]; a[0] = c[0] = x
            sec = lambda dx: [a + X * dx, c + X * dx, v(x + dx, wy + .035, wz - .012), v(x + dx, wy - .06, wz - .012)]
            loft(h, [sec(-.011), sec(.011)], *paint, smooth=False)
            n = unit(v(0, -.55, 1)); face(h, [p + n * .005 for p in (a + v(-.028, -.008, 0), a + v(.028, -.008, 0), c + v(.028, .008, 0), c + v(-.028, .008, 0))], n, 'plastic', '#2a2c2f')
    if lod == 2: return
    K.mirror(lod, .60, .905, size=(.085, .058), stalk=.04, color='#17181a')
    K.plate(h, S.body.P(L, .73)[0] + v(0, -.006, 0), (0, -1, .03), lod)
    # matt black window frames, door pillar and rear pillar edge: one dark band along the side
    above = lambda g: g.intersection(box(-9, .001, 99, S.H))
    for n, w in zip(('f', 'r'), K.win):
        up = K.door_g[n][1]; S.cab.panel(K.m(f'door_{n}r', lod), above(up.difference(w.buffer(-.002))), *black, lod, gap=0, edge=0, off=(.0016, .013)[lod], mirror=True, twin=K.m(f'door_{n}l', lod))
    S.cab.panel(K.m('door_rr', lod), S.side_poly([(-.805, .87), (-.84, .87), (-.84, 1.31), (-.805, 1.31)]).intersection(K.win[1]), *black, lod, gap=0, edge=0, off=(.001, .016)[lod], inner=(.016, *black) if lod == 0 else None, mirror=True, twin=K.m('door_rl', lod))
    edge = S.side_poly([(-.90, 1.325), (-1.005, 1.315), (-1.30, .88), (-1.16, .88)]).difference(K.door_g['r'][1])
    S.cab.panel(b, edge, *black, lod, gap=0, edge=0, off=(.0062, .015)[lod], mirror=True)
    S.cab.panel(b, S.side_poly([(SEAM + .025, .875), (SEAM - .025, .875), (SEAM - .025, 1.31), (SEAM + .025, 1.31)]), *black, lod, gap=0, edge=0, off=(.0006, .012)[lod], mirror=True)      # the pillar between the doors
    # the rear band: down the roof and pillar into the band on the rear door
    q = S.side_poly([(-.80, 1.39), (-1.10, 1.39), (-1.46, .875), (-1.04, .875)]).difference(K.door_g['r'][1].buffer(.004)).difference(edge.buffer(.002))
    S.cab.panel(b, q, 'carpaint', 'trim', lod, gap=0, edge=0, off=(.0045, .012)[lod], mirror=True, step=(.07, .07) if lod == 0 else None)
    for roof in (poly((-.8, .20), (.8, -.02), (.8, -.30), (-.8, -.08)), rect(-.8, .8, -1.12, -.82)):
        S.roof.panel(b, roof.intersection(S.rringp.buffer(-.012)), 'carpaint', 'trim', lod, gap=0, edge=0, off=(.004, .012)[lod], step=(.14, .12))
    # rear door trim: the kit sets armrest and pull for a door with a straight back edge; this one is cut round the arch
    if lod == 0:
        for sx, n in ((1, 'r'), (-1, 'l')):
            M = K.m('door_r' + n, 0); M.f = []; x0 = float(S.body.P(S.ua(-.6), .62)[0, 0]) - .076; f_ = lambda a_, b_: sorted((sx * a_, sx * b_))
            rbox(M, *f_(x0 - .065, x0 + .01), -.78, -.40, .60, .645, .015, 'plastic', CARD[1], along='y'); rbox(M, *f_(x0 - .014, x0 + .006), -.80, -.38, .69, .775, .01, 'fabric', CARD[2], along='y')
            pipe(M, [v(sx * (x0 - .006), -.40, .73), v(sx * (x0 - .03), -.43, .735), v(sx * (x0 - .03), -.51, .735)], .006, 6, 'chrome', ALU); disc(M, v(sx * (x0 - .003), -.41, .43), .07, -X * sx, 14, 'plastic', '#101113')
            W = np.array([S.body.P(S.ua(y), float(S.top(y)) - .012)[0] for y in np.linspace(SEAM - .02, -1.21, 6)]); N_ = W - X * .10
            quads(M, [W * [sx, 1, 1] + Z * .004, N_ * [sx, 1, 1], N_ * [sx, 1, 1] - Z * .045], 'plastic', CARD[1], close=False, inside=v(sx * .85, -.75, .55))
    # hood
    def top(x, y, up=0.): p = S.deck.P(x, y)[0]; return p + v(0, 0, up)
    bulge(hd, top); vents(K, lod, top, hd)
    # front: four flush round lamps with slim white rings round dark glass
    r = .068
    if lod == 1: flat(S.body, b, rect(*LAMPBOX), 'plastic', '#0d0e10', 1, gap=0, edge=0, off=.006, mirror=True)
    for x in LAMPX:
        if lod == 1:
            o = circle(x, .644, r, 12); inn = circle(x, .644, r - .012, 12)
            flat(S.body, b, o.difference(inn), 'lamp', LAMP['head'], 1, gap=0, edge=0, off=.012, mirror=True); flat(S.body, b, inn, 'plastic', '#1b262e', 1, gap=0, edge=0, off=.012, mirror=True); continue
        for sx in (1, -1):
            F = v(sx, 1, 1); p = S.body.P(x, .644)[0] * F; n = unit(S.body.N(x, .644)[0] * F)
            turned(b, p, [(-.012, r), (.001, r), (.0025, r - .004), (-.008, r - .009)], 16, 'lamp', LAMP['head'], axis=n, inside=(-.012, r - .004))
            disc(b, p - n * .006, r - .0085, n, 16, 'chrome', '#111a22'); disc(b, p - n * .0052, r * .52, n, 12, 'chrome', '#4a5862', r * .40); disc(b, p - n * .0048, r * .15, n, 10, 'chrome', '#8d9aa2')
    g = rect(*GRILLE, r=0)
    flat(S.body, b, g.buffer(.008, join_style='mitre').difference(g.buffer(-.004, join_style='mitre')), 'paint', ORANGE, lod, gap=0, edge=.015 if lod == 0 else 0, off=(.005, .010)[lod])
    y0 = float(S.body.P(0, .65)[0, 1]); b.box(-.012, .012, y0 - .02, y0 + .012, GRILLE[2], GRILLE[3], 'paint', ORANGE)
    # black splitter under the nose
    xs = [-.855, -.74, -.45, 0, .45, .74, .855]; yy = [1.915, 1.995, 2.012, 2.018, 2.012, 1.995, 1.915]
    loft(b, [[v(x, y, .185), v(x, y, .222), v(x * .96, y - .14, .222), v(x * .96, y - .14, .185)] for x, y in zip(xs, yy)], 'plastic', '#131416', smooth=False)
    # number square with a thin outline, and words of our own on light patches
    sq = S.body_poly([(.42, .45), (-.04, .45), (-.04, .815), (.42, .815)])
    band(K, lod, sq, 'paint', '#a2a7ac')
    if lod == 0: S.body.panel(K.m('door_fr', 0), sq.difference(sq.buffer(-.012, join_style='mitre')), 'paint', '#25282c', 0, gap=0, edge=0, off=.0046, mirror=True, twin=K.m('door_fl', 0))
    for y_a, y_b, z0, z1 in ((-.355, -.775, .648, .724), (-.41, -.72, .553, .619)): band(K, lod, S.body_poly([(y_a, z0), (y_b, z0), (y_b, z1), (y_a, z1)]), 'paint', '#dfe0dc')
    if lod == 0:
        words(K, '24', .19, .515, .235, '#101113', 'door_f', off=.0065)
        words(K, 'QUABBIN OIL', -.565, .662, .048, '#1c2a52', 'door_r', off=.0062)
        words(K, 'NOTCH TIRE', -.565, .567, .040, '#a31f22', 'door_r', off=.0062)
    else:
        for sx, q_ in ((1, 'r'), (-1, 'l')):
            p = S.body.P(S.ua(.19), .515)[0] * [sx, 1, 1]; label(K.m('door_f' + q_, 1), '24', p + X * sx * .016, v(0, sx, 0), Z, .235, '#101113', gap=0)
    # rear: a crease on the bumper, a black lower insert and a round pipe clear of it
    flat(S.body, b, S.wrap(L - .70, L + .70, .452, .480), *paint, lod, gap=0, edge=.014 if lod == 0 else 0, off=.012)
    flat(S.body, b, S.wrap(L - .70, L + .70, .440, .452), 'plastic', '#26282a', lod, gap=0, edge=0, off=.004)
    flat(S.body, b, S.wrap(L - .66, L + .66, .195, .372), 'plastic', '#151618', lod, gap=0, edge=.01 if lod == 0 else 0, off=.009)
    ye = float(S.body.P(L - .45, .285)[0, 1]); k = 12 if lod == 0 else 6
    rod(b, (-.45, ye + .18, .285), (-.45, ye - .052, .285), .036, k, 'metal', '#a4a8ab', False); disc(b, (-.45, ye - .046, .285), .029, (0, -1, 0), k, 'plastic', '#08080a')
    if lod == 0: turned(b, v(-.45, ye - .052, .285), [(0, .036), (0, .029)], 12, 'metal', '#c4c8ca', axis=(0, 1, 0), inside=(.05, .03))
    # roof antenna
    p = S.roof.P(.18, -.45)[0]; rod(b, p, p + v(0, -.07, .215), .0045, (5, 3)[lod], 'plastic', '#17181a')
    if lod == 1:
        for part, pane in (('body', K.ws), ('hatch', K.bl)): flat(S.cab, K.m(part, 1), pane.difference(pane.buffer(-.035, join_style='mitre')), *black, 1, gap=0, edge=0, off=.012)
        for sx in (1, -1): rod(b, v(sx * .62, -.34, .28), v(sx * .54, -.34, 1.27), .022, 4, 'metal', '#c9ccce')
        return
    # roll cage, seen through the glass
    cage = lambda *p: pipe(b, list(p), .020, 4, 'metal', '#c9ccce', caps=False)
    for sx in (1, -1):
        cage(v(sx * .66, -.34, .27), v(sx * .65, -.34, .90), v(sx * .565, -.34, 1.25), v(sx * .48, -.34, 1.29))
        cage(v(sx * .665, .72, .30), v(sx * .665, .66, .86), v(sx * .535, .27, 1.275), v(sx * .53, -.34, 1.285))
        cage(v(sx * .53, -.34, 1.285), v(sx * .55, -1.02, 1.265), v(sx * .60, -1.50, .79))
        cage(v(sx * .66, .66, .52), v(sx * .66, -.33, .40))
    cage(v(-.48, -.34, 1.29), v(.48, -.34, 1.29)); cage(v(-.535, .27, 1.275), v(.535, .27, 1.275)); cage(v(-.63, -.355, .30), v(.55, -.355, 1.24)); cage(v(-.55, -.37, 1.24), v(.63, -.37, .30)); cage(v(-.60, -.35, .80), v(.60, -.35, .80))
    # bucket seats: side wings at the shoulders and hips, and belts
    a_ = math.radians(20); d = v(0, -math.sin(a_), math.cos(a_)); nr = v(0, math.cos(a_), math.sin(a_))
    for x in (-.34, .34):
        o = v(x, -.275, .43)
        for sx in (1, -1):
            loft(b, [[o + d * t + nr * a + X * sx * (w + e) for a, e in ((-.06, 0), (-.06, .045), (f, .035), (f, .0))] for t, w, f in ((.06, .20, .10), (.34, .215, .09), (.55, .225, .06), (.66, .15, .02))], 'plastic', '#17181a')
            face(b, [o + d * t + nr * .048 + X * (sx * .085 + e) for t, e in ((.04, -.024), (.04, .024), (.56, .024), (.56, -.024))], nr, 'fabric', '#1d4fbf')
    # competition dash: a flat black panel with a few switches over the road car's radio and glovebox
    yd, zd = K.C['dash']; dk = ('rubber', '#0d0e0f')
    face(b, [v(a, yd - .026 + .05 * (abs(a) / .66) ** 2, c) for a, c in ((-.14, zd - .30), (.66, zd - .30), (.66, zd - .055), (-.14, zd - .055))], -Y, *dk)
    face(b, [v(a, yd - .024, c) for a, c in ((-.68, zd - .30), (-.52, zd - .30), (-.52, zd - .075), (-.68, zd - .075))], -Y, *dk)
    for a, col in ((-.08, '#c01a1a'), (-.02, '#d8d8d2'), (.04, '#d8d8d2'), (.10, '#d8d8d2'), (.16, '#e8b814'), (.34, '#c01a1a')):
        b.box(a - .016, a + .016, yd - .042, yd - .026, zd - .145, zd - .11, 'plastic', '#3a3d40', 'b'); rod(b, v(a, yd - .042, zd - .128), v(a, yd - .062, zd - .115), .0055, 6, 'chrome', col)
    b.box(.25, .52, yd - .034, yd - .026, zd - .265, zd - .18, 'metal', '#5c6064', 'b')
    for c, col in ((.28, '#c01a1a'), (.35, '#d97a14'), (.42, '#1c3fd0'), (.47, '#e9e9e2')): face(b, [v(c + e, yd - .0345, zd + f) for e, f in ((0, -.245), (.028, -.245), (.028, -.20), (0, -.20))], -Y, 'lamp', col)
    # red tow eyes and two catches on the hood
    for y, out_ in ((1.985, 1), (-1.875, -1)): pipe(b, [v(.52 + .035 * math.cos(t), y + out_ * (.02 + .03 * math.sin(t)), .235) for t in np.linspace(0, math.pi, 6)], .010, 5, 'metal', '#c01a1a')
    for sx in (1, -1): p = top(sx * .50, 1.84, .004); rod(hd, p, p + v(0, 0, .02), .016, 8, 'chrome', ALU)
    hb = S.cab.P(S.cu[-1], .05)[0]; face(h, [hb + v(-.28, -.006, 0), hb + v(.28, -.006, 0), hb + v(.28, -.006, .022), hb + v(-.28, -.006, .022)], -Y, 'lamp', LAMP['brake'])
    for n, sx, y in (('fr', 1, 1.24), ('fl', -1, 1.24), ('rr', 1, -1.24), ('rl', -1, -1.24)): tyre(K, 'wheel_' + n, v(sx * .76, y, .315), sx)
def vehicle(): return assemble(NAME, __doc__.strip(), spec(), spokes, RIM_WHITE, .236, extra, cap='#b9bdc0', deep=.028)
