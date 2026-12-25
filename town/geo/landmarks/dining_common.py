"""Shared tools for the UMass dining commons (dining.py). No ids of its own.
Massing is a set of roof zones (polygon, height) measured from the 2015 public lidar; walls are built only where a zone
stands above its neighbour, so there are no hidden or doubled walls. Wall work is done in wall coordinates:
x from left to right seen from outside, -y outward, z up; d = distance out from the wall (negative = into it)."""
import math
import shapely
from shapely.geometry import Polygon, Point
from shapely.geometry.polygon import orient
from mesh import Mesh
from letters import sign

BOT = -1.2
CONC = '#b5afa2'; CONC2 = '#a8a295'; CONCD = '#8a857a'; SOFFIT = '#6f6a62'
BRICK = '#8b4b3a'; BRICK2 = '#80442f'; BRICK3 = '#955541'; BRICKD = '#6d392c'
GLASS = '#2c414e'; GLASS2 = '#38525f'; GLASS3 = '#476270'
ALU = '#b7bbbd'; ALUD = '#767c80'; DARK = '#3b3f43'; DOOR = '#4b545a'; METAL = '#9aa0a3'


GROUND = [lambda x, y: 0.]


def set_ground(fn, ring):
    """fn(x, y) = ground in model z. The foundation is carried below the lowest ground round the ring."""
    global BOT
    GROUND[0] = fn
    pts = [(a[0] + (b[0] - a[0]) * t / 8, a[1] + (b[1] - a[1]) * t / 8) for a, b in zip(ring, ring[1:] + ring[:1]) for t in range(8)]
    BOT = min(-1.2, math.floor(min(fn(*p) for p in pts) - 1.0))


class Face:
    """One flat wall from p0 to p1, outside on the right of travel."""
    def __init__(s, p0, p1, pieces, lod):
        s.p0, s.p1 = p0, p1
        s.L = math.dist(p0, p1)
        s.t = ((p1[0] - p0[0]) / s.L, (p1[1] - p0[1]) / s.L)
        s.n = (s.t[1], -s.t[0])
        s.yaw = math.atan2(s.t[1], s.t[0])
        s.m = Mesh()
        s.pieces, s.lod = pieces, lod

    def world(s, x, d=0.):
        return (s.p0[0] + s.t[0] * x + s.n[0] * d, s.p0[1] + s.t[1] * x + s.n[1] * d)

    def local(s, p):
        """(x along the wall, distance in front of it) of a ground point."""
        v = (p[0] - s.p0[0], p[1] - s.p0[1])
        return v[0] * s.t[0] + v[1] * s.t[1], v[0] * s.n[0] + v[1] * s.n[1]

    def g(s, x, d=.4):
        """Ground height (model z) d metres in front of the wall at x."""
        return GROUND[0](*s.world(x, d))

    def gmax(s, a, b, d=.3):
        return max(s.g(a + (b - a) * t / 4, d) for t in range(5))

    def gmin(s, a, b, d=.3):
        return min(s.g(a + (b - a) * t / 4, d) for t in range(5))

    def piece(s, name, x, z, d=0., sx=1., sz=1.):
        if not s.lod:
            p = s.world(x, d)
            s.pieces.append((name, p[0], p[1], z, s.yaw, sx, sz))

    def q(s, x0, x1, z0, z1, d, color, slot='concrete'):
        if x1 - x0 > .002 and z1 - z0 > .002:
            s.m.poly([(x0, -d, z0), (x1, -d, z0), (x1, -d, z1), (x0, -d, z1)], slot, color)

    def box(s, x0, x1, d0, d1, z0, z1, color, slot='concrete', skip='b'):
        if x1 - x0 > .002 and z1 - z0 > .002:
            s.m.box(x0, x1, -d1, -d0, z0, z1, slot, color, skip + 'd' if z0 <= BOT else skip)

    def wall(s, x0, x1, z0, z1, color, slot='brick', ops=(), sill=CONC, soffit=SOFFIT, d=0.):
        """Wall panel x0..x1 with real openings. ops = O(...) tuples lying inside it."""
        if x1 - x0 < .002 or z1 - z0 < .002:
            return
        if s.lod:
            s.q(x0, x1, z0, z1, d, color, slot)
            for a, b, za, zb, *r in ops:
                s.q(a, b, za, zb, d + .04, r[3], 'glass')
            return
        zs = sorted({z0, z1, *[o[2] for o in ops], *[o[3] for o in ops]})
        for za, zb in zip(zs, zs[1:]):
            x = x0
            for o in sorted(o for o in ops if o[2] < zb - 1e-6 and o[3] > za + 1e-6):
                s.q(x, o[0], za, zb, d, color, slot)
                x = o[1]
            s.q(x, x1, za, zb, d, color, slot)
        f = s.m
        for a, b, za, zb, deep, nx, nz, glass, frame in ops:
            y, yb = -d, -d + deep
            if za > z0 + .02:
                f.poly([(a, y, za), (b, y, za), (b, yb, za), (a, yb, za)], 'concrete', sill)
            if zb < z1 - .02:
                f.poly([(a, yb, zb), (b, yb, zb), (b, y, zb), (a, y, zb)], 'concrete', soffit)
            f.poly([(a, yb, za), (a, yb, zb), (a, y, zb), (a, y, za)], slot, color)
            f.poly([(b, y, za), (b, y, zb), (b, yb, zb), (b, yb, za)], slot, color)
            s.q(a, b, za, zb, d - deep, glass, 'glass')
            for i in range(1, nx):
                x = a + (b - a) * i / nx
                s.box(x - .035, x + .035, d - deep, d - deep + .09, za, zb, frame, 'metal', 'bud')
            for z in nz:
                s.box(a, b, d - deep, d - deep + .06, z - .04, z + .04, frame, 'metal', 'blr')
            if za > z0 + .02:
                s.box(a - .06, b + .06, d, d + .07, za - .09, za, sill)

    def done(s, m):
        m.add(s.m, at=(s.p0[0], s.p0[1], 0), yaw=s.yaw)


