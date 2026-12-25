"""Highlander: lamps, grille, mouldings, mirrors, rails, wipers, wheels, underside."""
import outside as O
from outside import *
from parts import *
P1 = lambda f, *a: f([a])[0]
def onto(uvpoly_pts): return B.surf(uvpoly_pts)
def aim(p, k=.55): n = B.grad(p[None])[0]; return unit(n * k + A([0, np.sign(p[1]), 0]) * (1 - k))
def bulb(car, slot, color, c, d, r): car.solid('body', slot, color, move(facing(revolve([(0, r * .8), (r * .7, r * .55), (r, 0)], 7), [1, 0, 0]), c, look(d) @ rot((0, 0, 1), 90)), 80, 'body')
def headlamps(car):
    q = O.Q; g = inset(G['head'], .0032, B.surf); s = sheet(g, tol=.0015, ang=4, nmax=170); car.add('body', 'lens', '#e6eae8', s.P, s.N, s.T, s.uv, 'body')
    if q: s = sheet(g, offset(B.surf, B.nrm, .012), B.nrm, nmax=30); car.add('body', 'reflector', '#8f9498', s.P, s.N, s.T, None, 'body'); c = P1(B.front, .69, .82); car.solid('body', 'reflector', '#dfe3e6', move(facing(revolve([(0, .001), (.055, .003)], 10), [1, 0, 0]), c - B.grad(c[None])[0] * .008, look(aim(c)) @ rot((0, 0, 1), 90)), 60, 'body'); return
    P, N, T = flange(s, .0006, .004); car.add('body', 'lens', '#d9d6c6', P, N, T, None, 'body')
    ribbon(car, 'body', '#6f7377', G['head'], [(.004, .003), (.006, .030)], 'body', slot='frame')
    # amber corner behind the clear cover
    u = lambda y, z: B.uv(B.side([(y, z)]))[0]; am = largest(G['head'].buffer(-.006).intersection(Polygon([u(1.74, .70), u(1.905, .70), u(1.900, .80), u(1.880, .873), u(1.74, .873)]))); s = sheet(am, offset(B.surf, B.nrm, .010), B.nrm, nmax=50, tol=.003, ang=12); car.add('body', 'lens_amber', '#ff7a14', s.P, s.N, s.T, None, 'body'); s2 = sheet(am, offset(B.surf, B.nrm, .024), B.nrm, nmax=30, tol=.003, ang=12); car.add('body', 'lamp_turn', '#c85a10', s2.P, s2.N, s2.T, None, 'body')
    BZ = offset(B.surf, B.nrm, .020); holes = []
    for x, z, r, dep, back, slot, k in ((.690, .8215, .0790, .057, .024, 'lamp_low', .42), (.5600, .7985, .0530, .040, .021, 'lamp_high', .35), (.806, .842, .0500, .032, .027, 'lamp_turn', .62)):
        c = P1(B.front, x, z); d = aim(c, k); c = c - B.grad(c[None])[0] * back - d * .004; M = look(d); n = 24 if r > .05 else 18; car.solid('body', 'reflector', '#e6eaec', move(bowl(r - .006, dep, n, 3, .006), c, M), 32, 'body'); a_ = np.arange(n + 1) * 2 * np.pi / n; car.solid('body', 'chrome', '#eef1f3', move(tube(np.c_[(r - .004) * np.sin(a_), 0 * a_ + .003, (r - .004) * np.cos(a_)], .0032, 5), c, M), 70, 'body'); bulb(car, slot, '#fff3d8' if slot != 'lamp_turn' else '#ffd9a8', c - d * dep * .72, d, r * .24)
        if r > .05: car.solid('body', 'chrome', CHROME, move(facing(revolve([(.0, .014), (.012, .012), (.016, .0)], 10), [1, 0, 0]), c - d * dep * .52, M @ rot((0, 0, 1), 90)), 60, 'body')
        t = np.arange(n) * 2 * np.pi / n; mouth = c + np.c_[(r - .002) * np.sin(t), 0 * t - .002, (r - .002) * np.cos(t)] @ M.T; e = B.uv(mouth); e = e.mean(0) + (e - e.mean(0)) * 1.03; g_ = Polygon(e).buffer(0); holes.append(g_); car.solid('body', 'frame', '#a9aeb1', facing(grid(np.stack([BZ(e), mouth], 1), close_u=True), lambda q, c=c, d=d: c + d * .03 - q), 60, 'body')
    bz = G['head'].buffer(-.003).difference(unary_union(holes + [am.buffer(.002)])); s = sheet(largest(bz), BZ, B.nrm, nmax=150, tol=.004, ang=12); car.add('body', 'reflector', '#a9b0b6', s.P, s.N, s.T, None, 'body')
