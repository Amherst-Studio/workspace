"""The Acura's lamps, grille, badges, mouldings, mirrors, wipers, plates, underside, wheels, roof bars."""
import tl_outside as O
from tl_outside import *
import parts
from parts import *
P1 = lambda f, *a: f([a])[0]
def aim(p, k=.55): n = B.grad(p[None])[0]; return unit(n * k + A([0, np.sign(p[1]), 0]) * (1 - k))
def bulb(car, slot, color, c, d, r): car.solid('body', slot, color, move(facing(revolve([(0, r * .8), (r * .7, r * .55), (r, 0)], 7), [1, 0, 0]), c, look(d) @ rot((0, 0, 1), 90)), 80, 'body')
def plate3(poly, t, y0=0.):
    """A flat shape in the x,z plane as a solid looking to +y, thickness t, its edge leaning a little."""
    r = A(poly, float); r = r if not Polygon(r).exterior.is_ccw else r[::-1]; k = lambda s, y: np.c_[r[:, 0].mean() + (r[:, 0] - r[:, 0].mean()) * s, np.full(len(r), y), r[:, 1]]; g = Polygon(r); T = [t_ for t_ in shapely.constrained_delaunay_triangles(g).geoms] if hasattr(shapely, 'constrained_delaunay_triangles') else [t_ for t_ in shapely.ops.triangulate(g) if g.contains(t_.representative_point())]
    P = A([c for t_ in T for c in list(t_.exterior.coords)[:3]]); m = facing((np.c_[P[:, 0], np.full(len(P), y0 + t), P[:, 1]], np.arange(len(P)).reshape(-1, 3)), [0, 1, 0]); w = outward(loft([np.c_[r[:, 0], np.full(len(r), y0), r[:, 1]], np.c_[r[:, 0], np.full(len(r), y0 + t), r[:, 1]]], (False, False))); return join(m, w)
def badge(w, n=26, m=4):
    """The maker's round badge: a ring with a pair of callipers in it, open at the top, joined by a bar. Looks to +y."""
    leg = A([(-.335, -.375), (-.262, -.170), (-.195, .060), (-.135, .270), (-.082, .425), (-.030, .425), (-.050, .240), (-.082, .040), (-.112, -.140), (-.150, -.300)]) * w; bar = A([(-.118, -.120), (.118, -.120), (.135, -.215), (-.135, -.215)]) * w; t = w * .045
    return join(ellipse_ring(w * .94, w * .90, w * .050, (0, 0), n, m), plate3(leg, t), plate3(leg * [-1, 1], t), plate3(bar, t * .8))
parts.emblem = lambda w, n=28, m=5: badge(w * 1.15, n, m)                 # wheel caps
def headlamps(car):
    q = O.Q; g = inset(G['head'], .0030, B.surf); s = sheet(g, tol=.0015, ang=4, nmax=170, maxlen=.09); car.add('body', 'lens', '#e9edeb', s.P, s.N, s.T, s.uv, 'body')
    if q: s = sheet(g, offset(B.surf, B.nrm, .012), B.nrm, nmax=30); car.add('body', 'reflector', '#8f9498', s.P, s.N, s.T, None, 'body'); return
    P, N, T = flange(s, .0006, .004); car.add('body', 'lens', '#d9d9d2', P, N, T, None, 'body'); ribbon(car, 'body', '#7b7f83', G['head'], [(.004, .003), (.006, .030)], 'body', slot='frame')
    # amber corner low at the outer end
    u = lambda y, z: B.uv(B.side([(y, z)]))[0]; f = lambda x, z: B.uv(B.front([(x, z)]))[0]; am = largest(G['head'].buffer(-.006).intersection(Polygon([f(.742, .56), f(.772, .655), u(1.90, .672), u(1.78, .668), u(1.78, .56)]))); 
    for d, sl, col in ((.010, 'lens_amber', '#ffb347'), (.022, 'lamp_turn', '#ff9d1c')): s = sheet(am, offset(B.surf, B.nrm, d), B.nrm, nmax=50 if d < .02 else 25, tol=.003, ang=12); car.add('body', sl, col, s.P, s.N, s.T, None, 'body')
    BZ = offset(B.surf, B.nrm, .020); holes = []
    for x, z, r, dep, back, slot, k in ((.5120, .6430, .0480, .040, .021, 'lamp_low', .25), (.6330, .6460, .0480, .040, .025, 'lamp_high', .30)):
        c = P1(B.front, x, z); d = aim(c, k); c = c - B.grad(c[None])[0] * back - d * .004; M = look(d); n = 22; car.solid('body', 'reflector', '#e6eaec', move(bowl(r - .006, dep, n, 3, .006), c, M), 32, 'body'); a_ = np.arange(n + 1) * 2 * np.pi / n; car.solid('body', 'chrome', '#eef1f3', move(tube(np.c_[(r - .004) * np.sin(a_), 0 * a_ + .003, (r - .004) * np.cos(a_)], .0030, 5), c, M), 70, 'body'); bulb(car, slot, '#fff6e4', c - d * dep * .55, d, r * .24)
        if slot == 'lamp_low': car.solid('body', 'gloss', '#aeb9c4', move(facing(revolve([(0, .013), (.012, .0105), (.021, .004), (.024, -.004)], 16), [1, 0, 0]), c - d * dep * .42, M @ rot((0, 0, 1), 90)), 60, 'body')     # projector lens
        t = np.arange(n) * 2 * np.pi / n; mouth = c + np.c_[(r - .002) * np.sin(t), 0 * t - .002, (r - .002) * np.cos(t)] @ M.T; e = B.uv(mouth); e = e.mean(0) + (e - e.mean(0)) * 1.03; g_ = Polygon(e).buffer(0); holes.append(g_); car.solid('body', 'frame', '#b4b9bc', facing(grid(np.stack([BZ(e), mouth], 1), close_u=True), lambda q, c=c, d=d: c + d * .03 - q), 60, 'body')
    bz = G['head'].buffer(-.003).difference(unary_union(holes + [am.buffer(.002)]))
    for part in ([bz] if bz.geom_type == 'Polygon' else bz.geoms):
        if part.area > 1e-4: s = sheet(part, BZ, B.nrm, nmax=110, tol=.004, ang=12); car.add('body', 'reflector', '#b9c0c5', s.P, s.N, s.T, None, 'body')
