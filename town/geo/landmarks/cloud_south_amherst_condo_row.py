"""A row of eight condominium homes stepping back, south of Pomeroy Village, South Amherst (toa-15269).
MEASURED (scan 2015): each home's place and depth, the gable roofs with their ridges east to west (eaves 5.4 to 5.7 m, ridges 8.25 to
8.65 m), the one-storey part on each north side.
FOUND (MassGIS aerial 2025): brown shingle roofs, light end walls, small white chimneys, dark decks along the north.
INFERRED: two floors; decks on the one-storey north parts.
MADE UP: every window and door, the siding and its colour, the entrance hoods, steps and lamps. No ground photograph of this row was found."""
import numpy as np, math
import shapely
from shapely.geometry import Polygon, box as sbox
from mesh import Mesh

NAME = 'condominium row west street'; IDS = ['toa-15269']
SEAT = {'toa-15269': -.17}
SIDING = '#d8d7d1'; TRIM = '#efede6'; ROOF = '#93786a'; DOORS = ('#6d3b32', '#3f5261', '#56604a', '#6b5a45'); GLASS = '#33424e'
BOARD = TRIM; DARK = '#34373a'; FLAT = '#5d5650'; DECK = '#7d6a58'

# x0, x1, south wall, north wall of the two floors, north wall of the low part, ridge height, eave height
UNITS = ((-23.0, -17.15, -17.7, -5.3, -3.05, 8.65, 5.65), (-17.15, -11.6, -12.75, -1.3, .75, 8.28, 5.45),
         (-11.6, -5.6, -9.6, 2.8, 5.2, 8.65, 5.65), (-5.6, -.05, -6.4, 5.15, 7.2, 8.28, 5.45),
         (-.05, 6.6, -4.33, 8.0, 10.7, 8.62, 5.7), (6.6, 12.05, -2.45, 8.8, 10.9, 8.36, 5.6),
         (12.05, 17.95, -.35, 12.2, 14.3, 8.58, 5.68), (17.95, 23.4, -2.12, 9.2, 11.45, 8.32, 5.6))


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
    f.box(u - .05, u + .05, -.05, 0, z - .1, z + .06, 'metal', DARK, skip='b')
    f.box(u - .07, u + .07, -.16, -.05, z - .12, z + .12, 'lit_glass', '#e8ddb8')


def section(k):
    """The home's cut east to west: (south-north, height)."""
    x0, x1, s, n, nn, rz, ez = UNITS[k]
    main = Polygon([(s, -.4), (n, -.4), (n, ez), ((s + n) / 2, rz), (s, ez)])
    return main.union(sbox(n, -.4, nn, 3.05))


def side(m, x, facing, poly):
    """A side wall in the plane x, seen from the east (facing 1) or the west (-1)."""
    if poly.is_empty:
        return
    for p in getattr(poly, 'geoms', [poly]):
        if p.area < .02:
            continue
        for t in shapely.constrained_delaunay_triangles(p).geoms:
            c = list(shapely.geometry.polygon.orient(t, 1).exterior.coords)[:3]
            q = [(x, y, z) for y, z in c]
            m.poly(q if facing > 0 else q[::-1], 'clapboard', SIDING)


def slab(m, x0, x1, ya, za, yb, zb, col, under=TRIM):
    """A thin roof from (ya, za) to (yb, zb), ya < yb."""
    top = [(x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb)]
    m.poly(top, 'roof_asphalt', col)
    low = [(a, b, c - .14) for a, b, c in top]
    m.poly(low[::-1], 'paint', under)
    for i in range(4):
        j = (i + 1) % 4
        m.poly([low[i], low[j], top[j], top[i]], 'paint', under)