def foglamps(car):
    g = G['fog']
    if O.Q: s = sheet(g, offset(B.surf, B.nrm, .012), B.nrm, nmax=20); car.add('body', 'plastic', '#241013', s.P, s.N, s.T, None, 'body')
    else: ribbon(car, 'body', PAINT, g, [(-.007, .0030), (.0025, .0034), (.010, .030), (.016, .046)], 'body'); s = sheet(inset(g, .008, B.surf), offset(B.surf, B.nrm, .045), B.nrm, nmax=40); car.add('body', 'plastic', '#1a0c0e', s.P, s.N, s.T, None, 'body')
    c = P1(B.front, .703, .507); d = aim(c, .25); c = c - A([0, .030, 0]); M = look(d); k = 22 if O.Q == 0 else 10
    if O.Q == 0: car.solid('body', 'plastic', BLACK, move(facing(revolve([(.0355, .0025), (.047, .008), (.050, -.02)], 20, 'y'), lambda p: p * [1, 0, 1] + [0, .02, 0]), c, M), 40, 'body'); car.solid('body', 'reflector', '#e2e6e8', move(bowl(.034, .026, k, 3, .012), c, M), 40, 'body'); bulb(car, 'lamp_fog', '#fff6e2', c - d * .018, d, .009)
    car.solid('body', 'lens' if O.Q == 0 else 'reflector', '#eef0ee', move(facing(revolve([(0, .010), (.018, .008), (.036, .003)], k, 'y'), [0, 1, 0]), c, M), 60, 'body')
def grille(car):
    g = G['grille']; q = O.Q; s = sheet(g.buffer(.004), offset(B.surf, B.nrm, .052), B.nrm, nmax=60); car.add('body', 'plastic', '#08090a', s.P, s.N, s.T)
    ribbon(car, 'body', PAINT, g, [(-.007, .0032), (.0025, .0036), (.0045, .016)]) if q == 0 else None
    fr = g.buffer(-.001).difference(inset(g, .011, B.surf)); s = sheet(fr, offset(B.surf, B.nrm, .010), B.nrm, nmax=150, tol=.003, ang=14); car.add('body', 'paint', PAINT, s.P, s.N, s.T); 
    ribbon(car, 'body', BLACK, inset(g, .011, B.surf), [(0, .010), (.001, .052)], slot='frame')
    hw = lambda z: np.interp(z, [.72, .752, .895, .92], [.350, .376, .397, .380]) - .006
    for z, h in ((.8510, .036), (.7810, .034)):
        xs = np.linspace(-hw(z), hw(z), 11 if q == 0 else 5); p = B.front(np.c_[xs, np.full(len(xs), z)]); sec = [(-.5, -.030), (-.5, -.004), (-.36, .003), (0, .0065), (.36, .001), (.5, -.007), (.5, -.030)] if q == 0 else [(-.5, -.02), (-.4, .002), (.45, .0), (.5, -.02)]
        R = np.stack([p + [0, d - .012, a * h] for a, d in sec], 1); car.solid('body', 'paint', PAINT, facing(grid(R), [0, 1, 0]), 50)
    if q == 0:
        for x in np.linspace(-.345, .345, 12):
            for z0, z1 in ((.730, .764), (.798, .833), (.869, .902)): y = float(B.front([(x, (z0 + z1) / 2)])[0, 1]); P = A([(x, y - .05, z0), (x, y - .022, z0), (x, y - .022, z1), (x, y - .05, z1)]); car.solid('body', 'plastic', '#15171a', join((P + [.002, 0, 0], A([(0, 1, 2), (0, 2, 3)])), (P - [.002, 0, 0], A([(0, 2, 1), (0, 3, 2)])), (A([P[1] - [.002, 0, 0], P[1] + [.002, 0, 0], P[2] + [.002, 0, 0], P[2] - [.002, 0, 0]]), A([(0, 2, 1), (0, 3, 2)]))))
    c = P1(B.front, 0, .8155); d = B.grad(c[None])[0]; M = look(d); c = c + d * .001
    car.solid('body', 'gloss' if q == 0 else 'chrome', '#101114' if q == 0 else CHROME, move(facing(revolve([(0, .002), (.047, .001), (.049, -.014)], 26 if q == 0 else 10, 'y'), [0, 1, 0]), c, M @ np.diag([1.34, 1, .96])), 40)
    if q == 0: car.solid('body', 'chrome', CHROME, move(emblem(.124, 28, 5), c, M), 70)
