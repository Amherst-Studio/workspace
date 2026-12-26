"""The stepped condominium row south of Pomeroy Village, South Amherst (toa-15121; the record says 1955).
MEASURED (scan 2015): the outline's turns, the roof (western gable about 9.9 m with a hipped raised part at 11.2 m, eastern gable 9.35 m
with eaves at 6 m, a higher eastern end at 10 m, a flat porch roof at 6.8 m), the large central chimney (11.3 m).
FOUND (MassGIS aerial 2025 only): grey shingle roofs, light walls and trim, the parking court on the north.
MADE UP: every window, door, porch post, rail, lamp, vent pipe and colour of the walls; the two small chimneys are placed by eye. No ground photograph was found."""
import numpy as np, math
import shapely
from shapely.geometry import Polygon, LineString, Point, box as sbox
from mesh import Mesh

NAME = 'south amherst long condominium row'; IDS = ['toa-15121']
SEAT = {'toa-15121': -.17}
YAW = math.radians(-18.97)
SIDING = '#cdc8bb'; TRIM = '#ecebe5'; ROOF = '#817f7b'; GLASS = '#33424e'; DARK = '#34373a'; BRICK = '#8f5a48'
DOORS = ('#5c3a34', '#3b4c5c', '#4d5a48')
RING = [(-24.41, -1.99), (-24.41, -3.34), (-12.8, -3.34), (-12.79, -1.14), (-4.35, -1.14), (-4.35, -.81), (-3.54, -.81), (-3.54, -3.3),
        (-2.15, -3.3), (-2.16, -8.51), (5.07, -8.53), (5.06, -9.78), (9.75, -9.78), (9.75, -8.46), (16.51, -8.47), (16.51, -6.35),
        (22.93, -6.36), (22.94, -5.39), (25.51, -5.39), (25.51, -2.76), (27.83, -2.76), (27.84, 1.79), (22.27, 1.8), (22.27, 2.72),
        (19.29, 2.72), (19.29, 1.91), (16.77, 1.92), (16.77, 5.01), (-1.82, 5.04), (-1.81, 6.44), (-5.21, 6.45), (-5.21, 7.25),
        (-8.28, 7.25), (-8.27, 6.41), (-12.78, 6.41), (-12.77, 8.61), (-24.53, 8.5), (-24.53, 7.34), (-26.61, 7.35), (-26.63, -1.99)]
FOOT = Polygon(RING)
W = -2.52; E1 = 17.12; E2 = 25.5
ROOFS = (((-28, -5, W, 10), [(0, .3, 9.9 - .3 * 2.6), (0, -.4, 9.9 + .4 * 2.6)]),
         ((-28, -5, W, 10), [(0, .47, 11.2 - .47 * 2.9), (0, -.47, 11.2 + .47 * 2.9), (.65, 0, 11.2 + .65 * 22), (-.55, 0, 11.2 - .55 * 18.5)]),
         ((W, -11, E1, 7), [(0, .5, 9.35 + .5 * 1.8), (0, -.5, 9.35 - .5 * 1.8)]),
         ((E1, -8, E2, 4), [(0, .22, 10.0 + .22 * 1.8), (0, -.5, 10.0 - .5 * 1.8)]),
         ((E2, -8, 25.86, -3.08), [(0, .22, 10.0 + .22 * 1.8), (0, -.5, 10.0 - .5 * 1.8)]),
         ((E2, -4, 29, 3), [(0, 0, 6.8)]))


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


def height(R, x, y):
    v = [min(a * x + b * y + c for a, b, c in pl) for (x0, y0, x1, y1), pl in R
         if x0 - .01 <= x <= x1 + .01 and y0 - .01 <= y <= y1 + .01]
    return max(v) if v else 2.6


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
                m.poly(top, 'roof_asphalt', col)
                m.poly([(x, y, z - th) for x, y, z in top][::-1], 'paint', TRIM)


def lamp(f, u, z):
    f.box(u - .05, u + .05, -.05, 0, z - .1, z + .06, 'metal', DARK, skip='b')
    f.box(u - .07, u + .07, -.16, -.05, z - .12, z + .12, 'lit_glass', '#e8ddb8')


def section(x):
    """The roofed cut across the building at x: (south-north, height)."""
    iv = LineString([(x, -20), (x, 20)]).intersection(FOOT)
    out = []
    for g in getattr(iv, 'geoms', [iv]):
        if g.length < .05:
            continue
        ys = [c[1] for c in g.coords]; a, b = min(ys), max(ys)
        t = np.linspace(a, b, int((b - a) / .2) + 2)
        out.append(Polygon([(a, -.4)] + [(y, height(ROOFS, x, y)) for y in t] + [(b, -.4)]).buffer(0))
    return shapely.union_all(out)