def foglamps(car):
    g = G['fog']; q = O.Q
    if q: s = sheet(g, offset(B.surf, B.nrm, .010), B.nrm, nmax=16); car.add('body', 'reflector', '#8c9093', s.P, s.N, s.T, None, 'body')
    else:
        ribbon(car, 'body', '#1a1b1c', g, [(-.004, .0040), (.006, .0045), (.007, .030)], 'body', slot='plastic'); gi = inset(g, .008, B.surf); s = sheet(gi, offset(B.surf, B.nrm, .008), B.nrm, nmax=40); car.add('body', 'lens', '#eef0ea', s.P, s.N, s.T, None, 'body'); s = sheet(gi, offset(B.surf, B.nrm, .034), B.nrm, nmax=30); car.add('body', 'reflector', '#f2f4f5', s.P, s.N, s.T, None, 'body')
        c = P1(B.front, .575, .330); d = unit(A([.1, 1, 0.])); car.solid('body', 'reflector', '#eef0f1', move(bowl(.0145, .010, 14, 2, .003), c - [0, .016, 0], look(d)), 40, 'body'); bulb(car, 'lamp_fog', '#fff3d2', c - [0, .021, 0], d, .007)
    for k, dep in (('intake', .040), ('slot', .020)): s = sheet(G[k].buffer(.004), offset(B.surf, B.nrm, dep), B.nrm, nmax=40); car.add('body', 'plastic', '#08090a', s.P, s.N, s.T)
    if q == 0:
        ribbon(car, 'body', '#1b1c1d', G['intake'], [(-.004, .0060), (.004, .0065), (.006, .042)], slot='plastic')
        ribbon(car, 'body', '#1b1c1d', G['slot'], [(-.004, .0040), (.003, .0045), (.004, .022)], slot='plastic')
        for z in (.303, .3225, .342): xs = np.linspace(-.402, .402, 9); p = B.front(np.c_[xs, np.full(9, z)]) - [0, .022, 0]; car.solid('body', 'plastic', '#141516', facing(grid(np.stack([p + [0, -.012, .004], p + [0, 0, .003], p + [0, 0, -.003], p + [0, -.012, -.004]], 1)), [0, 1, 0]), 40)
