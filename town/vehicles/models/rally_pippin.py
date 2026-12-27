"""Pippin: a small three-door hatchback of about 2002 in light rally trim. White floating roof, black glasshouse, oval lamps in a clamshell hood, black arch bands."""
from _car import *
from _car import _sector, _dist
import shapely.affinity
from scipy.spatial import cKDTree
NAME = 'rally_pippin'; WHITE, BLK = '#e9e9e3', '#17181a'
GLOSS, RIMW, CREAM, SILVER = '#0a0b0d', '#e6e6e0', '#ece8d6', '#e2e6e8'
COLORS = [('red, white roof', '#b80014', WHITE), ('dark green, white roof', '#17402c', WHITE), ('silver blue, black roof', '#8ea7ba', '#1b1c1e'), ('yellow, black roof', '#e3b516', '#1b1c1e')]
CLAIM = dict(like='a small three-door hatchback of 2001 to 2006, raised 40 mm for gravel', length=(3.55, 3.82), width=(1.85, 2.05), height=(1.40, 1.51), wheelbase=(2.44, 2.50), source='small premium three-door hatchbacks of the period: 3.63 m long, 1.69 m wide without mirrors, 1.42 m high, 2.47 m wheelbase; 40 mm rally lift')
CARD = ('#2b2d30', '#1f2022', '#7a161a')
AX = 1.235
NUMBER = '23'

def spec():
    return dict(half=.832, track=1.46, wheel=(.305, .205), axles=(AX, -AX), arch=.352, archup=.015, z0=.19, sill=.37, bumper=.55, drive='f', lock=38, tub=.50,
        plan=[(0, 1.90), (.30, 1.885), (.52, 1.845), (.68, 1.755), (.775, 1.61), (.822, 1.36), (.832, 1.0), (.828, 0), (.832, -1.0), (.826, -1.35), (.80, -1.55), (.73, -1.67), (.55, -1.722), (.30, -1.735), (0, -1.737)],
        side=[(.17, .07), (.25, .03), (.34, .006), (.52, 0), (.76, .004), (.90, .016), (1.02, .036)], front=[(.17, .09), (.24, .035), (.32, 0), (.52, 0), (.62, .020), (.72, .060), (.80, .108), (.90, .180)], rear=[(.17, .09), (.28, .02), (.40, 0), (.66, 0), (.80, .012), (.95, .035), (1.04, .05)],
        top=[(1.91, .775), (1.86, .812), (1.81, .857), (1.70, .893), (1.50, .914), (1.2, .93), (.86, .948), (.4, .955), (-.3, .975), (-1.2, 1.005), (-1.75, 1.008)], crown=[(-1.75, .004), (.4, .018), (1.0, .04), (1.5, .032), (1.9, .01)], roll=.05, deckround=.36,
        belt=[(0, .87, .962), (.40, .83, .96), (.66, .69, .958), (.745, .44, .962), (.765, -.2, .985), (.76, -1.05, 1.012), (.715, -1.50, 1.018), (.45, -1.645, 1.018), (0, -1.675, 1.018)],
        roof=[(0, .48, 1.40), (.36, .465, 1.40), (.565, .385, 1.398), (.645, .20, 1.402), (.665, -.3, 1.412), (.66, -1.0, 1.405), (.615, -1.33, 1.395), (.40, -1.43, 1.39), (0, -1.45, 1.39)], H=.43, kA=2, roofcrown=.048, roofround=.3, bulge=.012, back=dict(w=.56, b0=.04, top=.075), pillar=.010, header=.030,
        hood_w=[(.70, .5), (.745, 1.35), (.74, 2.2)], prepare=prepare, cowl_w=.64, floor=.28, firewall=.95, cabin_back=-1.25, dash=(.56, .95), dash_deep=.28, drive_x=-.35, wheel_at=(-.35, .39, .86), tilt=24, wheel_r=.18, console=(-.36, .52, .28, .44), w=.09, inside=('#25272a', '#2b2d30', '#202124', '#b9b7af'), posts=[-.66], dash_accent='#1a1b1d', screen=False, step=(.25, .15), cabstep=(.27, .22), k1=8.0,
        doors=[(('f', .57, -.64, .37, [(.555, .992), (.33, 1.305), (.25, 1.345), (-.10, 1.355), (-.57, 1.352), (-.585, 1.012)], 'front', CARD), dict(handle=False, frame=.022))],
        roof_skin=('carpaint', 'trim'), bumper_skin=('plastic', BLK), rbumper_skin=('carpaint', 'accent'), nose_split=.278, lip=('plastic', BLK), lipout=.004, sideglass=[], pose='chair', trim_from=-.62,
        seats=[('driver', -.35, -.14, .48, .47, 'single'), ('front', .35, -.14, .48, .47, 'single')], seatback=.58, door_of=[('driver', 'door_fl'), ('front', 'door_fr')], exhaust=[dict(point=[-.30, -1.77, .25], dir=[0, -1, -.05])],
        bay_w=.44, parts=dict(hood=((0, 1.84, .56), (-1, 0, 0), dict(lim=[0, 48])), hatch=((0, -1.45, 1.39), (-1, 0, 0), dict(lim=[0, 80]))))