def tails(car):
    q = O.Q; g = inset(G['tail'], .0032, B.surf); u0, _, u1, _ = g.bounds; v = lambda y, z: B.uv(B.side([(y, z)]))[0, 1]; bands = (('lens_red', '#b30d12', .60, .8925), ('lens', '#f3efe6', .8950, .9820), ('lens_red', '#b30d12', .9845, 1.3))
    for sl, col, a, b in bands:
        s = sheet(largest(g.intersection(box(u0 - 1, a, u1 + 1, b))), nmax=150, tol=.002, ang=4 if q == 0 else 14, squash=1.); car.add('body', sl if q == 0 else ('lens_red' if sl == 'lens_red' else 'reflector'), col, s.P, s.N, s.T, None, 'body')
        if q == 0: P, N, T = flange(s, .0006, .004); car.add('body', sl, col, P, N, T, None, 'body')
    if q: s = sheet(g, offset(B.surf, B.nrm, .025), B.nrm, nmax=30); car.add('body', 'lamp_tail', '#6e0a0c', s.P, s.N, s.T, None, 'body'); return
    ribbon(car, 'body', '#7a1013', G['tail'], [(.004, .003), (.006, .036)], 'body', slot='frame')
    for sl, col, a, b in (('lamp_brake', '#8c1114', .6, .8925), ('reflector', '#8b8e92', .8925, .984), ('lamp_tail', '#8c1114', .984, 1.3)): s = sheet(largest(G['tail'].buffer(-.002).intersection(box(u0 - 1, a, u1 + 1, b))), offset(B.surf, B.nrm, .034), B.nrm, nmax=50, tol=.003, ang=10); car.add('body', sl, col, s.P, s.N, s.T, None, 'body')
    for f, sl, col in ((.27, 'lamp_turn', '#ff9d3a'), (.68, 'lamp_reverse', '#fff6e6')):
        u = u0 + (u1 - u0) * f; p = B.surf([[u, .9385]]); n = B.grad(p)[0]; c = p[0] - n * .010; car.solid('body', 'reflector', '#e4e7e9', move(bowl(.034, .020, 16, 2, .005), c, look(n)), 40, 'body'); bulb(car, sl, col, c - n * .012, n, .012)