def grille(car):
    g = G['grille']; q = O.Q; gi = inset(g, .017, B.surf); s = sheet(g.buffer(.004), offset(B.surf, B.nrm, .036), B.nrm, nmax=50); car.add('body', 'plastic', '#060707', s.P, s.N, s.T)
    fr = inset(g, .0015, B.surf).difference(gi); s = sheet(fr, offset(B.surf, B.nrm, lambda p: -.0035 + 0 * p[:, 0]), B.nrm, nmax=150, tol=.0015, ang=7, maxlen=.12); car.add('body', 'chrome', CHROME, s.P, s.N, s.T); P, N, T = flange(s, .0025, .014); car.add('body', 'chrome', CHROME, P, N, T)
    if q == 0:                                                          # dark dished border, then the net
        gb = inset(gi, .016, B.surf); ribbon(car, 'body', '#111213', gi, [(-.001, .010), (.016, .020), (.017, .036)], slot='plastic'); F = offset(B.surf, B.nrm, .021); x0, y0, x1, y1 = gb.bounds; W = []
        for sg in (1, -1):
            for k in np.arange(-.60, .60, .0245):
                L = shapely.LineString([(k + sg * (y0 - .60) * 2.1, y0), (k + sg * (y1 - .60) * 2.1, y1)]).intersection(gb)
                for l in ([L] if L.geom_type == 'LineString' else L.geoms):
                    if l.length > .008: p = F(A([l.coords[0], l.interpolate(.5, True).coords[0], l.coords[-1]])); u = A([0, 0, .0016]); W.append(facing(grid(np.stack([p + u, p + [0, .0025, 0], p - u], 1)), [0, 1, 0]))
        car.solid('body', 'plastic', '#1c1e20', join(*W), 30)
    zb = .6235; hw = .322; ks = np.linspace(0, 1, 6 if q == 0 else 3)                      # the two wings
    for sg in (1, -1):
        x = sg * (.040 + (hw - .040) * ks); p = B.front(np.c_[x, np.full(len(x), zb)]) - [0, .008, 0]; h = .0180 * (1 - .55 * ks); R = np.stack([p + np.c_[0 * h, -.012 + 0 * h, h * .55], p + np.c_[0 * h, .000 + 0 * h, h * .5], p + np.c_[0 * h, .006 + 0 * h, 0 * h], p + np.c_[0 * h, 0 * h, -h * .5], p + np.c_[0 * h, -.012 + 0 * h, -h * .55]], 1); car.solid('body', 'chrome', CHROME, facing(grid(R), [0, 1, 0]), 50)
    c = P1(B.front, 0, .622); d = unit(A([0, 1, .14])); M = look(d); c = c - d * .004; car.solid('body', 'gloss', '#0c0d0e', move(facing(revolve([(0, .002), (.040, .001), (.043, -.02)], 22 if q == 0 else 9, 'y'), [0, 1, 0]), c, M), 40); car.solid('body', 'chrome', CHROME, move(badge(.092, 28 if q == 0 else 9, 5 if q == 0 else 2), c, M), 60)
def tails(car):
    q = O.Q; g = inset(G['tail'], .0030, B.surf); lp = np.r_[Rear([(.36, .861), (.56, .8545), (.68, .8465)]), Side([(-2.34, .8350), (-2.20, .806)])]; e = B.uv(lp); up = Polygon(np.r_[e, [[e[-1, 0], 2], [e[0, 0], 2]]]).buffer(0)
    for sl, col, r in (('lens_red', '#c4141a', g.difference(up.buffer(.0008))), ('lens', '#eeeeea', g.intersection(up.buffer(-.0008)))):
        s = sheet(largest(r), nmax=170, tol=.0015, ang=4 if q == 0 else 14, squash=1., maxlen=.08); car.add('body', sl if q == 0 or sl != 'lens' else 'reflector', col, s.P, s.N, s.T, None, 'body')
        if q == 0: P, N, T = flange(s, .0006, .004); car.add('body', sl, col, P, N, T, None, 'body')
    if q: s = sheet(g, offset(B.surf, B.nrm, .020), B.nrm, nmax=30); car.add('body', 'lamp_tail', '#6e0a0c', s.P, s.N, s.T, None, 'body'); return
    ribbon(car, 'body', '#5e1013', G['tail'], [(.004, .003), (.006, .036)], 'body', slot='frame'); mid = B.uv(B.rear([(.615, .80)]))[0, 0]; t = G['tail'].buffer(-.002); u0, _, u1, _ = t.bounds; rd = largest(t.difference(up))
    for sl, col, r in (('lamp_brake', '#d01c20', rd.intersection(box(mid, 0, 9, 9))), ('lamp_tail', '#c0181c', rd.intersection(box(-9, 0, mid, 9))), ('satin', '#e4e6e6', t.intersection(up))): s = sheet(largest(r), offset(B.surf, B.nrm, .032), B.nrm, nmax=50, tol=.003, ang=10); car.add('body', sl, col, s.P, s.N, s.T, None, 'body')
    for x, z, r, sl, col in ((.535, .795, .036, 'lamp_brake', '#b3161b'), (.640, .790, .036, 'lamp_tail', '#a81318'), (.565, .893, .017, 'lamp_reverse', '#fff6e6'), (.665, .880, .017, 'lamp_turn', '#ff9d3a')):
        c = P1(B.rear, x, z); n = B.grad(c[None])[0]; c = c - n * .012; car.solid('body', 'reflector', '#e0484a' if r > .02 else '#e4e7e9', move(bowl(r, .016, 16, 2, .003), c, look(n)), 40, 'body'); bulb(car, sl, col, c - n * .010, n, r * .33)