SEAM = .545
def bead(m, surf, ab, w, h, off=.002, slot='chrome', color=SILVER, closed=False, k=5, step=.05, mirror=False, twin=None, taper=True):
    """Half-round moulding with smooth normals along a line in (a, b) of a surface; w: its width, h: its height."""
    ab = np.asarray(ab, float)
    if closed: ab = np.vstack([ab, ab[:1]])
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(ab, axis=0), axis=1))]; n = max(2, int(math.ceil(d[-1] / step)))
    t = np.unique(np.r_[np.linspace(0, d[-1], n + 1), d[1:-1] if len(ab) < 12 else []]); t = t[np.r_[True, np.diff(t) > .006]]; t[-1] = d[-1]
    a, b = np.interp(t, d, ab[:, 0]), np.interp(t, d, ab[:, 1]); P, N = surf.P(a, b), surf.N(a, b); K_ = len(P)
    if closed: T = np.roll(P[:-1], -1, 0) - np.roll(P[:-1], 1, 0); T = np.vstack([T, T[:1]])
    else: T = np.gradient(P, axis=0)
    T /= np.maximum(np.linalg.norm(T, axis=1), 1e-9)[:, None]; S_ = np.cross(N, T); S_ /= np.maximum(np.linalg.norm(S_, axis=1), 1e-9)[:, None]; sc = np.ones(K_)
    if not closed and taper and K_ > 2: sc[0] = sc[-1] = .45
    R, Q = [], []
    for th in np.linspace(0, math.pi, k):
        c, s_ = math.cos(th), math.sin(th); R.append(P + S_ * (c * w / 2 * sc)[:, None] + N * (off + h * s_ * sc)[:, None]); q = N if k == 2 else S_ * c / (w / 2) + N * max(s_, .12) / h; Q.append(q / np.linalg.norm(q, axis=1)[:, None])
    if off > .004 and k >= 4:                                                                                         # a foot down to the surface
        for i, at in ((0, 0), (k - 1, len(R))): R.insert(at, R[0 if at == 0 else -1] - N * off); Q.insert(at, Q[0 if at == 0 else -1])
    for sx in ((1, -1) if mirror else (1,)):
        M = m if sx == 1 or twin is None else twin; F = np.array([sx, 1, 1.])
        for r in range(len(R) - 1):
            for i in range(K_ - 1):
                p = [R[r][i] * F, R[r][i + 1] * F, R[r + 1][i + 1] * F, R[r + 1][i] * F]; q = [Q[r][i] * F, Q[r][i + 1] * F, Q[r + 1][i + 1] * F, Q[r + 1][i] * F]
                for j in ((0, 1, 2), (0, 2, 3)): M.tri([p[x] for x in j], [q[x] for x in j], slot, color)
        if not closed and k > 2:
            for i, sg in ((0, -1), (K_ - 1, 1)):
                e = [r_[i] * F for r_ in R]; nn = T[i] * F * sg
                for j in range(1, len(e) - 1): M.tri([e[0], e[j], e[j + 1]], [nn] * 3, slot, color)
def outline(g, n):
    """n points evenly round an outline."""
    r = g.exterior; return np.array([r.interpolate(r.length * i / n).coords[0] for i in range(n)])
def flat(m, surf, a, z0, z1, off, slot, color):
    """A ribbon that follows the surface from a[0] to a[-1]."""
    a = np.asarray(a, float)
    for i in range(len(a) - 1):
        A = np.array([a[i], a[i + 1], a[i + 1], a[i]]); Bz = np.array([z0, z0, z1, z1]); N = surf.N(A, Bz); p = surf.P(A, Bz) + N * off
        for j in ((0, 1, 2), (0, 2, 3)): m.tri(p[list(j)], N[list(j)], slot, color)