def build(b, lod, m, pieces):
    t_ = Mesh('b')
    O = lambda u0, u1, z0, z1, k='win', nx=2, ny=2, c=TRIM: (u0, u1, z0, z1, k, nx, ny, c)
    n = len(RING); door_count = 0
    for i in range(n):
        a, c = np.array(RING[i]), np.array(RING[(i + 1) % n]); d = c - a; L = float(np.hypot(*d))
        if L < .02:
            continue
        inw = np.array([-d[1], d[0]]) / L
        T = lambda u, a=a, d=d, L=L, inw=inw: height(ROOFS, *(a + d * min(max(u, .03), L - .03) / L + inw * .03))
        br = list(np.linspace(0, L, max(2, int(L / (.35 if not lod else 2.0)))))
        br += [(x - a[0]) * L / d[0] + s for x in (W, E1, E2) if abs(d[0]) > .5 and 0 < (x - a[0]) / d[0] < 1 for s in (-.015, .015)]
        opens = []; doors = []
        north = d[0] < -L * .9; south = d[0] > L * .9
        if L >= 2.2:
            k = max(1, int((L - .4) / 2.7)); pitch = L / k
            for j in range(k):
                u = (j + .5) * pitch
                top = min(T(u - .7), T(u + .7), T(u))
                for fl, z in enumerate((.9, 3.65, 6.4)):
                    if z + 1.35 > top - .45:
                        break
                    if fl == 0 and north and (j + i) % 2 == 0 and pitch > 2.0:
                        col = DOORS[door_count % 3]; door_count += 1
                        opens.append(O(u - .5, u + .5, .02, 2.15, 'door', c=col)); doors.append(u)
                    elif fl == 0 and south and (j + i) % 3 == 0 and pitch > 2.4:
                        opens.append(O(u - .9, u + .9, .05, 2.15, 'win', 2, 1))
                    else:
                        hw = .72 if (j + fl + i) % 4 else .55
                        if pitch > 2 * hw + .4:
                            opens.append(O(u - hw, u + hw, z, z + 1.35, 'win', 1 if lod else 2, 1 if lod else 2))

        if a[0] > 27.5 and c[0] > 27.5:                      # the end wall behind the porch: a sliding door on each floor
            opens = [O(L / 2 - .9, L / 2 + .9, z, z + 2.1, 'win', 2, 1) for z in (.04, 3.2)]
        if abs(a[0] - 25.51) < .05 and abs(c[0] - 25.51) < .05:
            opens = []                                       # this wall meets the step in the roof: no windows
        def extra(f, l, doors=doors):
            for u in doors:
                f.box(u - .8, u + .8, -.95, 0, -.4, .02, 'concrete', '#8d8b84', skip='b')
                for x in (u - .72, u + .72):
                    f.box(x - .05, x + .05, -.9, -.8, .02, 2.38, 'paint', TRIM, skip='ud')
                f.box(u - .82, u + .82, -.98, 0, 2.38, 2.52, 'paint', TRIM, skip='b')
                top = [(u - .86, -1.02, 2.52), (u, -1.02, 3.05), (u + .86, -1.02, 2.52)]
                f.poly([top[0], top[2], top[1]], 'paint', SIDING)
                f.poly([top[0], top[1], (u, 0, 3.05), (u - .86, 0, 2.52)], 'roof_asphalt', ROOF)
                f.poly([top[1], top[2], (u + .86, 0, 2.52), (u, 0, 3.05)], 'roof_asphalt', ROOF)
                lamp(f, u + .7, 1.85)
            if not lod and L > 1.5:
                f.box(-.02, .09, -.03, 0, -.4, T(0) - .12, 'paint', TRIM, skip='bud')
        wall(t_, a, c, T, 'clapboard', SIDING, opens, lod, z0=-.4, extra=extra, breaks=br)
    # walls where one roof stands above the next
    for x in (W, E1, E2):
        L_, R_ = section(x - .03), section(x + .03)
        for poly, facing in ((L_.difference(R_), 1), (R_.difference(L_), -1)):
            for p in getattr(poly, 'geoms', [poly]):
                if p.area < .03:
                    continue
                for tr in shapely.constrained_delaunay_triangles(p.simplify(.06 if lod else .005)).geoms:
                    q = [(x, y, z) for y, z in list(shapely.geometry.polygon.orient(tr, 1).exterior.coords)[:3]]
                    t_.poly(q if facing > 0 else q[::-1], 'clapboard', SIDING)
    # the roof, with its overhang, and a board along its edge
    over = FOOT.buffer(.32, join_style=2)
    wide = tuple(((x0, y0, x1, y1), pl) for (x0, y0, x1, y1), pl in ROOFS)
    for g, p in pieces_of(wide):
        g = g.intersection(over)
        for part in getattr(g, 'geoms', [g]):
            if part.geom_type == 'Polygon' and part.area > .05:
                roof(t_, [(part, p)], ROOF)
    for x in (W, E1, E2):                                    # the roof's own edge at each step, over the overhang too
        iv = LineString([(x, -20), (x, 20)]).intersection(over)
        for g in getattr(iv, 'geoms', [iv]):
            ys = [c[1] for c in g.coords]; y0_, y1_ = min(ys), max(ys)
            ts = np.linspace(y0_, y1_, int((y1_ - y0_) / (.25 if not lod else 1.5)) + 2)
            for p0, p1 in zip(ts, ts[1:]):
                for side_ in (-1, 1):                            # -1: the western roof is the higher
                    h0, h1 = height(ROOFS, x + side_ * .03, p0 + .005), height(ROOFS, x + side_ * .03, p1 - .005)
                    o0, o1 = height(ROOFS, x - side_ * .03, p0 + .005), height(ROOFS, x - side_ * .03, p1 - .005)
                    if h0 + h1 <= o0 + o1 + .02:
                        continue
                    x_ = x - side_ * .012
                    q = [(x_, p0, h0 - .08), (x_, p1, h1 - .08), (x_, p1, h1 + .07), (x_, p0, h0 + .07)]
                    t_.poly(q if side_ < 0 else q[::-1], 'paint', TRIM)
    ring = list(shapely.geometry.polygon.orient(over, 1).exterior.coords)
    for a, c in zip(ring, ring[1:]):
        a, c = np.array(a), np.array(c); d = c - a; L = float(np.hypot(*d))
        if L < .05:
            continue
        inw = np.array([-d[1], d[0]]) / L; out = -inw
        cuts = sorted(set([0., L] + list(np.linspace(0, L, max(2, int(L / (.35 if not lod else 3.0))))) +
                          [(x - a[0]) * L / d[0] + s for x in (W, E1, E2) if abs(d[0]) > .5 and 0 < (x - a[0]) / d[0] < 1 for s in (-.015, .015)]))
        for u0, u1 in zip(cuts, cuts[1:]):
            if u1 - u0 < .02:
                continue
            p, q = a + d * u0 / L, a + d * u1 / L
            zp = height(ROOFS, *(p + inw * .35 + d / L * .004)); zq = height(ROOFS, *(q + inw * .35 - d / L * .004))
            # the edge height is the roof plane carried out to the edge
            mid = (p + q) / 2 + inw * .35
            pl = max((pl for dom, pls in ROOFS if dom[0] - .01 <= mid[0] <= dom[2] + .01 for pl in [min(pls, key=lambda s: s[0] * mid[0] + s[1] * mid[1] + s[2])]),
                     key=lambda s: s[0] * mid[0] + s[1] * mid[1] + s[2])
            zp, zq = (pl[0] * v[0] + pl[1] * v[1] + pl[2] for v in (p, q))
            p2, q2 = p + out * .02, q + out * .02
            t_.poly([(p2[0], p2[1], zp - .14), (q2[0], q2[1], zq - .14), (q2[0], q2[1], zq + .07), (p2[0], p2[1], zp + .07)], 'paint', TRIM)
    # ridges, chimneys, vents
    for x0, x1, y, z in ((-12.0, W, 2.6, 9.9), (-22, -18.5, 2.9, 11.2), (W, E1, -1.8, 9.35), (E1, E2, -1.8, 10.0)):
        t_.tube((x0, y, z + .07), (x1, y, z + .07), .07, n=6, slot='roof_asphalt', color='#6d6b68')

    def chimney(x0, x1, y0, y1, z0, z1):
        t_.box(x0, x1, y0, y1, z0, z1, 'clapboard', SIDING, skip='du')
        t_.box(x0 - .1, x1 + .1, y0 - .1, y1 + .1, z1, z1 + .14, 'metal', '#77736c')
        if not lod:
            for x in np.linspace(x0 + .4, x1 - .4, max(1, int((x1 - x0) / 1.0))):
                t_.tube((x, (y0 + y1) / 2, z1 + .14), (x, (y0 + y1) / 2, z1 + .45), .14, n=8, slot='metal', color=DARK)
    # small vent pipes on the roofs
    for x, y in ((-7.0, .6), (11.5, .4), (13.0, -4.0), (-17.0, 4.6)):
        z = height(ROOFS, x, y)
        t_.tube((x, y, z - .1), (x, y, z + .45), .09, n=6, slot='metal', color=DARK)
    chimney(5.55, 8.65, -3.2, -.6, 8.0, 11.2)
    chimney(-9.3, -8.3, 3.2, 4.0, 9.0, 10.5)
    chimney(20.0, 21.0, -1.4, -.7, 9.2, 10.6)
    # the two-storey porch at the east end, under its flat roof
    t_.box(27.84, 29.0, -2.7, 1.75, 3.0, 3.16, 'wood', '#7d6a58', skip='l')
    for y in (-2.62, -.5, 1.67):
        t_.box(28.84, 28.96, y - .06, y + .06, -.4, 6.55, 'paint', TRIM, skip='d')
    for z in (3.16, 0.0):
        t_.box(28.86, 28.94, -2.62, 1.67, z + .92, z + .99, 'paint', TRIM)
        for y in np.arange(-2.45, 1.6, .18 if not lod else 2.5):
            t_.box(28.88, 28.92, y - .02, y + .02, z, z + .92, 'paint', TRIM, skip='ud')
    t_.box(28.8, 29.0, -2.7, 1.75, 6.5, 6.78, 'paint', TRIM)
    m.add(t_, (0, 0, 0), YAW)