def onside(y, z):
    saved = B.cups; B.cups = []; p = B.side(np.c_[y, np.broadcast_to(z, len(np.atleast_1d(y)))]); B.cups = saved; return p
def sidetrim(car):
    q = O.Q; sec = [(0., -.001), (.06, .0060), (.28, .0095), (.72, .0095), (.94, .0060), (1., -.001)] if q == 0 else [(0, 0), (.15, .009), (.85, .009), (1, 0)]
    for part, y0, y1 in (('body', .985, .832), ('door_fr', .8130, -.1930), ('door_rr', -.2100, -.9080)):
        ys = np.linspace(y0, y1, 9 if q == 0 else 4); R = np.stack([onside(ys, .503 + .047 * t + .010 * (.85 - ys)) + [d, 0, 0] for t, d in sec], 1); m = [facing(grid(R), [1, 0, 0])]
        if q == 0: m += [facing(fan(R[k]), [0, s, 0]) for k, s in ((0, 1), (-1, -1))]
        car.solid(part, 'paint', PAINT, join(*m), 40, part if part == 'body' else part[:-1] + 'l')
    # chrome line below the windows
    for part, y0, y1 in (('door_fr', .770, -.1960), ('door_rr', -.2080, -1.235)):
        ys = np.linspace(y0, y1, 9 if q == 0 else 4); k = [(-.0035, .000), (-.001, .0040), (.005, .0050), (.0095, .0025), (.0105, -.002)] if q == 0 else [(-.003, .002), (.010, .002)]; p = [onside(ys, belt(ys) + a) for a, _ in k]; car.solid(part, 'chrome', '#cfd2d4', facing(grid(np.stack([w + [d, 0, 0] for w, (_, d) in zip(p, k)], 1)), [1, 0, 0]), 60, part[:-1] + 'l')
    # chrome handles over their hollows
    for part, (y, z, a, b) in (('door_fr', B.cups[0]), ('door_rr', B.cups[1])):
        t = np.linspace(-1, 1, 9 if q == 0 else 4); p = onside(y + .068 * t, z + .006 + .004 * t); p = p + np.c_[.011 * (1 - np.abs(t) ** 4) - .001, 0 * t, 0 * t]; car.solid(part, 'chrome', '#d3d6d8', outward(sweep(p, rrect(.011, .034, .005, 2) if q == 0 else rrect(.011, .034, .001, 1), up=(0, 0, 1), scale=1 - .30 * np.abs(t) ** 4)), 60, part[:-1] + 'l')
        if q == 0:
            t = np.arange(18) * 2 * np.pi / 18; sq = lambda v: np.sign(v) * np.abs(v) ** .6; f = lambda k, d: onside(y + (a + .004) * k * sq(np.cos(t)), z + (b + .002) * k * sq(np.sin(t))) + [d, 0, 0]; car.solid(part, 'paint', PAINT, facing(grid(np.stack([f(1.03, -.0006), f(.99, .0022), f(.93, .0020), f(.90, -.003)], 1), close_u=True), [1, 0, 0]), 60, part[:-1] + 'l')
def visors(car):
    """Dark strips against the rain over the side windows, stuck on by the owner."""
    q = O.Q; from tl_outside import _top
    for part, y0, y1 in (('door_fr', .640, -.135), ('door_rr', -.180, -.960)):
        ys = np.linspace(y0, y1, 13 if q == 0 else 5); s = np.linspace(0, 1, len(ys)); k = np.minimum(1, np.minimum(s / .16, (1 - s) / .16)) ** .6; zt = np.interp(-ys, -s_top[:, 0], s_top[:, 1]) if part == 'door_rr' else _top(ys); rows = []
        for a, d in ((.010, .0015), (.030, .0085), (.030 + .046 * 1, .0135)): z = zt - (.010 + (a - .010) * k); p = onside(ys, z); rows.append(p + B.grad(p) * d)
        m = facing(grid(np.stack(rows, 1)), [1, 0, .3]); car.solid(part, 'glass_dark', '#23282a', m, 60, part[:-1] + 'l'); car.solid(part, 'glass_dark', '#23282a', flip((m[0] - [.0015, 0, 0], m[1])), 60, part[:-1] + 'l') if q == 0 else None