def oval(a, b, ra, rb, tilt=0., n=28):
    return shapely.affinity.rotate(Polygon([(a + ra * math.cos(t), b + rb * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]), tilt, origin=(a, b))

def clamshell(S, C, a1):
    """The nose above the bumper belongs to the hood: what the kit lays there is split off and collected in C['clam']."""
    C['clam'] = [KMesh('clam') for _ in range(3)]; z = SEAM; region = Polygon([(-a1, 9), (-a1, z + .09), (-a1 + .03, z + .03), (-a1 + .10, z), (a1 - .10, z), (a1 - .03, z + .03), (a1, z + .09), (a1, 9)]); orig = S.body.panel
    def panel(m, g, slot, color, lod=0, gap=.004, edge=.018, **kw):
        S.body.la = np.repeat([S.L - .52, S.L - .24, S.L, S.L + .24, S.L + .52], 2) if lod == 1 else None        # the middle level needs cuts round the tail, or its big faces fold
        if m.name != 'body' or not g.intersects(region): return orig(m, g, slot, color, lod, gap=0 if m.name == 'hood' else gap, edge=edge, **kw)
        cut_ = .0035 if lod == 0 else 0; inside = g.intersection(region.buffer(-cut_)); out = g.difference(region.buffer(cut_))
        if not out.is_empty: orig(m, out, slot, color, lod, gap=gap, edge=edge, **kw)
        if not inside.is_empty: orig(C['clam'][lod], inside, slot, color, lod, gap=0, edge=0, **dict(dict(step=(.11, .085)) if lod == 0 else {}, **kw))        # a fine grid: the nose curves both ways
        return g
    S.body.panel = panel
    deck = S.deck.panel
    xs = [0, .09, .18, .27, .36, .45, .53, .60, .66, .71, .76, .81]; X_ = np.array([-q for q in xs[::-1]] + xs[1:])
    Y_ = np.r_[np.arange(-1.75, 1.3, .13), 1.38, 1.47, 1.55, 1.62, 1.67, 1.71, 1.745, 1.775, 1.80, 1.83, 1.87]
    def dp(m, g, slot, color, lod=0, gap=.004, **kw):
        S.deck.la, S.deck.lb = (X_, Y_) if lod == 0 else (None, None)
        return deck(m, g, slot, color, lod, gap=0 if m.name == 'hood' else gap, **kw)
    S.deck.panel = dp
    C['deck_z'] = lambda x, y: S.deck.P(x, y)[:, 2]

def prepare(S, C):
    ua = S.ua; L = S.L; fa = lambda x: float(np.interp(x, S.x[:300], S.u[:300])); ra = lambda x: L - float(np.interp(x, S.x[::-1][:300], (L - S.u)[::-1][:300]))
    C['fa'], C['ra'] = fa, ra
    # the hood swells in the middle; nothing moves at the outline, so the sides still meet it
    f0 = S.deck.f; u = np.linspace(0, S.L, 1400); e = S._body(u, S.zt(u)); e = np.vstack([e, e * [-1, 1, 1]]); tree = cKDTree(e[:, :2])
    def f(x, y):
        p = f0(x, y); gap_, i_ = tree.query(p[:, :2], 90); gap = gap_[:, 0]; w_ = np.exp(-(gap_ ** 2 - gap[:, None] ** 2) / .10 ** 2); edge_z = (w_ * e[i_, 2]).sum(1) / w_.sum(1); edge_z += (e[i_[:, 0], 2] - edge_z) * (1 - smooth01(gap / .05))
        # the kit's deck takes its height from y, the sides from the outline: near the edge the deck follows the sides, so the clamshell closes on the nose
        p[:, 2] += (edge_z - p[:, 2]) * (1 - smooth01(gap / .26))
        mid = .026 * np.exp(-(x / .30) ** 4) * smooth01((y - .92) / .25) * smooth01((1.74 - y) / .30)
        p[:, 2] += mid * smooth01(gap / .16); return p
    S.deck.f = f; S.deck.step = (.12, .085); S.roof.k1 = 2.6
    # a roof skin a little wider than the glass
    S.rring = np.array(Polygon(S.rring).buffer(.004).exterior.coords)[:-1] if False else S.rring
    # headlamps: nearly round, mostly on the front face, leaning back with the nose
    a0 = fa(.600); zc = .702; C['lamp_at'] = (a0, zc)
    lamp = oval(a0, zc, .136, .126, 0, 32).intersection(S.wrap(a0 - .2, a0 + .2, .3).buffer(-.010))
    # grille: flat foot at full width, corners that come down steeply, an arched top
    g1 = fa(.445); top = [(g1 * t, .566 + .146 * max(0., 1 - abs(t) ** 2.8) ** .62) for t in np.sin(np.linspace(math.pi / 2, -math.pi / 2, 29))]; gr = Polygon(top).buffer(0); C['grille_top'] = top[::-1]
    k = fa(.43); intake = poly((-k + .07, .232), (k - .07, .232), (k, .30), (k - .05, .352), (-k + .05, .352), (-k, .30), r=.015)
    C['grille_g'] = gr
    C['front_end'] = dict(lamp_y=1.50, lamps=[(lamp, 'head', dict(depth=.024, bucket=CREAM, lens=False, part='hood'))], grilles=[(gr, dict(kind='slats', n=5, slot='carpaint', color='accent', t=.009, depth=.045)), (intake, dict(kind='mesh', n=3, nx=11, t=.007, slot='metal', color='#54585b'))])
    t0 = ra(.66); t = oval(t0, .80, .085, .15, -4); C['tail_g'] = t; part = lambda z0, z1: t.intersection(box(-9, z0, 99, z1)).buffer(-.008)
    C['rear_end'] = dict(bumper=.55, part='hatch', cabpart='hatch', lamps=[(t, 'tail', dict(parts=[(part(.82, 9).buffer(-.008), 'brake', .018), (part(.73, .815), 'turn', .02), (part(0, .725).buffer(-.008), 'reverse', .02)], depth=.04))], lid=lambda S: S.wrap(L - .50, L + .50, .62), deck=lambda S: box(-.60, -9, .60, -1.55), hatch=lambda S: shapely.box(S.cu[-1] - .64, -.05, S.cu[-1] + .64, S.H - .03))
    C['sideglass'] = [S.side_poly([(-.648, 1.022), (-.648, 1.352), (-.96, 1.350), (-1.14, 1.318), (-1.29, 1.235), (-1.42, 1.11), (-1.49, 1.035), (-1.44, 1.022)], .02)]
    clamshell(S, C, a0 + .175)

def five_soft(R): return [_sector(R, 2 * math.pi * i / 5 + math.pi / 2 + math.pi / 5, .34, .73, .41, .89, .022).simplify(.004) for i in range(5)]

def put(K, lod, g, slot, color, off=.006, edge=.02, part='body', mirror=True, surf=None, twin=None):
    """A piece laid on the side of the body (or another surface)."""
    surf = surf or K.S.body
    if lod == 2: lay(K, surf, g, slot, color, off=off + .012, mirror=mirror, part=part); return
    surf.panel(K.m(part, lod), g, slot, color, lod, gap=0, edge=edge if lod == 0 else 0, off=off, mirror=mirror, twin=twin)
def left(K, lod, g, slot, color, off=.006, edge=.012):
    """The same, on the left side only."""
    t = KMesh(); K.S.body.panel(t, g, slot, color, lod, gap=0, edge=edge, off=off); M = K.m('body', lod); F = np.array([-1, 1, 1.])
    for p, n, s, c in t.ex: M.tri((p * F)[::-1], (n * F)[::-1], s, c)
def ringof(g, w, inside=.004): return g.buffer(w, quad_segs=3).difference(g.buffer(-inside)).simplify(.004)

def mirrors(K, lod):
    if lod == 2: return
    for sx, q in ((1, 'r'), (-1, 'l')):
        m = K.m('door_f' + q, lod); o = v(sx * .895, .50, 1.075); n = (16, 7)[lod]; T = [2 * math.pi * i / n for i in range(n)]
        sec = ((-.040, .80), (-.022, 1.), (.015, .98), (.050, .80), (.072, .45), (.080, .12)) if lod == 0 else ((-.04, .85), (.02, 1.), (.075, .3))
        loft(m, [[o + v(.100 * f * math.cos(t) + sx * .0, y, .066 * f * math.sin(t)) for t in T] for y, f in sec], 'carpaint', 'trim', caps=(False, True))
        face(m, [o + v(.080 * math.cos(t), -.040, .052 * math.sin(t)) for t in T], -Y, 'chrome', '#cfd6da')
        pipe(m, [v(sx * .755, .515, .975), v(sx * .815, .51, .99), v(sx * .855, .505, 1.035)], [.034, .028, .030], (8, 4)[lod], 'plastic', BLK)

def arches_(K, lod):
    """Black bands over the wheels, the dark sill line between them and the red skirt."""
    S, C = K.S, K.C; ua = S.ua
    for y in C['axles'] if lod < 2 else ():
        c = (ua(y), K.zs + C['archup']); ri, ro = C['arch'] + .004, C['arch'] + .088
        g = circle(*c, ro, (24, 12)[lod > 0]).difference(circle(*c, ri, (24, 12)[lod > 0])).intersection(box(-9, C['z0'] + .012, 99, 9))
        put(K, lod, g, 'plastic', BLK, off=.014 if lod < 2 else .006, edge=.03)
        if lod == 1:                                                                                                  # a dark ring behind the opening: no daylight between tyre and arch
            T = np.linspace(-.3, math.pi + .3, 7); zc = K.zs + C['archup']
            for sx in (1, -1):
                x = sx * (C['half'] - .065); P = [[v(x, y + r * math.cos(t), zc + r * math.sin(t)) for t in T] for r in (.285, C['arch'] + .035)]
                for i in range(len(T) - 1): face(K.m('body', 1), [P[0][i], P[0][i + 1], P[1][i + 1], P[1][i]], X * sx, 'plastic', '#101112')
    a0, a1 = ua(AX) + C['arch'] + .06, ua(-AX) - C['arch'] - .06
    if lod < 2: put(K, lod, box(a0, .195, a1, .258), 'plastic', BLK, off=.012, edge=.02)
    if lod == 0: put(K, lod, poly((a0 + .0, .268), (a1, .268), (a1 - .03, .352), (a0 + .03, .352), r=.02), 'carpaint', 'accent', off=.022, edge=.03)

def front(K, lod):
    S, C = K.S, K.C; fa = C['fa']; lamp = C['front_end']['lamps'][0][0]; b = K.m('body', lod); h = K.m('hood', lod); B = S.body; ua = S.ua
    if lod == 2:
        e = float(ua(AX + .43)); flat(b, B, np.linspace(-e, e, 9), .185, .272, .02, 'plastic', BLK); return
    fine = lod == 0
    bead(h, B, outline(lamp, 29 if fine else 12), .032 if fine else .030, .018, off=.004 if fine else .014, closed=True, k=5 if fine else 2, step=.04 if fine else .09, mirror=True, slot='chrome' if fine else 'metal', color=SILVER if fine else '#8b9094')
    # chrome over the top of the grille only, and a straight strip on the bumper with its ends turned up
    top = C['grille_top']; bead(h, B, [(a, z + .006) for a, z in top], .034, .017, off=.006 if fine else .016, k=5 if fine else 2, step=.045 if fine else .13)
    k = fa(.455); bead(b, B, [(-k, .530), (-k + .025, .514), (-k + .06, .505), (k - .06, .505), (k - .025, .514), (k, .530)], .032, .016, off=.008 if fine else .016, k=5 if fine else 2, step=.06 if fine else .16)
    bead(b, B, [(fa(.385), .410), (fa(.655), .410)], .058, .032, off=.012 if fine else .018, mirror=True, k=5 if fine else 3, step=.055 if fine else .18)
    for x, z, r in ((.605, .504, .038), (.575, .322, .027)):
        a = fa(x); g = circle(a, z, r, (24, 8)[lod > 0])
        if fine: bead(b, B, outline(g, 20), .016, .009, off=.004, closed=True, k=3, step=.015, mirror=True, color=SILVER if z > .4 else '#2a2c2e', slot='chrome' if z > .4 else 'plastic')
        put(K, lod, g, 'lamp' if z > .4 else 'plastic', '#8f948e' if z > .4 else '#141516', off=.006, edge=.008)
    if lod: return
    # amber side marker: a narrow upright strip along the front edge of the arch band
    c = (AX, K.zs + C['archup']); T = [math.radians(t) for t in np.linspace(8, 23, 5)]; P = [(c[0] + r * math.cos(t), c[1] + r * math.sin(t)) for r, tt in ((.447, T), (.465, T[::-1])) for t in tt]
    put(K, lod, Polygon([(float(ua(y)), z) for y, z in P]), 'lamp', LAMP['turn'], off=.022, edge=.022)

def headlamps(K, lod):
    """What is in the glass: one large round element above, two small ones below, in a cream reflector."""
    if lod: return
    S = K.S.body; m = K.m('hood', 0); a0, zc = K.C['lamp_at']
    for da, dz, r in ((.004, .040, .060), (-.047, -.056, .040), (.047, -.056, .040)):
        for sx in (1, -1):
            F = v(sx, 1, 1); p, n = S.P(a0 + da, zc + dz)[0] * F, S.N(a0 + da, zc + dz)[0] * F; o = p - n * .022
            turned(m, o, [(.001, r * 1.14), (.006, r * 1.07), (.004, r)], 14, 'chrome', '#aab0b3', axis=n, inside=(-.05, r))
            turned(m, o, [(.003, r), (.014, r * .76), (.020, r * .40), (.022, 0)], 16, 'lamp', '#dcdccc' if r > .05 else '#cfd0c2', axis=n, inside=(-.05, 0))

def lamps_bar(K, lod):
    b = K.m('body', lod); seg = (20, 6)[lod]; zc = .398; y0 = 1.945; r = .051
    rod(b, (-.36, y0 - .055, .350), (.36, y0 - .055, .350), .012, (8, 4)[lod], 'metal', BLK)
    for x in (-.273, -.093, .093, .273):
        c = v(x, y0 - (.018 if abs(x) > .2 else 0), zc)
        if lod: disc(b, c, .056, Y, 6, 'lamp', '#cfd2c8'); continue
        turned(b, c, [(-.05, 0), (-.046, .028), (-.02, .046), (.018, r)], seg, 'plastic', BLK, axis=Y, inside=(0, 0))
        turned(b, c, [(.018, r), (.027, r - .002), (.029, r - .006), (.025, r - .010)], seg, 'chrome', SILVER, axis=Y, inside=(.0, .0))
        turned(b, c, [(.025, r - .010), (.006, .028), (-.006, .012)], seg, 'chrome', '#cdd3d6', axis=Y, inside=(-.06, .08))
        turned(b, c, [(-.006, .012), (.004, .009), (.008, 0)], 10, 'lamp', '#f3f1e4', axis=Y, inside=(-.05, 0))
        rod(b, c + v(0, -.035, -.02), v(x, y0 - .055, .350), .007, 5, 'metal', '#3c4043', False)
        K.lamps.append(dict(kind='white', point=[round(float(q), 3) for q in c + Y * .03], dir=[0, 1, 0], part='body'))
    if lod == 0:
        for sx in (1, -1): rod(b, (sx * .33, y0 - .055, .350), (sx * .33, 1.86, .33), .010, 5, 'metal', BLK, False)

def hood_trim(K, lod):
    """Stripes and the two louvred vents on the clamshell; the gap of the hood over the lamps."""
    S = K.S; D = S.deck; h = K.m('hood', lod)
    if lod == 2: return
    D.panel(h, poly((.205, 1.14), (.292, 1.14), (.292, 1.74), (.205, 1.74), r=.012), 'carpaint', 'trim', lod, gap=0, edge=.008 if lod == 0 else 0, off=.006, mirror=True)
    for sx in (1, -1) if lod == 0 else ():
        g = poly((.17, .985), (.56, .945), (.56, 1.005), (.17, 1.055), r=.018); g = g if sx > 0 else shapely.affinity.scale(g, -1, 1, origin=(0, 0))
        D.panel(h, g, 'plastic', '#0c0d0e', lod, gap=0, edge=.008 if lod == 0 else 0, off=.006, step=(.1, .1))
        if lod == 0:
            for i in range(7):
                x = sx * (.21 + i * .052); p = [v(*D.P(x, y)[0]) + Z * .011 for y in (.99 - i * .0035, 1.040 - i * .0055)]; rod(h, p[0], p[1], .0045, 4, 'plastic', '#3a3d40')

def sides(K, lod):
    S, C = K.S, K.C; ua = S.ua
    # vent with its amber lamp behind the front arch
    if lod: return doors(K, lod)
    a = ua(.72); put(K, lod, poly((a - .09, .762), (a + .09, .762), (a + .105, .808), (a - .09, .808), r=.018), 'plastic', '#0e0f10', off=.012)
    put(K, lod, oval(a + .065, .785, .028, .021), 'lamp', LAMP['turn'], off=.02)
    if lod == 2: return
    if lod == 0:
        for z in (.776, .794): put(K, 0, box(a - .075, z - .004, a + .025, z + .004), 'chrome', '#8f9498', off=.016, edge=.004)
    fl = circle(ua(-1.30), .865, .072, (24, 10)[lod])
    left(K, lod, fl.difference(fl.buffer(-.007)), 'rubber', '#2a0708', off=.004, edge=0); left(K, lod, fl.buffer(-.009), 'carpaint', 'accent', off=.008)
    doors(K, lod)

def doors(K, lod):
    S, C = K.S, K.C; ua = S.ua
    if lod == 2: return
    # chrome handles in a shallow dish, start numbers on the doors
    for sx, q in ((1, 'r'), (-1, 'l')):
        m = K.m('door_f' + q, lod); p = S.body.P(ua(-.47), .885)[0]; x = float(p[0])
        if lod == 0: turned(m, v(sx * (x + .001), -.475, .885), [(.001, 0), (.004, .046), (0, .052)], 18, 'rubber', BLK, axis=X * sx, inside=(-.05, 0))
        if lod == 0: rbox(m, *sorted((sx * (x + .006), sx * (x + .032))), -.545, -.395, .874, .903, .012, 'chrome', '#d3d7da', along='y', k=1)
    ac, z = ua(-.10), .665
    for q, sx in (('r', 1), ('l', -1)): pass
    disc_ = circle(ac, z, .185, (36, 14)[lod])
    S.body.panel(K.m('door_fr', lod), disc_, 'paint', '#f0f0ea', lod, gap=0, edge=0, off=.004, mirror=True, twin=K.m('door_fl', lod))
    if lod == 0:
        S.body.panel(K.m('door_fr', 0), disc_.difference(disc_.buffer(-.012)), 'paint', BLK, 0, gap=0, edge=0, off=.0055, mirror=True, twin=K.m('door_fl', 0))
        words(K, NUMBER, -.10, z - .083, .17, BLK, part='door_f', off=.008)
    # chrome line at the foot of the windows, one strip on each side
    G = S.cab; x0, _, x1, _ = K.door_g['f'][1].bounds; start, end = float(S.ku[1]) + .10, float(S.cu[-1]) - .66
    kw = dict(off=.006 if lod == 0 else .016, k=5 if lod == 0 else 2, step=.11 if lod == 0 else .24, mirror=True, taper=False)
    for m_, tw, a_, b__ in ((K.m('body', lod), None, start, x0 - .004), (K.m('door_fr', lod), K.m('door_fl', lod), x0, x1), (K.m('body', lod), None, x1 + .004, end)):
        if b__ - a_ > .02: bead(m_, G, [(a_, .002), (b__, .002)], .022, .010, twin=tw, **kw)

def rear(K, lod):
    S, C = K.S, K.C; L = S.L; ra = C['ra']; b = K.m('body', lod); h = K.m('hatch', lod)
    e = float(S.ua(-AX - .43))
    if lod == 2: flat(b, S.body, np.linspace(e, 2 * L - e, 9), .185, .31, .02, 'plastic', BLK); return
    bead(b, S.body, outline(C['tail_g'], 30 if lod == 0 else 10), .030, .016, off=.004 if lod == 0 else .012, closed=True, k=5 if lod == 0 else 2, step=.04 if lod == 0 else .1, mirror=True, slot='chrome' if lod == 0 else 'metal', color=SILVER if lod == 0 else '#8b9094')
    put(K, lod, box(e, .185, 2 * L - e, .338), 'plastic', BLK, off=.016, edge=.03, mirror=False)
    if lod == 0: bead(b, S.body, [(ra(.62), .45), (ra(.34), .45)], .048, .027, off=.010, mirror=True, k=5, step=.055)
    bead(h, S.body, [(L - .16, .83), (L + .16, .83)], .034, .020, off=.008 if lod == 0 else .016, k=5 if lod == 0 else 3, step=.05 if lod == 0 else .16)
    K.plate(h, S.body.P(L, .715)[0] + v(0, -.006, 0), (0, -1, .03), lod, text='00-R23')
    turned(b, v(-.30, -1.72, .25), [(.06, .030), (-.05, .036), (-.05, .028), (.02, .027)], (14, 6)[lod], 'chrome', '#aeb3b6', axis=Y, inside=(0, 0)); disc(b, v(-.30, -1.73, .25), .028, -Y, 10, 'plastic', '#0a0a0b')
    if lod == 0:
        p = S.cab.P(S.cu[-1], .07)[0]; q = S.cab.P(S.cu[-1] - .36, .12)[0]; rod(h, p + v(0, -.012, 0), q + v(0, -.012, 0), .006, 5, 'rubber', BLK)
        # small lip spoiler at the top of the hatch
        pts = [S.cab.P(S.cu[-1] + a, S.H - .055)[0] + v(0, -.02, .0) for a in np.linspace(-.46, .46, 11)]; pipe(h, pts, .017, 6, 'carpaint', 'trim', flat=.7)

def rally_gear(K, lod):
    b = K.m('body', lod); C = K.C
    # mud flaps behind all wheels, sump guard
    if lod == 0: loft(b, [[v(-w, y, z - .012), v(w, y, z - .012), v(w, y, z), v(-w, y, z)] for y, z, w in ((1.78, .230, .40), (1.62, .172, .44), (1.15, .168, .42))], 'metal', '#43474a', smooth=False)
    for y in C['axles']:
        for sx in (1, -1):
            y_, x0, x1, z0_ = (y - .405, .645, .852, .085) if y > 0 else (y - .345, .630, .832, .115)
            if lod: face(b, [v(sx * a, y_, c) for a, c in ((x0, z0_), (x1, z0_), (x1, .30), (x0, .30))], -Y, 'rubber', '#101112'); face(b, [v(sx * a, y_, c) for a, c in ((x0, z0_), (x1, z0_), (x1, .30), (x0, .30))], Y, 'rubber', '#101112')
            else: rbox(b, *sorted((sx * x0, sx * x1)), y_ - .012, y_ + .006, z0_, .31, .012, 'rubber', '#101112', along='y', k=1)
    if lod: return
    for x in (-.25, -.08, .08, .25): m_ = v(x, 1.775, .212); rod(b, m_ + v(0, .045, .017), m_ + v(0, -.045, -.017), .011, 5, 'metal', '#3c4043')
    # roll cage
    R = lambda P, r=.022: [pipe(b, [v(sx * x, y, z) for x, y, z in P], r, 5, 'metal', '#c9ccce') for sx in (1, -1)]
    R([(.64, -.55, .30), (.66, -.54, .98), (.575, -.53, 1.27), (.46, -.52, 1.33), (.0, -.52, 1.345)])
    R([(.54, -.50, 1.32), (.52, .22, 1.32), (.54, .38, 1.25), (.595, .60, .95), (.62, .65, .32)])
    R([(.50, -.54, 1.31), (.55, -1.30, .80)]); R([(.0, .27, 1.32), (.52, .25, 1.32)], .018)
    rod(b, (-.62, -.54, .62), (.62, -.54, 1.22), .019, 5, 'metal', '#c9ccce'); rod(b, (-.64, -.545, .88), (.64, -.545, .88), .019, 5, 'metal', '#c9ccce')
    # bucket seats: a shell with wings at the shoulders and head, red belts
    r = math.radians(24); d, n = v(0, -math.sin(r), math.cos(r)), v(0, math.cos(r), math.sin(r))
    for x in (-.35, .35):
        o = v(x, -.14 - .145, .48)
        for s in (-1, 1):
            for t0, t1, w, dp in ((.30, .50, .215, .10), (.60, .76, .14, .07)):
                pts = [o + d * t + X * s * w + n * e for t, e in ((t0, -.04), ((t0 + t1) / 2, dp * .5), (t1, -.03))]; pipe(b, pts, [.028, .038, .022], 7, 'fabric', '#1b1c1f')
            pipe(b, [o + d * t + X * s * .07 + n * e for t, e in ((.02, .14), (.18, .075), (.40, .06), (.57, .03))], .022, 5, 'fabric', '#a81a1e', flat=.3, up=n)
    # boot floor, spare wheel
    face(b, [v(-.64, -.60, .42), v(.64, -.60, .42), v(.60, -1.66, .42), v(-.60, -1.66, .42)], Z, 'fabric', '#232528'); face(b, [v(-.64, -.60, .28), v(.64, -.60, .28), v(.64, -.60, .42), v(-.64, -.60, .42)], Y, 'fabric', '#232528')
    turned(b, v(0, -1.12, .50), [(-.075, 0), (-.075, .27), (-.04, .29), (.04, .29), (.075, .27), (.075, .17), (.03, .16)], 14, 'rubber', TYRE, axis=Z, inside=(0, .1)); disc(b, v(0, -1.12, .53), .17, Z, 14, 'metal', '#c9ccce')
    for sx in (1, -1): face(b, [v(sx * .66, y, z) for y, z in ((-.66, .42), (-1.60, .42), (-1.60, .98), (-.66, .96))], -X * sx, 'fabric', '#232528')

def hubs(K, lod):
    """The big round centre of the wheels."""
    r, w = K.C['wheel']; h = w / 2
    for i, y in enumerate(K.C['axles']):
        for sx, q in ((1, 'r'), (-1, 'l')):
            if lod: continue
            m = K.m('wheel_' + 'fr'[i] + q, lod); c = v(sx * (K.C['track'] / 2 + h * .72 - .018), y, r)
            turned(m, c, [(-.006, .090), (.012, .085), (.019, .072), (.019, .040), (.025, .032), (.027, 0)], (14, 8)[lod], 'paint', RIMW, axis=X * sx, inside=(-.05, 0))

def coarser_tyres(K, lod):
    """A lighter tyre in place of the kit's, the same radius and width."""
    r, w = K.C['wheel']; h = w / 2; rim = .228; s = r - rim
    for i, y in enumerate(K.C['axles']):
        for sx, q in ((1, 'r'), (-1, 'l')):
            m = K.m('wheel_' + 'fr'[i] + q, 0); m.f = [f for f in m.f if f[2] != TYRE]
            turned(m, v(sx * K.C['track'] / 2, y, r), [(-h * .80, rim - .002), (-h, rim + s * .5), (-h * .92, r - s * .14), (-h * .70, r - .001), (0, r + .0005), (h * .70, r - .001), (h * .92, r - s * .14), (h, rim + s * .5), (h * .80, rim - .002)], 20, 'rubber', TYRE, inside=(0, rim + s / 2))

def trim_tyres(K, lod):
    """The fine tread rings cost 700 triangles and are lost under gravel."""
    if lod: return
    for n in ('fr', 'fl', 'rr', 'rl'): m = K.m('wheel_' + n, 0); m.f = [f for f in m.f if '#0b0b0c' not in f]
    coarser_tyres(K, lod)

def wheel_faces(K, lod):
    """A lighter rim in place of the kit's: five broad soft spokes, rounded into the openings. The middle level gets a lighter tyre too."""
    r, w = K.C['wheel']; h = w / 2; rim = .228; R = rim - .012
    for i, y in enumerate(K.C['axles']):
        for sx, q in ((1, 'r'), (-1, 'l')):
            c = v(sx * K.C['track'] / 2, y, r)
            if lod == 1:
                m = K.m('wheel_' + 'fr'[i] + q, 1); m.f = [f for f in m.f if f[2] != TYRE]
                turned(m, c, [(-h * .9, rim - .004), (-h * .8, r), (h * .8, r), (h * .9, rim - .004)], 12, 'rubber', TYRE, inside=(0, rim))
            if lod: continue
            m = K.m('wheel_' + 'fr'[i] + q, 0); m.f = [f for f in m.f if RIMW not in f]
            if hasattr(m, 'ex'): m.ex = [e for e in m.ex if e[3] != RIMW]
            turned(m, c, [(sx * a, b) for a, b in ((h * .72, rim - .012), (h * .86, rim - .006), (h * .86, rim + .006), (h * .80, rim - .001))], 24, 'paint', RIMW, inside=(0, rim))
            turned(m, c, [(sx * h * .72, R), (-sx * h * .8, rim - .004)], 16, 'metal', '#3a3d40', inside=(0, 9))
            x = sx * h * .72; n = 13; rings = []
            for g in five_soft(R):
                g = shapely.geometry.polygon.orient(g); inner = outline(g, n); T = np.roll(inner, -1, 0) - np.roll(inner, 1, 0); O = np.c_[T[:, 1], -T[:, 0]]; rings.append((inner, inner + O / np.linalg.norm(O, axis=1)[:, None] * .008, np.array(g.centroid.coords[0])))
            face_ = circle(0, 0, R + .001, 30).difference(unary_union([Polygon(o) for _, o, _ in rings]))
            at = lambda a, b, d: c + v(x - sx * d, a, b)
            for g in getattr(face_, 'geoms', [face_]):
                for t in shapely.constrained_delaunay_triangles(g).geoms: face(m, [at(a, b, 0) for a, b in np.array(t.exterior.coords)[:3]], X * sx, 'paint', RIMW)
            for inner, outer, mid in rings:
                for k in range(n):
                    j = (k + 1) % n
                    for (p0, d0), (p1, d1) in (((outer, 0), (inner, .011)), ((inner, .011), (inner, .040))):
                        quad = [at(*p0[k], d0), at(*p0[j], d0), at(*p1[j], d1), at(*p1[k], d1)]; to = at(*mid, -.02) - sum(quad) / 4
                        face(m, quad[:3], to, 'paint', RIMW, True); face(m, [quad[0], quad[2], quad[3]], to, 'paint', RIMW, True)

def extra(K, lod):
    trim_tyres(K, lod); wheel_faces(K, lod); arches_(K, lod); front(K, lod); headlamps(K, lod); sides(K, lod) ; hood_trim(K, lod); rear(K, lod); mirrors(K, lod); hubs(K, lod); roof_lip(K, lod)
    if lod == 2: return
    lamps_bar(K, lod); rally_gear(K, lod); dial(K, lod)

def roof_lip(K, lod):
    """The thin rounded edge of the roof skin, a little wider than the glass under it."""
    if lod == 2: return
    S = K.S; b = K.m('body', lod); R = S.rring; n = (44, 20)[lod]; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([R, R[:1]]), axis=0), axis=1))]; t = np.linspace(0, d[-1], n, endpoint=False); Q = np.vstack([R, R[:1]]); P = np.c_[np.interp(t, d, Q[:, 0]), np.interp(t, d, Q[:, 1])]
    T = np.roll(P, -1, 0) - np.roll(P, 1, 0); O = np.c_[T[:, 1], -T[:, 0]]; O /= np.linalg.norm(O, axis=1)[:, None]; O *= np.sign((O * (P - P.mean(0))).sum(1).sum()); top = S.roof.P(P[:, 0], P[:, 1]); up = S.roof.N(P[:, 0] * .985, P[:, 1] * .985)
    prof_ = ((-.006, .002, 0., 1.), (.012, -.003, .7, .7), (.017, -.012, 1., 0.), (.011, -.022, .5, -.85), (-.012, -.022, 0., -1.))
    if lod: prof_ = (prof_[0], prof_[2], prof_[4])
    rows = [(top + np.c_[O * o, np.full(n, z)], np.array([unit(v(*(O[i] * a), c)) for i in range(n)])) for o, z, a, c in prof_]
    for (p0, n0), (p1, n1) in zip(rows, rows[1:]):
        for i in range(n):
            j = (i + 1) % n; b.tri([p0[i], p0[j], p1[j]], [n0[i], n0[j], n1[j]], 'carpaint', 'trim'); b.tri([p0[i], p1[j], p1[i]], [n0[i], n1[j], n1[i]], 'carpaint', 'trim')

