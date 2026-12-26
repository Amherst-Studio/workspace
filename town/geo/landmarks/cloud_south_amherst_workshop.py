"""The workshop buildings in a store yard west of West Street, South Amherst (toa-15258).
MEASURED (scan 2015): the tall hall (main gable ridge north to south 12.65 m, cross gable ridge east to west 12.4 m), the lower western
building (two gables about 6.5 m and a north lean-to), the small south-west gable (4.5 m), the ground rising to the east.
FOUND (MassGIS aerial 2025 only): pale metal roofs, a darker middle roof on the west building, a round vent on the hall roof. The round
tank and the yard things stand outside the outline and are left out.
MADE UP: every wall: cladding, colours, doors, windows, gutters, lamps. No photograph of the walls was found."""
import numpy as np, math
import shapely
from shapely.geometry import Polygon, box as sbox
from mesh import Mesh

NAME = 'south amherst workshop'; IDS = ['toa-15258']
SEAT = {'toa-15258': -.96}
YAW = math.radians(-1.6)
HALL = '#b6b2a6'; LOW = '#9d8f7d'; TRIM = '#d9d9d4'; ROOF = '#d3d5d6'; DARKROOF = '#8b8e91'; DOOR = '#6f747a'; GLASS = '#33424e'; DARK = '#34373a'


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


W0 = -17.4
# roofs as (outline, planes): each gable is the lower of its planes z = a*x + b*y + c, the roof the highest gable
HALL_ROOF = (((-3.05, -13.0, 14.05, 11.65), [(.49, 0, 12.65 - .49 * 5.45), (-.49, 0, 12.65 + .49 * 5.45)]),
             ((-3.05, -13.0, 14.05, 11.65), [(0, .68, 12.4 - .68 * 4.75), (0, -.68, 12.4 + .68 * 4.75)]))
LOW_ROOF = (((W0 - .3, -4.95, -10.65, 11.55), [(.6, 0, 6.85 + .6 * 14.25), (-.6, 0, 6.85 - .6 * 14.25)]),
            ((-14.25, -1.95, -2.75, 6.0), [(0, .55, 6.5 - .55 * 2.2), (0, -.55, 6.5 + .55 * 2.2)]),
            ((-10.65, 6.0, -2.75, 11.55), [(0, -.3, 5.9)]))
SHED_ROOF = (((-7.7, -17.1, -2.75, -8.9), [(.65, 0, 4.5 + .65 * 4.55), (-.65, 0, 4.5 - .65 * 4.55)]),
             ((-2.75, -17.1, -1.45, -12.7), [(.65, 0, 4.5 + .65 * 4.55), (-.65, 0, 4.5 - .65 * 4.55)]))


def height(R, x, y):
    v = [min(a * x + b * y + c for a, b, c in pl) for (x0, y0, x1, y1), pl in R
         if x0 - .01 <= x <= x1 + .01 and y0 - .01 <= y <= y1 + .01]
    return max(v) if v else 2.6


def hall(x, y):
    return height(HALL_ROOF, x, y)


def low(x, y):
    return height(LOW_ROOF, x, y)


def shed(x, y):
    return height(SHED_ROOF, x, y)


def half(a, b, c):
    """Where a*x + b*y + c > 0."""
    l = math.hypot(a, b)
    if l < 1e-9:
        return sbox(-90, -90, 90, 90) if c > 0 else Polygon()
    n = np.array([a, b]) / l; o = -c / l * n; t = np.array([-n[1], n[0]])
    return Polygon([o + t * 90, o - t * 90, o - t * 90 + n * 90, o + t * 90 + n * 90])


def pieces_of(R):
    out = []
    for i, (d, pl) in enumerate(R):
        for p in pl:
            g = sbox(*d)
            for q in pl:
                if q != p:
                    g = g.intersection(half(*np.subtract(q, p)))
            for j, (d2, pl2) in enumerate(R):
                if j == i:
                    continue
                hi = sbox(*d2)
                for q in pl2:
                    a, b, c = np.subtract(q, p)
                    if abs(a) + abs(b) + abs(c) < 1e-9 and j > i:
                        c = -1.
                    hi = hi.intersection(half(a, b, c) if abs(a) + abs(b) + abs(c) >= 1e-9 else sbox(-90, -90, 90, 90))
                g = g.difference(hi)
            if g.area > .05:
                out.append((g, p))
    return out