def mirrors(car):
    q = O.Q; n = 4 if q == 0 else 1; c = A([.962, .640, .992]); xs = np.linspace(-1, 1, 9 if q == 0 else 5); R = []
    for t in xs:                                                        # sections across the shell, from the door outwards
        k = (1 - abs(t) ** 3.2) ** (1 / 2.6); ty = .5 * (1 - .15 * t); a = rrect(2, 2, (.95, .95, .60, .60), n); R.append(np.c_[np.full(len(a), c[0] + .112 * t), c[1] + a[:, 0] * -.062 * k * ty * 1.4 + .012 * (1 - k) - .014 * t, c[2] + .006 * t + a[:, 1] * .066 * max(k, .02)])
    m = outward(loft(R)); y0 = c[1] - .030; P = m[0].copy(); P[:, 1] = np.maximum(P[:, 1], y0 - .10 * (P[:, 0] - c[0]) * .6); car.solid('door_fr', 'paint', PAINT, (P, m[1]), 50, 'door_fl')
    pl = rrect(.166, .088, .028, 4 if q == 0 else 1); face = lambda k, dy: np.c_[c[0] + .001 + pl[:, 0] * k, y0 - dy - .06 * (pl[:, 0] * k), c[2] + .001 + pl[:, 1] * k]; car.solid('door_fr', 'plastic', BLACK, facing(grid(np.stack([face(1.13, -.010), face(1.06, -.002), face(1.03, .003), face(.97, .001)], 1), close_u=True), [0, -1, 0]), 30, 'door_fl'); car.solid('door_fr', 'mirror', '#cfd6da', facing(fan(face(.98, .0012)), [0, -1, 0]), 30, 'door_fl')
    b = onside([.664], .952)[0]; path = A([b - [.012, 0, .0], b + [.022, -.002, .001], [c[0] - .072, c[1] + .006, c[2] - .024]]); car.solid('door_fr', 'paint', PAINT, outward(sweep(path, rrect(.058, .040, .016, 2 if q == 0 else 1), up=(0, 0, 1))), 60, 'door_fl')
    if q == 0: g = largest(G['frame_f'].intersection(box(-9, 0, B.uv(B.side([(.586, .95)]))[0, 0], 1.30))); s = sheet(g.buffer(-.004), offset(B.surf, B.nrm, -.0020), B.nrm, nmax=40); car.add('door_fr', 'frame', '#17181a', s.P, s.N, s.T, None, 'door_fl')
def wipers(car):
    if O.Q: return
    for x0, x1, L in ((-.50, -.16, .62), (.06, .40, .52)):
        base = P1(B.top, x0, Y0(x0) - .004) + [0, 0, .010]; yb = Y0(x1) - .070; tip = P1(B.top, x1, yb) + [0, 0, .016]; mid = (base + tip) / 2 + [0, .004, .012]; car.solid('body', 'plastic', BLACK, tube([base, base * .8 + mid * .2 + [0, 0, .008], mid, tip], [.011, .009, .006, .004], 6), 60); car.solid('body', 'plastic', BLACK, rbox((.045, .045, .03), .012, base, n=2), 50)
        xs = np.linspace(x1 - L * .48, x1 + L * .44, 9); xs = np.clip(xs, -.63, .63); bl = B.top(np.c_[xs, Y0(xs) - .066]) + [0, 0, .007]; car.solid('body', 'rubber', RUB, tube(bl, .0052, 5, up=(0, 1, 0)), 70); car.solid('body', 'plastic', BLACK, tube(bl[1:-1] + [0, 0, .008], .0035, 4, up=(0, 1, 0)), 70)
JP = [[[(4.2, 9.6), (1, 8.6)], [(.3, 6.8), (5, 6.8)], [(2.7, 9), (2.7, 0)], [(2.6, 6.6), (.3, 3)], [(2.9, 6), (4.8, 4)], [(7.3, 9.4), (5.4, 1.4), (9, 2)], [(8, 4.5), (9.6, .6)]], [[(1.6, 9), (1.2, 4), (1.6, .6), (2.4, 2.4)], [(4.6, 7.4), (8.8, 7.4)], [(4.4, 3), (4.8, 1.4), (9.2, 1.2)]],
      [[(3, 9.8), (.8, 6.4)], [(2.4, 8.4), (9, 8.4)], [(2.4, 6.8), (8, 6.8)], [(1.4, 5.2), (7.6, 5.2), (7.8, 2), (8.8, .4), (9.6, 2)], [(5.6, 4), (1.4, .2)], [(2, 3.6), (6, .6)]], [[(.6, 6.6), (6, 7.6), (8.4, 5.6), (7.4, 2.4), (3.6, .6)], [(7.6, 9.6), (8.4, 8.2)], [(9, 9.9), (9.8, 8.5)]],
      [[(1.6, 8), (1.4, 3.4), (2.6, 1.2), (3.8, 2.8)], [(7.2, 7.6), (8.8, 3.4)]], [[(.8, 8), (9, 8.6), (5.6, 6.4), (4.4, 3.6), (5.6, 1.2), (7.8, .6)]], [[(5, 9.6), (5, 2.2), (3.4, .6), (1.8, 1.8), (3.4, 3), (8.6, 1)], [(5, 6.4), (8.6, 6.8)]]]      # 私に気づいてよ as pen strokes on a ten by ten field