def dial(K, lod):
    """The large round dial in the middle of the dash."""
    if lod: return
    b = K.m('body', 0); y1, z = K.C['dash']; o = v(0, y1 - .022, z - .083); r = .098
    turned(b, o, [(.07, r * .9), (.004, r), (-.008, r - .004), (-.010, r - .012), (-.001, r - .016)], 24, 'chrome', '#9aa0a4', axis=Y, inside=(.03, 0))
    disc(b, o, r - .015, -Y, 24, 'plastic', '#141517')
    for i in range(13):
        t = math.radians(225 - 22.5 * i); d = X * math.cos(t) + Z * math.sin(t); s = np.cross(d, Y) * .0017; face(b, [o - Y * .001 + d * r * .60 - s, o - Y * .001 + d * r * .60 + s, o - Y * .001 + d * r * .78 + s, o - Y * .001 + d * r * .78 - s], -Y, 'lamp', '#e9e9e2')
    t = math.radians(200); d = X * math.cos(t) + Z * math.sin(t); s = np.cross(d, Y) * .004; face(b, [o - Y * .003 - s, o - Y * .003 + s, o - Y * .003 + d * r * .70], -Y, 'lamp', '#d2441c'); disc(b, o - Y * .004, .012, -Y, 12, 'chrome', '#9aa0a4')

