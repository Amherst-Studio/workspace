"""The shop building of 1969 at Pomeroy Village, South Amherst (toa-15257).
MEASURED (scan 2015): the two flat roofs (the south one about 4.0 to 4.5 m, the north one 5.3 to 6.1 m), the gabled two-storey wing along
the east (ridge 8.65 m, eaves about 6.2 m), the parapet of the south shop front, the porch roof along the north part of the west side.
FOUND (photographs of the shops on review and listing sites; MassGIS aerials 2019-2025): on the west the brick bar front with red-brown
cornice, black pressed-metal parapet with four piers, small-paned windows and doors and its own sign; the raised white porch with steps to
the north of it; on the south grey block with glass-block windows and the cream gable end with the antique shop's sign, blue siding on
the east; the white flat roof of 2025.
INFERRED: the sizes of the openings; the porch's posts and rails beyond its south end.
MADE UP: the windows and doors of the east and north sides, the north projections' doors, downpipes, rooftop units' forms."""
import numpy as np, math
from mesh import Mesh
from letters import sign

NAME = 'pomeroy village shops'; IDS = ['toa-15257']
SEAT = {'toa-15257': -.16}
YAW = math.radians(-10.6)
BRICK = '#b36a50'; RED = '#70262a'; TIN = '#303235'; TIN2 = '#3b3d41'; CREAM = '#ddcfa4'; BLUE = '#7893a6'; BLOCK = '#9a9b98'; WHITE = '#e8e8e3'
GLASS = '#33424e'; ROOF = '#d6d7d5'; SHINGLE = '#585b60'; DECK = '#8d8b86'; DARK = '#34373a'; BOARD = '#22211f'


def quad(m, x0, x1, y, z0, z1, slot, col):
    """A face in the plane y, seen from -y."""
    m.poly([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], slot, col)


def opening(f, o, lod):
    """o = (u0, u1, z0, z1, kind, columns, rows, frame colour) on a wall at y=0 facing -y."""
    u0, u1, z0, z1, kind, nx, ny, fr = o
    d = .10
    if lod:
        quad(f, u0, u1, -.02, z0, z1, 'paint' if kind == 'door' else 'glass', fr if kind == 'door' else GLASS)
        return
    for x, s in ((u0, 1), (u1, -1)):
        q = [(x, 0, z0), (x, d, z0), (x, d, z1), (x, 0, z1)]
        f.poly(q if s > 0 else q[::-1], 'paint', fr)
    f.poly([(u0, 0, z1), (u0, d, z1), (u1, d, z1), (u1, 0, z1)], 'paint', fr)
    f.poly([(u0, 0, z0), (u1, 0, z0), (u1, d, z0), (u0, d, z0)], 'concrete', '#8f8d86')
    if kind == 'door':
        w = u1 - u0; a, b, c, e = u0 + w * .2, u1 - w * .2, z0 + (z1 - z0) * .42, z1 - .2
        for q in ((u0, a, z0, z1), (b, u1, z0, z1), (a, b, z0, c), (a, b, e, z1)):
            quad(f, q[0], q[1], d - .03, q[2], q[3], 'paint', fr)
        quad(f, a, b, d, c, e, 'glass', GLASS)
        for k in range(1, 3):
            f.box(a + (b - a) * k / 3 - .012, a + (b - a) * k / 3 + .012, d - .03, d, c, e, 'paint', fr, skip='bud')
            f.box(a, b, d - .018, d, c + (e - c) * k / 3 - .012, c + (e - c) * k / 3 + .012, 'paint', fr, skip='blr')
        f.box(u1 - .14, u1 - .1, d - .09, d - .03, z0 + .95, z0 + 1.2, 'metal', '#c9c6bc', skip='b')
    elif kind == 'blocks':
        quad(f, u0, u1, d - .02, z0, z1, 'glass', '#8fa3a8')
        for k in range(1, nx):
            x = u0 + (u1 - u0) * k / nx
            f.box(x - .012, x + .012, d - .04, d - .02, z0, z1, 'concrete', '#c4c6c2', skip='bud')
        for k in range(1, ny):
            z = z0 + (z1 - z0) * k / ny
            f.box(u0, u1, d - .03, d - .02, z - .012, z + .012, 'concrete', '#c4c6c2', skip='blr')
    else:
        quad(f, u0, u1, d, z0, z1, 'glass', GLASS)
        for k in range(nx + 1):
            x = min(max(u0 + (u1 - u0) * k / nx, u0 + .03), u1 - .03); h = .03 if k in (0, nx) else .016
            f.box(x - h, x + h, d - .05, d, z0, z1, 'paint', fr, skip='bud')
        for k in range(ny + 1):
            z = min(max(z0 + (z1 - z0) * k / ny, z0 + .03), z1 - .03); h = .03 if k in (0, ny) else .016
            f.box(u0, u1, d - .034, d, z - h, z + h, 'paint', fr, skip='blr')
    # casing on the wall
    w = .09
    for q in ((u0 - w, u0, z0, z1), (u1, u1 + w, z0, z1), (u0 - w, u1 + w, z1, z1 + w)):
        f.box(q[0], q[1], -.03, 0, q[2], q[3], 'paint', fr, skip='b')
    if kind != 'door':
        f.box(u0 - w, u1 + w, -.06, 0, z0 - .08, z0, 'paint' if kind != 'blocks' else 'concrete', fr, skip='b')


