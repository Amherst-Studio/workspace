"""Cars, vans and pickups: one builder driven by a table of numbers (the spec). Right side is +X. See bottom of the file for the order of work."""
from _skin import *
import shapely.affinity
GLASS, SEAL, UNDER = '#8fa3a3', '#141516', '#1c1d1f'
smooth01 = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
def prof(P):
    P = np.array(sorted(P), float); f = PchipInterpolator(P[:, 0], P[:, 1]); a, b = P[0, 0], P[-1, 0]; return lambda z: f(np.clip(z, a, b))
class Shell:
    """The three skins of a car body: side (a: length along the outline from the nose, b: height), deck (x, y), and cabin (a: along the belt, b: height above the belt), with its roof (x, y)."""
    def __init__(s, C):
        s.C = C; q, _, _, _ = smoothline(C['plan'], 700); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; s.L = L[-1]; s.u = np.linspace(0, s.L, 900); s.x, s.y = (np.interp(s.u, L, q[:, i]) for i in (0, 1)); d = np.gradient(np.c_[s.x, s.y], axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; k = np.ones(25) / 25
        n = np.c_[-d[:, 1], d[:, 0]]; n = np.c_[np.convolve(np.pad(n[:, 0], 12, 'reflect', reflect_type='odd'), k, 'valid'), np.convolve(np.pad(n[:, 1], 12, 'edge'), k, 'valid')]; n[0], n[-1] = (0, 1), (0, -1); s.n = n / np.linalg.norm(n, axis=1)[:, None]
        s.side, s.front, s.rear = prof(C['side']), prof(C['front']), prof(C['rear']); s.top = prof(C['top']); s.crown = prof(C['crown']); s.R = C.get('roll', .05); s.lines = [dict(z=prof(q['z']), h=prof(q['h']) if np.ndim(q['h']) else (lambda y, h=q['h']: np.full(len(np.atleast_1d(y)), h)), up=q['up'], dn=q['dn']) for q in C.get('lines', [])]; s.dlines = C.get('decklines', []); s.body = Surf(s._body, (0, 0, .5), C.get('step', (.17, .10))).orient(s.ua(0.), .5)
        W = []; g = np.linspace(s.y[-1], s.y[0], 90)
        for q in s.lines: k = q['h'](g) > 1e-4; W += [LineString(np.c_[s.ua(g[k]), q['z'](g[k]) + o]) for o in (0, q['up'], -q['dn'] * .4)] if k.sum() > 1 else []
        for ya in C['axles'] if C.get('flare') else (): W += [LineString(np.c_[s.ua(ya + r * np.cos(t)), C['wheel'][0] + C.get('archup', .01) + r * np.sin(t)]) for t in [np.linspace(-.6, math.pi + .6, 22)] for r in (C['arch'] + C.get('flare_w', .11) * f for f in (.45, 1.))]
        if C.get('fine'): g = np.linspace(-.2, 2 * s.L + .2, 90); W += [LineString(np.c_[g, s.zt(g) - s.R * f]) for f in (.16, .60)]                  # the rounded shoulder
        if W: s.body.cuts = unary_union(W)
        u = np.linspace(0, s.L, 260); p = s._body(u, s.zt(u)); s.ring = np.vstack([p[:, :2], (p[:, :2] * [-1, 1])[::-1][1:-1]]); s.ringz = np.r_[p[:, 2], p[::-1, 2][1:-1]]; s.ringp = Polygon(s.ring).buffer(0); s.deck = Surf(s._deck, (0, 0, -9), C.get('deckstep', (.15, .16))).orient(.2, s.y[0] - .5)
        if s.dlines: s.deck.cuts = unary_union([LineString(np.c_[sx * (np.maximum(prof(P)(g) + o, .01)), g]) for P, h, w, y0, y1 in s.dlines for g in [np.linspace(y0, y1, 12)] for o in (0, w, -w * 1.2) for sx in (1, -1)])
        if 'belt' in C: s._cabin(C)
    def feat(s, y, b):
        """How far the side stands out here: body lines (sharp crests along the car) and the flares round the wheels."""
        d = np.zeros(len(y))
        for q in s.lines: t = b - q['z'](y); d += q['h'](y) * np.where(t > 0, np.clip(1 - t / q['up'], 0, 1), np.clip(1 + t / q['dn'], 0, 1)) ** 2
        for ya in s.C['axles'] if s.C.get('flare') else ():
            e = np.clip((np.hypot(y - ya, b - s.C['wheel'][0] - s.C.get('archup', .01)) - s.C['arch']) / s.C.get('flare_w', .11), 0, 1); d += s.C['flare'] * (1 - e) ** 2 * (1 + .6 * e)
        return d
    def ua(s, y): return np.interp(-np.asarray(y, float), -s.y, s.u)
    def zt(s, u): q = np.abs(u); return s.top(np.interp(np.where(q > s.L, 2 * s.L - q, q), s.u, s.y))
    def _body(s, a, b):
        q = np.abs(a); sg = np.where(a < 0, -1, 1) * np.where(q > s.L, -1, 1); q = np.where(q > s.L, 2 * s.L - q, q); x, y, nx, ny = (np.interp(q, s.u, c) for c in (s.x, s.y, s.n[:, 0], s.n[:, 1])); i = nx ** 2 * s.side(b) + np.where(ny > 0, s.front(b), s.rear(b)) * ny ** 2; t = np.clip((s.R - (s.top(y) - b)) / s.R, 0, .9); i = i + s.R * (1 - np.sqrt(1 - t * t)) - (s.feat(y, b) * nx ** 2 if s.lines or s.C.get('flare') else 0); return np.c_[(x - nx * i) * sg, y - ny * i, b]
    def _deck(s, x, y):
        d = _dist(s.ring, x, y); D = s.C.get('deckround', .42); w = np.clip(1 - d / .30, 0, 1) ** 2; z = s.top(y) * (1 - w) + _dist(s.ring, x, y, s.ringz) * w + s.crown(y) * (1 - (1 - np.clip(d / D, 0, 1)) ** 2)
        for P, h, w, y0, y1 in s.dlines:                                                                             # creases of the hood: crest at |x| = P(y), falling away outwards over w
            t = np.abs(x) - prof(P)(y); k = smooth01((y - y0) / .25) * smooth01((y1 - y) / .25); z = z + h * k * (np.where(t > 0, np.clip(1 - t / w, 0, 1) ** 2, np.clip(1 + t / (w * 2.2), 0, 1) ** 2))
        return np.c_[x, y, z]
    def _cabin(s, C):
        B, R = np.array(C['belt'], float), np.array(C['roof'], float); K = np.arange(len(B)); k = np.linspace(0, K[-1], 900); f = lambda A: np.array([PchipInterpolator(K, A[:, i])(k) for i in range(3)]).T
        s.B, s.Ro = f(B), f(R); s.rl = prof(C['roofline']) if 'roofline' in C else None; s.rw = np.abs(R[:, 0]).max(); s.Ro[:, 2] = s._rz(s.Ro[:, 0], s.Ro[:, 1]) if s.rl else s.Ro[:, 2]; s.cu = np.r_[0, np.cumsum(np.linalg.norm(np.diff(s.B[:, :2], axis=0), axis=1))]; s.ku = np.interp(K, k, s.cu); m = (s.B + s.Ro)[:, :2]; d = np.gradient(m, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; s.cn = np.c_[-d[:, 1], d[:, 0]]; s.H = C['H']; s.bulge = C.get('bulge', .018); s.RR = C.get('roofroll', .03)
        s.cab = Surf(s._cab, (0, B[:, 1].mean(), B[:, 2].mean()), C.get('cabstep', (.18, .15))).orient(s.cu[450], s.H / 2); u = np.linspace(0, s.cu[-1], 240); p = s._cab(u, np.full(240, s.H)); s.rring = np.vstack([p[:, :2], (p[:, :2] * [-1, 1])[::-1][1:-1]]); s.rringp = Polygon(s.rring).buffer(0); ry, rz = _mono(p[:, 1], p[:, 2]); g = np.linspace(ry[0], ry[-1], 25); g = np.interp(g, ry, rz); gy = np.linspace(ry[0], ry[-1], 25); s.rz = lambda y: np.interp(y, gy, g); s.roof = Surf(s._roof, (0, 0, -9), (.2, .2)).orient(.1, p[:, 1].mean())
    def _cab(s, a, b):
        q = np.abs(a); sg = np.where(a < 0, -1, 1) * np.where(q > s.cu[-1], -1, 1); q = np.where(q > s.cu[-1], 2 * s.cu[-1] - q, q); B, R = (np.array([np.interp(q, s.cu, A[:, i]) for i in range(3)]).T for A in (s.B, s.Ro)); n = np.c_[np.interp(q, s.cu, s.cn[:, 0]), np.interp(q, s.cu, s.cn[:, 1])]; t = (b / s.H)[:, None]; p = B + (R - B) * t; r = np.clip((s.RR - (s.H - b)) / s.RR, 0, .9); o = s.bulge * np.sin(np.pi * np.clip(t[:, 0], 0, 1)) - s.RR * (1 - np.sqrt(1 - r * r)); p[:, :2] += n * o[:, None]
        if s.rl: e = R[:, :2] - n * (s.RR * (1 - math.sqrt(.19))); p[:, 2] += (s._rz(e[:, 0], e[:, 1]) - R[:, 2]) * np.clip(t[:, 0], 0, 1) ** 3
        return p * np.c_[sg, np.ones(len(a)), np.ones(len(a))]
    def _rz(s, x, y): return s.rl(y) - s.C.get('roofcrown', .065) * (np.abs(x) / s.rw) ** 2.6
    def _roof(s, x, y):
        if s.rl: return np.c_[x, y, s._rz(x, y)]
        d = _dist(s.rring, x, y); D = s.C.get('roofround', .4); return np.c_[x, y, s.rz(y) + s.C.get('roofcrown', .05) * (1 - (1 - np.clip(d / D, 0, 1)) ** 2)]
    def ab(s, y, z):
        """Side view (y, z) -> cabin (a, b)."""
        out = []; u = np.linspace(s.ku[1] * .6, s.cu[-1] - .1, 300)
        for y_, z_ in zip(np.atleast_1d(y), np.atleast_1d(z)):
            b = s.H / 2
            for _ in range(6): p = s._cab(u, np.full(300, b)); a = np.interp(-y_, -p[:, 1], u); q = s._cab(np.array([a, a]), np.array([b, b + .01])); b = float(np.clip(b + (z_ - q[0, 2]) / max(1e-3, (q[1, 2] - q[0, 2]) / .01), -.3, s.H))
            out.append((a, b))
        return np.array(out)
    def side_poly(s, P, r=0.):
        g = Polygon(P); g = g.buffer(-r, join_style='mitre').buffer(r, quad_segs=5) if r else g; c = np.array(shapely.segmentize(g, .07).exterior.coords); return Polygon(s.ab(c[:, 0], c[:, 1])).buffer(0)
    def body_poly(s, P, r=0.): g = Polygon(P); g = g.buffer(-r, join_style='mitre').buffer(r, quad_segs=5) if r else g; c = np.array(shapely.segmentize(g, .06).exterior.coords); return Polygon(np.c_[s.ua(c[:, 0]), c[:, 1]]).buffer(0)
    def wrap(s, a0, a1, z0, z1=None):
        """Part of the side between two lengths and heights; z1 None: up to the shoulder."""
        a = np.linspace(a0, a1, max(2, int(abs(a1 - a0) / .06))); up = s.zt(a) if z1 is None else np.minimum(np.full(len(a), z1), s.zt(a)); return Polygon(np.vstack([np.c_[a, np.full(len(a), z0)], np.c_[a, up][::-1]])).buffer(0)
def _mono(y, z): o = np.argsort(y); y, z = y[o], z[o]; k = np.r_[True, np.diff(y) > 1e-4]; return y[k], z[k]
def _dist(R, x, y, index=False):
    """Distance to the ring; with index, a value per ring point: that value at the nearest place."""
    P = np.c_[x, y]; A, B = R, np.roll(R, -1, 0); d = B - A; L = np.maximum((d ** 2).sum(1), 1e-12); best = np.full(len(P), 9.); near = np.zeros(len(P))
    for i in range(0, len(P), 4000):
        q = P[i:i + 4000, None] - A[None]; t = np.clip((q * d).sum(2) / L, 0, 1); e = np.linalg.norm(q - t[..., None] * d, axis=2); best[i:i + 4000] = e.min(1)
        if index is not False: k = e.argmin(1); u = t[np.arange(len(k)), k]; near[i:i + 4000] = index[k] * (1 - u) + index[(k + 1) % len(R)] * u
    if index is not False: return near
    return best

# ---- wheels
def road_wheel(m, c, r, w, rim, style, lod, sx, hub=None, rimc='#b9bdc0', deep=.045, cap=None):
    """Tyre and rim; sx: +1 when the outside looks to +X. rim: its radius; style: function rim -> list of holes in the (y, z) disc."""
    c = np.asarray(c, float); h = w / 2; seg = (30, 12, 8)[lod]
    if lod == 2: turned(m, c, [(-sx * h * .9, r), (sx * h * .9, r), (sx * h * .9, min(r * .8, rim))], seg, 'rubber', TYRE, inside=(-sx * h * .5, r * .7)); disc(m, c + X * sx * h * .92, min(r * .82, rim * 1.08), X * sx, seg, 'metal', rimc); return
    s = r - rim; P = [(-h * .80, rim - .002), (-h * .955, rim + s * .16), (-h, rim + s * .48), (-h * .95, r - s * .20), (-h * .84, r - .006), (-h * .45, r), (0, r + .0005), (h * .45, r), (h * .84, r - .006), (h * .95, r - s * .20), (h, rim + s * .48), (h * .955, rim + s * .16), (h * .80, rim - .002)]
    turned(m, c, P if lod == 0 else [P[0], P[2], P[4], P[8], P[10], P[12]], seg, 'rubber', TYRE, inside=(0, rim + s / 2))
    if lod == 0:
        for q in (-.45, 0, .45): turned(m, c, [(q * h - .005, r + .0009), (q * h + .005, r + .0009)], seg, 'rubber', '#0b0b0c', inside=(0, 0))
    lip = [(h * .80, rim - .001), (h * .86, rim + .006), (h * .86, rim - .008), (h * .74, rim - .014), (h * .5, rim - .022), (-h * .55, rim - .026), (-h * .8, rim - .004)]; turned(m, c, [(q * sx, e) for q, e in (lip if lod == 0 else lip[1::2])], seg, 'metal', rimc, inside=(0, 9))
    if isinstance(style, dict): cast(m, c, rim - .012, h * .74, sx, style, rimc, lod, cap); return
    R = rim - .012; f = Surf(lambda a, b: np.c_[np.full(len(a), 0.) + sx * (h * .72 - deep * np.clip(1 - np.hypot(a, b) / R, 0, 1) ** 1.5), a, b] + c, c - X * sx, (.09, .09)).orient(.01, .01); g = circle(0, 0, R, seg); H = style(R) if lod == 0 or style is not steel else []; H = [q.simplify(.012) for q in H] if lod else H; f.panel(m, g.difference(unary_union(H)) if H else g, 'metal', rimc, lod, gap=0, edge=.028 if lod == 0 else 0)
    disc(m, c - X * sx * .02, R, X * sx, (16, 8)[lod], 'metal', '#26282a')
    if lod == 0:
        q = c + X * sx * (h * .72 - deep); turned(m, q, [(sx * .001, R * .17), (sx * .014, R * .155), (sx * .017, R * .11), (sx * .018, 0)], 16, 'metal', cap or rimc, inside=(0, 0))
        for i in range(5): a = 2 * math.pi * i / 5 + .3; e = q + v(0, R * .27 * math.cos(a), R * .27 * math.sin(a)); rod(m, e - X * sx * .004, e + X * sx * .016, .0095, 6, 'chrome', '#9ea2a5')
def spokes(n=10, split=0., w=(.17, .13), dish=.030, bow=.006, thick=.024, root=.20, bevel=.62, lug=5):
    """Cast wheel. n spokes, w wide at the hub and at the rim (parts of the rim radius); split: each opens into two, this far apart at the rim; dish: how deep the hub sits."""
    return dict(n=n, split=split, w=w, dish=dish, bow=bow, thick=thick, root=root, bevel=bevel, lug=lug)
def cast(m, c, R, xf, sx, st, rimc, lod, cap=None, dark='#1d1f21'):
    """The face of a cast wheel; xf: how far out its rim lies."""
    c = np.asarray(c, float); O = X * sx; K = (5, 2)[lod > 0]; T = np.linspace(st['root'], 1.0, K); face_x = lambda t: xf - st['dish'] * (1 - t) ** 1.6 + st['bow'] * math.sin(math.pi * t)
    for i in range(st['n']):
        a0 = 2 * math.pi * i / st['n'] + math.pi / 2
        for k in ((-1, 1) if st['split'] else (0,)):
            S = []
            for t in T:
                a = a0 + k * st['split'] / 2 * smooth01(np.array((t - .30) / .70)); d = Y * math.cos(a) + Z * math.sin(a); q = -Y * math.sin(a) + Z * math.cos(a); w = R * (st['w'][0] + (st['w'][1] - st['w'][0]) * t) * (.62 if k else 1) / 2; x = face_x(t); w1 = w * (1 + .35 * smooth01(np.array((t - .82) / .18))); th = st['thick'] * (1.15 - .4 * t)
                S.append([c + O * (x - th) + d * R * t - q * w1, c + O * (x - .005) + d * R * t - q * w1 * .98, c + O * x + d * R * t - q * w1 * st['bevel'], c + O * x + d * R * t + q * w1 * st['bevel'], c + O * (x - .005) + d * R * t + q * w1 * .98, c + O * (x - th) + d * R * t + q * w1] if lod == 0 else [c + O * (x - th) + d * R * t - q * w1, c + O * x + d * R * t - q * w1 * .8, c + O * x + d * R * t + q * w1 * .8, c + O * (x - th) + d * R * t + q * w1])
            quads(m, S, 'metal', rimc, False, close=False, inside=c - O * .3)
    h = st['root']; x0 = face_x(h); turned(m, c, [(sx * (x0 - .03), R * (h + .10)), (sx * (x0 - .002), R * (h + .07)), (sx * (x0 + .002), R * h), (sx * (x0 + .001), R * .13), (sx * (x0 + .004), R * .125), (sx * (x0 + .007), R * .08), (sx * (x0 + .008), 0)] if lod == 0 else [(sx * (x0 - .02), R * (h + .10)), (sx * x0, R * h), (sx * (x0 + .006), 0)], (24, 10)[lod > 0], 'metal', rimc, inside=(sx * (x0 - .2), 0))
    if lod == 0:
        disc(m, c + O * (x0 + .0085), R * .10, O, 16, 'metal', cap or '#54585b')
        for i in range(st['lug']): a = 2 * math.pi * (i + .5) / st['lug'] + math.pi / 2; e = c + Y * R * .185 * math.cos(a) + Z * R * .185 * math.sin(a) + O * (x0 - .004); disc(m, e + O * .0066, R * .042, O, 10, 'plastic', '#17181a'); rod(m, e, e + O * .012, R * .028, 6, 'chrome', '#8d9194')
    disc(m, c - O * .035, R * .97, O, (20, 10)[lod > 0], 'metal', dark)
def _sector(R, a, w0, w1, r0, r1, r=.012):
    """Hole between radii r0 and r1, w0 wide inside and w1 outside (as angles)."""
    p = [(R * r0 * math.cos(a + t), R * r0 * math.sin(a + t)) for t in (-w0 / 2, w0 / 2)] + [(R * r1 * math.cos(a + t), R * r1 * math.sin(a + t)) for t in np.linspace(w1 / 2, -w1 / 2, 5)]; g = Polygon(p); return g.buffer(-r).buffer(r, quad_segs=3)
def five(R): return [_sector(R, 2 * math.pi * i / 5 + math.pi / 2, .55, .98, .36, .93) for i in range(5)]
def ten(R): return [_sector(R, 2 * math.pi * i / 10, .30, .47, .38, .93, .008) for i in range(10)]
def seven(R): return [_sector(R, 2 * math.pi * i / 7, .42, .68, .36, .93) for i in range(7)]
def steel(R): return [circle(R * .70 * math.cos(2 * math.pi * i / 12), R * .70 * math.sin(2 * math.pi * i / 12), R * .075, 8) for i in range(12)]
def rally(R): return [_sector(R, 2 * math.pi * i / 5 + math.pi / 2, .30, .42, .50, .84, .012) for i in range(5)]
def brake(m, c, r, sx, lod):
    if lod: return
    for k in (1, -1): disc(m, np.asarray(c) + X * sx * (.012 + k * .009), r, X * k, 24, 'metal', '#8d9194', r * .5)
    turned(m, np.asarray(c) + X * sx * .012, [(-.009, r), (.009, r)], 24, 'metal', '#6f7376', inside=(0, 0)); rbox(m, c[0] + sx * .012 - .035, c[0] + sx * .012 + .035, c[1] - r * 1.05, c[1] - r * .55, c[2] - .06, c[2] + .06, .015, 'metal', '#4b4f52')

# ---- inside
def seat(m, x, y, z, w, lod, cloth, back=.62, rec=24, bench=False, head=True, base=True, trim=None):
    """Seat with the hip point at (x, y, z). bench: flat across; w: its width."""
    n = (5, 3)[lod > 0]; T = np.linspace(-1, 1, (9, 5)[lod > 0]); trim = trim or DARK; hw = w / 2; r = math.radians(rec); bol = (lambda t: 0 * t) if bench else (lambda t: .034 * np.clip((np.abs(t) - .55) / .3, 0, 1))
    if bench: T = np.linspace(-1, 1, (7, 3)[lod > 0])
    # cushion: loops across, from back to front
    L = [(-.14, -.02), (.0, .0), (.16, .018), (.30, .032), (.355, .012), (.365, -.05)]; under = -.115; up = lambda t, b: z + b + bol(t) - .02 * (np.abs(t) > .97)
    S = [[v(x + t * hw, y + a, up(t, b)) for t in T] + [v(x + hw * .97, y + a * .97, z + under), v(x - hw * .97, y + a * .97, z + under)] for a, b in (L if not lod else L[::2] + L[-1:])]; loft(m, S, 'fabric', cloth)
    # back
    d, nrm = v(0, -math.sin(r), math.cos(r)), v(0, math.cos(r), math.sin(r)); o = v(x, y - .145, z + .0); B = [(-.02, .0, 1.), (.14, .018, 1.), (.32, .012, 1.0), (.48, 0, .97), (back - .05, -.012, .88), (back, -.035, .80)]
    S = [[o + d * a + nrm * (b + bol(t) * (1.15 if a < .45 else .5)) + X * t * hw * k for t in T] + [o + d * a - nrm * (.085 if a < .5 else .06) + X * hw * k * .95, o + d * a - nrm * (.085 if a < .5 else .06) - X * hw * k * .95] for a, b, k in (B if not lod else [B[0], B[2], B[-1]])]; loft(m, S, 'fabric', cloth)
    if head:
        for hx in ([0] if not bench else [-hw * .56, hw * .56]):
            h = o + d * (back + .115) + X * hx - nrm * .035
            if lod == 0: [rod(m, h - d * .15 + X * q, h - d * .05 + X * q, .006, 6, 'chrome', STEEL) for q in (-.05, .05)]
            k = (12, 6)[lod > 0]; loft(m, [[h + d * e + X * .125 * f * math.cos(a) * (1 if abs(math.cos(a)) < .8 else .97) + nrm * .05 * f * math.sin(a) for a in [2 * math.pi * i / k for i in range(k)]] for e, f in ((-.085, .80), (-.05, 1), (.05, 1), (.085, .78))], 'fabric', cloth)
    if base and lod == 0:
        for q in (-1, 1): m.box(x + q * hw * .72 - .02, x + q * hw * .72 + .02, y - .2, y + .3, z - .22, z - .185, 'metal', '#3a3d40'); rbox(m, x + q * hw * 1.0 - .012, x + q * hw * 1.0 + .012, y - .2, y + .22, z - .14, z - .03, .02, 'plastic', trim)
        m.box(x - hw * .8, x + hw * .8, y - .17, y + .27, z - .19, z - .115, 'plastic', '#1e1f21', 'u')
def steering(V, C, lod, c, r=.185, tilt=24, color='#1d1e20'):
    """Steering wheel at c; tilt: how far the wheel leans back from upright, degrees."""
    V.parts.setdefault('steering', {}); m = V.m('steering', lod); a = math.radians(tilt); ax = v(0, -math.cos(a), math.sin(a)); up = v(0, math.sin(a), math.cos(a)); n, k = ((28, 8), (10, 3), (8, 3))[lod]; c = np.asarray(c, float)
    if lod == 2: return ax
    pipe(m, [c + (X * math.cos(t) + up * math.sin(t)) * r for t in [2 * math.pi * i / n for i in range(n)]], .0145, k, 'plastic', color, close=True)
    for t in (C.get('spokes_at') or (8, 172, 270)): t = math.radians(t); d = X * math.cos(t) + up * math.sin(t); s = np.cross(ax, d); q = c - ax * .02; loft(m, [[q + d * e + s * i * wd + ax * j * .008 for i, j in ((1, 1), (-1, 1), (-1, -1), (1, -1))] for e, wd in ((.05, .026), (r * .97, .015))], 'plastic', color, smooth=False)
    if lod: return ax
    q = c - ax * .02; g = [(.075 * math.copysign(abs(math.cos(t)) ** .7, math.cos(t)), .062 * math.copysign(abs(math.sin(t)) ** .7, math.sin(t))) for t in [2 * math.pi * i / (16, 8)[lod] for i in range((16, 8)[lod])]]; loft(m, [[q + X * i * f + up * j * f + ax * e for i, j in g] for e, f in ((-.03, .7), (.008, 1.), (.02, .92), (.024, .7))], 'plastic', color)
    rod(V.m('body', lod), c - ax * .05, c - ax * .30, .034, 10, 'plastic', DARK)
    if lod == 0:
        for s, L in ((1, .15), (-1, .15)): rod(V.m('body', 0), c - ax * .085 + X * s * .03, c - ax * .075 + X * s * L + up * .02, .0065, 6, 'plastic', BLACK, r1=.009)
    return ax
def dashboard(m, C, lod, y1, z, hw, sx=-1, color=DARK, accent=GREY, screen=True):
    """Dash across the car. y1: its face towards the driver; z: its top; sx: side of the driver."""
    n = (9, 4)[lod > 0]; xs = np.linspace(-hw, hw, n); k = lambda x: 1 - .05 * (abs(x) / hw) ** 2; dd = C.get('dash_deep', .42); P = [(y1 + dd, z + .015), (y1 + dd * .52, z + .02), (y1 + .05, z + .005), (y1 + .004, z - .03), (y1 + .012, z - .10), (y1 + .035, z - .20), (y1 + .07, z - .31), (y1 + .14, z - .37), (y1 + dd, z - .37)]; P = P if lod == 0 else [P[0], P[2], P[4], P[6], P[8]]
    B = sorted((q[1], q[0]) for q in C['belt'][:5]); lim = lambda y: np.clip((np.interp(y, [q[0] for q in B], [q[1] for q in B]) - .035) / hw, .55, 1.)                       # the dash narrows with the windscreen
    loft(m, [[v(x * lim(p + .03), p + (1 - k(x)) * 1.2, q * 1.) for p, q in P] for x in xs], 'plastic', color); dx = C['drive_x'] * 1.
    # cluster hood over the gauges
    hood = [(-.19, 0), (-.175, .055), (-.11, .083), (0, .092), (.11, .083), (.175, .055), (.19, 0)]; loft(m, [[v(dx + a, yy, z - .012 + b * f) for a, b in hood] for yy, f in ((y1 + .24, .35), (y1 + .10, .9), (y1 + .005, 1.))], 'plastic', color, caps=(False, False))
    ya = y1 + .055; face(m, [v(dx + a * .95, ya, z - .022 + b * .92) for a, b in hood] + [v(dx + .16, ya - .02, z - .075), v(dx - .16, ya - .02, z - .075)], -Y, 'plastic', '#0c0d0e')
    if lod == 0:
        quads(m, [[v(dx + a, y1 + .005, z - .012 + b) for a, b in hood], [v(dx + a * .94, y1 + .06, z - .02 + b * .9) for a, b in hood]], 'plastic', '#101113', close=False, inside=v(dx, y1, z + .4))
        for q, r in ((-.082, .052), (.082, .052)):
            o = v(dx + q, ya - .004, z + .012); turned(m, o, [(-.012, r), (-.012, r - .004), (0, r - .006)], 24, 'chrome', '#7e8386', axis=Y, inside=(-.006, 9)); disc(m, o + Y * .001, r, -Y, 24, 'plastic', '#121315')
            for i in range(11): t = math.radians(225 - 27 * i); d = X * math.cos(t) + Z * math.sin(t); s = np.cross(d, Y) * .0011; face(m, [o - Y * .001 + d * r * .74 - s, o - Y * .001 + d * r * .74 + s, o - Y * .001 + d * r * .9 + s, o - Y * .001 + d * r * .9 - s], -Y, 'lamp', '#e9e9e2')
            t = math.radians(215); d = X * math.cos(t) + Z * math.sin(t); s = np.cross(d, Y) * .002; face(m, [o - Y * .003 - s - d * .008, o - Y * .003 + s - d * .008, o - Y * .003 + d * r * .8], -Y, 'lamp', '#d2441c')
        for x0, w in ((-hw * .92, .13), (hw * .92 - .13, .13), (-.115, .105), (.01, .105)):                           # air vents
            q = v(x0, y1 - .002 + .06 * (abs(x0 + w / 2) / hw) ** 2, z - .088); m.box(x0, x0 + w, q[1] - .004, q[1] + .03, q[2] - .032, q[2] + .032, 'plastic', '#0b0c0d'); [m.box(x0 + .005, x0 + w - .005, q[1] - .010, q[1] - .004, q[2] + e - .003, q[2] + e + .003, 'plastic', '#3a3d40', 'b') for e in (-.02, -.0067, .0067, .02)]
        if screen: rbox(m, -.105, .105, y1 - .012, y1 + .02, z - .225, z - .13, .006, 'plastic', '#0b0c0d', along='y'); face(m, [v(a, y1 - .0125, b) for a, b in ((-.096, z - .217), (.096, z - .217), (.096, z - .138), (-.096, z - .138))], -Y, 'lamp', '#22424e')
        else:                                                                                                         # an old car has a radio with two knobs, and a clock
            rbox(m, -.09, .09, y1 - .010, y1 + .02, z - .20, z - .145, .006, 'chrome', '#8d9194', along='y'); face(m, [v(a, y1 - .0105, b) for a, b in ((-.05, z - .19), (.05, z - .19), (.05, z - .155), (-.05, z - .155))], -Y, 'lamp', '#3a3a26'); [turned(m, v(a, y1 - .008, z - .172), [(0, .013), (.022, .011), (.022, 0)], 10, 'chrome', '#c3c8cb', axis=-Y, inside=(0, 0)) for a in (-.072, .072)]
        for q in (-.07, 0, .07): rod(m, v(q, y1 - .004, z - .262), v(q, y1 + .03, z - .262), .019, 14, 'plastic', '#3a3d40')
        gx = -dx; face(m, [v(gx + a, y1 + .018 + (.045 if b < -.2 else .0) - .006, z + b) for a, b in ((-.19, -.285), (.19, -.285), (.19, -.15), (-.19, -.15))], v(0, -1, -.1), 'plastic', accent); m.box(gx - .03, gx + .03, y1 + .004, y1 + .012, z - .178, z - .165, 'plastic', BLACK, 'b')
def console(m, C, lod, y0, y1, z0, z1, lever='auto', w=.11, color=DARK):
    """Between the front seats."""
    rbox(m, -w, w, y0, y1, z0, z1, .03, 'plastic', color, along='y', k=1 if lod else 2)
    if lod: return
    yb = y0 + .22; rbox(m, -w * .95, w * .95, y0 - .01, yb, z1, z1 + .085, .03, 'fabric', '#26282a', along='y')
    for s in (-1, 1): turned(m, v(s * .045, yb + .09, z1 - .03), [(.032, .036), (.031, .031), (-.02, .029), (-.02, 0)], 14, 'plastic', '#101113', axis=Z, inside=(.05, .0))
    g = v(0, y1 - .16, z1); m.box(-.05, .05, g[1] - .08, g[1] + .08, z1, z1 + .006, 'plastic', '#0f1011', 'd'); rod(m, g, g + v(0, -.02, .10), .008, 8, 'chrome', STEEL); rbox(m, -.02, .02, g[1] - .055, g[1] + .01, z1 + .085, z1 + .135, .015, 'plastic', BLACK)
def pedals(m, C, lod, y, z):
    if lod: return
    dx = C['drive_x']
    for q, w, h in ((.13, .026, .06), (.0, .045, .034)): p = v(dx + q, y, z + .10 + (.02 if q == 0 else 0)); f = v(0, .35, .94); s = np.cross(X, f); loft(m, [[p + X * w * i + f * h * j - unit(s) * .008 * e for i, j in ((1, 1), (-1, 1), (-1, -1), (1, -1))] for e in (0, 1)], 'rubber', BLACK, smooth=False); rod(m, p + v(0, .01, h), p + v(0, .14, .20), .008, 5, 'metal', DARK)

C_r = lambda C: C.get('win_r', .035)
tub = lambda C, y: C.get('tub2', C.get('tub', .50)) if y < 0 else C.get('tub', .50)                                   # half the width between the wheel wells; tub2: at the back, where no wheel steers
class Car:
    """Common work on a car. A maker sets the spec C, then calls the steps it needs for every level."""
    def __init__(s, name, what, C): s.C = C; s.V = Vehicle(name, what); s.V.mesh = KMesh; s.S = Shell(C); s.holes = []; s.lamps = []; s.zs = C['wheel'][0]
    def m(s, part, lod): s.V.parts.setdefault(part, dict(kind='fixed', parent='body', pivot=[0, 0, 0], axis=[1, 0, 0], lim=None)); return s.V.m(part, lod)
    def arches(s, extra=0.):
        g = unary_union([circle(s.S.ua(y), s.zs + s.C.get('archup', .01), s.C['arch'] + extra, 36).union(box(s.S.ua(y) - s.C['arch'] - extra, -1, s.S.ua(y) + s.C['arch'] + extra, s.zs + .01)) for y in s.C['axles']]); f = shapely.affinity.scale; return unary_union([g, f(g, -1, 1, origin=(0, 0)), f(g, -1, 1, origin=(s.S.L, 0))])
    def wheels(s, lod, style, rimc, rim, cap=None, deep=.045):
        r, w = s.C['wheel']; tr = s.C['track'] / 2
        for i, y in enumerate(s.C['axles']):
            for sx, q in ((1, 'r'), (-1, 'l')):
                n = 'fr'[i] + q; st = f'hub_{n}'; c = v(sx * tr, y, r); W = s.m('wheel_' + n, lod); road_wheel(W, c if lod < 2 else v(sx * (s.C['half'] - w / 2 + .014), y, r), r, w, rim, style, lod, sx, rimc=rimc, cap=cap, deep=deep)
                if i == 0:
                    if lod == 0: brake(s.m(st, 0), c, rim * .76, sx, lod)
                else: brake(s.m('body', lod), c, rim * .72, sx, lod)
    def liners(s, lod):
        """Inside of the wheel arches."""
        b = s.m('body', lod); A = s.C['arch']; r = s.zs + s.C.get('archup', .01)
        if lod == 2: return
        for y in s.C['axles']:
            for sx in (1, -1): x1 = s.C['half'] - .03; x0 = tub(s.C, y); turned(b, v(0, y, r), [(sx * x1, A + .002), (sx * x0, A + .002)], (18, 8)[lod], 'plastic', UNDER, inside=(sx * (x0 + x1) / 2, 9), arc=(172, 368)); face(b, [v(sx * x0, y + (A + .002) * math.cos(t), r + (A + .002) * math.sin(t)) for t in np.linspace(-.14, math.pi + .14, (18, 8)[lod])], X * sx, 'plastic', UNDER)
        if lod == 0:                                                                                                 # the same seen from inside
            for y in s.C['axles']:
                for sx in (1, -1): x1 = s.C['half'] - .04; x0 = tub(s.C, y) - .012; R_ = A + .014; turned(b, v(0, y, r), [(sx * x0, R_), (sx * x1, R_)], 12, 'fabric', '#1f2022', inside=(sx * (x0 + x1) / 2, 0), arc=(172, 368)); face(b, [v(sx * x0, y + R_ * math.cos(t), r + R_ * math.sin(t)) for t in np.linspace(-.14, math.pi + .14, 13)], -X * sx, 'fabric', '#1f2022')
    def lamp(s, lod, surf, g, kind, parts=(), depth=.05, mirror=True, lens=True, bucket=None, part='body', bulbs=()):
        """Lamp in the hole g: a bucket, the lit pieces parts=[(outline, kind, depth)], round bulbs=[(a, b, r, kind)] and a clear cover."""
        m = s.m(part, lod); w = 'chrome'
        if lod: surf.panel(m, g, 'lamp', LAMP[kind], lod, gap=0, edge=0, mirror=mirror)
        else:
            surf.panel(m, g, 'chrome' if kind == 'head' else 'plastic', bucket or ('#8f9497' if kind == 'head' else '#3a0f10'), 0, gap=.002, edge=0, mirror=mirror, off=-depth); surf.panel(m, g, 'plastic', bucket or '#2c2e31', 0, gap=.002, edge=depth, mirror=mirror, outer=False, flip=True)
            for q, k, d in parts: surf.panel(m, q, 'lamp', LAMP[k], 0, gap=0, edge=max(.004, depth - d), mirror=mirror, off=-d)
            for a, b, r, k in bulbs:
                for sx in ((1, -1) if mirror else (1,)):
                    p, n = surf.P(a, b)[0], surf.N(a, b)[0]; p = p * [sx, 1, 1]; n = n * [sx, 1, 1]; ax = unit(n * [.35, 1, .15]); o = p - n * depth * .55 - ax * .01; turned(m, o, [(.018, r), (.004, r * .86), (-.012, r * .5), (-.018, 0)], 14, 'chrome', '#d5d9db', axis=ax, inside=(.09, 0)); turned(m, o, [(.018, r), (.022, r * 1.06), (.018, r * 1.12), (-.01, r * 1.12)], 14, 'chrome', '#a9aeb1', axis=ax, inside=(-.02, 0)); turned(m, o, [(-.012, r * .62), (.004, r * .56), (.012, r * .36), (.015, 0)], 10, 'lamp', LAMP[k], axis=ax, inside=(-.02, 0))
            if lens: surf.panel(m, g, 'glass', GLASS, 0, gap=.003, edge=.006, mirror=mirror, off=-.001)
        if lod == 0:
            c = g.representative_point(); p, n = surf.P(c.x, c.y)[0], surf.N(c.x, c.y)[0]
            for sx in ((1, -1) if mirror else (1,)): s.lamps.append(dict(kind=kind, point=[round(float(q), 3) for q in p * [sx, 1, 1]], dir=[round(float(q), 3) for q in unit(n * [sx * .3, 1, 0])], part=part))
            for q, k, _ in parts:
                if k != kind:
                    c = q.representative_point(); p, n = surf.P(c.x, c.y)[0], surf.N(c.x, c.y)[0]
                    for sx in ((1, -1) if mirror else (1,)): s.lamps.append(dict(kind=k, point=[round(float(e), 3) for e in p * [sx, 1, 1]], dir=[round(float(e), 3) for e in unit(n * [sx * .3, 1, 0])], part=part))
    def glass(s, lod, surf, g, part, mirror=False, twin=None, seal=.014, off=-.006):
        """Pane with a black band round it and thick edges."""
        m = s.m(part, lod); tw = s.m(twin, lod) if twin else None
        if lod == 0: surf.panel(m, g.difference(g.buffer(-seal, join_style='mitre')), 'rubber', SEAL, 0, gap=.0, edge=0, off=off + .0012, mirror=mirror, twin=tw, inner=(.0065, 'rubber', SEAL))
        surf.panel(m, g, 'glass', GLASS, lod, gap=0, edge=.0045 if lod == 0 else 0, off=off, inner=(.0045, 'glass', GLASS) if lod == 0 else None, mirror=mirror, twin=tw, edgec='#4f6a62')
    def door(s, lod, name, y0, y1, z0, win, hinge, card, handle=True, zb=None, frame=.05, cutout=None, seam=None, r=.04, front_a=None, hinge_kind='turn', travel=0):
        """Door on both sides. y0 > y1 its front and rear edge, z0 its lower edge, win the window outline in the side view."""
        S = s.S; R, L = f'door_{name}r', f'door_{name}l'; mr, ml = s.m(R, lod), s.m(L, lod); top = float(S.top((y0 + y1) / 2)); g = S.wrap(S.ua(y0), S.ua(y1), z0); lo = g.buffer(-r, join_style='mitre').buffer(r, quad_segs=4); g = g.intersection(lo.union(box(S.ua(y0) - 1, (z0 + top) / 2, S.ua(y1) + 1, 9))).difference(s.arches(.012)); s.holes.append(('body', g))
        if cutout is not None: g = g.difference(cutout)
        w = S.side_poly(win, C_r(s.C)) if win else None
        if win is None: e_ = S.ab([y0, y0, y1, y1], [top, 9, 9, top]); up = Polygon([(e_[0, 0], -.06), (e_[1, 0], 9), (e_[2, 0], 9), (e_[3, 0], -.06)]).intersection(box(-9, -.06, 99, S.H - s.C.get('rail', .034)))
        else: up = w.buffer(frame, join_style='mitre', mitre_limit=2); b0 = -.06; up = unary_union([up, shapely.box(w.bounds[0] - frame, b0, w.bounds[2] + frame, w.bounds[1] + .02)]).intersection(box(-9, b0, 99, S.H - s.C.get('rail', .034)))
        if seam is not None: up = up.intersection(seam)
        s.holes.append(('cab', up)); s.win = getattr(s, 'win', []) + ([w] if w is not None else []); 
        s.door_g = getattr(s, 'door_g', {}); s.door_g[name] = (g, up); S.body.panel(mr, g, *s.C.get('door_skin', ('carpaint', 'accent')), lod, edge=.075 if lod == 0 else 0, mirror=True, twin=ml); S.cab.panel(mr, (up.difference(w) if w is not None else up).difference(s.trimmed), *s.C.get('door_skin', ('carpaint', 'accent')), lod, edge=.032 if lod == 0 else 0, mirror=True, twin=ml, edgec=('rubber', SEAL) if lod == 0 else None, inner=(.034, 'plastic', s.C['inside'][3]) if lod == 0 else None); s.dress(lod, mr, up.difference(w) if w is not None else up, ml); s.glass(lod, S.cab, w, R, True, L) if w is not None else None
        if lod: return g, w
        # inner card, armrest, pull, switches, speaker
        S.body.panel(mr, g.intersection(box(-9, -9, 99, top - .02)), 'plastic', card[0], 0, gap=.010, edge=0, off=-.074, outer=False, inner=(0.001, 'plastic', card[0]), mirror=True, twin=ml); c = g.bounds; ym, zm = (y0 + y1) / 2, top - .235; half = (y0 - y1) * .30; X0 = float(S.body.P(S.ua(ym), zm)[0, 0]) - .076
        for sx, M in ((1, mr), (-1, ml)) if hinge_kind == 'turn' else ():
            f = lambda x0, x1: sorted((sx * x0, sx * x1)); rbox(M, *f(X0 - .065, X0 + .01), ym - half * 1.0, ym + half * .7, zm - .02, zm + .025, .015, 'plastic', card[1], along='y'); rbox(M, *f(X0 - .014, X0 + .006), y1 + .10, y0 - .12, zm + .06, zm + .15, .01, 'fabric', card[2], along='y'); M.box(*f(X0 - .055, X0 - .02), ym + half * .25, ym + half * .55, zm + .025, zm + .031, 'plastic', '#0c0d0e', 'd')
            pipe(M, [v(sx * (X0 - .006), y0 - .20, zm + .105), v(sx * (X0 - .03), y0 - .23, zm + .11), v(sx * (X0 - .03), y0 - .30, zm + .11)], .006, 6, 'chrome', ALU); zz = max(z0 + .12, zm - .24); disc(M, v(sx * (X0 - .003), y0 - .19, zz), .07, -X * sx, 18, 'plastic', '#101113'); xx = X0 + .012; quads(M, [[v(sx * (X0 + .02), y0 - .06, top - .05), v(sx * (X0 + .02), y1 + .06, top - .05)], [v(sx * (X0 - .004), y0 - .06, top - .045), v(sx * (X0 - .004), y1 + .06, top - .045)]], 'plastic', card[1], close=False, inside=v(0, ym, top - .5)) if 0 else None
        # sill of the window, closing the door on top
        W = np.array([S.body.P(S.ua(y), top - .012)[0] for y in np.linspace(y0 - .02, y1 + .02, 6)]); N_ = W - X * .10
        for sx, M in ((1, mr), (-1, ml)): quads(M, [W * [sx, 1, 1] + Z * .004, N_ * [sx, 1, 1] - Z * .0, N_ * [sx, 1, 1] - Z * .045], 'plastic', card[1], close=False, inside=v(sx * .85, ym, top - .3))
        if handle:
            hy, hz = y1 + .15 if hinge_kind == 'turn' else y0 - .17, top - .085 if zb is None else zb; e = Surf(S.body.f, S.body.away, (.04, .04)); e.sgn = S.body.sgn; a = S.ua(hy); q = poly((a - .10, hz - .018), (a + .085, hz - .018), (a + .085, hz + .018), (a - .10, hz + .018), r=.014); H = s.C.get('handle')
            if H:
                cup = shapely.affinity.scale(circle(a - .004, hz, .034, 20), 1.5, .95); e.panel(mr, cup, 'carpaint', 'accent', 0, gap=0, edge=0, off=.0006, mirror=True, twin=ml); P_ = np.linspace(a - .105, a + .095, 9); O_ = [.004, .020, .029, .032, .033, .032, .029, .021, .004]
                for sx, M in ((1, mr), (-1, ml)): F = np.array([sx, 1, 1.]); B0 = S.body.P(P_, np.full(9, hz)); BN = S.body.N(P_, np.full(9, hz)); loft(M, [[(B0[k] + BN[k] * (O_[k] + .007 * math.sin(t)) + Z * .0135 * (1 if 0 < k < 8 else .75) * math.cos(t)) * F for t in np.arange(8) * math.pi / 4] for k in range(9)], *H)
                return g, w
            e.panel(mr, q.buffer(.004), 'plastic', '#17181a', 0, gap=0, edge=0, off=.0008, mirror=True, twin=ml); e.panel(mr, q.intersection(box(a - .10, hz - .009, a + .07, hz + .013)), 'carpaint', s.C.get('handlec', 'accent'), 0, gap=0, edge=.02, off=.022, mirror=True, twin=ml)
        return g, w
    def dlo(s):
        """Outline of the side windows as one shape. What lies between them is black; a bright or black line runs round it all."""
        C = s.C; s.blk = s.trim = s.trimmed = Polygon(); t = C.get('dlo')
        if not t: return
        W = [s.S.side_poly(d[0][4], C_r(C)) for d in C['doors'] if d[0][4]] + list(C.get('sideglass', [])); j = t.get('join', .07); W0 = unary_union(W); D = W0.buffer(j, join_style='mitre').buffer(-j, join_style='mitre').union(W0); D = unary_union([D] + [s.S.side_poly(p) for p in t.get('add', [])]); D = s.S.side_poly(t['outline'], t.get('r', .03)) if t.get('outline') else D.buffer(.03, quad_segs=4).buffer(-.03, quad_segs=4); s.blk = D.difference(W0); w = t.get('w', .013)
        s.trim = D.buffer(w, join_style='mitre', mitre_limit=2).difference(D); s.trimmed = D.union(s.trim) if t.get('trim') else D
    def dress(s, lod, m, g, twin=None):
        t = s.C.get('dlo')
        if not t: return
        kw = dict(gap=0, edge=0, mirror=True, twin=twin); s.S.cab.panel(m, g.intersection(s.blk), 'plastic', '#0c0d0e', lod, inner=(.034, 'plastic', s.C['inside'][3]) if lod == 0 else None, **kw)
        if t.get('trim'): s.S.cab.panel(m, g.intersection(s.trim), *(t['trim'] if lod == 0 else ('plastic', '#6f7477') if t['trim'][0] == 'chrome' else t['trim']), lod, off=.003 if lod == 0 else 0, gap=0, edge=.006 if lod == 0 else 0, mirror=True, twin=twin, inner=(.037, 'plastic', s.C['inside'][3]) if lod == 0 else None)
    def mirror(s, lod, y, z, out=.0, color='accent', size=(.085, .066), door='f', stalk=.09):
        """Door mirrors, part of the front doors."""
        if lod == 2: return
        x = float(s.S.cab.P(*s.S.ab(y, z + .03)[0])[0, 0]) if z > float(s.S.top(y)) else float(s.S.body.P(s.S.ua(y), z)[0, 0])
        for sx, n in ((1, 'r'), (-1, 'l')):
            m = s.m(f'door_{door}{n}', lod); o = v(sx * (x + stalk + size[0]), y, z + size[1] * .9); k = (14, 6)[lod]; sh = lambda t, f: (size[0] * math.copysign(abs(math.cos(t)) ** .6, math.cos(t)) * f, size[1] * math.copysign(abs(math.sin(t)) ** .6, math.sin(t)) * f); T = [2 * math.pi * i / k for i in range(k)]
            loft(m, [[o + v(a, yy, b) for a, b in (sh(t, f) for t in T)] for yy, f in ((-.03, 1), (.02, .98), (.06, .78), (.08, .4))], 'carpaint', color, caps=(False, True)); face(m, [o + v(a, -.022, b) for a, b in (sh(t, .93) for t in T)], -Y, 'chrome', '#cfd6da')
            if lod == 0: quads(m, [[o + v(a, -.03, b) for a, b in (sh(t, 1) for t in T)], [o + v(a, -.022, b) for a, b in (sh(t, .93) for t in T)]], 'plastic', BLACK, inside=o - Y * 1)
            loft(m, [[o + v(-sx * size[0] * .8, dy, dz - size[1] * .5) for dy, dz in ((.045, .0), (-.01, .0), (-.01, .03), (.045, .03))], [v(sx * (x - .012), y + dy + .02, z + dz) for dy, dz in ((.07, -.02), (-.04, -.02), (-.04, .04), (.07, .04))]], 'plastic', DARK, smooth=False)
    def mirror2(s, lod, y, z, color='accent', size=(.105, .075, .085), reach=.075, door='f', lamp=True):
        """Door mirror as on a newer car: a full shell on a short arm from the door, black below, glass behind."""
        if lod == 2: return
        x = float(s.S.body.P(s.S.ua(y), z)[0, 0]) if z <= float(s.S.top(y)) else float(s.S.cab.P(*s.S.ab(y, z)[0])[0, 0]); a, b, d = size; k = (16, 8)[lod]
        def ring(t, f, sx, o, dx=0): return [o + v(sx * (dx + a * f * math.copysign(abs(math.cos(q)) ** .72, math.cos(q))), t, b * f * math.copysign(abs(math.sin(q)) ** .72, math.sin(q)) * (1 - .12 * math.cos(q))) for q in np.arange(k) * 2 * math.pi / k]
        for sx, n in ((1, 'r'), (-1, 'l')):
            m = s.m(f'door_{door}{n}', lod); o = v(sx * (x + reach + a), y, z + b * .85); L = [(-.030, 1., 0), (-.012, 1.03, 0), (.025, 1., -.002), (d * .62, .86, -.008), (d * .9, .60, -.018), (d, .28, -.03)]; L = L if lod == 0 else L[::2] + L[-1:]
            loft(m, [ring(t, f, sx, o, dx) for t, f, dx in L], 'carpaint', color, caps=(False, True)); face(m, ring(-.020, .93, sx, o), -Y, 'chrome', '#cfd6da')
            if lod == 0: quads(m, [ring(-.030, 1., sx, o), ring(-.018, .92, sx, o)], 'plastic', BLACK, inside=o - Y)
            c = lambda px, w, h, dz: [v(sx * px, y + w * i + .018, z + dz + h * j) for i, j in ((1, 1), (-1, 1), (-1, -1), (1, -1))]; loft(m, [c(x - .02, .055, .022, .0), c(x + reach * .5, .040, .016, .004), c(x + reach + a * .45, .034, .014, .012)], 'plastic', '#141517', smooth=False)
            if lamp and lod == 0: q = o + v(sx * a * .55, d * .80, -.004); rbox(m, *sorted((q[0] - .035, q[0] + .035)), q[1] - .03, q[1] - .012, q[2] - .005, q[2] + .005, .004, 'lamp', LAMP['turn'], along='x', k=1)
    def plate(s, m, c, out, lod, text=None):
        """Number plate, 0.305 x 0.152. The numbers are fictional on sight: two zeros, a dash and a code of our own; colours of no state."""
        text = text or PLATES[s.V.name]
        out = unit(out); r = unit(np.cross(Z, out)); u = np.cross(out, r); c = np.asarray(c, float); q = [c + r * a * .1525 + u * b * .076 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        if lod == 0: loft(m, [[p + out * .004 for p in q], [p - out * .006 for p in q]], 'paint', '#e8e8e2', smooth=False); label(m, text, c - u * .030 + out * .004, r, u, .062, '#2b2d2f', gap=.0015); face(m, [c + r * a * .145 + u * b + out * .0055 for a, b in ((-1, .054), (1, .054), (1, .062), (-1, .062))], out, 'paint', '#5d7466')
        elif lod == 1: face(m, [p + out * .004 for p in q], out, 'paint', '#e8e8e2')
        s.V.plate = getattr(s.V, 'plate', []) + ([dict(point=[round(float(a), 3) for a in c], dir=[round(float(a), 3) for a in out])] if lod == 0 else [])
PLATES = dict(sedan='00-A01', police='00-P27', taxi='00-T14', wagon='00-A02', hatchback='00-A03', suv='00-A04', muscle='00-A05', pickup='00-C01', van='00-C02', ambulance='00-E02', fireengine='00-E01', townbus='00-B07', schoolbus='00-B42')
def coarse(m, surf, A, B, pick, sides=(1, -1)):
    """Few big faces for the far level. pick(a, b) -> (slot, colour) or None."""
    for i in range(len(A) - 1):
        for j in range(len(B) - 1):
            zz = lambda a, b: b(a) if callable(b) else b; am = (A[i] + A[i + 1]) / 2; k = pick(am, (zz(am, B[j]) + zz(am, B[j + 1])) / 2)
            if not k: continue
            a = np.array([A[i], A[i + 1], A[i + 1], A[i]]); b = np.array([zz(A[i], B[j]), zz(A[i + 1], B[j]), zz(A[i + 1], B[j + 1]), zz(A[i], B[j + 1])]); p, n = surf.P(a, b), surf.N(a, b)
            for sx in sides: F = np.array([sx, 1, 1.]); [m.tri(p[t] * F, n[t] * F, *k) for t in ([0, 1, 2], [0, 2, 3])]

def band(K, lod, g, slot, color, sides=True):
    """Painted stripe g (length along the outline, height) on both sides; what lies on a door moves with it."""
    S = K.S.body; g = g.difference(K.arches(.012)); off = (.0028, .010, .024)[lod]; kw = dict(gap=0, edge=0, off=off, mirror=True)
    if lod == 2: lay(K, S, g, slot, color, off=off, mirror=True, step=(1.3, 9)); return
    for n, (d, _) in K.door_g.items(): S.panel(K.m(f'door_{n}r', lod), g.intersection(d.buffer(-.004)), slot, color, lod, twin=K.m(f'door_{n}l', lod), **kw)
    for q in getattr(g.difference(unary_union([d for d, _ in K.door_g.values()]).buffer(.004)), 'geoms', [g.difference(unary_union([d for d, _ in K.door_g.values()]).buffer(.004))]): S.panel(K.m('body', lod), q, slot, color, lod, **kw)
def words(K, text, y, z, h, color, part='body', slot='paint', cab=False, style='sans', off=.005):
    """The same words on both sides, readable from each; part: a door name without its side letter."""
    S = K.S
    for sx, q in ((1, 'r'), (-1, 'l')):
        F = v(sx, 1, 1); a = S.ab(y, z)[0] if cab else (float(S.ua(y)), z); su = S.cab if cab else S.body; p, n = su.P(*a)[0] * F, su.N(*a)[0] * F; r = unit(np.cross(Z, n)); label(K.m(part if part == 'body' else part + q, 0), text, p + n * off, r, np.cross(n, r), h, color, slot, style, gap=0)
def mirrored_words(m, text, p, n, h, color, slot='paint'):
    """Letters the wrong way round, to be read in a mirror."""
    import letters
    n = unit(n); r = -unit(np.cross(Z, n)); u = np.cross(r, n) ; u = u if u[2] > 0 else -u; W, pos, _ = letters._layout(text, 'sans'); o = np.asarray(p, float) - r * W * h / 2 - u * h / 2
    for ch, x in pos:
        for t in letters.glyph(ch, 'sans')[1]: face(m, [o + r * (x + px) * h + u * pz * h for px, pz in t], n, slot, color)
def lightbar(K, lod, y, w=.56, z=None, kinds=('red', 'red', 'white', 'blue', 'blue'), d=.13, h=.085, part='body'):
    """Flashing lights across the roof at y; each kind is a lamp of its own in the metadata."""
    b = K.m(part, lod); zr = float(K.S.roof.P(0, y)[0, 2]) if z is None else z; ze = float(K.S.roof.P(w * .9, y)[0, 2]) if z is None else z; n = len(kinds)
    if lod == 2: [b.box(-w + 2 * w * i / n, -w + 2 * w * (i + 1) / n, y - d, y + d, zr + .02, zr + .02 + h, 'lamp', LAMP[k], 'd' + ('l' if i else '') + ('r' if i < n - 1 else '')) for i, k in enumerate(kinds)]; return
    rbox(b, -w, w, y - d * 1.04, y + d * 1.04, zr + .022, zr + .042, .01, 'plastic', '#17181a', along='x', k=1)
    for i, k in enumerate(kinds):
        x0, x1 = -w + 2 * w * i / n + .004, -w + 2 * w * (i + 1) / n - .004; rbox(b, x0, x1, y - d, y + d, zr + .042, zr + .022 + h, .025, 'lamp', LAMP[k], along='x', k=2 if lod == 0 else 1)
        if lod == 0: K.lamps.append(dict(kind=k, point=[round((x0 + x1) / 2, 3), round(y, 3), round(zr + h * .7, 3)], dir=[0, 1, 0], part=part, flash=i % 2))
    for sx in (1, -1): b.box(*sorted((sx * w * .82, sx * w * .90)), y - .05, y + .05, ze - .012, zr + .024, 'metal', '#5c6064', 'du')
# ---- the whole car
def skin(K, lod):
    """Painted body, glass and openings from the spec. Works for a car with a trunk lid, a hatch or a tailgate."""
    C, S = K.C, K.S; b = K.m('body', lod); B, G = S.body, S.cab; far = lod == 2; zb = C['z0']; zs = C['bumper']; arch = K.arches(); ua = S.ua; L = S.L; paint = ('carpaint', 'accent'); bump = C.get('bumper_skin', paint); bk = lambda *q: unary_union([g for k, g in K.holes if k in q]); K.holes = []; e = dict(edge=.02 if lod == 0 else 0); K.dlo()
    ws_a = S.ku[C['kA']] - C.get('pillar', .045); ws = shapely.box(-ws_a, -.05, ws_a, S.H - C.get('header', .05)); ws = ws.buffer(-.05, join_style='mitre').buffer(.05, quad_segs=4); LC = S.cu[-1]; bl = None
    if C.get('back'): w = C['back']; bl = shapely.box(LC - w['w'], w['b0'], LC + w['w'], S.H - w.get('top', .05)).buffer(-.05, join_style='mitre').buffer(.05, quad_segs=4)
    # doors
    for d in C['doors']: K.door(lod, *d[0], **d[1])
    cabcut = bk('cab')
    # front: nose, grille and lamps
    ff = C['front_end']; nose = S.wrap(-ua(C['axles'][0]), ua(C['axles'][0]), zb, zs).union(S.wrap(-ua(ff['lamp_y']), ua(ff['lamp_y']), zs - .001)).difference(arch); cut = [g for g, *_ in ff['lamps']] + [g for g, *_ in ff['grilles']]; cutm = unary_union([shapely.affinity.scale(g, -1, 1, origin=(0, 0)) for g in cut] + cut); K.nose = nose
    split = S.wrap(-3, 3, zb, C['nose_split']) if C.get('nose_split') else None; N = nose.difference(cutm)
    for g, sk in (((N.intersection(split), bump), (N.difference(split), paint)) if split is not None else ((N, bump),)): B.panel(b, g, *sk, lod, **e)
    for g, kind, kw in ff['lamps']: K.lamp(lod, B, g, kind, **kw)
    for g, st in ff['grilles']: grille(K, lod, B, g, st)
    # rear: bumper, lamps, lid
    rr = C['rear_end']; rb = S.wrap(ua(C['axles'][1]), 2 * L - ua(C['axles'][1]), zb, rr['bumper']).difference(arch); rc = [g for g, *_ in rr['lamps']]; mir = lambda g: shapely.affinity.scale(g, -1, 1, origin=(L, 0)); rcm = unary_union(rc + [mir(g) for g in rc]); rs = S.wrap(0, 2 * L, zb, C['rbumper_split']) if C.get('rbumper_split') else None; rb_ = rb.difference(rcm)
    for g, sk in (((rb_.intersection(rs), bump), (rb_.difference(rs), C.get('rbumper_skin', bump))) if rs is not None else ((rb_, C.get('rbumper_skin', bump)),)): B.panel(b, g, *sk, lod, **e)
    for g, kind, kw in rr['lamps']: K.lamp(lod, B, g, kind, part=kw.get('part', 'body'), **{k: q for k, q in kw.items() if k != 'part'})
    lid = rr['lid'](S) if rr.get('lid') else None; half = rr.get('split'); ld = K.m(rr['part'] + ('_r' if half else ''), lod) if lid is not None else None; ld2 = K.m(rr['part'] + '_l', lod) if half else None; cutr = box(-9, -9, L, 99)
    if lid is not None: B.panel(ld, lid.difference(rcm).intersection(cutr) if half else lid.difference(rcm), *paint, lod, inner=(rr.get('thick', .03), 'plastic', rr.get('inside', DARK)) if lod == 0 else None, mirror=bool(half), twin=ld2, edge=(rr.get('thick', .02) if lod == 0 else 0))
    # sides
    sill = S.wrap(ua(C['axles'][0]) + C['arch'] - .02, ua(C['axles'][1]) - C['arch'] + .02, zb, C['sill']).difference(arch); B.panel(b, sill, *C.get('sill_skin', paint), lod, mirror=True, edge=.02 if lod == 0 else 0)
    used = unary_union([bk('body').buffer(1e-4), nose, rb, sill, rcm, arch, *([lid] if lid is not None else [])]); rest = S.wrap(0, L, zb).difference(used)
    if C.get('sidecut'): rest = rest.difference(C['sidecut'](S))
    for g in getattr(rest, 'geoms', [rest]): B.panel(b, g, *paint, lod, mirror=True, **e)
    if lod == 0:                                                                                                     # rolled lip of the arches
        for y in C['axles']:
            q = circle(ua(y), K.zs + C.get('archup', .01), C['arch'] + .011, 36).difference(circle(ua(y), K.zs + C.get('archup', .01), C['arch'], 36)).intersection(box(-9, max(zb + .02, K.zs + C.get('archup', .01)), 99, 9)); B.panel(b, q, *C.get('lip', paint), 0, gap=0, edge=.045, off=C.get('lipout', .003), mirror=True)
    # deck: hood, cowl, lid, shoulders
    D = S.deck; P = S.ringp; belt = Polygon(np.vstack([S.B[::9, :2], (S.B[::9, :2] * [-1, 1])[::-1]])).buffer(0); i = np.linspace(0, len(S.B) - 1, 900).astype(int); fr = S.B[S.cu < S.ku[C['kA']] + .02]; hl = np.vstack([(fr[::8, :2] * [-1, 1])[::-1], fr[::8, :2]]) + [0, C.get('cowl', .06)]; hw = C['hood_w']
    hood = Polygon(np.vstack([[[-2, 9]], [[-2, hl[0, 1]]], hl, [[2, hl[-1, 1]]], [[2, 9]]])).buffer(0).intersection(P).intersection(Polygon([(x * s_, y) for s_, Q in ((1, hw), (-1, hw[::-1])) for x, y in Q])); hd = K.m('hood', lod); D.panel(hd, hood, *paint, lod, inner=(.03, 'metal', '#6a6d70') if lod == 0 else None, **e); K.hood = hood
    cowl = Polygon(np.vstack([hl - [0, .10], hl[::-1]])).buffer(0).intersection(P).intersection(box(-C.get('cowl_w', .655), -9, C.get('cowl_w', .655), 9)).difference(hood); D.panel(b, cowl, 'plastic', BLACK, lod, edge=0)
    lid2 = rr['deck'](S).intersection(P) if rr.get('deck') else Polygon()
    if not lid2.is_empty: D.panel(ld, lid2.intersection(box(0, -9, 9, 9)) if half else lid2, *paint, lod, inner=(.03, 'plastic', DARK) if lod == 0 else None, mirror=bool(half), twin=ld2, **e)
    sh = P.difference(unary_union([hood, cowl, lid2, belt.buffer(-.03)]))
    if C.get('deckcut'): sh = sh.difference(C['deckcut'](S))
    for d in C['doors']:                                                                                             # the ledge under the windows belongs to the doors
        n, ya, yb = d[0][:3]; g = sh.intersection(box(.3, yb, 2, ya)); sh = sh.difference(unary_union([box(.3, yb, 2, ya), box(-2, yb, -.3, ya)])); D.panel(K.m(f'door_{n}r', lod), g, *C.get('door_skin', paint), lod, gap=.004, edge=.03 if lod == 0 else 0, mirror=True, twin=K.m(f'door_{n}l', lod), step=(.2, .2) if lod == 0 else None)
    for g in getattr(sh, 'geoms', [sh]): D.panel(b, g, *paint, lod, gap=.003, edge=.012 if lod == 0 else 0, step=(.12, .16) if lod == 0 else None)
    # cabin: pillars, screens, roof
    back = rr.get('cabpart') if not half else None; cabpart = K.m(back, lod) if back else None; rub = ('rubber', SEAL) if lod == 0 else None; opened = [ws, cabcut] + ([bl] if bl is not None else []); strip_ = shapely.box(-.002, -.05, LC + .002, S.H + .002); hat = rr['hatch'](S) if rr.get('hatch') else None; extra = C.get('sideglass', [])
    for w in extra: opened.append(w); K.glass(lod, G, w, 'body', True); K.win.append(w)
    pil = strip_.difference(unary_union(opened + ([hat] if hat is not None else []))); ins = (.034, 'plastic', C['inside'][3]) if lod == 0 else None
    K.dress(lod, b, pil); pil = pil.difference(K.trimmed)
    for g in getattr(pil, 'geoms', [pil]): G.panel(b, g, *paint, lod, mirror=True, inner=ins, edgec=rub, edge=.034 if lod == 0 else 0)
    if hat is not None and half:
        gl = bl.intersection(shapely.box(-9, -9, LC - .06, 99)).buffer(-.03).buffer(.03, quad_segs=3); G.panel(ld, hat.intersection(shapely.box(-9, -9, LC, 99)).difference(gl), *paint, lod, inner=ins, mirror=True, twin=ld2, edgec=rub, edge=.034 if lod == 0 else 0); K.glass(lod, G, gl, rr['part'] + '_r', True, rr['part'] + '_l')
    elif hat is not None: G.panel(cabpart, hat.difference(bl), *paint, lod, inner=ins, edgec=rub, edge=.034 if lod == 0 else 0)
    K.glass(lod, G, ws, 'body')
    if bl is not None and not half: K.glass(lod, G, bl, back or 'body')
    S.roof.panel(b, S.rringp, *C.get('roof_skin', paint), lod, gap=0, edge=0, inner=(.035, 'fabric', C['inside'][3]) if lod == 0 else None, step=None if lod < 2 else (9, 9)); K.ws = ws; K.bl = bl; K.liners(lod)
    if lod == 0:                                                                                                     # headliner down to the trim
        u = np.linspace(0, 2 * LC, 61); h = np.full(61, S.H); p = G.P(u, h); q = p - G.N(u, h) * .034; w = S.roof.P(p[:, 0], p[:, 1]) - S.roof.N(p[:, 0] * .97, p[:, 1] * .97 + .03 * p[:, 1].mean()) * .035; quads(b, [q + v(0, 0, -.01), w], 'fabric', C['inside'][3], close=False, inside=p.mean(0) * [1, 1, 3])
    # underneath
    if lod < 2:
        flat = Surf(lambda x, y: np.c_[x, y, np.full(len(x), zb + .035)], (0, 0, 9), (9, 9)).orient(.1, .1); pan = P.buffer(-.13).difference(unary_union([box(x0, y - C['arch'], x1, y + C['arch']) for y in C['axles'] for x0, x1 in ((-2, -tub(C, y)), (tub(C, y), 2))])); flat.panel(b, pan, 'plastic', UNDER, lod, gap=0, edge=-.03 if lod == 0 else 0, inner=(.02, 'plastic', UNDER) if lod == 0 else None)
        flat.panel(b, box(C['half'] - .30, C['axles'][1] + C['arch'], C['half'] - .055, C['axles'][0] - C['arch']), 'plastic', UNDER, lod, gap=0, edge=0, mirror=True)
    if lod == 0:                                                                                                     # rubber behind the door gaps
        for k, su, d in (('body', B, .055), ('cab', G, .0295)):
            for g in [g for n, g in K.holes if n == k]: su.panel(b, g.buffer(.022, join_style='mitre').difference(g.buffer(-.014, join_style='mitre')).intersection(box(-9, .02, 99, 9) if k == 'cab' else box(-9, 0, 99, float(S.top(0.)) - .05)), 'rubber', SEAL, 0, gap=0, edge=0, off=-d, inner=(.002, 'rubber', SEAL), mirror=True, step=(.3, .25))
        for y in C['axles']: rod(b, (-C['track'] / 2 + .05, y, K.zs), (C['track'] / 2 - .05, y, K.zs), .03, 8, 'metal', '#2b2d2f')
def grille(K, lod, surf, g, st):
    """st: dict(kind='bars'|'slats'|'mesh'|'open', n, color, frame)."""
    b = K.m('body', lod); full = g.bounds[0] < 0; mirror = not full; dp = st.get('depth', .05); surf.panel(b, g, 'plastic', '#0a0b0c', lod, gap=0, edge=0, off=-dp if lod == 0 else 0, mirror=mirror)
    if lod: return
    surf.panel(b, g, 'plastic', BLACK, 0, gap=0, edge=dp, mirror=mirror, outer=False, flip=True); x0, z0, x1, z1 = g.bounds; n = st.get('n', 4); col = st.get('color', '#1b1d1f'); sl = st.get('slot', 'plastic'); t = st.get('t', .012)
    if st['kind'] in ('slats', 'mesh'):
        for i in range(n): z = z0 + (i + 1) * (z1 - z0) / (n + 1); surf.panel(b, g.intersection(box(x0, z - t / 2, x1, z + t / 2)), sl, col, 0, gap=0, edge=.022, off=-.012, mirror=mirror)
    if st['kind'] in ('bars', 'mesh'):
        k = st.get('nx', 14)
        for i in range(k): x = x0 + (i + 1) * (x1 - x0) / (k + 1); surf.panel(b, g.intersection(box(x - t / 2, z0, x + t / 2, z1)), sl, col, 0, gap=0, edge=.018, off=-.016, mirror=mirror)
    if st.get('frame'): f = st['frame']; surf.panel(b, g.buffer(.012, join_style='mitre').difference(g.buffer(-.004, join_style='mitre')), f[0], f[1], 0, gap=0, edge=.02, off=.005, mirror=mirror)
def cabin(K, lod):
    """Floor, seats, dash, controls. C['seats']: [(name, x, y, z, w, kind)]."""
    C = K.C; S = K.S; b = K.m('body', lod); zf = C['floor']; hx = C['half'] - .15; y1 = C['firewall']; y0 = C['cabin_back']; fl, tr, cl, head = C['inside']
    if lod == 2: return
    b.box(-hx, hx, y0, y1, zf - .02, zf, 'fabric', fl, 'dlrfb'); hb = C['belt'][C['kA']][2]
    face(b, [v(-hx, y1, zf), v(hx, y1, zf), v(hx, y1 + .02, hb - .02), v(-hx, y1 + .02, hb - .02)], -Y, 'fabric', '#1b1c1e')
    dash = C['dash']; dashboard(b, C, lod, dash[0], dash[1], hx - .035, color=tr, screen=C.get('screen', True), accent=C.get('dash_accent', GREY)); K.axis = steering(K.V, C, lod, C['wheel_at'], C.get('wheel_r', .185), C.get('tilt', 24)); pedals(b, C, lod, y1 - .14, zf)
    if C.get('console'): console(b, C, lod, *C['console'], color=tr)
    for s in C['seats']: seat(b, *s[1:5], lod, cl, bench=s[5] == 'bench', back=C.get('seatback', .60), rec=s[6] if len(s) > 6 else 24, head=s[5] != 'bench' or C.get('rear_heads', True))
    if lod: return
    rod(b, v(0, y1 - .02, zf + .0), v(0, y0 + .1, zf + .0), .11, 10, 'fabric', fl)                                    # tunnel
    ax = C['axles']
    for sx in (1, -1):                                                                                               # sill, and the post behind the front door
        C['sill'] - .004 > zf - .02 and b.box(sx * (C['half'] - .16), sx * (C['half'] - .035), ax[1] + C['arch'] + .002, ax[0] - C['arch'] - .002, zf - .02, C['sill'] - .004, 'plastic', tr, 'd')
    for y in C.get('posts', []):
        q = S.wrap(S.ua(y + .055), S.ua(y - .055), C['sill'] - .02); S.body.panel(b, q, 'carpaint', 'accent', 0, gap=0, edge=.05, off=-.079, inner=(.05, 'plastic', tr), mirror=True); a = S.ab([y, y], [C['belt'][3][2] + .02, C['roof'][3][2] - .03]); q = Polygon([(a[0, 0] - .05, -.05), (a[0, 0] + .05, -.05), (a[1, 0] + .045, S.H - .02), (a[1, 0] - .045, S.H - .02)]); S.cab.panel(b, q, 'plastic', tr, 0, gap=0, edge=.02, off=-.037, inner=(.02, 'plastic', tr), mirror=True)
    q = S.wrap(S.ua(C.get('trim_from', C['doors'][-1][0][2] + .05)), S.ua(y0 - .02), C['sill']).difference(K.arches(.03)); S.body.panel(b, q, 'plastic', tr, 0, gap=0, edge=0, outer=False, inner=(.12, 'plastic', tr), mirror=True)
    q = S.wrap(S.ua(y1 + .03), S.ua(C['doors'][0][0][1] - .02), C['sill']).difference(K.arches(.03)); S.body.panel(b, q, 'plastic', tr, 0, gap=0, edge=0, outer=False, inner=(.12, 'plastic', tr), mirror=True)
    yf = C['doors'][0][0][1] - .022
    for sx in (1, -1): face(b, [v(sx * a, yf, z) for a, z in ((C['half'] - .19, zf), (C['half'] - .07, zf), (C['half'] - .08, hb - .03), (C['half'] - .19, hb - .03))], -Y, 'plastic', tr)
    # rear view mirror and visors
    p, n = S.cab.P(0, S.H - .16)[0], S.cab.N(0, S.H - .16)[0]; c = p - n * .055 + v(0, -.03, 0); rod(b, p - n * .008, c, .008, 6, 'plastic', BLACK); rbox(b, c[0] - .11, c[0] + .11, c[1] - .022, c[1] + .004, c[2] - .032, c[2] + .032, .02, 'plastic', BLACK, along='y'); face(b, [v(c[0] + i * .10, c[1] - .0225, c[2] + j * .025) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], v(0, -1, 0), 'chrome', '#cfd6da')
    for sx in (1, -1): p = S.cab.P(sx * .33, S.H - .02)[0]; b.box(p[0] - .17, p[0] + .17, p[1] - .22, p[1] - .06, p[2] - .035, p[2] - .018, 'fabric', head)
def engine(K, lod):
    """What one sees under the hood. Narrower than the space between the front wheel wells, or its sides show in the arches."""
    if lod: return
    C = K.C; b = K.m('body', 0); y0 = C['firewall'] + .06; y1 = K.S.y[0] - .22; w = min(C.get('bay_w', .52), tub(C, C['axles'][0]) - .03); q_ = lambda x: x * min(1, (w - .02) / .50); z0 = K.C['z0'] + .06; m = (y0 + y1) / 2; zt = min(float(K.S.top(C['axles'][0])), float(K.S.top(m + .2)) - .02) - .05; zn = min(zt, float(K.S.top(y1 - .04)) - .05)
    face(b, [v(-w, y0, z0), v(w, y0, z0), v(w, y1, z0), v(-w, y1, z0)], Z, 'plastic', UNDER); f = lambda y: float(K.S.top(y)) - .035
    for sx in (1, -1): quads(b, [[v(sx * w, y, z0) for y in np.linspace(y0, y1, 6)], [v(sx * w, y, f(y)) for y in np.linspace(y0, y1, 6)], [v(sx * (C.get('bay_w', .52) + .20), y, f(y) + .015) for y in np.linspace(y0, y1, 6)]], 'carpaint', 'accent', close=False, flip=None, inside=v(sx * 2, (y0 + y1) / 2, 0))
    face(b, [v(-w, y0, z0), v(w, y0, z0), v(w, y0, zt + .1), v(-w, y0, zt + .1)], Y, 'plastic', DARK); face(b, [v(-w, y1, z0), v(w, y1, z0), v(w, y1, f(y1)), v(-w, y1, f(y1))], -Y, 'plastic', BLACK)
    m = (y0 + y1) / 2; rbox(b, -.24, .26, m - .22, m + .20, z0, zt - .10, .03, 'metal', '#6a6e70', along='x'); rbox(b, -.20, .22, m - .17, m + .13, zt - .10, zt - .045, .03, 'plastic', '#212326', along='x'); [m_ for m_ in ()]
    for i in range(4): rbox(b, -.17 + i * .095, -.115 + i * .095, m - .05, m + .03, zt - .045, zt - .03, .01, 'plastic', '#3b3e41')
    rbox(b, q_(.30), q_(.48), m - .30, m - .04, z0 + .18, zt - .06, .015, 'plastic', '#17181a'); [rod(b, v(q_(q), m - .1, zt - .06), v(q_(q), m - .1, zt - .035), .012, 8, 'metal', c) for q, c in ((.34, '#9b2f26'), (.44, ALU))]; rbox(b, q_(-.49), q_(-.30), m - .1, m + .12, z0 + .2, zt - .08, .03, 'plastic', '#d7d9d2'); rod(b, v(q_(-.40), m, zt - .08), v(q_(-.40), m, zt - .05), .03, 12, 'plastic', '#1f4c8a'); rbox(b, q_(-.50), q_(-.28), y1 - .26, y1 - .04, zn - .22, zn - .07, .03, 'plastic', '#26282a'); pipe(b, curve([v(-.38, y1 - .2, zn - .1), v(-.2, y1 - .16, zn - .06), v(.0, m + .16, zt - .07)], 4), .036, 9, 'rubber', '#1c1d1f')
    m2 = b; m2.box(-w + .02, w - .02, y1 - .045, y1 - .01, z0 + .02, f(y1) - .05, 'metal', '#3c4043')
def wipers(K, lod, n=2):
    if lod: return
    b = K.m('body', 0); S = K.S
    for a0, a1 in ((-.52, .02), (.0, .54))[:n]:
        p = [S.cab.P(a0 + (a1 - a0) * t, .035 + .02 * t)[0] + S.cab.N(a0 + (a1 - a0) * t, .04)[0] * .010 for t in np.linspace(0, 1, 6)]; pipe(b, p, .005, 4, 'rubber', BLACK); q = S.cab.P(a1 - .02, -.03)[0] + S.cab.N(a1, .0)[0] * .02; pipe(b, [q, (q + p[3]) / 2 + S.cab.N(a1, .02)[0] * .012, p[3] + S.cab.N(a0, .04)[0] * .008], .007, 5, 'plastic', '#1c1d1f')
FARGLASS = ('plastic', '#303b41')
def lay(K, surf, g, slot, color, off=.022, mirror=False, tol=.03, step=(9, 9), part='body'):
    """A plain piece laid on a surface in the far level."""
    for q in getattr(g, 'geoms', [g]):
        q = q.simplify(tol)
        if q.area > .004: surf.panel(K.m(part, 2), q, slot, color, 2, gap=0, edge=0, off=off, mirror=mirror, step=step)
def far(K):
    """Level 2: under 600 triangles. Closed body, dark windows, lamps, grille and wheels where they belong."""
    C, S = K.C, K.S; m = K.V.m('body', 2); ua = S.ua; L = S.L; P = ('carpaint', 'accent'); ff, rr = C['front_end'], C['rear_end']; bump = C.get('bumper_skin', P); y0, y1 = S.y[0], S.y[-1]
    A = np.unique(np.round(np.r_[0, np.interp([.45, .78, .93], S.x[:300] / C['half'], S.u[:300]), ua(y0 - .75), ua(C['axles'][0]), ua(0.), ua(C['axles'][1]), ua(y1 + .5), L - np.interp([.45, .8, .95], S.x[::-1][:300] / C['half'], (L - S.u)[::-1][:300]), L], 3)); mid = C['bumper']
    coarse(m, S.body, A, [C['z0'], mid, lambda a: float(S.zt(a))], lambda a, b: bump if b < mid and not float(ua(C['axles'][0])) < a < float(ua(C['axles'][1])) else P)
    for g, k, *_ in ff['lamps'] + rr['lamps']: lay(K, S.body, g, 'lamp', LAMP[k], mirror=True)
    for g, *_ in ff['grilles']: lay(K, S.body, g, 'plastic', '#101112', mirror=g.bounds[0] > 0, off=.04, step=(.4, 9))
    ring = S.ringp.simplify(.02)
    if C.get('deckcut'): ring = ring.difference(C['deckcut'](S))
    S.deck.panel(m, ring.difference(Polygon(np.vstack([S.B[::60, :2], (S.B[::60, :2] * [-1, 1])[::-1]])).buffer(-.06).simplify(.05)), *P, 2, gap=0, edge=0, step=(C['half'] * .7, 1.1))
    cu = S.cu[-1]; k = S.ku; As = np.unique(np.round(np.r_[0, k[C['kA']] * .6, k[C['kA']], k[C['kA'] + 1], np.linspace(k[C['kA'] + 1], k[-3], 4)[1:], k[-2], cu], 3)); As = As[np.r_[True, np.diff(As) > .05]]; As[-1] = cu
    coarse(m, S.cab, As, [-.05, S.H * .5, S.H] if S.H > .9 else [-.05, S.H], lambda a, b: P)
    for g in K.win: lay(K, S.cab, g, *FARGLASS, mirror=True, off=.026)
    lay(K, S.cab, K.ws, *FARGLASS, step=(.45, 9), off=.02, tol=.05)
    if K.bl is not None: lay(K, S.cab, K.bl, *FARGLASS, step=(.6, 9), off=.02, tol=.05)
    i = np.arange(0, len(S.rring), 24); e = np.c_[S.rring[i], S.rz(S.rring[i][:, 1])]; q = e.copy(); c = np.r_[0, S.rring[:, 1].mean()]; q[:, :2] = c + (e[:, :2] - c) * .72; f = S.roof.P(q[:, 0], q[:, 1]); n = lambda p: S.roof.N(p[:, 0] * .96, c[1] + (p[:, 1] - c[1]) * .96); ne, nf = n(e), n(f); R_ = C.get('roof_skin', P)
    for a in range(len(e)): b = (a + 1) % len(e); m.tri(np.array([e[a], e[b], f[b]]), np.array([ne[a], ne[b], nf[b]]), *R_); m.tri(np.array([e[a], f[b], f[a]]), np.array([ne[a], nf[b], nf[a]]), *R_)
    face(m, f, Z, *R_)
    for y in C['axles']:
        for sx in (1, -1): face(m, [v(sx * (C['half'] + .003), y + C['arch'] * math.cos(t), K.zs + C['arch'] * math.sin(t)) for t in np.linspace(-.25, math.pi + .25, 8)], X * sx, 'plastic', '#0e0f10')
def assemble(name, what, C, style, rimc, rim, extra=None, cap=None, deep=.045):
    K = Car(name, what, C); C['prepare'](K.S, C) if 'prepare' in C else None; K.holes = []; K.S.body.k1 = K.S.cab.k1 = C.get('k1', 3.2)
    for lod in (0, 1):
        K.holes = []; K.win = []; skin(K, lod); cabin(K, lod); engine(K, lod); wipers(K, lod); K.wheels(lod, style, rimc, rim, cap, deep); K.far_glass = K.win + [K.ws] + ([K.bl] if K.bl is not None else []); extra(K, lod) if extra else None
    lamps = K.lamps; far(K); K.wheels(2, style, rimc, rim); extra(K, 2) if extra else None; K.lamps = lamps; frame(K); return K.V
def frame(K):
    """Pivots, seats, holds, boxes: everything that is not a shape."""
    C, V, S = K.C, K.V, K.S; r, w = C['wheel']; tr = C['track'] / 2; R = lambda p: [round(float(q), 3) for q in p]; names = [n for n in V.parts if n != 'body']; V.parts = {'body': V.parts['body']}; hinge = lambda y, x=None: (x if x is not None else float(S.body.P(ua_(y), .6)[0, 0]) - .03, y, .6); ua_ = S.ua
    for q, sx in (('r', 1), ('l', -1)): V.part('hub_f' + q, (sx * tr, C['axles'][0], r), Z, lim=[-C.get('lock', 36), C.get('lock', 36)]); V.part('wheel_f' + q, (sx * tr, C['axles'][0], r), X, 'hub_f' + q, 'spin'); V.part('wheel_r' + q, (sx * tr, C['axles'][1], r), X, None, 'spin')
    V.part('steering', C['wheel_at'], K.axis, lim=[-480, 480])
    for d in C['doors']:
        n, y0, y1 = d[0][0], d[0][1], d[0][2]
        for q, sx in (('r', 1), ('l', -1)):
            if d[1].get('hinge_kind') == 'slide': V.part(f'door_{n}{q}', (sx * (C['half'] - .05), (y0 + y1) / 2, .8), (sx * .0, -1, 0), None, 'slide', [0, d[1]['travel']]); V.parts[f'door_{n}{q}']['out'] = [round(sx * .10, 3), 0, 0]; continue
            x, y, z = hinge(y0 - .02 if d[0][5] == 'front' else y1 + .02); V.part(f'door_{n}{q}', (sx * x, y, z), Z * sx * (1 if d[0][5] == 'front' else -1), lim=[0, C.get('door_open', 66)])
    for n in names:
        if n not in V.parts: p = C['parts'][n]; V.part(n, *p[:2], **p[2])
    for k in ('hub_fr', 'hub_fl'):
        if k not in names: V.parts.pop(k); V.parts['wheel_' + k[4:]]['parent'] = 'body'
    lo, hi = S.y[-1], S.y[0]; dx = C['drive_x']; wa = np.array(C['wheel_at']); ax = K.axis; up = np.cross(ax, X) * -1; up = up if up[2] > 0 else -up; rr = C.get('wheel_r', .185); seats = []
    for q in C['seats']:
        nm, x, y, z, sw, kd = q[:6]; xs = [x] if kd != 'bench' else ([x - sw * .28, x + sw * .28] if sw < 1.45 else [x - sw * .32, x, x + sw * .32])
        for i, xx in enumerate(xs): seats.append(dict(name=nm if len(xs) == 1 else f'{nm}_{i + 1}', point=R((xx, y, z)), facing=[0, 1, 0], pose=C.get('pose', 'chair'), driver=nm == 'driver'))
    dv = next(q for q in seats if q['driver']); f = C['firewall']; hold = [dict(name=n, seat='driver', point=R(wa + X * sx * rr * .94 + up * rr * .3), part='steering') for n, sx in (('left', -1), ('right', 1))]; foot = [dict(name='right', seat='driver', point=R((dx + .11, f - .20, C['floor'] + .05)), part='body'), dict(name='left', seat='driver', point=R((dx - .16, f - .22, C['floor'] + .02)), part='body')]
    C['axles'][0]; col = C.get('boxes') or [dict(name='front', lo=[-C['half'] + .03, C['firewall'], C['z0']], hi=[C['half'] - .03, hi, float(S.top(C['axles'][0])) + .04]), dict(name='middle', lo=[-C['half'], lo + .85, C['z0']], hi=[C['half'], C['firewall'], float(S.top(0.))]), dict(name='rear', lo=[-C['half'] + .03, lo, C['z0']], hi=[C['half'] - .03, lo + .85, float(S.top(lo + .4)) + .02]), dict(name='cabin', lo=[-C['belt'][4][0] + .06, float(S.rring[:, 1].min()) - .25, float(S.top(0.))], hi=[C['belt'][4][0] - .06, float(S.rring[:, 1].max()) + .25, float(S.roof.P(0, S.rring[:, 1].mean())[0, 2])])]
    V.meta = dict(kind=C.get('kind', 'car'), wheels=[dict(part='wheel_' + n, centre=R((sx * tr, y, r)), radius=r, width=w, drive=n[0] in C.get('drive', 'f'), steer=n[0] == 'f') for n, sx, y in (('fr', 1, C['axles'][0]), ('fl', -1, C['axles'][0]), ('rr', 1, C['axles'][1]), ('rl', -1, C['axles'][1]))], axles=[R((0, y, r)) for y in C['axles']], steering=dict(part='steering', pivot=R(wa), axis=R(ax), ratio=C.get('ratio', 15), lock=C.get('lock', 36)), seats=seats, handholds=hold, footpoints=foot,
        door_side='left', doors=[dict(seat=nm, part=pt) for nm, pt in C.get('door_of', [])], stand=dict(left=R((-C['half'] - .45, dv['point'][1] + .1, 0)), right=R((C['half'] + .45, dv['point'][1] + .1, 0))), passengers=len(seats) - 1, lamps=K.lamps, plate=getattr(V, 'plate', None), exhaust=C.get('exhaust'), collision=[dict(name=c['name'], lo=R(c['lo']), hi=R(c['hi'])) for c in col],
        crumple=[dict(name='front', lo=R((-C['half'], hi - .65, C['z0'])), hi=R((C['half'], hi, .85)), depth=.45, parts=['hood']), dict(name='rear', lo=R((-C['half'], lo, C['z0'])), hi=R((C['half'], lo + .55, .95)), depth=.35, parts=[n for n in ('trunk', 'hatch', 'tailgate', 'back_r', 'back_l') if n in V.parts]), dict(name='left', lo=R((-C['half'], -1.1, .25)), hi=R((-C['half'] + .2, 1.0, .9)), depth=.15, parts=[n for n in V.parts if n[:5] == 'door_' and n[-1] == 'l']), dict(name='right', lo=R((C['half'] - .2, -1.1, .25)), hi=R((C['half'], 1.0, .9)), depth=.15, parts=[n for n in V.parts if n[:5] == 'door_' and n[-1] == 'r'])])
    V.shape = dict(wheelbase=round(C['axles'][0] - C['axles'][1], 3), track=C['track'], wheel_radius=r, tyre_width=w, seats=len(seats), seat_height=dv['point'][2], ground_clearance=C['z0'], front_axle_y=C['axles'][0], rear_axle_y=C['axles'][1])