def cut(p, n, f):
    """Splits a triangle where f(point) changes sign: two lists of (p, n), the part above and the part below."""
    d = [f(q) for q in p]; up, dn = [], []
    for i in range(3):
        j = (i + 1) % 3; (up if d[i] >= 0 else dn).append((p[i], n[i]))
        if (d[i] >= 0) != (d[j] >= 0):
            t = d[i] / (d[i] - d[j]); m = (p[i] + (p[j] - p[i]) * t, unit(n[i] + (n[j] - n[i]) * t)); up.append(m); dn.append(m)
    fan = lambda P: [(np.array([P[0][0], P[k][0], P[k + 1][0]]), np.array([P[0][1], P[k][1], P[k + 1][1]])) for k in range(1, len(P) - 1)]
    return fan(up), fan(dn)
def glasshouse(V, C):
    """Black pillars under a white roof: repaint what the kit painted in the body colour above the window line."""
    B, R = np.array(C['belt']), np.array(C['roof'])
    zat = lambda A, y: float(np.interp(y, A[::-1, 1], A[::-1, 2]))
    roofline = lambda q: q[2] - (zat(R, q[1]) - .022)
    beltline = lambda q: min(q[2] - zat(B, q[1]) - .012, (.90 - q[1]))
    for L in V.lod:
        for name, m in L.items():
            if name == 'hood' or name.startswith('wheel') or name.startswith('hub') or not hasattr(m, 'ex'): continue
            out = []
            for p, n, slot, col in m.ex:
                c = p.mean(0)
                if L is V.lod[2] and slot == 'plastic' and col == BLK and c[1] > 1.3 and .28 < c[2] < .56 and p[:, 2].max() > .5: slot, col = 'carpaint', 'accent'      # the far bumper is painted; only its lip is black
                if slot != 'carpaint' or col != 'accent' or p[:, 2].max() < .96: out.append((p, n, slot, col)); continue
                if L is V.lod[2]:
                    q = p.mean(0); out.append((p, n, slot, 'trim') if roofline(q) > 0 else (p, n, slot, GLOSS) if beltline(q) > 0 else (p, n, slot, col)); continue
                top, rest = cut(p, n, roofline); out += [(a, b, slot, 'trim') for a, b in top]
                for a, b in rest:
                    hi, lo = cut(a, b, beltline); out += [(c, d, slot, GLOSS) for c, d in hi] + [(c, d, slot, col) for c, d in lo]
            m.ex = out

