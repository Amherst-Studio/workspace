"""Motorcycles and scooters: wheels, forks, engines, tanks and lamps to put together. The chain is on the left (-X)."""
from _kit import *
from _bike import chain_link, beam_
P_ = ('carpaint', 'accent')
def loop(y, z, w, h, n=16, p=2.6, x=0., low=None):
    """Rounded cross-section at y; w wide, h high; low: another half height below the middle."""
    out = []
    for i in range(n):
        a = 2 * math.pi * (i + .5) / n; c, s = math.cos(a), math.sin(a); f = lambda q: math.copysign(abs(q) ** (2 / p), q); out.append(v(x + w / 2 * f(c), y, z + (h / 2 if s > 0 or low is None else low) * f(s)))
    return out
def skin(m, S, slot, color, lod, n=16, p=2.6, k=3, x=0., caps=(True, True)):
    """Body along y through the sections (y, z, w, h), rounded between them."""
    A = np.array(S, float)
    if lod == 0 and k > 1: A = curve(A, k)
    elif lod == 2 and len(A) > 3: A = A[[0, len(A) // 2, -1]]
    loft(m, [loop(q[0], q[1], max(q[2], .004), max(q[3], .004), (n, 8, 4)[lod], p, x) for q in A], slot, color, caps)
def stripe(m, S, n, p, k, y0, y1, h, slot='carpaint', color='trim', up=.0):
    """Painted line of height h along both sides of a body made with skin(), from y0 back to y1."""
    A = curve(np.array(S, float), k); A = A[(A[:, 0] <= y0) & (A[:, 0] >= y1)]
    for e in (1, -1):
        L = []
        for y, z, w, H in A:
            r = []
            for t in (-1, 0, 1): zz = H * up + h * t * min(1., (y - y1) / .06 + .15); s = abs(zz) / (H / 2); c = (1 - min(.99, s) ** p) ** (1 / p); r.append(v(e * (w / 2 * c + .0022), y, z + zz))
            L.append(r)
        quads(m, L, slot, color, close=False, inside=v(0, (y0 + y1) / 2, A[len(A) // 2][1]))
def wheel(V, name, c, r, w, rim, lod, kind='cast', rimc='#24272a', discs=(1, -1), dr=.15, knobs=False, hub=.045, dx=None):
    """Tyre with a round tread. kind: cast (five double spokes) or wire; discs: sides with a brake disc."""
    m = V.m(name, lod); c = np.asarray(c, float); h = w / 2; seg = (30, 14, 8)[lod]; s = r - rim
    if lod == 2: turned(m, c, [(-h * .8, rim), (0, r), (h * .8, rim)], seg, 'rubber', TYRE, inside=(0, rim)); [disc(m, c + X * e * h * .5, rim, X * e, seg, 'metal', rimc) for e in (1, -1)]; return
    T = [(h * .74, rim - .004), (h * .92, rim + s * .28), (h, rim + s * .52), (h * .93, rim + s * .72), (h * .72, r - s * .12), (h * .40, r - s * .025), (0, r)]; T = T if lod == 0 else [T[0], T[2], T[4], T[6]]; prof = T + [(-a, b) for a, b in T[-2::-1]]; turned(m, c, prof, seg, 'rubber', TYRE, inside=(0, rim))
    if knobs and lod == 0:
        for i in range(44):
            a = 2 * math.pi * i / 44; d = v(0, math.cos(a), math.sin(a)); e = v(0, -math.sin(a), math.cos(a))
            for x in ((-.74, .74, -.02) if i % 2 else (-.36, .36)): rr = r - s * .12 * (abs(x) / .72) ** 2; q = c + X * x * h + d * (rr - .012); loft(m, [[q + d * t + e * .013 * u + X * .011 * w_ for u, w_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for t in (0, .0122)], 'rubber', '#222223', (False, True), False)
    elif lod == 0:
        for i in range(18):
            a = 2 * math.pi * i / 18
            for sx in (1, -1):
                q = [c + v(sx * h * x, (rr + .0012) * math.cos(a + da), (rr + .0012) * math.sin(a + da)) for x, rr, da in ((.12, r - .0004, 0), (.12, r - .0004, .025), (.74, r - s * .13, .12), (.74, r - s * .13, .10))]; face(m, q, v(sx * .3, math.cos(a), math.sin(a)), 'rubber', '#0a0a0b')
    k = h * .74; R = rim; prof = [(-k, R + .004), (-k - .003, R - .006), (-k * .7, R - .016), (-k * .3, R - .026), (k * .3, R - .026), (k * .7, R - .016), (k + .003, R - .006), (k, R + .004)]; turned(m, c, prof if lod == 0 else [prof[1], prof[3], prof[4], prof[6]], seg, 'metal' if kind == 'cast' else 'chrome', rimc, inside=(0, R + .02)); turned(m, c, [(-k * .3, R - .0255), (k * .3, R - .0255)], seg, 'metal', rimc, inside=(0, 9)) if lod == 9 else None
    ri = R - .024
    turned(m, c, [(-.062, .012), (-.062, hub * .8), (-.03, hub), (.03, hub), (.062, hub * .8), (.062, .012)] if lod == 0 else [(-.06, 0), (-.06, hub), (.06, hub), (.06, 0)], (14, 6)[lod], 'metal', rimc if kind == 'cast' else ALU, inside=(0, 0))
    if kind == 'cast':
        for i in range(5):
            for da in ((-.17, .17) if lod == 0 else (0,)):
                a = 2 * math.pi * i / 5 + .3; b = a + da * .8; d0 = v(0, math.cos(a + da * 1.6), math.sin(a + da * 1.6)); d1 = v(0, math.cos(b), math.sin(b)); A, B = c + d0 * hub * .9, c + d1 * (ri + .004); u = unit(np.cross(X, B - A)); L = []
                for q, t, x in ((A, .011, .024), ((A + B) / 2, .008, .017), (B, .010, .019)) if lod == 0 else ((A, .016, .022), (B, .013, .018)): L.append([q + u * t * i_ + X * x * j for i_, j in ((1, .6), (.4, 1), (-.4, 1), (-1, .6), (-1, -.6), (-.4, -1), (.4, -1), (1, -.6))] if lod == 0 else [q + u * t * i_ + X * x * j for i_, j in ((1, 1), (-1, 1), (-1, -1), (1, -1))])
                loft(m, L, 'metal', rimc, (False, False))
    else:
        for i in range(36 if lod == 0 else 14):
            a = 2 * math.pi * i / (36 if lod == 0 else 14); e = 1 if i % 2 else -1; b = a + ((.7 if (i // 2) % 2 else -.7) if lod == 0 else .3); A, B = c + v(e * .035, hub * .95 * math.cos(b), hub * .95 * math.sin(b)), c + v(e * .004, (ri + .002) * math.cos(a), (ri + .002) * math.sin(a)); rod(m, A, B, .0019 if lod == 0 else .003, 3, 'metal', '#c3c7c9', False)
    for e in discs:
        x = e * (dx or .072); disc(m, c + X * (x + e * .0025), dr, X * e, (30, 10)[lod], 'metal', '#a5a9ab', dr * .66 if lod == 0 else 0); disc(m, c + X * (x - e * .0025), dr, -X * e, (30, 10)[lod], 'metal', '#a5a9ab', dr * .66 if lod == 0 else 0)
        if lod == 0:
            turned(m, c, [(x - .0025, dr), (x + .0025, dr)], 30, 'metal', '#8d9193', inside=(x, 0)); turned(m, c, [(x - .0025, dr * .66), (x + .0025, dr * .66)], 30, 'metal', '#5b5f62', inside=(x, 9)); disc(m, c + X * (x + e * .001), dr * .70, X * e, 20, 'metal', '#3c3f42', .03); turned(m, c, [(e * .06, .034), (x + e * .004, .034), (x + e * .006, .012)], 14, 'metal', '#3c3f42', inside=(0, 0))
            for i in range(15): a = 2 * math.pi * i / 15; q = c + v(x + e * .0032, dr * .83 * math.cos(a), dr * .83 * math.sin(a)); disc(m, q, .005, X * e, 5, 'metal', '#2b2d2f')
def front(B):
    """Points of the steering from wheelbase, wheel radius, head angle, offset, fork length and height of the head."""
    a = math.radians(B['head']); hd = v(0, -math.cos(a), math.sin(a)); side = v(0, math.sin(a), math.cos(a)); F, R = v(0, B['wb'] / 2, B['rf']), v(0, -B['wb'] / 2, B['rr']); ax = F - side * B['offset']; lo = ax + hd * B['fork']; hi = lo + hd * B['headtube']; return dict(F=F, R=R, hd=hd, side=side, ax=ax, lo=lo, hi=hi)
def fork(V, lod, P, B, x=.095, r=.0205, gaiter=False, upside=False, lowc='#8d9193', topc='#b9bdbf'):
    """Two legs with yokes: the tubes turn with the bars, the lower legs also slide."""
    s, f = V.m('steer', lod), V.m('fork_lower', lod); hd, side, o = P['hd'], P['side'], B['offset']; n = (14, 6, 3)[lod]; F, lo, hi = P['F'], P['lo'], P['hi']; L = B['fork']
    for e in (1, -1):
        c = F + X * e * x; j = c + hd * L * B.get('leg', .52); top = c + hd * (L + B['headtube'] + .012)
        rod(s, j - hd * .02 if lod == 0 else j, top, r if not upside else r * 1.35, n, 'metal', topc)
        if lod < 2: pipe(f, [c - hd * .028, c - hd * .02, c + hd * .02, j - hd * .012, j] if lod == 0 else [c - hd * .02, j], [r * .7, r * 1.1, r * 1.35, r * 1.35, r * 1.42] if lod == 0 else r * 1.3, n, 'metal', lowc)
        else: rod(f, c, j, r * 1.3, n, 'metal', lowc)
        if gaiter and lod == 0: q = np.linspace(0, 1, 23); pipe(s, [j + hd * (L * .38 * t) for t in q], [r * (1.95 if i % 2 else 1.5) for i in range(23)], 12, 'rubber', '#1d1e20')
        elif gaiter and lod == 1: rod(s, j, j + hd * L * .38, r * 1.75, 6, 'rubber', '#1d1e20')
        if lod == 0: rod(s, top, top + hd * .008, r * .8, 10, 'metal', '#5c6064'); rod(f, c - X * e * .02 - side * 0, c + X * e * .022, .015, 10, 'metal', '#5c6064')
    for q, h in ((lo, .034), (hi, .028)):
        m_ = q + side * o; w = x + r * 1.5
        if lod == 0: loft(s, [[m_ + X * a + side * b + hd * z for a, b in ((-w, .02), (-w + .02, .033), (-.03, .012), (.03, .012), (w - .02, .033), (w, .02), (w, -.02), (w - .02, -.033), (.035, -.02 - o), (-.035, -.02 - o), (-w + .02, -.033), (-w, -.02))] for z in (-h / 2, h / 2)], 'metal', '#2c2e31' if q is lo else ALU, smooth=False)
        elif lod == 1: loft(s, [[m_ + X * a + side * b + hd * z for a, b in ((-w, .03), (w, .03), (w, -.05), (-w, -.05))] for z in (-h / 2, h / 2)], 'metal', '#2c2e31', smooth=False)
    if lod == 0: rod(s, lo - hd * .01, hi + hd * .02, .014, 10, 'metal', STEEL); rod(f, F - X * x, F + X * x, .009, 8, 'metal', STEEL)
    elif lod == 1: rod(f, F - X * x, F + X * x, .010, 4, 'metal', STEEL)
def caliper(m, c, r, e, x, lod, a=150, color='#2f3235'):
    if lod: return
    a = math.radians(a); q = np.asarray(c, float) + v(0, r * math.cos(a), r * math.sin(a)); u = v(0, -math.sin(a), math.cos(a)); d = v(0, math.cos(a), math.sin(a)); loft(m, [[q + u * i * .042 + d * j * .026 + X * e * h for i, j in ((1, .6), (.6, 1), (-.6, 1), (-1, .6), (-1, -.6), (-.7, -1), (.7, -1), (1, -.6))] for h in (x - .022, x + .024)], 'metal', color, smooth=False); [rod(m, q + u * i * .02 + X * e * (x + .02), q + u * i * .02 + X * e * (x + .03), .013, 10, 'metal', '#5c6064') for i in (1, -1)]
def bars(V, lod, B, c, grip, rise, sweep=.05, color='#1d1f21', levers=True, mirror=True, r=.0115, gripc='#17181a', boxes=True, ml=.17):
    """Handlebar from the clamp c to the grips; grip: outer end (x, y, z). Returns the middle of the grips."""
    m = V.m('steer', lod); g = v(*grip); n = (9, 5, 3)[lod]; k = v(g[0] * .34, c[1] + rise[0], c[2] + rise[1]); i_ = g + v(-.13, sweep * .55, .004); line = [v(-q[0], q[1], q[2]) for q in (g, i_, k)] + [v(-.05, *c[1:]), v(.05, *c[1:])] + [k, i_, g]
    if lod == 2: line = [line[0], line[2], line[-3], line[-1]]
    pipe(m, curve(line, 3) if lod == 0 else line, r if lod < 2 else r * 1.3, n, 'metal', color)
    for e in (1, -1):
        M = v(e, 1, 1); a, b = g * M, (g + v(-.125, sweep * .53, .003)) * M; d = unit(a - b)
        if lod == 2:
            if mirror: p = b + v(0, .01, 0); q = p + v(e * .10, .03, ml + .01); two(m, [p - X * .006, p + X * .006, q], 'metal', '#17181a'); two(m, [q + v(-.06, 0, -.043), q + v(.06, 0, -.043), q + v(.06, 0, .043), q + v(-.06, 0, .043)], 'plastic', '#17181a')
            continue
        pipe(m, [b, b + d * .006, b + d * .008, a - d * .004, a + d * .004] if lod == 0 else [b, a], [.021, .021, .0165, .0168, .014] if lod == 0 else .017, (10, 5)[lod], 'rubber', gripc)
        if lod == 0: rod(m, a + d * .004, a + d * .022, .012, 10, 'metal', '#5c6064')
        if boxes and lod == 0: q = b - d * .03; rbox(m, *sorted((q[0] - .022, q[0] + .022)), q[1] - .02, q[1] + .026, q[2] - .02, q[2] + .02, .008, 'plastic', '#1c1d1f', along='x'); [rbox(m, q[0] - .010 + t, q[0] - .002 + t, q[1] - .024, q[1] - .018, q[2] - .004, q[2] + .006, .003, 'plastic', c_, along='y') for t, c_ in ((0, '#8c2a24'), (.012, '#c9cbc8'))]
        if levers:
            p = b - d * .02 + v(0, .03, 0); f = [p, p + d * .03 + v(0, .02, -.004), p + d * .10 + v(0, .024, -.008), p + d * .17 + v(0, .018, -.012)]; pipe(m, curve(f, 3) if lod == 0 else [f[0], f[1], f[3]], [.007] * 4 + [.0052] * 5 + [.008] if lod == 0 else .006, (6, 3)[lod], 'metal', '#a9adaf')
            if lod == 0 and e == 1: rbox(m, p[0] - .03, p[0] + .02, p[1] - .012, p[1] + .025, p[2] + .012, p[2] + .042, .006, 'plastic', '#1c1d1f', along='z')
        if mirror:
            p = b - d * .03 + v(0, .008, .015); q = p + v(e * .07, .035, ml); pipe(m, curve([p, p + v(e * .01, .03, .07), q], 4) if lod == 0 else [p, q], .0052, (7, 3)[lod], 'metal', '#17181a'); mirror_(m, q + v(e * .03, -.008, .012), e, lod)
    return g + v(-.06, sweep * .25, 0)
def mirror_(m, c, e, lod, w=.062, h=.043):
    out = unit(v(-e * .12, -1, .04)); u = unit(np.cross(Z, out)); up = np.cross(out, u); n = (12, 8)[lod]; L = lambda s, d: [c + u * w * s * math.copysign(abs(math.cos(a)) ** .75, math.cos(a)) + up * h * s * math.copysign(abs(math.sin(a)) ** .75, math.sin(a)) - out * d for a in [2 * math.pi * i / n for i in range(n)]]
    loft(m, [L(1, 0), L(1.03, .008), L(.85, .024), L(.3, .032)] if lod == 0 else [L(1, 0), L(.7, .026)], 'plastic', '#17181a'); face(m, [q + out * .0015 for q in L(.9, 0)], out, 'chrome', '#cfd6da')
def lamp(V, m, part, kind, c, out, r, lod, bucket=('plastic', '#1c1d1f'), depth=.10, ring='chrome', lens=True, meta=None):
    """Round lamp with depth."""
    o = unit(out); c = np.asarray(c, float); n = (24 if r > .04 else 12, 8 if r > .04 else 5, 5)[lod]
    turned(m, c, [(-depth, r * .25), (-depth * .8, r * .62), (-depth * .35, r * .95), (0, r * 1.02)] if lod == 0 else [(-depth, r * .4), (0, r)], n, *bucket, axis=o, inside=(-depth / 2, 0)); disc(m, c - o * depth, r * (.25 if lod == 0 else .4), -o, n, *bucket)
    if lod: disc(m, c, r, o, n, 'lamp', LAMP[kind])
    else:
        turned(m, c, [(-.004, r * 1.04), (.006, r * 1.05), (.008, r * .93), (.0, r * .90)], n, ring, '#b9bdbf' if ring == 'chrome' else '#1c1d1f', axis=o, inside=(0, r * .97))
        if lens: turned(m, c, [(0, r * .92), (-.02, r * .62), (-.034, r * .26), (-.036, 0)], n, 'chrome', '#c3c7c9', axis=o, inside=(.09, 0)); turned(m, c, [(-.034, r * .3), (-.012, r * .26), (-.004, 0)], 12, 'lamp', LAMP[kind], axis=o, inside=(-.03, 0)); turned(m, c, [(.002, r * .92), (.012, r * .55), (.015, 0)], n, 'glass', '#dfe8ea', axis=o, inside=(-.05, 0))
        else: turned(m, c, [(.002, r * .92), (.012, r * .6), (.016, 0)], n, 'lamp', LAMP[kind], axis=o, inside=(-.05, 0))
        V.lamps.append(dict(kind=kind, point=[round(float(q), 3) for q in c + o * .015], dir=[round(float(q), 3) for q in o], part=part))
def signals(V, m, part, c, out, lod, stalk=.06, r=.026):
    for e in (1, -1):
        q = v(e * c[0], c[1], c[2]); p = q + X * e * stalk
        if lod < 2: rod(m, q, p, .006, (7, 3)[lod], 'rubber', '#17181a')
        if lod < 2: lamp(V, m, part, 'turn', p + v(e * .02, 0, 0) + v(*out) * .022, out, r, lod, depth=.04, ring='plastic', lens=False)
def plate(V, m, c, out, lod, text, part='body'):
    o = unit(out); r = unit(np.cross(o, Z)) * -1; u = np.cross(r, o) * -1; u = u if u[2] > 0 else -u; r = np.cross(u, o); c = np.asarray(c, float); Q = [c + r * a * .089 + u * b * .051 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; face(m, Q, o, 'paint', '#dfe1de'); face(m, [q - o * .003 for q in Q], -o, 'metal', '#8a8d8f')
    if lod == 0: label(m, text, c - u * .008, r, u, .040, '#2b2d2f'); face(m, [c + o * .001 + r * a * .085 + u * b for a, b in ((-1, .036), (1, .036), (1, .046), (-1, .046))], o, 'paint', '#5d7466')
    if lod == 0: V.plate_ = dict(centre=[round(float(q), 3) for q in c], out=[round(float(q), 3) for q in o], size=[.178, .102], part=part, text=text)
def fins(m, c, d, w, l, n, step, lod, color='#8f9396', core='#6f7375', s0=0., grow=0.):
    """Finned cylinder block: c the middle of its foot, d its direction; w wide (x), l long."""
    d = unit(d); u = unit(np.cross(X, d)); H = n * step; L = lambda a, b, h: [c + X * i * a / 2 + u * j * b / 2 + d * h for i, j in ((1, .8), (.9, 1), (-.9, 1), (-1, .8), (-1, -.8), (-.9, -1), (.9, -1), (1, -.8))]
    loft(m, [L(w * .90, l * .86, s0), L(w * .90, l * .86, H)] if lod == 0 else [L(w, l, s0), L(w, l, H)], 'metal', core, smooth=False)
    if lod == 0: [loft(m, [L(w * (1 + grow * i / n), l * (1 + grow * i / n), i * step), L(w * (1 + grow * i / n), l * (1 + grow * i / n), i * step + step * .36)], 'metal', color, smooth=False) for i in range(1, n)]
def spring(m, a, b, r, w, turns, lod, color='#b3b7b9', body='#2a2c2e'):
    a, b = np.asarray(a, float), np.asarray(b, float); d = unit(b - a); rod(m, a, b, r * .45, (8, 4, 3)[lod], 'metal', '#c3c7c9')
    if lod == 2: return
    rod(m, a + d * .02, a + (b - a) * .45, r * .72 if lod == 0 else r, (10, 5)[lod], 'metal', body)
    if lod == 0:
        u = unit(np.cross(d, X)) if abs(d[0]) < .9 else Z; w_ = np.cross(d, u); L = np.linalg.norm(b - a); N = turns * 8; pipe(m, [a + d * L * (.12 + .74 * i / N) + r * (math.cos(2 * math.pi * i / 8) * u + math.sin(2 * math.pi * i / 8) * w_) for i in range(N + 1)], w, 4, 'metal', color); rod(m, a + d * L * .86, a + d * L * .90, r * 1.15, 12, 'metal', body); rod(m, a + d * L * .09, a + d * L * .12, r * 1.15, 12, 'metal', body)
        for q in (a, b): rod(m, q - X * .014, q + X * .014, .014, 9, 'metal', '#3c3f42')
def chain(V, lod, B, A, R, ra, rr, x):
    """Chain over the front sprocket at A and the rear one at R; the rear sprocket turns with the wheel."""
    b = V.m('swing', lod); A, R = np.asarray(A, float), np.asarray(R, float); W = V.m('wheel_r', lod); c = X * x
    if lod == 2: return
    for s in (1, -1):
        d = unit(R - A); n_ = unit(np.cross(X, d)); n_ = n_ if n_[2] > 0 else -n_; p, q = A + n_ * s * ra + c, R + n_ * s * rr + c
        if lod == 0:
            N = int(np.linalg.norm(q - p) / .0165); P = [p + (q - p) * i / N - Z * (.012 * math.sin(math.pi * i / N) if s < 0 else 0) for i in range(N + 1)]; [chain_link(b, a_, b_, .0062 if i % 2 else .0046) for i, (a_, b_) in enumerate(zip(P, P[1:]))]
        else: two(b, [p - Z * .006, q - Z * .006, q + Z * .006, p + Z * .006], 'metal', '#4a4d50')
    if lod == 0:
        M = 34; [face(W, [R + c + X * e * .003, R + c + X * e * .003 + v(0, rr * (.96 + .07 * (i % 2)) * math.cos(2 * math.pi * i / 68), rr * (.96 + .07 * (i % 2)) * math.sin(2 * math.pi * i / 68)), R + c + X * e * .003 + v(0, rr * (1.03 - .07 * (i % 2)) * math.cos(2 * math.pi * (i + 1) / 68), rr * (1.03 - .07 * (i % 2)) * math.sin(2 * math.pi * (i + 1) / 68))], X * e, 'metal', '#74787b') for i in range(68) for e in (1, -1)]
    else: [disc(W, R + c + X * e * .003, rr, X * e, 10, 'metal', '#74787b') for e in (1, -1)]
def muffler(m, a, b, r, lod, slot='chrome', color='#aeb2b4', tip=True):
    a, b = np.asarray(a, float), np.asarray(b, float); d = unit(b - a); L = np.linalg.norm(b - a); n = (16, 7, 3)[lod]
    if lod == 2: turned(m, a, [(0, r * .6), (L, r)], 3, slot, color, axis=d, inside=(L / 2, 0)); return
    turned(m, a, [(0, r * .5), (L * .12, r * .92), (L * .2, r), (L * .93, r), (L * .985, r * .86), (L, r * .62)] if lod == 0 else [(0, r * .5), (L * .18, r), (L, r * .9)], n, slot, color, axis=d, inside=(L / 2, 0)); disc(m, b, r * (.62 if lod == 0 else .9), d, n, 'metal', '#2b2d2f')
    if lod == 0 and tip: turned(m, b, [(-.01, r * .4), (.012, r * .4), (.012, r * .34), (-.0, r * .34)], 12, slot, color, axis=d, inside=(0, r * .37)); disc(m, b + d * .001, r * .33, d, 12, 'plastic', '#060607')
def make(name, what, B, build, parts=('steer', 'fork_lower', 'wheel_f', 'swing', 'wheel_r', 'stand')):
    """Runs build(V, lod, B, P) three times and writes the metadata."""
    V = Vehicle(name, what); V.lamps = []; V.plate_ = None; P = front(B)
    for n in parts: V.parts[n] = {}
    for l in range(3): build(V, l, B, P)
    for n in parts: V.parts.pop(n)
    V.part('steer', P['lo'], P['hd'], lim=[-B['lock'], B['lock']]); V.part('fork_lower', P['F'], P['hd'], 'steer', 'slide', [0, B['travel']]) if 'fork_lower' in parts else None; V.part('wheel_f', P['F'], X, 'fork_lower' if 'fork_lower' in parts else 'steer', 'spin'); V.part('swing', B['pivot'], X, None, lim=[-8, 14]); V.part('wheel_r', P['R'], X, 'swing', 'spin'); V.part('stand', B['stand'], B.get('stand_axis', (1, 0, .0)), lim=B.get('stand_lim', [0, 95])) if 'stand' in parts else None
    for k in ('kick', 'lid'):
        if k in parts: V.part(k, *B[k][:2], lim=B[k][2])
    r = lambda p: [round(float(c), 3) for c in p]; M = [-1, 1, 1]; g = np.array(B['hand']); ft = np.array(B['foot']); a = math.radians(B['head']); seats = [dict(name='rider', point=r(B['rider']), facing=[0, 1, 0], pose=B.get('pose', 'ride'), driver=True)]; hold = [dict(name='left', seat='rider', point=r(g * M), part='steer'), dict(name='right', seat='rider', point=r(g), part='steer')]; foot = [dict(name='right', seat='rider', point=r(ft), part='body'), dict(name='left', seat='rider', point=r(ft * M), part='body')]
    if B.get('pillion'):
        q, h, f = (np.array(e, float) for e in B['pillion']); seats.append(dict(name='pillion', point=r(q), facing=[0, 1, 0], pose='ride', driver=False)); hold += [dict(name='left', seat='pillion', point=r(h * M), part='body'), dict(name='right', seat='pillion', point=r(h), part='body')]; foot += [dict(name='right', seat='pillion', point=r(f), part='body'), dict(name='left', seat='pillion', point=r(f * M), part='body')]
    pts = np.array([p for m in V.lod[0].values() for p in m.v]); lo, hi = pts.min(0), pts.max(0); col = [dict(name=n, lo=r(np.maximum(l_, lo)), hi=r(np.minimum(h_, hi))) for n, l_, h_ in B['boxes']]
    V.meta = dict(kind=B.get('kind', 'motorcycle'), wheels=[dict(part='wheel_f', centre=r(P['F']), radius=B['rf'], width=B['wf'], drive=False, steer=True), dict(part='wheel_r', centre=r(P['R']), radius=B['rr'], width=B['wr'], drive=True, steer=False)], axles=[r(P['F']), r(P['R'])], steering=dict(part='steer', pivot=r(P['lo']), axis=r(P['hd']), head_angle=B['head'], trail=round((B['rf'] * math.cos(a) - B['offset']) / math.sin(a), 4), lock=B['lock']), seats=seats, handholds=hold, footpoints=foot, door_side='left', stand=dict(left=[-.5, r(B['rider'])[1], 0], right=[.5, r(B['rider'])[1], 0]), passengers=len(seats) - 1, lamps=V.lamps, plate=V.plate_, exhaust=B['exhaust'], collision=col, lean_max=B['lean'], lean_parked=B.get('parked', 11),
        crumple=[dict(name='front', lo=r((-.2, P['F'][1] - .1, .2)), hi=r((.2, hi[1], 1.0)), depth=.15, parts=['steer', 'wheel_f'])])
    V.shape = dict(wheelbase=B['wb'], track=0, wheel_radius=B['rr'], wheel_radius_front=B['rf'], tyre_width=B['wr'], tyre_width_front=B['wf'], seats=len(seats), seat_height=seats[0]['point'][2], head_angle=B['head'], trail=V.meta['steering']['trail'], fork_travel=B['travel'], ground_clearance=B['clear']); return V