def strokes(lines, w):
    """Pen lines in the plane as flat strips: (points a,b; triangles)."""
    P, T = [], []
    for l in lines:
        for a, b in zip(A(l, float), A(l, float)[1:]): d = unit(b - a); n = A([-d[1], d[0]]) * w / 2; e = d * w * .4; k = len(P); P += [a - e + n, a - e - n, b + e - n, b + e + n]; T += [(k, k + 1, k + 2), (k, k + 2, k + 3)]
    return A(P), A(T)
def plates(car):
    q = O.Q; parts.PLATE[0] = '00-T32'
    for part, c, d in (('body', P1(B.front, 0, .432) + [0, .010, 0], (0, 1, .05)), ('bumper', P1(B.rear, 0, .513) - [0, .006, 0], (0, -1, .02))):
        n0 = len(car.ch); d = unit(A(d, float)); plate(car, 'body', c, d) if q == 0 else car.solid('body', 'plate', '#dcd8d6', move(rbox((.305, .003, .152), .001, n=1), c, look(d)))
        if part == 'bumper' and q == 0:
            b = Board(car, 'body', c - [0, 0, .006], d); b.frame('plastic', '#0e0f10', rrect(.326, .182, .012, 3), rrect(.292, .138, .008, 3) + [0, .008], .007, -.003); z = .0045; h = .0145
            for k, ch in enumerate(JP): P, T = strokes([A(l) * h / 10 for l in ch], .0016); at = A([(k - 3) * .0178 - h / 2, -.0745 - h / 2]); b.put('plate', '#eeeeea', (np.c_[P + at, np.full(len(P), z)], T))
            car.freeze(n0)
def lidtrim(car):
    q = O.Q; c = P1(B.rear, 0, .868); n = unit(A([0, -1, .06])); car.solid('tailgate', 'chrome', CHROME, move(badge(.088, 24 if q == 0 else 8, 4 if q == 0 else 2), c + n * .001, look(n)), 60)
    if q: return
    pl = lambda x0, z, w=1.: lambda qq: (lambda p: (p + A([0, -.0004, 0]), B.grad(p)))(B.rear(np.c_[x0 + qq[:, 0] * w, z + qq[:, 1]]))
    for k, ch in enumerate('ACURA'): put_text(car, 'tailgate', 'chrome', '#d3d6d8', ch, .0235, pl((k - 2) * .066, .786, 1.75), raised=.0026, side='#55585b', space=1.0)
    put_text(car, 'tailgate', 'chrome', '#cfd2d4', '3.2TL', .0290, pl(.352, .892, 1.12), slant=.12, center=False, raised=.0024, side='#55585b', space=1.06)