def sidetrim(car):
    q = O.Q; sec = [(.0, -.001), (.06, .0085), (.50, .0104), (.58, .0068), (.64, .0068), (.72, .0100), (.96, .0070), (1., -.001)] if q == 0 else [(0, 0), (.1, .009), (.9, .009), (1, 0)]
    saved = B.dents, B.cups; B.dents = []; B.cups = []
    for part, y0, y1 in (('door_fr', .8475, -.2000), ('door_rr', -.2110, -.9620)):
        ys = np.linspace(y0, y1, 9 if q == 0 else 4); z = lambda t: .601 + .074 * t; R = np.stack([B.side(np.c_[ys + (0 if part == 'door_fr' else .045 * t * (ys < -.9)), np.full(len(ys), z(t))]) + [d, 0, 0] for t, d in sec], 1); m = [facing(grid(R), [1, 0, 0])]
        if q == 0: m += [facing(fan(R[k]), [0, s, 0]) for k, s in ((0, 1), (-1, -1))]
        car.solid(part, 'paint', PAINT, join(*m), 40, part[:-1] + 'l')
    B.dents, B.cups = saved
    for part, y, z in (('door_fr', -.055, 1.006), ('door_rr', -1.030, 1.042)):
        t = np.linspace(-1, 1, 9 if q == 0 else 4); yy = y + .088 * t; saved = B.cups; B.cups = []; p = B.side(np.c_[yy, np.full(len(t), z)]); B.cups = saved; out = .024 * (1 - np.abs(t) ** 4) + .001; p = p + np.c_[out, 0 * t, .002 * (1 - t * t)]
        car.solid(part, 'paint', PAINT, outward(sweep(p, rrect(.012, .030, .006, 2) if q == 0 else rrect(.012, .03, .001, 1), up=(0, 0, 1), scale=1 - .25 * np.abs(t) ** 5)), 60, part[:-1] + 'l')
    # LIMITED on the wing, just before the door
    if q == 0:
        def pl(qq): y = .876 + qq[:, 0]; p = B.side(np.c_[y, .893 + qq[:, 1]]); return p + [.0004, 0, 0], B.grad(p)
        for car_ in (car,): put_text(car_, 'body', 'satin', '#dfe2e4', 'LIMITED', .0265, pl, slant=.28, center=False, raised=.0028, side='#55585b', space=1.10)
        def pr(qq): W = text('LIMITED', .0265, 0, space=1.10)[1]; y = .876 + W - qq[:, 0]; p = B.side(np.c_[y, .893 + qq[:, 1]]) + [.0004, 0, 0]; return p * [-1, 1, 1], B.grad(p) * [-1, 1, 1]
        put_text(car, 'body', 'satin', '#dfe2e4', 'LIMITED', .0265, pr, slant=.28, center=False, raised=.0028, side='#55585b', space=1.10)
def mirrors(car):
    q = O.Q; n = 4 if q == 0 else 1; c = A([1.000, .715, 1.152]); xs = np.linspace(-1, 1, 9 if q == 0 else 5); R = []
    for t in xs:                                                        # sections across the shell, from the door outwards
        k = (1 - abs(t) ** 3.4) ** (1 / 2.6); ty = .5 * (1 - .20 * t); a = rrect(2, 2, (.95, .95, .55, .55), n); R.append(np.c_[np.full(len(a), c[0] + .119 * t), c[1] + a[:, 0] * -.064 * k * ty * 1.4 + .012 * (1 - k) - .012 * t, c[2] + .004 * t + a[:, 1] * .088 * max(k, .02)])
    m = outward(loft(R)); y0 = c[1] - .034; P = m[0].copy(); P[:, 1] = np.maximum(P[:, 1], y0 - .10 * (P[:, 0] - c[0]) * .6); car.solid('door_fr', 'paint', PAINT, (P, m[1]), 50, 'door_fl')
    pl = rrect(.170, .114, .032, 4 if q == 0 else 1); face = lambda k, dy: np.c_[c[0] + .001 + pl[:, 0] * k, y0 - dy - .06 * (pl[:, 0] * k), c[2] + pl[:, 1] * k]; car.solid('door_fr', 'plastic', BLACK, facing(grid(np.stack([face(1.13, -.010), face(1.06, -.002), face(1.03, .003), face(.97, .001)], 1), close_u=True), [0, -1, 0]), 30, 'door_fl'); car.solid('door_fr', 'mirror', '#cfd6da', facing(fan(face(.98, .0012)), [0, -1, 0]), 30, 'door_fl')
    b = P1(B.side, .735, 1.112); path = A([b - [.010, 0, .0], b + [.030, -.002, .001], [c[0] - .075, c[1] + .006, c[2] - .036]]); car.solid('door_fr', 'paint', PAINT, outward(sweep(path, rrect(.052, .046, .018, 2 if q == 0 else 1), up=(0, 0, 1))), 60, 'door_fl')
    if q == 0: g = largest(G['frame_f'].intersection(box(-9, 0, B.uv(B.side([(.668, 1.1)]))[0, 0], 1.30))); s = sheet(g.buffer(-.012), offset(B.surf, B.nrm, -.0025), B.nrm, nmax=40); car.add('door_fr', 'plastic', '#17181a', s.P, s.N, s.T, None, 'door_fl')
