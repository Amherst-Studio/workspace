"""Bicycles: one builder, three characters. The chain is on the right (+X)."""
from _kit import *
def wheel(V, name, c, B, lod, parent, front):
    r, t = B['r'], B['tyre'] / 2; m = V.m(name, lod); seg = (34, 14, 8)[lod]; c = np.asarray(c, float)
    if lod == 2:
        for s in (1, -1): turned(m, c, [(s * t, r - t * 2), (s * t * .2, r)], seg, 'rubber', TYRE, inside=(0, r - t))
        return
    n = 8 if lod == 0 else 4; prof = [(t * math.sin(a), r - t + t * math.cos(a)) for a in [(.5 if lod else 0) * math.pi / 2 + 2 * math.pi * i / n for i in range(n)]]; turned(m, c, prof, seg, 'rubber', B.get('wall', TYRE) if lod == 0 and B.get('wall') else TYRE, closed=True)
    if lod == 0 and B.get('wall'): turned(m, c, [(-t * .72, r - t * .42), (-t * .4, r - .0005 - t * .08), (0, r + .0008), (t * .4, r - .0005 - t * .08), (t * .72, r - t * .42)], seg, 'rubber', TYRE, inside=(0, r - t))
    if B.get('knobs') and lod == 0:
        for i in range(46):
            a = 2 * math.pi * i / 46
            for x in ((-.62, .62) if i % 2 else (0,)): q = c + v(x * t, 0, 0); d = v(0, math.cos(a), math.sin(a)); e = v(0, -math.sin(a), math.cos(a)); h = r - t + t * math.cos(math.asin(abs(x))); P = [q + d * (h + .0016) + e * (.0085 * u) + X * (.009 * w) for u, w in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; face(m, P, d, 'rubber', '#222223')
    k = t * .62; rim = [(-k, r - 2 * t + .004), (-k, r - 2 * t - .012), (-k * .45, r - 2 * t - B['rim']), (k * .45, r - 2 * t - B['rim']), (k, r - 2 * t - .012), (k, r - 2 * t + .004)]; turned(m, c, rim if lod == 0 else [rim[0], rim[2], rim[3], rim[5]], seg, 'metal', B['rimc'], closed=True)
    ri = r - 2 * t - B['rim']; fl = .032; hr = .024 if front else .029
    if lod == 0:
        turned(m, c, [(-.05, .008), (-.05, .017), (-fl - .003, .019), (-fl, hr), (-fl + .004, hr), (-fl + .008, .016), (fl - .008, .016), (fl - .004, hr), (fl, hr), (fl + .003, .019), (.05, .017), (.05, .008)], 14, 'metal', ALU, inside=(0, .002))
        for i in range(B['spokes']):
            a = 2 * math.pi * i / B['spokes']; s = 1 if i % 2 else -1; b = a + (.62 if (i // 2) % 2 else -.62); rod(m, c + v(s * fl * .97, hr * .93 * math.cos(b), hr * .93 * math.sin(b)), c + v(s * k * .2, (ri + .003) * math.cos(a), (ri + .003) * math.sin(a)), .00115, 3, 'metal', '#c9cdcf', caps=False)
        for s in (1, -1): rod(m, c + v(s * .05, 0, 0), c + v(s * .066, 0, 0), .0085, 6, 'metal', STEEL)
        if B.get('disc'): dx = -.047; [disc(m, c + v(dx + s * .001, 0, 0), .088, v(s, 0, 0), 22, 'metal', '#9a9ea1', .062) for s in (1, -1)]; [two(m, [c + v(dx, .02 * math.cos(a), .02 * math.sin(a)), c + v(dx, .066 * math.cos(a + .35), .066 * math.sin(a + .35)), c + v(dx, .066 * math.cos(a + .55), .066 * math.sin(a + .55))], 'metal', '#7f8487') for a in [k_ * math.pi / 3 for k_ in range(6)]]
        a = .4; rod(m, c + v(0, (ri - .035) * math.cos(a), (ri - .035) * math.sin(a)), c + v(0, ri * math.cos(a), ri * math.sin(a)), .0028, 5, 'metal', '#303234')
    else:
        turned(m, c, [(-.05, .016), (.05, .016)], 5, 'metal', ALU, inside=(0, 0))
        for i in range(12): a = 2 * math.pi * i / 12; e = .0022; two(m, [c + v(0, .015 * math.cos(a), .015 * math.sin(a)), c + v(0, ri * math.cos(a - e / ri), ri * math.sin(a - e / ri)), c + v(0, ri * math.cos(a + e / ri), ri * math.sin(a + e / ri))], 'metal', '#b6babc')
def guard(m, c, r, w, a0, a1, lod, color):
    """Mudguard: a curved strip, seen from both sides. Angles from the front (0) over the top (90) to the back (180)."""
    k = (14, 6, 2)[lod]; a0 += 180; a1 += 180; pr = [(-w, r - .012), (-w * .6, r), (w * .6, r), (w, r - .012)] if lod < 1 else [(-w, r), (w, r)]
    turned(m, c, pr, k, 'carpaint', color, inside=(0, 0), arc=(a0, a1)); turned(m, c, [(pr[0][0], pr[0][1] - .002), (pr[-1][0], pr[-1][1] - .002)] if lod else [(x, q - .002) for x, q in pr], k, 'plastic', DARK, inside=(0, 9), arc=(a0, a1)) if lod < 2 else None
def saddle(m, p, L, W, lod, color, tilt=0.):
    n = (10, 6, 4)[lod]; S = []; T = np.linspace(0, 1, (8, 4, 2)[lod])
    for t in T:
        w = W / 2 * (.24 + .76 * max(0, (t - .3) / .7) ** 1.3) if lod < 2 else W / 2 * (.3 + .6 * t); w *= 1 if t < .97 else .86; h = .034 + .02 * t; y = p[1] + L * (.56 - t); z = p[2] + .012 * (2 * t - 1) ** 2 - (.016 if t in (0, 1) else 0)
        S.append([v(p[0] + w * math.cos(a), y, z - .001 + (h * .32 * math.sin(a) if math.sin(a) > 0 else h * 1.3 * math.sin(a)) - h * .32) for a in [2 * math.pi * i / n for i in range(n)]])
    loft(m, S, 'fabric' if lod < 2 else 'plastic', color)
    if lod == 0:
        for s in (1, -1): pipe(m, curve([(s * .012, p[1] + L * .42, p[2] - .05), (s * .022, p[1] + .05, p[2] - .066), (s * .022, p[1] - .05, p[2] - .066), (s * .04, p[1] - L * .34, p[2] - .055)], 3), .0035, 5, 'metal', STEEL)
def build(V, lod, B):
    wb, r = B['wb'], B['r']; R, F = v(0, -wb / 2, r), v(0, wb / 2, r); n = (9, 5, 3)[lod]; c = 'accent'; b = V.m('body', lod); s = V.m('steer', lod); tube = B['tube']
    ha, sa = math.radians(B['head']), math.radians(B['seat']); hd = v(0, -math.cos(ha), math.sin(ha)); sd = v(0, -math.cos(sa), math.sin(sa)); side = v(0, math.sin(ha), math.cos(ha))
    bb = v(0, R[1] + math.sqrt(B['stay'] ** 2 - B['drop'] ** 2), r - B['drop']); ax = F - side * B['rake']                                             # a point on the steering line
    lo = ax + hd * B['fork']; hi = lo + hd * B['headtube']; st = bb + sd * B['st']; sp = bb + sd * B['sit']; V.P = dict(R=R, F=F, bb=bb, lo=lo, hi=hi, hd=hd, st=st, sp=sp, ax=ax)
    # ---- frame
    J = lambda a, b_, ra, rb=None: rod(b, a, b_, ra, n, 'carpaint', c, False, rb)
    if B.get('step'):
        pipe(b, curve([lo + hd * .012, lo + v(0, -.11, -.11), bb + v(0, .17, .1), bb + v(0, .03, .012)], (5, 3)[lod]) if lod < 2 else [lo, bb], tube, n, 'carpaint', c, False); pipe(b, curve([hi - hd * .03, hi + v(0, -.12, -.16), bb + sd * .24 + v(0, .13, .03), bb + sd * .2], (5, 3)[lod]) if lod < 2 else [hi - hd * .03, bb + sd * .2], tube * .8, n, 'carpaint', c, False)
    else: J(hi - hd * B.get('ttd', .03), bb + sd * B['tt'], tube * .92); J(lo + hd * .028, bb, tube * 1.12)
    J(bb, st, tube * .9); J(lo - hd * .002, hi + hd * .002, tube * 1.15)
    for x in ((1, -1) if lod < 2 else (0,)):
        w = B['tyre'] / 2 + .014; q = R + v(x * .062, 0, 0)
        if lod == 0: pipe(b, curve([bb + v(x * .028, 0, 0), bb + (R - bb) * .2 + v(x * w, 0, 0), bb + (R - bb) * .52 + v(x * w * 1.2, 0, 0), q], 3), [.0115] * 6 + [.0095] * 4, 8, 'carpaint', c, False); a = bb + sd * B['ss']; pipe(b, curve([a + v(x * .012, 0, 0), a + (R - a) * .16 + v(x * w, 0, 0), a + (R - a) * .6 + v(x * w * 1.2, 0, 0), q], 3), .0078, 7, 'carpaint', c, False)
        else: rod(b, bb + v(x * .03, 0, 0), q, .011, 4 if lod == 1 else 3, 'carpaint', c, False); rod(b, bb + sd * B['ss'] + v(x * .014, 0, 0), q, .009, 4 if lod == 1 else 3, 'carpaint', c, False)
        if lod == 0: rbox(b, q[0] - .003, q[0] + .003, q[1] - .016, q[1] + .022, q[2] - .02, q[2] + .018, .008, 'metal', STEEL)
    if lod == 0:
        rod(b, bb - X * .036, bb + X * .036, .0215, 14, 'carpaint', c)
        for z in (lo - hd * .006, hi + hd * .006): rod(b, z - hd * .006, z + hd * .006, tube * 1.32, 16, 'metal', DARK)
        rod(b, st - sd * .012, st + sd * .008, tube * 1.08, 14, 'metal', DARK)
    rod(b, st - sd * .02, sp - sd * .062, B.get('post', .0136), n, 'metal', B.get('postc', ALU)); saddle(b, sp, *B['saddle'], lod, B['saddlec'])
    if lod == 0: rbox(b, -.026, .026, sp[1] - .024, sp[1] + .024, sp[2] - .078, sp[2] - .056, .01, 'metal', DARK, along='x')
    # ---- fork
    w = B['tyre'] / 2 + (.02 if lod < 2 else 0)
    if B.get('travel'):
        f = V.m('fork_lower', lod); cr = ax + hd * (B['fork'] - .035)
        if lod < 2: pipe(s, curve([cr + v(-.066, 0, -.012), cr + v(-.03, 0, .012), cr + v(.03, 0, .012), cr + v(.066, 0, -.012)], (3, 1)[lod > 0]), .02, n, 'metal', '#232527')
        for x in ((1, -1) if lod < 2 else (0,)):
            q = cr + v(x * .064, 0, -.01); e = F + v(x * .064, 0, 0) + side * -.012; mid = q + (e - q) * .47; rod(s, q, q + (e - q) * .62, .0165, n, 'chrome', '#8b8067'); rod(f, mid, e, .0225, n, 'metal', '#232527')
            if lod == 0: rod(f, mid + hd * .012, mid, .025, n, 'plastic', BLACK); rbox(f, e[0] - .012, e[0] + .012, e[1] - .012, e[1] + .026, e[2] - .02, e[2] + .02, .009, 'metal', '#232527'); rod(s, q - hd * -.012, q + hd * .02, .017, 12, 'metal', '#b5472a' if x > 0 else DARK)
        if lod == 0: q = cr + (F - cr) * .5; pipe(f, curve([q + v(.066, -.02, 0), q + v(.05, -.034, .04), q + v(-.05, -.034, .04), q + v(-.066, -.02, 0)], 3), .011, 8, 'metal', '#232527')
    else:
        cr = ax + hd * (B['fork'] - .02)
        for x in ((1, -1) if lod < 2 else (0,)):
            L = [cr + v(x * w, 0, .006), cr + (ax - cr) * .3 + v(x * (w + .004), 0, 0), cr + (ax - cr) * .6 + v(x * (w + .008), 0, 0), F + v(x * .052, 0, 0)]; pipe(s, curve(L, 3) if lod == 0 else [L[0], L[2], L[3]], ([.014] * 4 + [.0135, .013, .0125, .0118, .0105, .009]) if lod == 0 else .012, n, 'carpaint', B.get('forkc', c), lod == 0, flat=.8)
        if lod == 0: rod(s, cr - hd * .012, cr + hd * .018, .02, 12, 'carpaint', B.get('forkc', c)); rod(s, cr - X * (w + .012), cr + X * (w + .012), .0145, 10, 'carpaint', B.get('forkc', c))
    # ---- stem and bars
    top = hi + hd * B['stack']; rod(s, hi, top, .0145, n, 'metal', B['stemc']); g = top + side * B['stem'] + v(0, 0, B['rise']); rod(s, top - hd * .012, g, .0155, n, 'metal', B['stemc'])
    half = [np.asarray(p, float) + g for p in B['bar']]; k = (4, 2, 1)[lod]; right = curve(half, k) if lod < 2 else np.array([half[i] for i in B['far']]); line = np.vstack([(right * [-1, 1, 1])[::-1], right[1:]]) if half[0][0] < 1e-6 else right; pipe(s, line, B.get('barr', .0125), (8, 5, 3)[lod], 'metal', B['barc'])
    gp = [np.asarray(p, float) + g for p in B['grip']]
    if lod < 2:
        for x in (1, -1): pipe(s, [p * [x, 1, 1] for p in (curve(gp, 3 if len(gp) > 2 else 1) if lod == 0 else gp)], B.get('gripr', .0165), (8, 5)[lod], B.get('gripm', 'rubber'), B['gripc'])
    if lod == 0:
        rod(s, g - X * .024, g + X * .024, .021, 14, 'metal', B['stemc'])
        for x in (1, -1):
            if B.get('hoods'):
                h = [p * [x, 1, 1] + g * [0, 1, 1] for p in map(np.asarray, B['hoods'])]; pipe(s, curve(h, 4), [.015, .0165, .018, .0185, .019, .019, .0185, .017, .013], 7, 'rubber', BLACK); q = h[-1]; pipe(s, curve([q + v(0, -.012, -.01), q + v(x * .004, .004, -.05), q + v(x * .008, -.016, -.105), q + v(x * .008, -.05, -.14)], 2), [.0095] * 3 + [.0085, .0075, .0065, .005], 5, 'metal', DARK, flat=.65)
            else:
                e = gp[0] * [x, 1, 1]; f = gp[-1] * [x, 1, 1]; d = unit(f - e); a = e - d * .028; rod(s, a - d * .012, a + d * .014, .019, 10, 'plastic', DARK); pipe(s, curve([a + v(0, .012, -.002), a + v(0, .04, -.014) + d * .025, a + v(0, .05, -.03) + d * .07, a + v(0, .046, -.036) + d * .115], 2), [.0065] * 5 + [.0055, .007], 5, 'metal', ALU if B['barc'] != DARK else '#3a3d40', flat=.7)
            pipe(s, curve([(g + v(x * .1, .012, 0)) if B.get('hoods') else gp[0] * [x, 1, 1] + v(-x * .03, .03, -.01), g + v(x * .06, .07, -.01), g + v(x * .028, .045, -.09), hi + v(x * tube * 1.3, .012, -.05)], 3), .0024, 3, 'rubber', '#202122', False)
    # ---- cranks, pedals, chain
    cl = .044; K = V.m('crank', lod); a0 = math.radians(B.get('crank_at', 0)); arm = B['arm']; cd = v(0, math.cos(a0), math.sin(a0)); rg = B['ring']
    if lod < 2:
        N = 34 if lod == 0 else 9; prof = [(cl - .0015, rg), (cl + .0015, rg)]; turned(K, bb, prof, N, 'metal', B.get('ringc', STEEL), inside=(cl, 0))
        for sgn in (1, -1): disc(K, bb + X * (cl + sgn * .0015), rg, X * sgn, N, 'metal', B.get('ringc', STEEL), rg * .74)
        if lod == 0:
            for i in range(5): a = a0 + math.pi * 2 * i / 5 + .6; q = v(0, math.cos(a), math.sin(a)); beam_(K, bb + X * cl + q * .012, bb + X * cl + q * rg * .77, .016, .005, 'metal', B.get('armc', ALU))
            for i in range(N): a = 2 * math.pi * i / N; q = [bb + X * cl + (rg + e) * v(0, math.cos(a + w_), math.sin(a + w_)) for e, w_ in ((0, -.05), (.006, 0), (0, .05))]; two(K, q, 'metal', B.get('ringc', STEEL))
    if lod < 2: rod(K, bb - X * .062, bb + X * .064, .011, n, 'metal', STEEL)
    for x, sg in ((1, 1), (-1, -1)):
        o = bb + X * x * .066; e = o + cd * sg * arm
        if lod == 0: pipe(K, [o - cd * sg * .016, o, o + (e - o) * .5, e, e + cd * sg * .012], [.013, .0165, .0125, .013, .010], 8, 'metal', B.get('armc', ALU), flat=.55, up=v(0, -cd[2], cd[1]))
        elif lod == 1: rod(K, o, e, .012, 4, 'metal', B.get('armc', ALU))
        else: two(K, [o - v(0, 0, .012), o + v(0, 0, .012), e], 'metal', B.get('armc', ALU))
        P = V.m('pedal_r' if x > 0 else 'pedal_l', lod) if lod < 2 else None; u = e + X * x * .06; hw, hl = .046, B.get('pedal', .038)
        if lod == 0:
            rod(P, e + X * x * .006, e + X * x * .1, .006, 8, 'metal', STEEL)
            for sy in (1, -1): rbox(P, u[0] - hw, u[0] + hw, u[1] + sy * hl - .007, u[1] + sy * hl + .007, u[2] - .0105, u[2] + .0105, .003, B.get('pedm', 'rubber'), DARK, along='x'); [face(P, [u + v(a, sy * (hl + .0072), b_) for a, b_ in ((-.028, -.006), (.028, -.006), (.028, .006), (-.028, .006))], v(0, sy, 0), 'lamp', LAMP['side'])]
            for q in (-hw + .006, 0, hw - .006): P.box(u[0] + q - .005, u[0] + q + .005, u[1] - hl, u[1] + hl, u[2] - .009, u[2] + .009, B.get('pedm', 'rubber'), DARK, 'fb')
        elif lod == 1: P.box(u[0] - hw, u[0] + hw, u[1] - hl, u[1] + hl, u[2] - .01, u[2] + .01, 'plastic', DARK)
    if lod < 2:
        rc = B.get('cog', .032); t1 = math.asin((rg - rc) / math.dist(bb[1:], R[1:])); dv = unit(R - bb); pv = v(0, -dv[2], dv[1]) * (-1 if dv[1] > 0 else 1); pv = pv if pv[2] > 0 else -pv
        up = [bb + pv * rg * math.cos(t1) + dv * rg * math.sin(t1), R + pv * rc * math.cos(t1) + dv * rc * math.sin(t1)]; dn = [bb - pv * rg * math.cos(t1) + dv * rg * math.sin(t1), R - pv * rc * math.cos(t1) + dv * rc * math.sin(t1)]
        if B.get('mech'): j1 = R + v(0, .03, -.075); j2 = R + v(0, .055, -B['mech']); dn = [dn[0], j2 + v(0, .02, -.012), j1 + v(0, -.02, .0), R + v(0, -rc * .8, -rc * .6)]
        arcs = lambda o, q, p0, p1, k: [o + q * unit(p0 - o + (p1 - p0) * 0 if i == 0 else rot(p0, o, X, i * ((ang(p0 - o, p1 - o)) / k)) - o) for i in range(k + 1)]
        ang = lambda a, b_: -((math.degrees(math.atan2(a[2], a[1]) - math.atan2(b_[2], b_[1]))) % 360)
        k = 11 if lod == 0 else 3; front = [bb + rg * v(0, math.cos(a), math.sin(a)) for a in np.linspace(math.atan2(*(up[0] - bb)[[2, 1]]), math.atan2(*(dn[0] - bb)[[2, 1]]), k)]; back = [R + rc * v(0, math.cos(a), math.sin(a)) for a in np.linspace(math.atan2(*(up[1] - R)[[2, 1]]), math.atan2(*(dn[-1] - R)[[2, 1]]) % (2 * math.pi), 8 if lod == 0 else 3)]
        P = [up[1], *front, *dn[1:-1], *back[::-1]]; P = [p + X * (cl if i <= k else cl - (0 if not B.get('mech') else .004)) for i, p in enumerate(P)]
        if lod == 0:
            Q = [P[0]]
            for p, q in zip(P, P[1:] + P[:1]): L_ = math.dist(p, q); Q += [p + (q - p) * i / max(1, round(L_ / .0254)) for i in range(1, max(1, round(L_ / .0254)) + 1)]
            for i, (p, q) in enumerate(zip(Q, Q[1:])):
                if math.dist(p, q) > .004: chain_link(b, p, q, .0032 if i % 2 else .0024)
        else:
            for p, q in zip(P, P[1:] + P[:1]):
                if math.dist(p, q) > .02: nrm = unit(np.cross(q - p, X)) * .004; two(b, [p - nrm, q - nrm, q + nrm, p + nrm], 'metal', '#4a4d50')
        W = V.m('wheel_r', lod)
        if lod == 0:
            for i in range(B.get('cogs', 1)): x = cl - .010 * .42 * i + (.004 if B.get('mech') else 0); q = rc + (.0035 * i if B.get('mech') else 0); turned(W, R, [(x - .0021, q), (x + .001, q)], 15, 'metal', STEEL, inside=(x, 0)); disc(W, R + X * (x + .001), q, X, 15, 'metal', STEEL if i % 2 else '#74787b'); disc(W, R + X * (x - .0021), q, -X, 15, 'metal', STEEL) if i == B.get('cogs', 1) - 1 else None
        else: [disc(W, R + X * (cl + e * .002), rc + .01, X * e, 8, 'metal', STEEL) for e in (1, -1)]
        if B.get('mech') and lod == 0:
            for j, q in ((j1, .017), (j2, .017)): turned(b, j + X * (cl - .004), [(-.004, q * .4), (-.004, q), (.004, q), (.004, q * .4)], 12, 'plastic', BLACK, inside=(0, q * .5))
            for e in (.007, -.015): beam_(b, j1 + X * (cl + e), j2 + X * (cl + e), .02, .003, 'metal', '#4a4d50')
            pipe(b, curve([R + v(.062, -.004, -.02), R + v(.075, .0, -.045), j1 + v(cl + .012, 0, 0)], 3), .011, 7, 'metal', '#4a4d50')
    for w_, p in (('wheel_f', F), ('wheel_r', R)): wheel(V, w_, p, B, lod, None, w_ == 'wheel_f')
def beam_(m, a, b, w, t, slot, color):
    """Flat bar in a plane x = const."""
    d = unit(np.asarray(b) - a); q = np.cross(X, d) * w / 2; h = X * t / 2; loft(m, [[a + q * i + h * j for i, j in ((1, 1), (-1, 1), (-1, -1), (1, -1))], [b + q * i + h * j for i, j in ((1, 1), (-1, 1), (-1, -1), (1, -1))]], slot, color, smooth=False)
def chain_link(m, p, q, w):
    d = unit(q - p); n = np.cross(X, d) * .0042; h = X * w; e = d * .002; A = [p - e + n, p - e - n, q + e - n, q + e + n]
    for s in (1, -1): face(m, [a + h * s for a in A], X * s, 'metal', '#5a5d60' if w > .003 else '#74787a')
    face(m, [A[0] + h, A[0] - h, A[3] - h, A[3] + h], n, 'metal', '#4a4d50'); face(m, [A[1] + h, A[1] - h, A[2] - h, A[2] + h], -n, 'metal', '#4a4d50')
def skeleton(V, B):
    """Parts and metadata; needs V.P, so call after building the first level."""
    P = V.P; cd = math.radians(B.get('crank_at', 0)); arm = v(0, math.cos(cd), math.sin(cd)) * B['arm']
    V.part('steer', P['lo'], P['hd'], lim=[-B.get('lock', 65), B.get('lock', 65)]); fp = 'steer'
    if B.get('travel'): V.part('fork_lower', P['F'], P['hd'], 'steer', 'slide', [0, B['travel']]); fp = 'fork_lower'
    V.part('wheel_f', P['F'], X, fp, 'spin'); V.part('wheel_r', P['R'], X, None, 'spin'); V.part('crank', P['bb'], X, None, 'spin'); V.part('pedal_r', P['bb'] + arm + X * .066, X, 'crank', 'spin'); V.part('pedal_l', P['bb'] - arm - X * .066, X, 'crank', 'spin')
def make(NAME, what, B, extra, more):
    V = Vehicle(NAME, what)
    for l in range(3):
        for n in ('steer', 'fork_lower', 'wheel_f', 'wheel_r', 'crank', 'pedal_r', 'pedal_l'): V.parts.setdefault(n, {})
        if not B.get('travel'): V.parts.pop('fork_lower', 0)
        build(V, l, B); extra(V, l, B)
    for n in list(V.parts)[1:]: V.parts.pop(n)
    skeleton(V, B); more_parts = B.get('parts', []); [V.part(*p[:3], **p[3]) for p in more_parts]; P = V.P; r = lambda p: [round(float(c), 3) for c in p]; cd = math.radians(B.get('crank_at', 0)); arm = v(0, math.cos(cd), math.sin(cd)) * B['arm']; g = B['hand']; top = P['hi'] + P['hd'] * B['stack'] + v(0, math.sin(math.radians(B['head'])), math.cos(math.radians(B['head']))) * B['stem'] + v(0, 0, B['rise'])
    V.meta = dict(kind='bicycle', wheels=[dict(part=n, centre=r(P[k]), radius=B['r'], width=B['tyre'], drive=n == 'wheel_r', steer=n == 'wheel_f') for n, k in (('wheel_f', 'F'), ('wheel_r', 'R'))], axles=[r(P['F']), r(P['R'])],
        steering=dict(part='steer', pivot=r(P['lo']), axis=r(P['hd']), head_angle=B['head'], trail=round((B['r'] * math.cos(math.radians(B['head'])) - B['rake']) / math.sin(math.radians(B['head'])), 4), lock=B.get('lock', 65)),
        seats=[dict(name='rider', point=r(P['sp']), facing=[0, 1, 0], pose=B['pose'], driver=True)], handholds=[dict(name='left', point=r((top + g) * [-1, 1, 1]), part='steer'), dict(name='right', point=r(top + g), part='steer')],
        footpoints=[dict(name='right', point=r(P['bb'] + arm + v(.12, 0, .012)), part='pedal_r'), dict(name='left', point=r(P['bb'] - arm + v(-.12, 0, .012)), part='pedal_l')], stand=dict(right=[.32, r(P['bb'])[1] - .05, 0], left=[-.32, r(P['bb'])[1] - .05, 0]), door_side='left', passengers=0, lean_max=B.get('lean', 38), **more(V, B))
    pts = np.array([p for m in V.lod[0].values() for p in m.v]); lo, hi = pts.min(0), pts.max(0)
    for c in V.meta['collision']: c['lo'] = [round(max(a, float(q)), 3) for a, q in zip(c['lo'], lo)]; c['hi'] = [round(min(a, float(q)), 3) for a, q in zip(c['hi'], hi)]
    V.shape = dict(wheelbase=B['wb'], track=0, wheel_radius=B['r'], tyre_width=B['tyre'], seats=1, seat_height=round(float(P['sp'][2]), 3), bottom_bracket_height=round(float(P['bb'][2]), 3), crank_length=B['arm'], gear_ratio=round(B['ring'] / B.get('cog', .032), 2), head_angle=B['head'], trail=V.meta['steering']['trail']); return V