def O(x0, x1, z0, z1, depth=.25, nx=1, nz=(), glass=GLASS, frame=ALU):
    return (x0, x1, z0, z1, depth, nx, nz, glass, frame)


# ------------------------------------------------------------------ massing
def clean(g):
    g = shapely.set_precision(g, .01)
    return [orient(p, 1.) for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon' and p.area > 1.5]


def massing(m, pieces, lod, zones, facade, step=None, roofcol=('#7d7b76', 'roof_membrane')):
    """zones: list of (name, shapely polygon, roof height). facade(f, zone name, z0, z1, on_ground) draws each wall."""
    verts = [c for _, p, _ in zones for r in [p.exterior, *p.interiors] for c in r.coords[:-1]]

    def height_at(pt, me):
        for k, (_, p, h) in enumerate(zones):
            if k != me and p.contains(Point(pt)):
                return h
        return None

    for k, (name, poly, h) in enumerate(zones):
        for t in shapely.constrained_delaunay_triangles(poly).geoms:
            c = list(orient(t, 1.).exterior.coords)[:3]
            m.poly([(x, y, h) for x, y in c], roofcol[1], roofcol[0])
        for ring in [poly.exterior, *poly.interiors]:
            C = list(ring.coords)[:-1]
            segs = []
            for i, a in enumerate(C):
                b = C[(i + 1) % len(C)]
                d = (b[0] - a[0], b[1] - a[1])
                L = math.hypot(*d)
                if L < .02:
                    continue
                cuts = {0., 1.}
                for v in verts:
                    u = ((v[0] - a[0]) * d[0] + (v[1] - a[1]) * d[1]) / L ** 2
                    if .001 < u < .999 and abs((v[0] - a[0]) * d[1] - (v[1] - a[1]) * d[0]) / L < .03:
                        cuts.add(u)
                cuts = sorted(cuts)
                for u0, u1 in zip(cuts, cuts[1:]):
                    p0 = (a[0] + d[0] * u0, a[1] + d[1] * u0)
                    p1 = (a[0] + d[0] * u1, a[1] + d[1] * u1)
                    n = (d[1] / L, -d[0] / L)
                    nb = height_at(((p0[0] + p1[0]) / 2 + n[0] * .06, (p0[1] + p1[1]) / 2 + n[1] * .06), k)
                    # merge with the previous run if it is straight on and at the same level
                    if segs:
                        q0, q1, qn = segs[-1]
                        e = (q1[0] - q0[0], q1[1] - q0[1])
                        if qn == nb and math.dist(q1, p0) < .02 and abs(e[0] * n[0] + e[1] * n[1]) / math.hypot(*e) < .004:
                            segs[-1] = (q0, p1, qn)
                            continue
                    segs.append((p0, p1, nb))
            for p0, p1, nb in segs:
                z0 = BOT if nb is None else nb
                if h - z0 < .05 or math.dist(p0, p1) < .05:
                    continue
                f = Face(p0, p1, pieces, lod)
                facade(f, name, z0, h, nb is None)
                f.done(m)


def offset(P, d):
    """Mitred offset of a counter-clockwise ring; d > 0 goes outward."""
    out = []
    n = len(P)
    for i in range(n):
        a, b, c = P[i - 1], P[i], P[(i + 1) % n]

        def nl(p, r):
            L = math.dist(p, r)
            return ((r[1] - p[1]) / L, -(r[0] - p[0]) / L)
        u, v = nl(a, b), nl(b, c)
        k = max(.35, 1 + u[0] * v[0] + u[1] * v[1])
        out.append((b[0] + (u[0] + v[0]) * d / k, b[1] + (u[1] + v[1]) * d / k))
    return out


def band(m, P, z0, z1, out, inn, color, slot='concrete', top=None, soffit=SOFFIT, roofz=None, lod=0):
    """Slab edge or parapet round a ccw ring: face at `out` beyond the ring, top back to `inn` inside it."""
    O_ = offset(P, out)
    I = offset(P, -inn)
    n = len(P)
    for i in range(n):
        j = (i + 1) % n
        m.poly([(*O_[i], z0), (*O_[j], z0), (*O_[j], z1), (*O_[i], z1)], slot, color)
        m.poly([(*O_[i], z1), (*O_[j], z1), (*I[j], z1), (*I[i], z1)], slot, top or color)
        if not lod:
            if out > .02 and soffit:
                m.poly([(*P[i], z0), (*P[j], z0), (*O_[j], z0), (*O_[i], z0)], slot, soffit)
            if roofz is not None and z1 > roofz + .02:
                m.poly([(*I[j], roofz), (*I[i], roofz), (*I[i], z1), (*I[j], z1)], slot, color)


# ------------------------------------------------------------------ things by the door
def doors(f, x, z, n=2, d=0., w=1.05, glazed=True):
    """n door leaves centred on x, standing just proud of depth d."""
    W = n * w
    f.q(x - W / 2 - .1, x + W / 2 + .1, z, z + 2.55, d + .012, ALUD, 'metal')
    for i in range(n):
        a = x - W / 2 + i * w
        f.q(a + .05, a + w - .05, z + .05, z + 2.12, d + .024, DOOR, 'metal')
        if not f.lod:
            if glazed:
                f.q(a + .14, a + w - .14, z + .35, z + 2.0, d + .036, GLASS3, 'glass')
            h = a + w - .17 if i % 2 == 0 else a + .12
            f.box(h, h + .05, d + .03, d + .1, z + .9, z + 1.35, ALU, 'metal')
    f.q(x - W / 2, x + W / 2, z + 2.2, z + 2.48, d + .024, GLASS2, 'glass')


def apron(f, x, width, e, out, run=.32):
    """Landing at threshold height e out to `out`, then steps down to whatever ground lies beyond it."""
    f.box(x - width / 2, x + width / 2, 0, out, BOT, e, CONC2)
    if f.lod:
        return
    drop = e - f.g(x, out + .6)
    n = max(0, min(18, math.ceil(drop / .17) - 1))
    for i in range(n):
        f.box(x - width / 2 + .004 * i, x + width / 2 - .004 * i, out + i * run, out + (i + 1) * run, BOT,
              e - (i + 1) * drop / (n + 1), CONC2)
    if n > 2:
        end = out + n * run
        for rx in (x - width / 2 + .25, x, x + width / 2 - .25):
            f.m.tube((rx, -out + .2, e + .9), (rx, -end, e - drop + .95), .03, n=6, slot='metal', color=DARK)
            f.m.tube((rx, -out + .2, e), (rx, -out + .2, e + .92), .028, n=6, slot='metal', color=DARK, caps=False)
            f.m.tube((rx, -end, e - drop - .1), (rx, -end, e - drop + .95), .028, n=6, slot='metal', color=DARK, caps=False)


def letters(f, text, x, z, h, d, color='#f1eee4', depth=.05):
    sign(f.m, text, x, -d, z, h, 0, depth, 'paint', color, 'sans', f.lod)


def louvre(f, a, b, z0, z1, d=0.):
    f.q(a, b, z0, z1, d + .02, DARK, 'metal_panel')
    if f.lod:
        return
    f.box(a - .08, b + .08, d, d + .09, z1, z1 + .09, ALUD, 'metal')
    z = z0 + .12
    while z < z1 - .1:
        f.box(a + .06, b - .06, d + .02, d + .08, z, z + .07, METAL, 'metal', 'blr')
        z += .26


def pipe(f, x, z0, z1, d=.0, r=.07):
    if f.lod:
        return
    f.m.tube((x, -d - .12, z0), (x, -d - .12, z1), r, n=6, slot='metal', color=DARK, caps=False)
    f.box(x - .18, x + .18, d, d + .28, z1 - .05, z1 + .28, DARK, 'metal')


def lamp(f, x, z=2.35, d=0.):
    f.piece('sconce', x, z, d, 1.6, 1.6)


def dock(f, x0, x1, d=0.):
    """Loading dock 1.1 m above the service yard: two roll-up doors, platform with bumpers, a roof, steps, clutter."""
    w = x1 - x0
    zg = f.g((x0 + x1) / 2, 2.0)
    z_dock = f.gmax(x0, x1, 2.0) + 1.1
    for x in (x0 + w * .27, x0 + w * .73):
        f.piece('dock_door', x, z_dock, d, min(1., w * .4 / 3.), 1.)
    f.box(x0, x1, d, d + 2.2, BOT, z_dock - .02, CONCD)
    if f.lod:
        return
    f.box(x0 - .2, x1 + .2, d, d + 2.5, z_dock + 3.3, z_dock + 3.55, ALUD, 'metal')
    for x in (x0 + .1, x1 - .1):
        f.m.tube((x, -d - 2.3, z_dock + 3.5), (x, -d - .03, z_dock + 4.3), .035, n=5, slot='metal', color=DARK, caps=False)
    x = x0 + .35
    while x < x1 - .5:
        f.box(x, x + .3, d + 2.2, d + 2.32, z_dock - .45, z_dock - .08, DARK, 'metal')
        x += 1.6
    f.box(x0 + .05, x0 + .2, d + 2.2, d + 2.3, BOT, z_dock, '#b0913a', 'metal')
    f.box(x1 - .2, x1 - .05, d + 2.2, d + 2.3, BOT, z_dock, '#b0913a', 'metal')
    steps_x = x1 + .7
    for i in range(6):
        f.box(steps_x - .65, steps_x + .65, d + .02 + i * .34, d + .36 + i * .34, BOT, z_dock - i * .18, CONC2)
    # yard: a lidded dumpster, pallets and a bollard or two
    dx = x0 - 2.0
    if dx > 1.3:
        g = f.gmin(dx - 1.1, dx + 1.1, 1.0)
        f.box(dx - 1.1, dx + 1.1, .5, 1.8, g, g + 1.35, '#3f5a49', 'metal_panel', 'bd')
        f.box(dx - 1.16, dx + 1.16, .44, 1.86, g + 1.35, g + 1.46, '#2f3d35', 'metal', 'd')
    for k in range(4):
        f.box(x1 - 2.2, x1 - 1.0, .3, 1.5, z_dock + .16 * k, z_dock + .16 * k + .1, '#8d7354', 'wood', '')
    for bx in (x0 - .5, x1 + 1.6):
        if .3 < bx < f.L - .3:
            f.m.tube((bx, -2.9, zg - .2), (bx, -2.9, zg + 1.0), .11, n=8, slot='metal', color='#b0913a')


def bench(f, x, d):
    g = f.g(x, d)
    for dz, dd, hh in ((.42, 0, .07), (.75, -.24, .22)):
        f.box(x - .9, x + .9, d + dd - .2 * (dz < .5), d + dd + .2 * (dz < .5) + .06, g + dz, g + dz + hh, '#7d5f43', 'wood', '')
    for s in (-.75, .75):
        f.box(x + s - .05, x + s + .05, d - .22, d + .2, g - .1, g + .42, DARK, 'metal')


def planter(f, x, d, w=1.6):
    g = f.g(x, d)
    f.box(x - w / 2, x + w / 2, d - .45, d + .45, g - .3, g + .55, CONC2, 'concrete', 'd')
    for k, (dx, r, h) in enumerate(((-.45, .34, .55), (.05, .42, .75), (.5, .3, .45))):
        f.m.lathe([(r * .7, g + .53), (r, g + .55 + h * .45), (0, g + .55 + h)], 7, (x + dx * w / 1.6, -d), 'paint',
                  ('#4d6136', '#5a6b3a', '#45572f')[k], False)


def bollard(f, x, d):
    g = f.g(x, d)
    f.m.tube((x, -d, g - .2), (x, -d, g + .9), .09, n=8, slot='metal', color='#55595c')


def eave(m, outline, out, z0, z1, roofz, color, lod=0, beams=0., beam_color=CONCD, top='#b9b5aa'):
    """A deep roof edge built from polygons (no mitres to fold over): soffit, fascia, parapet top and inner face."""
    big = outline.buffer(out + 1.4, join_style='mitre', mitre_limit=3).buffer(-1.4, join_style='mitre', mitre_limit=3).simplify(.3)
    inner = outline.buffer(-.3, join_style='mitre').simplify(.15)

    def flat(g, z, slot, col, down=False):
        for p in clean(g):
            for t in shapely.constrained_delaunay_triangles(p).geoms:
                c = list(orient(t, 1.).exterior.coords)[:3]
                m.poly([(x, y, z) for x, y in (c[::-1] if down else c)], slot, col)
    flat(big.difference(inner), z1, 'concrete', top)
    flat(big.difference(outline.buffer(-.02)), z0, 'concrete', SOFFIT, True)
    for p in clean(big):
        C = list(orient(p, 1.).exterior.coords)[:-1]
        for i, a in enumerate(C):
            b = C[(i + 1) % len(C)]
            m.poly([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], 'concrete', color)
            L = math.dist(a, b)
            if beams and not lod and L > beams:
                t = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
                yaw = math.atan2(t[1], t[0])
                n = int(L / beams)
                for k in range(n):
                    s = (L - (n - 1) * beams) / 2 + k * beams
                    bm = Mesh()
                    bm.box(-.14, .14, .12, out + .25, -.34 - (i % 3) * .008, -.005 - (i % 2) * .006, 'concrete', beam_color, 'u')
                    m.add(bm, (a[0] + t[0] * s, a[1] + t[1] * s, z0), yaw)
    if not lod:
        for p in clean(inner):
            C = list(orient(p, 1.).exterior.coords)[:-1]
            for i, a in enumerate(C):
                b = C[(i + 1) % len(C)]
                m.poly([(*b, roofz), (*a, roofz), (*a, z1), (*b, z1)], 'concrete', color)


def roof_patch(m, x, y, w, d, z, yaw, color, lift=.012, slot='roof_membrane'):
    t = Mesh()
    t.poly([(-w / 2, -d / 2, lift), (w / 2, -d / 2, lift), (w / 2, d / 2, lift), (-w / 2, d / 2, lift)], slot, color)
    m.add(t, (x, y, z), yaw)


def duct(m, x, y, z, length, yaw, w=.8):
    t = Mesh()
    t.box(-length / 2, length / 2, -w / 2, w / 2, .3, .3 + w * .7, 'metal', '#9a9fa2', '')
    for k in range(int(length / 1.6) + 1):
        u = -length / 2 + .2 + k * 1.6
        if u < length / 2 - .1:
            t.box(u - .04, u + .04, -w / 2 - .04, w / 2 + .04, .26, .34 + w * .7, 'metal', '#7d8285', '')
            t.box(u - .06, u + .06, -w / 2 + .1, w / 2 - .1, 0, .26, 'metal', DARK, 'ud')
    m.add(t, (x, y, z), yaw)


def skylight(m, x, y, z, w, d, yaw, lod=0):
    """A ridged glass monitor on a kerb."""
    t = Mesh()
    t.box(-w / 2, w / 2, -d / 2, d / 2, 0, .35, 'metal', ALUD, 'du')
    r = .35 + min(1.0, d * .28)
    a, b, c, e = (-w / 2, -d / 2, .35), (w / 2, -d / 2, .35), (w / 2, d / 2, .35), (-w / 2, d / 2, .35)
    p, q = (-w / 2 + d * .3, 0, r), (w / 2 - d * .3, 0, r)
    t.poly([a, b, q, p], 'glass', '#56707c')
    t.poly([c, e, p, q], 'glass', '#56707c')
    t.poly([b, c, q], 'glass', '#4a626e')
    t.poly([e, a, p], 'glass', '#4a626e')
    if not lod:
        n = max(2, int((w - d * .6) / 1.2))
        for k in range(n + 1):
            u = -w / 2 + d * .3 + (w - d * .6) * k / n
            for s in (-1, 1):
                t.tube((u, s * d / 2, .37), (u, 0, r + .02), .035, n=4, slot='metal', color=ALU, caps=False)
        t.tube((p[0], 0, r + .02), (q[0], 0, r + .02), .06, n=5, slot='metal', color=ALU)
    m.add(t, (x, y, z), yaw)


def plant(m, pieces, lod, items):
    """Roof units: (kit name, x, y, z, yaw, sx, sz, (w, d, h) box for the far view and the mesh curb)."""
    for name, x, y, z, yaw, s, size in items:
        w, d, h = size
        if not lod:
            pieces.append((name, x, y, z, yaw, s, s))
        c, sn = math.cos(yaw), math.sin(yaw)
        t = Mesh()
        # a low screen base in the mesh so the roof reads from the towers beyond the piece range
        t.box(-w * s / 2 + .2, w * s / 2 - .2, -d * s / 2 + .2, d * s / 2 - .2, 0, h * s * .7, 'metal_panel', '#8f9496', 'd')
        m.add(t, (x, y, z), yaw)