def rails(car):
    q = O.Q; y = A([.285, .180, .04, -.14, -.45, -.80, -1.15, -1.45, -1.63, -1.74, -1.815]); top = _rail(y); xs = .562 - .010 * np.clip((-y - 1.2) / .6, 0, 1); z0 = B.top(np.c_[xs, y])[:, 2]; lift = A([.000, .024, .042, .049, .052, .052, .052, .051, .048, .034, .000]); p = np.c_[xs, y, z0 + lift]
    p[:, 2] += (SPEC['height'] - .0205) - p[:, 2].max(); p[[0, -1], 2] = z0[[0, -1]] + .002; f = lambda k: k if q == 0 else k[[0, 2, 3, 6, 8, 10]]; t = np.linspace(0, 1, 11); car.solid('body', 'plastic', SATIN, outward(sweep(f(p), rrect(.037, .043, .013, 2) if q == 0 else rrect(.034, .036, .001, 1), up=(0, 0, 1), scale=f(A([.35, .85, 1, 1, 1, 1, 1, 1, 1, .9, .5])))), 50, 'body')
    for yc, l in ((-.80, .14), (.10, .19), (-1.68, .20)): zt = np.interp(-yc, -p[:, 1], p[:, 2]); zr = P1(B.top, .555, yc)[2]; car.solid('body', 'plastic', SATIN, rbox((.026, l, zt - zr + .004), .008, (.560, yc, (zt + zr) / 2 - .004), n=1), 50, 'body')
    for yc in (-.42, -1.34):                                             # cross bars, sitting between the rails
        zt = np.interp(-yc, -p[:, 1], p[:, 2]); x = np.linspace(-.552, .552, 7); b = np.c_[x, np.full(7, yc), zt - .004 + .006 * (1 - (x / .55) ** 2) - .006]; car.solid('body', 'plastic', '#222325', outward(sweep(b, rrect(.052, .017, .008, 2) if q == 0 else rrect(.05, .015, .001, 1), up=(0, 0, 1))), 50)