def build(b, lod, m, pieces):
    W = lambda u0, u1, z0, z1, k='win', nx=2, ny=2, c=TRIM: (u0, u1, z0, z1, k, nx, ny, c)
    for k, (x0, x1, s, n, nn, rz, ez) in enumerate(UNITS):
        w = x1 - x0; door = DOORS[(k * 3 + 1) % 4]; flip = k % 2
        M = lambda a, b_: (w - b_, w - a) if flip else (a, b_)
        # south front
        front = [W(*M(.55, 1.55), .02, 2.15, 'door', c=door), W(*M(2.6, w - .5), .85, 2.15, nx=3 if k % 3 else 4),
                 W(*M(.7, 2.0), 3.45, 4.75), W(*M(w - 2.5, w - .7), 3.45, 4.75, nx=2 + (k % 3 == 1))]

        def sx(f, L, k=k, M=M):
            a, b_ = M(.35, 1.75)
            f.box(a, b_, -.75, 0, 2.42, 2.52, 'paint', TRIM)
            f.poly([(a, -.78, 2.53), (b_, -.78, 2.53), (b_, -.0, 2.95), (a, 0, 2.95)], 'roof_asphalt', ROOF)
            for x, sg in ((a, -1), (b_, 1)):
                q = [(x, -.78, 2.53), (x, 0, 2.53), (x, 0, 2.95)]
                f.poly(q if sg > 0 else q[::-1], 'paint', TRIM)
            u, v = M(.45, 1.65)
            f.box(u, v, -.7, 0, -.4, .02, 'concrete', '#8d8b84', skip='b')
            lamp(f, M(1.85, 1.85)[0], 1.85)
        wall(m, (x0, s), (x1, s), ez, 'clapboard', SIDING, front, lod, z0=-.4, extra=sx)
        # north: the low part with a sliding door, the upper wall behind its deck
        L = w
        wall(m, (x1, nn), (x0, nn), 3.05, 'clapboard', SIDING, [W(.6, 2.9, .05, 2.2, 'win', 2, 1), W(3.6, w - .6, .9, 2.1)], lod, z0=-.4)
        wall(m, (x1, n), (x0, n), ez, 'clapboard', SIDING, [W(.8, 2.0, 3.12, 5.0, 'door'), W(w - 2.4, w - .8, 3.7, 4.9)], lod, z0=3.0)
        m.poly([(x0, n, 3.07), (x1, n, 3.07), (x1, nn + .1, 3.07), (x0, nn + .1, 3.07)], 'wood', DECK)
        m.poly([(x0, nn + .1, 2.95), (x1, nn + .1, 2.95), (x1, n, 2.95), (x0, n, 2.95)], 'paint', TRIM)
        wall(m, (x1, nn + .1), (x0, nn + .1), 3.07, 'paint', TRIM, lod=lod, z0=2.95)
        # deck rail
        for a, c in (((x0 + .1, nn + .02), (x1 - .1, nn + .02)),):
            m.box(a[0], c[0], nn - .02, nn + .04, 3.95, 4.02, 'paint', TRIM)
            for u in np.arange(x0 + .12, x1 - .1, .16 if not lod else 1.4):
                m.box(u - .018, u + .018, nn - .008, nn + .028, 3.07, 3.95, 'paint', TRIM, skip='ud')
        for x in (x0 + .09, x1 - .09):
            m.box(x - .03, x + .03, n, nn - .02, 3.95, 4.02, 'paint', TRIM, skip='f')
            m.box(x - .03, x + .03, nn - .05, nn + .01, 3.07, 3.95, 'paint', TRIM, skip='ud')
        # sides: only what stands out from the neighbour
        me = section(k)
        for nb, x, facing in ((k - 1, x0, -1), (k + 1, x1, 1)):
            side(m, x, facing, me.difference(section(nb)) if 0 <= nb < 8 else me)
        if lod == 0:
            if k in (0, 7):
                xw, fc = (x0, -1) if k == 0 else (x1, 1)
                for y in (s + 3.0, n - 4.0):
                    a, c = ((xw, y + 1.0), (xw, y)) if fc < 0 else ((xw, y), (xw, y + 1.0))
                    for z in (1.0, 3.6):
                        d = np.array(c) - a; f = Mesh('s')
                        opening(f, W(0, 1.0, z, z + 1.2), 1)
                        f.box(-.08, 0, -.05, 0, z, z + 1.2, 'paint', TRIM, skip='b'); f.box(1.0, 1.08, -.05, 0, z, z + 1.2, 'paint', TRIM, skip='b')
                        f.box(-.08, 1.08, -.05, 0, z + 1.2, z + 1.28, 'paint', TRIM, skip='b'); f.box(-.08, 1.08, -.07, 0, z - .08, z, 'paint', TRIM, skip='b')
                        m.add(f, (a[0], a[1], 0), math.atan2(d[1], d[0]))
        # roof
        yr = (s + n) / 2; sl = (rz - ez) / (yr - s); o = .35
        slab(m, x0 - .06, x1 + .06, s - o, ez - sl * o + .16, yr, rz + .16, ROOF)
        slab(m, x0 - .06, x1 + .06, yr, rz + .16, n + o, ez - sl * o + .16, ROOF)
        if not lod:
            m.tube((x0 - .03, yr, rz + .17), (x1 + .03, yr, rz + .17), .06, n=6, slot='roof_asphalt', color='#73604f')
            m.box(x0, x1, s - o - .09, s - o, ez - sl * o - .02, ez - sl * o + .1, 'metal', '#dcdad2')
            px = x0 + .12 if flip else x1 - .12
            m.box(px - .045, px + .045, s - .11, s - .02, -.3, ez - sl * o, 'metal', '#dcdad2', skip='ud')
        if k % 2 == 0:
            cx = x1 - .75
            m.box(cx - .32, cx + .32, yr - 1.0, yr - .35, rz - 1.0, rz + .75, 'paint', '#e6e2d8', skip='d')
            m.box(cx - .38, cx + .38, yr - 1.06, yr - .29, rz + .75, rz + .85, 'metal', '#77736c')
        else:
            m.tube((x0 + 1.2, yr + 1.0, rz - .8), (x0 + 1.2, yr + 1.0, rz + .1), .06, n=6, slot='metal', color=DARK)