def finish(V, C):
    """The nose joins the hood; white wheels in every colour; a cream reflector; clean paint."""
    for i, L in enumerate(V.lod):
        if C['clam'][i].ex: L.setdefault('hood', KMesh('hood')).ex += C['clam'][i].ex
        for name, m in L.items():
            if name.startswith('wheel'):
                m.f = [tuple('paint' if (k == 1 and f[2] == RIMW) else e for k, e in enumerate(f)) for f in m.f if '#9ea2a5' not in f]
                if hasattr(m, 'ex'): m.ex = [(p, n, 'paint' if col == RIMW else slot, col) for p, n, slot, col in m.ex]
            elif hasattr(m, 'ex'): m.ex = [(p, n, 'paint' if col == CREAM and slot == 'chrome' else slot, col) for p, n, slot, col in m.ex]
    for L in V.lod[:1]:
        m = L['body']; q = np.array(m.v); i = np.where((q[:, 1] > 1.2) & (q[:, 1] < 1.9) & (np.abs(q[:, 0]) < .76) & (q[:, 2] > .76))[0]; z = np.minimum(q[i, 2], C['deck_z'](q[i, 0], q[i, 1]) - .035)
        for k, h_ in zip(i, z): m.v[k] = (m.v[k][0], m.v[k][1], float(h_))
    m = V.lod[1]['body']; m.ex = [(p, n, 'plastic' if (q := col == 'accent' and n[:, 2].mean() > .6 and p[:, 2].mean() > .93 and abs(p[:, 0].mean()) > .55 and -1.7 < p[:, 1].mean() < .6) else slot, BLK if q else col) for p, n, slot, col in m.ex]
    save = V.save
    def clean(path):
        for c in V.meta.get('colors', []): c['age'] = 0
        return save(path)
    V.save = clean

def vehicle():
    C = spec(); V = assemble(NAME, __doc__.strip(), C, five_soft, RIMW, .228, extra, cap=RIMW, deep=.018); glasshouse(V, C); finish(V, C); return V