def _rail(y): return y
def wipers(car):
    if O.Q: return
    for x0, x1, L in ((-.46, .02, .60), (.10, .53, .52)):
        base = P1(B.top, x0, Y0(x0) - .012) + [0, 0, .010]; yb = Y0(x1) - .070; tip = P1(B.top, x1, yb) + [0, 0, .016]; mid = (base + tip) / 2 + [0, .006, .012]; car.solid('body', 'plastic', BLACK, tube([base, base * .8 + mid * .2 + [0, 0, .008], mid, tip], [.011, .009, .006, .004], 6), 60); car.solid('body', 'plastic', BLACK, rbox((.045, .045, .03), .012, base, n=2), 50)
        xs = np.linspace(x1 - L * .52, x1 + L * .30, 9); bl = np.c_[xs, Y0(xs) - .070 - .0 * xs]; bl = B.top(bl) + [0, 0, .007]; car.solid('body', 'rubber', RUB, tube(bl, .0052, 5, up=(0, 1, 0)), 70); car.solid('body', 'plastic', BLACK, tube(bl[1:-1] + [0, 0, .008], .0035, 4, up=(0, 1, 0)), 70)
    # rear wiper
    b = P1(B.rear, -.09, 1.082); n = B.grad(b[None])[0]; car.solid('tailgate', 'plastic', BLACK, move(rbox((.05, .05, .034), .014, n=3), b + n * .012, look(n) @ rot((1, 0, 0), -90)), 50); a = [b + n * .030, P1(B.rear, .02, 1.120) + n * .034, P1(B.rear, .20, 1.150) + n * .022]; car.solid('tailgate', 'plastic', BLACK, tube(a, [.012, .009, .006], 6), 60); xs = np.linspace(.02, .37, 7); bl = B.rear(np.c_[xs, 1.142 + .03 * (xs - .02)]) + n * .008; car.solid('tailgate', 'rubber', RUB, tube(bl, .006, 5, up=(0, 1, 0)), 70)
def gatetrim(car):
    q = O.Q; xs = np.linspace(-.300, .300, 13 if q == 0 else 4); p = B.rear(np.c_[xs, np.full(len(xs), 1.012)]); sec = [(-.026, -.001), (-.022, -.016), (.0, -.022), (.022, -.015), (.026, -.001)]; R = np.stack([p + [0, d * (1), dz] for dz, d in sec], 1); car.solid('tailgate', 'paint', PAINT, join(facing(grid(R), [0, -1, 0]), facing(fan(R[0]), [-1, 0, 0]), facing(fan(R[-1]), [1, 0, 0])), 50)
    pc = P1(B.rear, 0, .865); n = B.grad(pc[None])[0]; plate(car, 'tailgate', pc + n * .007, n, small=q == 0) if q == 0 else car.solid('tailgate', 'plate', '#dcd6d6', move(rbox((.305, .003, .152), .001, n=1), pc + n * .005, look(n)))
    if q == 0:
        c = P1(B.rear, 0, 1.014) + A([0, -.0225, 0]); car.solid('tailgate', 'chrome', CHROME, move(emblem(.088, 22, 4), c, look((0, -1, .08))), 70)
        def pl(x0, z): return lambda qq: (lambda p: (p + A([0, -.0004, 0]), B.grad(p)))(B.rear(np.c_[x0 + qq[:, 0], z + qq[:, 1]]))
        put_text(car, 'tailgate', 'satin', '#dfe2e4', 'TOYOTA', .021, pl(-.545, .985), center=False, raised=.0024, side='#55585b'); put_text(car, 'tailgate', 'satin', '#dfe2e4', 'HIGHLANDER', .021, pl(.335, .985), slant=.2, center=False, raised=.0024, side='#55585b')
    # spoiler over the rear window with the third brake lamp
    xs = np.linspace(-.605, .605, 17 if q == 0 else 7); R = []
    for x in xs:
        a = abs(x) / .605; y0 = -1.955 + .03 * a ** 2; zr = P1(B.top, min(abs(x), .555), y0)[2] + .004; e = 1 - .55 * a ** 6; tip = -2.140 + .055 * a ** 2.5; dz = -.030 * a ** 5
        R.append(A([(x, y0, zr + .001), (x, (y0 * .55 + tip * .45), zr + .010 * e + dz * .4), (x, tip + .012, 1.618 - .040 * a ** 3 + dz), (x, tip, 1.609 - .040 * a ** 3 + dz), (x, tip + .010, 1.598 - .042 * a ** 3 + dz), (x, y0 - .075, 1.572 - .050 * a ** 3 + dz), (x, y0 - .020, zr - .020)]))
    car.solid('tailgate', 'paint', PAINT, outward(loft(R)), 48)
    x = np.linspace(-.13, .13, 5); y = -2.140 + .055 * (np.abs(x) / .605) ** 2.5 - .0012; car.solid('tailgate', 'lamp_brake', '#a01218', facing(grid(np.stack([np.c_[x, y + .001, np.full(5, 1.615)], np.c_[x, y, np.full(5, 1.609)], np.c_[x, y + .0068, np.full(5, 1.600)]], 1)), [0, -1, 0]), 60)