def roof(m, fs, col, th=.12):
    for g, (a, b, c) in fs:
        for part in getattr(g, 'geoms', [g]):
            if part.area < .05:
                continue
            for t in shapely.constrained_delaunay_triangles(part).geoms:
                q = list(shapely.geometry.polygon.orient(t, 1).exterior.coords)[:3]
                top = [(x, y, a * x + b * y + c + .06) for x, y in q]
                m.poly(top, 'metal', col)
                m.poly([(x, y, z - th) for x, y, z in top][::-1], 'paint', TRIM)


def edge(m, a, b, zfun, lod, breaks=()):
    """A white barge board or eaves gutter along the roof edge from a to b (outside on the right)."""
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d); out = np.array([d[1], -d[0]]) / L
    ts = sorted(set([0., 1.] + [float(v) for v in breaks if 0 < v < 1]))
    for t0, t1 in zip(ts, ts[1:]):
        p, q = a + d * t0 + out * .06, a + d * t1 + out * .06
        zp, zq = zfun(*(a + d * t0)), zfun(*(a + d * t1))
        m.poly([(p[0], p[1], zp - .16), (q[0], q[1], zq - .16), (q[0], q[1], zq + .08), (p[0], p[1], zp + .08)], 'paint', TRIM)
        pi, qi = p - out * .07, q - out * .07
        m.poly([(p[0], p[1], zp + .08), (q[0], q[1], zq + .08), (qi[0], qi[1], zq + .07), (pi[0], pi[1], zp + .07)], 'paint', TRIM)


def side(m, a, b, zfun, col, opens, lod, z0=-.5, ribs=True, extra=None):
    a_, b_ = np.array(a, float), np.array(b, float); d = b_ - a_; L = float(np.hypot(*d))
    T = lambda u: zfun(*(a_ + d * u / L))
    br = list(np.linspace(0, L, max(2, int(L / .35))))

    def more(f, l):
        if ribs and not lod:                                  # standing seams of the sheet cladding
            u = .45
            while u < L - .2:
                top = T(u) - .2
                gaps = sorted((o[2] - .16, o[3] + .16) for o in opens if o[0] - .16 < u < o[1] + .16)
                z = z0
                for h0, h1 in gaps + [(top, top)]:
                    if min(h0, top) - z > .05:
                        f.box(u - .02, u + .02, -.035, 0, z, min(h0, top), 'metal', col, skip='bud')
                    z = max(z, h1)
                u += .9
        if extra:
            extra(f, l)
    wall(m, a, b, T, 'metal' if ribs else 'board_batten', col, opens, lod, z0=z0, extra=more, breaks=br)


def lamp(f, u, z):
    f.box(u - .04, u + .04, -.07, 0, z - .02, z + .03, 'metal', DARK, skip='b')
    f.box(u - .14, u + .14, -.3, -.07, z - .08, z + .08, 'metal', DARK)
    f.box(u - .1, u + .1, -.27, -.1, z - .1, z - .08, 'lit_glass', '#e8ddb8')


def big_door(f, u0, u1, z0, z1, lod):
    """A sliding door on a track, standing proud of the cladding."""
    f.box(u0, u1, -.09, -.02, z0, z1, 'metal', DOOR, skip='b')
    if not lod:
        for k in range(1, int((u1 - u0) / .3)):
            u = u0 + k * .3
            f.box(u - .012, u + .012, -.105, -.09, z0 + .08, z1 - .08, 'metal', '#62676d', skip='b')
        for z in (z0, z1 - .08):
            f.box(u0, u1, -.11, -.09, z, z + .08, 'metal', '#565b61', skip='b')
        f.box((u0 + u1) / 2 - .02, (u0 + u1) / 2 + .02, -.112, -.09, z0 + .08, z1 - .08, 'metal', '#4c5156', skip='bud')
        f.box((u0 + u1) / 2 + .12, (u0 + u1) / 2 + .16, -.15, -.09, z0 + 1.0, z0 + 1.3, 'metal', DARK, skip='b')
    f.box(u0 - .6, u1 + .6, -.16, -.02, z1 + .02, z1 + .14, 'metal', DARK, skip='b')