def wall(m, a, b, top, slot, col, opens=(), lod=0, z0=-.36, extra=None, breaks=()):
    """A wall from a to b (the outside on the right). top is a height or a function of u."""
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = float(np.hypot(*d))
    T = top if callable(top) else (lambda u: top)
    f = Mesh('f')
    cuts = sorted(set([0., L] + [float(v) for o in opens for v in o[:2]] + [float(v) for v in breaks]))
    for u0, u1 in zip(cuts, cuts[1:]):
        if u1 - u0 < 1e-3:
            continue
        hole = sorted((o[2], o[3]) for o in opens if o[0] <= u0 + 1e-6 and o[1] >= u1 - 1e-6)
        zs = z0
        for h0, h1 in hole:
            if h0 > zs + 1e-3:
                quad(f, u0, u1, 0, zs, h0, slot, col)
            zs = h1
        t0, t1 = T(u0), T(u1)
        if max(t0, t1) > zs + 1e-3:
            q = [(u0, 0, zs), (u1, 0, zs)]
            if t1 > zs + 1e-3:
                q.append((u1, 0, t1))
            if t0 > zs + 1e-3:
                q.append((u0, 0, t0))
            f.poly(q, slot, col)
    for o in opens:
        opening(f, o, lod)
    if extra:
        extra(f, L)
    m.add(f, (a[0], a[1], 0), math.atan2(d[1], d[0]))


def lamp(f, u, z):
    f.box(u - .04, u + .04, -.08, 0, z - .02, z + .04, 'metal', DARK, skip='b')
    f.box(u - .09, u + .09, -.22, -.08, z - .14, z + .12, 'lit_glass', '#e8ddb8')
    f.box(u - .11, u + .11, -.24, -.06, z + .12, z + .17, 'metal', DARK)


def bar_front(f, L, lod):
    """The brick shop front: cornice, pressed-metal parapet, piers, sign."""
    f.box(-.02, L + .06, -.12, 0, 2.93, 3.12, 'paint', RED, skip='b')
    f.box(-.02, L + .1, -.18, 0, 3.12, 3.3, 'paint', RED, skip='b')
    piers = (.25, 4.3, 7.9, L - .3)
    for p in piers:
        f.box(p - .24, p + .24, -.14, .2, 3.3, 4.92, 'metal', TIN, skip='d')
        f.box(p - .29, p + .29, -.19, .25, 4.92, 5.02, 'metal', TIN2)
    f.box(0, L, -.07, .16, 4.68, 4.76, 'metal', TIN2, skip='lr')
    if not lod:                                           # the rock-faced blocks of the pressed sheets
        for j in range(5):
            z = 3.33 + j * .265
            u = .03 + (j % 2) * .17
            while u < L - .34:
                if not any(abs(u + .16 - p) < .42 for p in piers):
                    q = [(u, 0, z), (u + .32, 0, z), (u + .32, 0, z + .24), (u, 0, z + .24)]
                    r = [(u + .06, -.045, z + .05), (u + .26, -.045, z + .05), (u + .26, -.045, z + .19), (u + .06, -.045, z + .19)]
                    f.poly(r, 'metal', TIN2)
                    for k in range(4):
                        f.poly([q[k], q[(k + 1) % 4], r[(k + 1) % 4], r[k]], 'metal', TIN)
                u += .34
    c = 8.0
    f.box(c - 1.35, c + 1.35, -.24, -.16, 3.52, 4.38, 'paint', BOARD)
    disc = [(c + .1 + .44 * math.cos(t), -.256, 3.95 + .44 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 20, endpoint=False)]
    f.poly(disc, 'paint', '#d9765a')
    sign(f, 'the Moan', c - .84, -.245, 3.86, .24, 0, .02, color='#f2efe6', lod=lod)
    sign(f, 'and', c + .08, -.257, 3.68, .19, 0, .02, color=BOARD, lod=lod)
    sign(f, 'Dove', c + .86, -.245, 3.86, .24, 0, .02, color='#f2efe6', lod=lod)
    for u in (3.05, 8.95):
        lamp(f, u, 2.15)
    for u in (5.4, 6.6, 9.4, 10.2):
        f.box(u - .35, u + .35, -.2, -.0, 2.6, 2.76, 'metal', '#4a3526', skip='b')
    f.tube((7.3, -.02, 2.95), (7.3, -.4, 3.2), .025, n=6, slot='metal', color=DARK)
    f.box(7.18, 7.42, -.52, -.36, 3.16, 3.32, 'metal', DARK)