def under(car):
    q = O.Q
    # wheel houses
    for y in (AX, -AX):
        n = 12; a = np.radians(np.linspace(-14, 194, n)); x1 = B.side(np.c_[y + ARR * np.cos(a), np.maximum(ARC + ARR * np.sin(a), .275)])[:, 0] - (.010 if q == 0 else .001); o = np.c_[y + .418 * np.cos(a), np.maximum(ARC + .418 * np.sin(a), .262)]; e = np.c_[y + (ARR + .001) * np.cos(a), np.maximum(ARC + (ARR + .001) * np.sin(a), .285)]
        R = np.stack([np.c_[np.full(n, .50), o], np.c_[x1 - .04, o], np.c_[x1, e]], 1); car.solid('body', 'under', '#1a1918', facing(grid(R), lambda c, y=y: A([0, y, ARC]) - c * [0, 1, 1]), 60, 'body'); W = np.r_[np.c_[np.full(n, .50), o]]; car.solid('body', 'under', '#151413', facing(fan(W), [1, 0, 0]), 30, 'body')
    # floor, sills, front and rear trays: closed from below, dark
    ys = [2.10, 1.80, AX + .43, AX - .43, .4, -.4, -AX + .43, -AX - .43, -2.0, -2.28]; w = [.42, .52, .52, .74, .765, .765, .74, .52, .55, .50]; zz = [.262, .235, .225, .235, .240, .240, .235, .26, .30, .345]; R = np.stack([np.c_[-A(w), ys, A(zz) + .035], np.c_[-A(w) * .86, ys, zz], np.c_[A(w) * .86, ys, zz], np.c_[w, ys, A(zz) + .035]], 1); car.solid('body', 'under', '#1c1b19', facing(grid(R), [0, 0, -1]), 25)
    if q == 0:
        for y0, y1 in ((.86, -.955),): ys = np.linspace(y0, y1, 6); a = B.side(np.c_[ys, np.full(6, .277)]) - [.004, 0, 0]; car.solid('body', 'under', '#1d1b19', facing(grid(np.stack([a, np.c_[a[:, 0] - .05, ys, np.full(6, .262)], np.c_[np.full(6, .73), ys, np.full(6, .275)]], 1)), [0, 0, -1]), 40, 'body')
        # bumper undersides, following their lower edge
        for low, y1, zi in ((G['low_f'], 1.72, .268), (G['low_r'], -1.72, .312)):
            p = low[A(sorted(thin(np.r_[low, [[0, low[0, 1] * .5, .3]]], .004, .4)))[:-1]]; p = np.r_[p, (p * [-1, 1, 1])[::-1]]; car.solid('body', 'under', '#161514', facing(grid(np.stack([p + [0, 0, .0012], np.c_[p[:, 0] * .70, np.full(len(p), y1), np.full(len(p), zi)]], 1)), [0, 0, -1]), 40)
        # exhaust, silencer, suspension arms
        car.solid('body', 'frame', '#8a857c', outward(tube([(.30, -1.55, .27), (.50, -1.95, .275), (.565, -2.20, .285), (.575, -2.385, .282)], .024, 10, caps=False)), 60); car.solid('body', 'under', '#0c0b0b', facing(revolve([(0, 0), (.021, 0)], 10, 'y'), [0, -1, 0])[0:2] if False else move(facing(revolve([(0, 0), (.0245, 0)], 10, 'y'), [0, -1, 0]), (.575, -2.3835, .282)), 60)
        car.solid('body', 'steel', '#57534d', rbox((.62, .24, .15), .05, (.05, -2.02, .285), n=2), 50); car.solid('body', 'steel', '#4c4843', outward(tube([(.0, 1.0, .235), (0, -1.6, .232), (.0, -1.92, .27)], .027, 6)), 60)
        for y in (AX, -AX): car.solid('body', 'under', '#2b2927', outward(tube([(.30, y - .02, .262), (.70, y, .270)], [.035, .022], 6)), 60, 'body')
        # splash guards behind the wheels, in body colour as Toyota sold them
        for y, yy in ((AX, .905), (-AX, -1.805)):
            z = np.linspace(.205, .43, 5); sg = 1; yb = yy + (.030 if y > 0 else -.004) + (z - .205) * (.05 if y > 0 else .03); x = B.side(np.c_[np.full(5, yy - .01), np.maximum(z, .31)])[:, 0] + .010; R = np.stack([np.c_[np.full(5, .755), yb, z], np.c_[x - .02, yb, z], np.c_[x, yb - .018, z], np.c_[x - .004, yb - .050, z + .01]], 1); car.solid('body', 'frame', PAINT, outward(loft(np.concatenate([R, (R - [.004, .004, 0])[:, ::-1]], 1))), 50, 'body')
    # low slots of the front bumper
    for g, m in ((G['slot'], None), (G['slot2'], 'body')): s = sheet(g.buffer(.006), offset(B.surf, B.nrm, .022), B.nrm, nmax=20); car.add('body', 'plastic', '#0b0b0c', s.P, s.N, s.T, None, m)
    if q == 0:                                                           # tow eye cover: a rounded square line in the bumper
        c = P1(B.front, .415, .470); r = rrect(.060, .060, .018, 4); a = B.front(r + [.415, .470]); b = B.front(r * .955 + [.415, .470]); car.solid('body', 'plastic', '#2a060a', facing(grid(np.stack([a, b], 1) + [0, .0006, 0], close_u=True), [0, 1, 0]), 60)
    d = A([0, 1, .02]); c = P1(B.front, 0, .505); plate(car, 'body', c + [0, .009, 0], unit(d)) if q == 0 else car.solid('body', 'plate', '#dcd6d6', rbox((.305, .003, .152), .001, c + [0, .006, 0], n=1))