def build(b, lod, m, pieces):
    t = Mesh('b')
    O = lambda u0, u1, z0, z1, k='win', nx=2, ny=2: (u0, u1, z0, z1, k, nx, ny, TRIM)
    D = lambda u, z: (u, u + 1.0, z, z + 2.15, 'door', 1, 1, DOOR)
    X0, X1, Y0, Y1 = -2.75, 13.75, -12.65, 11.3
    # ---- the hall
    def south(f, l):
        big_door(f, 7.0, 11.6, .55, 5.0, lod)
        lamp(f, 4.4, 3.9); lamp(f, 12.9, 3.9)
        for u in (.06, l - .06):
            f.box(u - .07, u + .07, -.07, 0, -.45, 8.55, 'paint', TRIM, skip='b')
    side(t, (X0, Y0), (X1, Y0), hall, HALL, [D(4.0, .5), O(2.0, 3.0, 1.7, 2.8), O(5.8, 6.9, 7.0, 8.0), O(10.6, 11.7, 7.0, 8.0)], lod, extra=south)

    def east(f, l):
        for u in (.06, l - .06):
            f.box(u - .07, u + .07, -.07, 0, 0, 8.3, 'paint', TRIM, skip='b')
        for u in (8.0, 14.0):
            f.box(u - .05, u + .05, -.12, -.02, 1.2, 8.6, 'metal', TRIM, skip='b')
        f.box(3.0, 3.7, -.2, 0, 2.4, 3.3, 'metal', '#8e9396', skip='b')
    side(t, (X1, Y0), (X1, Y1), hall, HALL, [O(u, u + 1.2, 3.2, 4.3) for u in (5.5, 11.0, 18.0)] + [D(20.8, 1.55)], lod, extra=east)

    def north(f, l):
        big_door(f, 4.0, 8.6, 0.0, 4.6, lod)
        lamp(f, 9.4, 3.3)
        for u in (.06, l - .06):
            f.box(u - .07, u + .07, -.07, 0, -.45, 8.4, 'paint', TRIM, skip='b')
    side(t, (X1, Y1), (X0, Y1), hall, HALL, [D(10.6, 0.0), O(12.6, 13.8, 1.3, 2.4), O(5.4, 6.6, 6.6, 7.6), O(9.9, 11.1, 6.6, 7.6)], lod, extra=north)
    side(t, (X0, Y1), (X0, -1.66), hall, HALL, [O(3.0, 4.0, 6.6, 7.6)], lod, z0=2.4)
    side(t, (X0, -1.66), (X0, Y0), hall, HALL, [O(3.0, 4.0, 6.6, 7.6), D(5.8, -.1)], lod)
    roof(t, pieces_of(HALL_ROOF), ROOF)
    hz = lambda x, y: hall(x, y)
    for a, b_ in (((X0 - .24, Y0 - .29), (X1 + .24, Y0 - .29)), ((X1 + .24, Y0 - .29), (X1 + .24, Y1 + .29)),
                  ((X1 + .24, Y1 + .29), (X0 - .24, Y1 + .29)), ((X0 - .24, Y1 + .29), (X0 - .24, Y0 - .29))):
        L = math.hypot(b_[0] - a[0], b_[1] - a[1])
        edge(t, a, b_, hz, lod, np.linspace(0, 1, max(2, int(L / (.3 if not lod else 2.0)))))
    t.tube((5.45, Y0 - .35, 12.72), (5.45, Y1 + .35, 12.72), .09, n=6, slot='metal', color=ROOF)
    t.tube((7.0, -2.0, hall(7.0, -2.0) - .3), (7.0, -2.0, 13.3), .38, n=10, slot='metal', color='#b9bdc0')
    t.tube((7.0, -2.0, 13.3), (7.0, -2.0, 13.55), .55, n=10, slot='metal', color='#a5a9ac')
    # ---- the lower western building
    w0 = -17.4
    side(t, (w0, -4.68), (-10.77, -4.68), low, LOW, [D(1.2, -.3), O(3.6, 4.8, .9, 2.0)], lod, ribs=False)
    side(t, (-10.77, -4.68), (-10.77, -1.66), low, LOW, [O(.9, 2.1, .9, 2.0)], lod, ribs=False)
    side(t, (-10.77, -1.66), (X0, -1.66), low, LOW, [D(.8, -.3), (2.8, 6.2, -.3, 2.9, 'door', 1, 1, DOOR), O(6.7, 7.6, 1.0, 2.1)], lod, ribs=False,
         extra=lambda f, l: lamp(f, 2.3, 2.7))
    side(t, (X0, Y1), (w0, Y1), low, LOW, [O(2.0, 3.0, .9, 1.8), O(7.0, 8.0, .9, 1.8), D(10.6, -.2)], lod, ribs=False)
    side(t, (w0, Y1), (w0, -4.68), low, LOW, [O(2.0, 3.2, 1.0, 2.2), O(6.5, 7.7, 1.0, 2.2), D(9.5, -.3), O(12.6, 13.8, 1.0, 2.2)], lod, ribs=False)
    for g, p in pieces_of(LOW_ROOF):
        roof(t, [(g, p)], ROOF if p[1] == 0 else DARKROOF)
    for a, b2 in (((w0 - .24, -4.89), (-10.65, -4.89)), ((w0 - .24, 11.49), (w0 - .24, -4.89)), ((X0, 11.49), (w0 - .24, 11.49))):
        L = math.hypot(b2[0] - a[0], b2[1] - a[1])
        edge(t, a, b2, low, lod, np.linspace(0, 1, max(2, int(L / (.3 if not lod else 1.0)))))
    edge(t, (-10.65, -4.89), (-10.65, -1.9), low, lod)
    edge(t, (-10.6, -1.9), (X0, -1.9), low, lod)
    for x, y in ((-6.5, 4.5), (-9.0, 3.8)):
        t.tube((x, y, low(x, y) - .2), (x, y, low(x, y) + .5), .09, n=6, slot='metal', color=DARK)
    # the gable ends and steps standing above the north lean-to
    side(t, (-10.66, 6.02), (-10.66, 11.3), low, LOW, [], lod, z0=2.4, ribs=False)
    side(t, (X0, 5.99), (-10.66, 5.99), low, LOW, [], lod, z0=3.9, ribs=False)
    # ---- the small south-west gable
    side(t, (-7.43, -16.86), (-1.7, -16.86), shed, LOW, [(1.2, 3.8, -.15, 2.4, 'door', 1, 1, DOOR)], lod, ribs=False)
    side(t, (-7.43, -9.11), (-7.43, -16.86), shed, LOW, [O(2.0, 3.0, .9, 1.9), D(5.2, -.2)], lod, ribs=False)
    side(t, (-1.7, -16.86), (-1.7, -12.83), shed, LOW, [O(1.4, 2.4, .9, 1.8)], lod, ribs=False)
    side(t, (-1.7, -12.83), (X0, -12.83), shed, LOW, [], lod, ribs=False)
    side(t, (X0, -9.11), (-7.43, -9.11), shed, LOW, [], lod, ribs=False)
    roof(t, pieces_of(SHED_ROOF), ROOF)
    edge(t, (-7.64, -17.04), (-1.5, -17.04), shed, lod, (.4715,))
    edge(t, (-7.64, -8.9), (-7.64, -17.04), shed, lod)
    edge(t, (-1.5, -17.04), (-1.5, -12.83), shed, lod)
    m.add(t, (0, 0, 0), YAW)