def rearthings(car):
    q = O.Q; s = sheet(G['refl'], offset(B.surf, B.nrm, -.0022), B.nrm, nmax=30, maxlen=.03); car.add('body', 'gloss', '#c21a14', s.P, s.N, s.T, None, 'body')
    for sg in (1, -1):                                                   # exhaust ends, one on each side
        x = sg * .500; car.solid('body', 'chrome', '#b4b2ae', outward(tube([(x * .985, -2.24, .225), (x, -2.33, .222), (x, -2.462, .219)], [.027, .033, .034], 14 if q == 0 else 6, caps=False)), 60); car.solid('body', 'under', '#050505', move(facing(revolve([(0, 0), (.0335, 0)], 14 if q == 0 else 6, 'y'), [0, -1, 0]), (x, -2.452, .219)), 60)
        if q == 0: car.solid('body', 'chrome', '#b4b2ae', move(facing(revolve([(.034, 0), (.0325, -.0035), (.0305, 0), (.0300, .02)], 14, 'y'), [0, -1, 0]), (x, -2.462, .219)), 60)
    # mud flaps behind the rear wheels; the pictures show none in front
    for y, yy, zz in ((-AX, -1.775, .115),):
        z = np.linspace(zz, .44, 4); yb = yy + (z - zz) * .10 if y > 0 else y - np.sqrt(.352 ** 2 - (np.maximum(z, .19) - ARC) ** 2) - np.maximum(.19 - z, 0) * .5; x = onside(np.full(4, yy), np.maximum(z, .20))[:, 0] + np.array([.004, -.006, -.016, -.022]) if y > 0 else np.array([.846, .856, .858, .866]); R = np.stack([np.c_[np.full(4, .600 if y < 0 else .640), yb, z], np.c_[x - .02, yb, z], np.c_[x, yb - .010, z], np.c_[x - .006, yb - .028, z]], 1); car.solid('body', 'frame', '#111213', outward(loft(np.concatenate([R, (R - [.004, -.005, 0])[:, ::-1]], 1))), 50, 'body')
    # aerial on the back of the roof
    c = P1(B.top, 0, -.872); car.solid('aerial', 'rubber', '#0e0f10', outward(loft([c + np.c_[rrect(.040 * k, .070 * k, .018 * k, 3 if q == 0 else 1) + [0, -.006 * i], np.full(16 if q == 0 else 8, z)] for i, (k, z) in enumerate(((1, -.004), (.95, .008), (.55, .022), (.30, .030)))])), 60); car.solid('aerial', 'rubber', '#0e0f10', tube([c + [0, -.012, .024], c + [0, -.055, .066], c + [0, -.105, .112]], [.0045, .0036, .0030], 6 if q == 0 else 3), 60)
    if q: return
    # what somebody drew or stuck on the rear window
    L = [[(0, .45), (.10, .80), (.19, .15), (.33, .02)], [(.36, .06), (.47, .45), (.60, 1.), (.655, .55), (.575, .16), (.74, 0)], [(.80, .06), (.93, .70), (.985, .42)]]; P, T = strokes([A(l) * [.30, .082] for l in L], .0115); p = B.top(np.c_[P[:, 0] - .27, -1.500 + P[:, 1]]); n = B.grad(p); car.solid('body', 'gloss', '#f1f1ee', facing((p + n * .0006, T), [0, 0, 1]))
    # scuffs on the right of the bumper
    r = np.random.default_rng(7)
    for k in range(16):
        x, z = (.62 + r.uniform(-.05, .06), .575 + r.uniform(-.02, .022)) if k < 9 else (.70 + r.uniform(-.06, .05), .335 + r.uniform(-.03, .03)); d = A([r.uniform(.012, .034), r.uniform(-.008, .010)]); w = r.uniform(.0012, .0034); e = unit(A([-d[1], d[0]])) * w; Pq = A([(x, z), (x + d[0], z + d[1]), (x + d[0] * .9 + e[0], z + d[1] * .9 + e[1]), (x + e[0], z + e[1])]); p = B.rear(Pq); car.solid('body', 'plastic', ['#7d7a72', '#54524d', '#a6a298'][k % 3], facing((p + B.grad(p) * .0004, A([(0, 1, 2), (0, 2, 3)])), [0, -1, 0]))
def under(car):
    q = O.Q
    for y in (AX, -AX):
        n = 12; a = np.radians(np.linspace(-22, 202, n)); x1 = onside(y + ARR * np.cos(a), np.maximum(ARC + ARR * np.sin(a), .19))[:, 0] - (.008 if q == 0 else .001); o = np.c_[y + .405 * np.cos(a), np.maximum(ARC + .405 * np.sin(a), .178)]; e = np.c_[y + (ARR + .001) * np.cos(a), np.maximum(ARC + (ARR + .001) * np.sin(a), .19)]
        R = np.stack([np.c_[np.full(n, .50 if y > 0 else .585), o], np.c_[x1 - .04, o], np.c_[x1, e]], 1); car.solid('body', 'under', '#161514', facing(grid(R), lambda c, y=y: A([0, y, ARC]) - c * [0, 1, 1]), 60, 'body'); car.solid('body', 'under', '#121110', facing(fan(np.c_[np.full(n, .50 if y > 0 else .585), o]), [1, 0, 0]), 30, 'body')
    ys = [2.18, 1.85, AX + .42, AX - .42, .4, -.4, -AX + .42, -AX - .42, -2.0, -2.40]; w = [.40, .50, .50, .72, .745, .745, .72, .50, .52, .48]; zz = [.182, .172, .168, .165, .165, .165, .165, .185, .21, .262]; R = np.stack([np.c_[-A(w), ys, A(zz) + .03], np.c_[-A(w) * .88, ys, zz], np.c_[A(w) * .88, ys, zz], np.c_[w, ys, A(zz) + .03]], 1); car.solid('body', 'under', '#191816', facing(grid(R), [0, 0, -1]), 25)
    if q: return
    ys = np.linspace(.955, -.955, 6); a = onside(ys, .192) - [.004, 0, 0]; car.solid('body', 'under', '#1a1917', facing(grid(np.stack([a, np.c_[a[:, 0] - .05, ys, np.full(6, .180)], np.c_[np.full(6, .70), ys, np.full(6, .196)]], 1)), [0, 0, -1]), 40, 'body')
    for low, y1, zi in ((G['low_f'], 1.78, .186), (G['low_r'], -1.78, .205)): p = low[A(sorted(thin(np.r_[low, [[0, low[0, 1] * .5, .3]]], .004, .4)))[:-1]]; p = np.r_[p, (p * [-1, 1, 1])[::-1]]; car.solid('body', 'under', '#131211', facing(grid(np.stack([p + [0, 0, .0012], np.c_[p[:, 0] * .70, np.full(len(p), y1), np.full(len(p), zi)]], 1)), [0, 0, -1]), 40)
    for sg in (1, -1): car.solid('body', 'steel', '#55514b', rbox((.24, .46, .14), .05, (sg * .47, -2.06, .240), n=2), 50)
    car.solid('body', 'steel', '#4c4843', outward(tube([(0, 1.0, .190), (0, -1.55, .188), (.0, -1.85, .22)], .024, 6)), 60)
    for y in (AX, -AX): car.solid('body', 'under', '#2b2927', outward(tube([(.30, y - .02, .200), (.68, y, .215)], [.032, .022], 6)), 60, 'body')