def windows5():
    """Openings between the five wide spokes: rounded, broader outside."""
    out = []
    for i in range(5):
        a0 = math.pi / 2 + 2 * math.pi * (i + .5) / 5; t = np.linspace(-1, 1, 9); o = [(.1835 * math.cos(a0 + .345 * k), .1835 * math.sin(a0 + .345 * k)) for k in t]; o += [(.108 * math.cos(a0 + .19 * k), .108 * math.sin(a0 + .19 * k)) for k in t[::-1]]; g = Polygon(o); out.append(g.buffer(-.0165).buffer(.0165, quad_segs=5))
    return out
def dish(r, p):
    a = np.arctan2(p[:, 1], p[:, 0]); s = np.cos(5 * (a - math.pi / 2)); return .034 - .030 * sstep(.045, .19, r) + .012 * sstep(.13, .20, r) - .010 * sstep(.052, .036, r) + .004 * s * sstep(.08, .14, r) * sstep(.21, .18, r)
def wheels(car):
    f = spoke_face(windows5(), dish, hubr=.031, nuts=.0572)
    for n, x, y in (('fr', SPEC['track_front'] / 2, AX), ('fl', -SPEC['track_front'] / 2, AX), ('rr', SPEC['track_rear'] / 2, -AX), ('rl', -SPEC['track_rear'] / 2, -AX)): wheel(car, 'wheel_' + n, (x, y, WR), 1 if x > 0 else -1, SPEC, O.Q, .148 if y > 0 else .144, face=f)
def trim(car):
    for f in (headlamps, foglamps, grille, tails, sidetrim, mirrors, rails, wipers, gatetrim, under, wheels): f(car)