def build(b, lod, m, pieces):
    t = Mesh('b')
    OA = lambda u0, u1, z0, z1, k='win', nx=4, ny=3, c=RED: (u0, u1, z0, z1, k, nx, ny, c)
    # ---- the brick shop front, west, south part
    a0, a1 = (-20.03, -4.59), (-20.11, -15.58); L = 10.99
    wall(t, a0, a1, 3.3, 'brick', BRICK, [OA(1.7, 2.7, .02, 2.35, 'door'), OA(4.9, 7.1, .85, 2.45), OA(7.6, 8.6, .02, 2.35, 'door'), OA(9.0, 10.5, .85, 2.45, nx=3)],
         lod, extra=lambda f, l: bar_front(f, l, lod))
    wall(t, a0, a1, 4.7, 'metal', TIN, lod=lod, z0=3.3)
    # back of the parapet and its two returns
    wall(t, (-19.88, -15.58), (-19.8, -4.59), 4.7, 'metal', TIN, lod=lod, z0=3.9)
    t.poly([(-20.11, -15.58, 4.7), (-19.88, -15.58, 4.7), (-19.8, -4.59, 4.7), (-20.03, -4.59, 4.7)], 'metal', TIN2)
    # ---- south side of the flat part: brick corner, then grey block with glass-block windows
    s0, s1 = (-20.11, -15.58), (-17.9, -15.6)
    def cornice(f, l):
        f.box(-.02, l, -.14, 0, 2.93, 3.3, 'paint', RED, skip='b')
    wall(t, s0, s1, 3.3, 'brick', BRICK, [OA(.5, 1.7, .85, 2.45, nx=3)], lod, extra=cornice)
    wall(t, s0, s1, 4.7, 'metal', TIN, lod=lod, z0=3.3)
    wall(t, (-17.9, -15.4), (-19.88, -15.4), 4.7, 'metal', TIN, lod=lod, z0=3.9)
    wall(t, (-17.9, -15.6), (-17.9, -15.4), 4.7, 'metal', TIN, lod=lod, z0=3.9)
    t.poly([(-20.11, -15.58, 4.7), (-17.9, -15.6, 4.7), (-17.9, -15.4, 4.7), (-19.88, -15.4, 4.7)], 'metal', TIN2)
    g0, g1 = s1, (8.6, -15.77)
    G = [OA(u, u + 1.8, 1.25, 2.65, 'blocks', 6, 5, '#b7b9b4') for u in (2.0, 8.2, 14.4)] + [OA(20.5, 21.5, .02, 2.2, 'door', c=DARK)]

    def south(f, l):
        f.box(-.01, l - .02, -.08, .1, 4.0, 4.14, 'metal', '#b9bbb6', skip='lr')
        for u in (.3, l - .5):
            f.box(u - .05, u + .05, -.11, -.01, .05, 3.95, 'metal', '#b9bbb6', skip='b')
        lamp(f, 19.9, 2.4)
        for u in (5.5, 12.0):
            f.box(u - .3, u + .3, -.12, 0, .5, 1.3, 'metal', '#8e9396', skip='b')
    wall(t, g0, g1, 4.02, 'block', BLOCK, G, lod, extra=south)
    # ---- east wing (two storeys under a gable roof)
    RX, RZ, WZ, EZ = 15.0, 8.65, 6.05, 6.25
    W0, W1 = 8.58, 21.05

    def gz(x):
        return WZ + (RZ - WZ) * (x - W0) / (RX - W0) if x < RX else RZ - (RZ - EZ) * (x - RX) / (W1 - RX)
    U = lambda u0, u1, z0, z1, k='win', nx=2, ny=2: (u0, u1, z0, z1, k, nx, ny, WHITE)
    wall(t, (8.6, -15.77), (8.58, -18.29), WZ, 'clapboard', CREAM, lod=lod)
    p, q = (8.58, -18.29), (20.95, -18.37)

    def post_sign(f, l):
        f.box(3.55, 5.45, -.07, -.02, 2.55, 3.95, 'paint', '#efeae0')
        for txt, z, h in (('THE', 3.54, .26), ('TRADING', 3.15, .3), ('POST', 2.74, .28)):
            sign(f, txt, 4.5, -.08, z, h, 0, .02, color='#9a2b23', lod=lod)
        lamp(f, 3.3, 2.5)
        f.box(5.9, 6.3, -.02, 0, 5.9, 6.4, 'metal', '#5a5d60', skip='b')
        for u in (.06, l - .06):
            f.box(u - .07, u + .07, -.04, 0, 0, 5.9, 'paint', WHITE, skip='b')
    wall(t, p, q, lambda u: gz(8.58 + u), 'clapboard', CREAM,
         [U(1.8, 2.8, .02, 2.2, 'door'), U(6.4, 7.8, .9, 2.3), U(9.2, 10.6, .9, 2.3), U(2.4, 3.3, 3.9, 5.2), U(6.6, 7.6, 3.9, 5.2), U(9.4, 10.4, 3.9, 5.2)],
         lod, extra=post_sign, breaks=(RX - 8.58,))
    e0, e1 = (20.95, -18.37), (21.16, 15.16); EL = 33.53
    east = []
    for k in range(5):
        u = 1.2 + k * 6.5
        east += [U(u, u + 1.0, .02, 2.2, 'door'), U(u + 1.7, u + 4.1, .7, 2.35, nx=4), U(u + .2, u + 1.2, 3.8, 5.15), U(u + 2.4, u + 3.4, 3.8, 5.15)]

    def eastx(f, l):
        f.box(-.02, l, -.1, 0, 2.62, 2.82, 'paint', WHITE, skip='b')
        for u in (.1, 6.6, 13.1, 19.6, 26.1, l - .1):
            f.box(u - .045, u + .045, -.12, -.02, .05, EZ - .15, 'paint', WHITE, skip='b')
        for k in range(5):
            lamp(f, 1.2 + k * 6.5 + 1.35, 2.25)
    wall(t, e0, e1, EZ, 'clapboard', BLUE, east, lod, extra=eastx)
    wall(t, (21.16, 15.16), (8.6, 15.18), lambda u: gz(21.16 - u), 'clapboard', BLUE,
         [U(1.0, 2.0, 3.8, 5.15), U(6.8, 7.8, 3.8, 5.15), U(9.6, 10.6, 3.8, 5.15)], lod, breaks=(21.16 - RX,))
    # the wing's wall above the flat roofs
    for y0, y1, z in ((15.17, -4.6, 5.2), (-4.6, -15.77, 4.0)):
        wall(t, (8.6, y0), (8.6, y1), WZ, 'clapboard', CREAM, lod=lod, z0=z)
    ya, yb = -18.6, 15.45
    for x0, z0, x1, z1 in ((8.3, gz(8.3), RX, RZ), (RX, RZ, 21.3, gz(21.3))):
        t.poly([(x0, ya, z0 + .02), (x1, ya, z1 + .02), (x1, yb, z1 + .02), (x0, yb, z0 + .02)], 'roof_asphalt', SHINGLE)
        t.poly([(x0, yb, z0 - .08), (x1, yb, z1 - .08), (x1, ya, z1 - .08), (x0, ya, z0 - .08)], 'paint', WHITE)
        for y, s in ((ya, -1), (yb, 1)):
            r = [(x0, y, z0 - .16), (x1, y, z1 - .16), (x1, y, z1 + .02), (x0, y, z0 + .02)]
            t.poly(r if s < 0 else r[::-1], 'paint', WHITE)
    for x, z, s in ((8.3, gz(8.3), -1), (21.3, gz(21.3), 1)):
        r = [(x, yb, z - .16), (x, ya, z - .16), (x, ya, z + .02), (x, yb, z + .02)]
        t.poly(r if s < 0 else r[::-1], 'paint', WHITE)
    t.tube((RX, ya, RZ + .03), (RX, yb, RZ + .03), .08, n=6, slot='roof_asphalt', color='#4a4d52')
    # ---- the north flat part with its porch on the west
    nz = lambda y: 6.1 - .045 * (y + 3)
    N = lambda u0, u1, z0, z1, k='win', nx=3, ny=3: (u0, u1, z0, z1, k, nx, ny, WHITE)
    w0, w1 = (-20.5, 15.45), (-20.5, -4.6); PF = 1.1
    west = []
    for u in (1.0, 6.0, 11.0, 15.6):
        west += [N(u, u + 1.0, PF + .02, PF + 2.15, 'door'), N(u + 1.7, u + 3.5, PF + .7, PF + 2.0)]

    def westx(f, l):
        for u in (.3, 5.0, 10.0, 15.0, l - .3):
            f.box(u - .22, u + .22, -.12, .26, 4.62, 6.3, 'paint', WHITE, skip='d')
            f.box(u - .28, u + .28, -.18, .32, 6.3, 6.4, 'paint', WHITE)
        f.box(0, l, -.07, .2, 6.08, 6.18, 'paint', WHITE, skip='lr')
        if not lod:
            u = .65
            while u < l - .5:
                f.box(u - .03, u + .03, -.06, -.02, 5.45, 6.08, 'paint', WHITE, skip='bud')
                u += .28
        f.box(0, l, -.08, 0, 5.37, 5.45, 'paint', WHITE, skip='blr')
    wall(t, w0, w1, 6.1, 'clapboard', CREAM, west, lod, extra=westx)
    wall(t, (-20.3, -4.6), (-20.3, 15.45), 6.1, 'clapboard', CREAM, lod=lod, z0=5.2)
    wall(t, (-20.5, -4.6), (8.6, -4.6), 6.12, 'clapboard', CREAM, lod=lod, z0=3.9,
         extra=lambda f, l: f.box(0, l, -.06, .12, 6.1, 6.18, 'metal', '#b9bbb6', skip='lr'))
    back = [N(u, u + 1.4, 1.0, 2.4) for u in (2.5, 7.0, 16.5, 21.0)] + [N(11.5, 12.5, .02, 2.2, 'door')]
    wall(t, (8.6, 15.45), (-20.5, 15.45), 5.3, 'clapboard', CREAM, back, lod)
    # flat roofs
    t.poly([(-19.85, -15.72, 3.98), (8.6, -15.75, 3.98), (8.6, -4.6, 4.46), (-19.85, -4.6, 4.46)], 'metal', ROOF)
    t.poly([(-20.3, -4.6, nz(-4.6)), (8.6, -4.6, nz(-4.6)), (8.6, 15.45, nz(15.45)), (-20.3, 15.45, nz(15.45))], 'metal', ROOF)
    for x, y in ((-2.5, 11), (-3.3, 7), (-11, 5), (-5, 4.5), (-5, 2), (4.5, 1), (-9, -5.8), (-6, -5.8), (-9.5, -10)):
        z = nz(y) if y > -4.6 else 4.0 + .043 * (y + 15.7)
        t.box(x - .3, x + .3, y - .3, y + .3, z - .05, z + .38, 'metal', '#c3c5c2', skip='d')
        if not lod:
            t.box(x - .36, x + .36, y - .36, y + .36, z + .38, z + .46, 'metal', '#a9aca9')
    wall(t, (-20.5, -4.6), (-20.03, -4.6), 6.1, 'clapboard', CREAM, lod=lod)
    t.poly([(-12.75, 17.05, -.36), (-12.75, 15.45, -.36), (-12.75, 15.45, PF - .14), (-12.75, 17.05, PF - .14)][::-1], 'paint', WHITE)
    # ---- porch: deck, posts, rail, roof
    X0, XW = -22.4, -20.5
    t.box(X0 + .05, XW, -4.6, 17.1, PF - .14, PF, 'wood', DECK, skip='r')
    t.box(XW, -12.7, 15.45, 17.1, PF - .14, PF, 'wood', DECK, skip='l')
    for x0, x1, y0, y1 in ((X0 + .1, X0 + .16, -4.55, 17.05), (X0 + .16, -12.75, 16.99, 17.05)):
        t.box(x0, x1, y0, y1, -.36, PF - .14, 'paint', WHITE, skip='d')
    t.box(X0 + .16, XW, -4.55, -4.49, -.36, PF - .14, 'paint', WHITE, skip='d')

    def rail(a, c):
        a, c = np.array(a, float), np.array(c, float); l = float(np.hypot(*(c - a))); f = Mesh('r')
        f.box(0, l, -.03, .03, PF + .9, PF + .97, 'paint', WHITE)
        if not lod:
            f.box(0, l, -.02, .02, PF + .12, PF + .17, 'paint', WHITE)
            for u in np.arange(.12, l - .05, .17):
                f.box(u - .016, u + .016, -.016, .016, PF + .17, PF + .9, 'paint', WHITE, skip='ud')
        t.add(f, (a[0], a[1], 0), math.atan2(c[1] - a[1], c[0] - a[0]))
    ys = [-4.5, -1.6, 1.8, 5.2, 8.6, 12.0, 15.4, 17.0]
    for y in ys:
        t.box(X0 + .08, X0 + .24, y - .08, y + .08, PF, 3.42, 'paint', WHITE, skip='d')
    for y0, y1 in zip(ys, ys[1:]):
        rail((X0 + .16, y0 + .08), (X0 + .16, y1 - .08))
    for x in (-17.6, -12.8):
        t.box(x - .08, x + .08, 16.85, 17.01, PF, 3.42, 'paint', WHITE, skip='d')
    for x0, x1 in ((X0 + .24, -17.68), (-17.52, -12.88)):
        rail((x1, 16.93), (x0, 16.93))
    t.box(X0, X0 + .26, -4.65, 17.15, 3.42, 3.62, 'paint', WHITE)
    t.box(X0 + .26, -12.7, 16.89, 17.15, 3.42, 3.62, 'paint', WHITE, skip='l')
    # hip roof: the west slope and the north slope meet on a hip line
    E, H = 3.62, 4.62
    wr = [(X0 - .1, -4.75, E), (XW, -4.75, H), (XW, 15.45, H), (X0 - .1, 17.25, E)]
    nr = [(X0 - .1, 17.25, E), (XW, 15.45, H), (-12.6, 15.45, H), (-12.6, 17.25, E)]
    t.poly(wr[::-1] if False else [wr[0], wr[1], wr[2], wr[3]], 'roof_asphalt', SHINGLE)
    t.poly(nr, 'roof_asphalt', SHINGLE)
    t.poly([(x, y, E - .02) for x, y in ((X0 - .1, -4.75), (X0 - .1, 17.25), (XW, 15.45), (XW, -4.75))], 'paint', WHITE)
    t.poly([(x, y, E - .02) for x, y in ((X0 - .1, 17.25), (-12.6, 17.25), (-12.6, 15.45), (XW, 15.45))], 'paint', WHITE)
    t.poly([(X0 - .1, -4.75, E - .02), (XW, -4.75, E - .02), (XW, -4.75, H)], 'paint', WHITE)
    t.poly([(-12.6, 17.25, E - .02), (-12.6, 15.45, H), (-12.6, 15.45, E - .02)], 'paint', WHITE)
    # steps at the south end, going up to the north
    n = 6
    for k in range(n):
        y = -6.3 + k * .3; z = PF * (k + 1) / (n + 1)
        t.box(-22.25, -20.75, y, -4.6, -.36 if k == 0 else PF * k / (n + 1), z, 'wood', DECK, skip='bd' if k else 'd')
    for x in (-22.25, -20.75):
        t.tube((x, -6.2, 0), (x, -6.2, 1.05), .025, n=6, slot='metal', color=DARK)
        t.tube((x, -4.65, PF), (x, -4.65, PF + 1.0), .025, n=6, slot='metal', color=DARK)
        t.tube((x, -6.2, 1.05), (x, -4.65, PF + 1.0), .025, n=6, slot='metal', color=DARK)
    # ---- the two small additions on the north side
    for x0, x1, y1 in ((5.63, 9.99, 17.13), (16.11, 18.83, 17.68)):
        wall(t, (x1, y1), (x0, y1), 2.9, 'clapboard', BLUE, [N((x1 - x0) / 2 - .5, (x1 - x0) / 2 + .5, .02, 2.2, 'door')], lod)
        wall(t, (x0, y1), (x0, 15.15), 2.9, 'clapboard', BLUE, lod=lod)
        wall(t, (x1, 15.15), (x1, y1), 2.9, 'clapboard', BLUE, lod=lod)
        t.box(x0 - .08, x1 + .08, 15.45 if x0 < 8 else 15.18, y1 + .1, 2.9, 3.06, 'metal', '#b9bbb6')
    m.add(t, (0, 0, 0), YAW)