def roofbars(car):
    """Black square bars with feet clamped at the door frames: a part of their own, to leave out if wanted."""
    q = O.Q; p = 'roof_bars'
    for y in (.045, -.700):
        e = float(RL(y)) + .012; zr = P1(B.top, e - .012, y)[2]; zb = SPEC['height'] + .046; x = np.linspace(-e - .035, e + .035, 5 if q == 0 else 2); car.solid(p, 'plastic', '#141516', outward(sweep(np.c_[x, np.full(len(x), y), np.full(len(x), zb)], rrect(.034, .024, .005, 2) if q == 0 else rrect(.034, .024, .001, 1), up=(0, 0, 1))), 50)
        for s in (1, -1):
            f = lambda k, l, z, dx: np.c_[rrect(k, l, min(k, l) * .3, 3 if q == 0 else 1) + [s * (e - .010 + dx), y], np.full(16 if q == 0 else 8, z)]; car.solid(p, 'plastic', '#17181a', outward(loft([f(.060, .092, zr - .006, 0), f(.056, .084, zr + .012, .002), f(.042, .054, zr + .032, .006), f(.042, .048, zb - .012, .006), f(.044, .050, zb + .016, .006), f(.034, .040, zb + .021, .006)])), 50)
            if q == 0: a = P1(B.top, e + .010, y); b = onside([y], a[2] - .055)[0]; w = np.stack([a * [s, 1, 1] + [s * .010, 0, .010], (a * .5 + b * .5) * [s, 1, 1] + [s * .018, 0, .012], b * [s, 1, 1] + [s * .003, 0, 0]]); car.solid(p, 'steel', '#2a2b2d', both(facing(grid(np.stack([w + [0, .022, 0], w - [0, .022, 0]], 1)), [s, 0, .4])), 50)
def windows(n, ro, ho, ri, hi, r):
    out = []
    for i in range(n): a0 = math.pi / 2 + 2 * math.pi * (i + .5) / n; t = np.linspace(-1, 1, 9); o = [(ro * math.cos(a0 + ho * k), ro * math.sin(a0 + ho * k)) for k in t] + [(ri * math.cos(a0 + hi * k), ri * math.sin(a0 + hi * k)) for k in t[::-1]]; out.append(Polygon(o).buffer(-r).buffer(r, quad_segs=4))
    return out
def dish17(r, p): a = np.arctan2(p[:, 1], p[:, 0]); s = np.cos(5 * (a - math.pi / 2)); return .012 - .020 * sstep(.04, .13, r) + .026 * sstep(.13, .205, r) - .006 * sstep(.050, .036, r) + .005 * s * sstep(.07, .13, r) * sstep(.212, .18, r)
def dish16(r, p): a = np.arctan2(p[:, 1], p[:, 0]); s = np.cos(5 * (a - math.pi / 2)); return .026 - .022 * sstep(.045, .18, r) + .008 * sstep(.15, .195, r) - .008 * sstep(.050, .036, r) + .008 * s * sstep(.06, .12, r) * sstep(.20, .16, r)
def wheels(car, kind=17):
    if kind == 17: spec, f = SPEC, spoke_face(windows(5, .1985, .455, .078, .33, .010), dish17, hubr=.031, nuts=.0572, color='#bcbfc2')
    else: spec, f = SPEC | SPEC_B, spoke_face(windows(5, .1850, .47, .094, .16, .018), dish16, hubr=.033, nuts=.0572, color='#a3a5a6')
    for n, x, y in (('fr', SPEC['track_front'] / 2, AX), ('fl', -SPEC['track_front'] / 2, AX), ('rr', SPEC['track_rear'] / 2, -AX), ('rl', -SPEC['track_rear'] / 2, -AX)): wheel(car, 'wheel_' + n, (x, y, spec['tyre_radius']), 1 if x > 0 else -1, spec, O.Q, .150 if y > 0 else .141, face=f)
def trim(car):
    for f in (headlamps, foglamps, grille, tails, sidetrim, visors, mirrors, wipers, plates, lidtrim, rearthings, under, roofbars, wheels): f(car)
