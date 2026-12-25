"""Shared dressing for big flat-faced buildings: entrance bay and stair tower masses, a service block and downpipes at
the back, and roof plant grouped the way real buildings carry it. Used by styles/campus_brick, school and retail."""
import math
import numpy as np
import terrain
from shapely.geometry import Polygon, Point, box as sbox
from shapely import affinity, contains_xy
from mesh import Mesh


def rect_in(poly, ang, maxw, maxd, step=1.0):
    """Biggest rectangle (sides capped) at angle `ang` (radians) inside poly -> (ring, polygon) or None"""
    q = affinity.rotate(poly, -ang, origin=(0, 0), use_radians=True)
    if q.is_empty:
        return None
    x0, y0, x1, y1 = q.bounds
    X, Y = np.meshgrid(np.arange(x0, x1, step), np.arange(y0, y1, step))
    if not X.size:
        return None
    g = contains_xy(q, X, Y)
    best, h = None, np.zeros(g.shape[1], int)
    for j in range(g.shape[0]):
        h = np.where(g[j], h + 1, 0)
        st = []
        for i, v in enumerate(list(h) + [0]):
            s = i
            while st and st[-1][1] >= v:
                s, hh = st.pop()
                w, d = min((i - s - 1) * step, maxw), min((hh - 1) * step, maxd)
                if w > 0 and d > 0 and (not best or w * d > best[0]):
                    best = (w * d, x0 + s * step, y0 + (j - hh + 1) * step, w, d)
            st.append((s, v))
    if not best:
        return None
    _, a, c, w, d = best
    r = affinity.rotate(sbox(a, c, a + w, c + d), ang, origin=(0, 0), use_radians=True)
    ring = [(round(x, 3), round(y, 3)) for x, y in r.exterior.coords[:-1]]
    if not r.exterior.is_ccw:
        ring.reverse()
    return ring, r


def walls_facing(b, want, least=8.0, cos=.7):
    """Ring edges looking along `want`, best (long and foremost) first: (start, direction, normal, length)."""
    out = []
    for p0, p1 in zip(b.ring, b.ring[1:] + b.ring[:1]):
        a, c = np.array(p0, float), np.array(p1, float)
        L = float(np.linalg.norm(c - a))
        if L < least:
            continue
        d = (c - a) / L
        n = np.array([d[1], -d[0]])
        if n @ want > cos:
            out.append((min(L, 40) + .5 * float((a + c) / 2 @ want), a, d, n, L))
    return [t[1:] for t in sorted(out, key=lambda t: -t[0])]


def bay_ring(b, wall, u, width, out, deep):
    """A block standing `out` metres proud of a wall, `width` wide at distance u along it, running `deep` into the
    building. The two points on the wall line let compile cut the wall there. None if it would not sit on the building."""
    a, d, n, L = wall
    c = a + d * u
    for dp in (deep, deep * .6, 2.0):
        inner = Polygon([c - d * (width / 2 - .1), c + d * (width / 2 - .1),
                         c + d * (width / 2 - .1) - n * dp, c - d * (width / 2 - .1) - n * dp])
        if inner.difference(b.poly.buffer(.15)).area < .3:
            break
    else:
        return None
    outer = Polygon([c - d * width / 2 + n * out, c + d * width / 2 + n * out,
                     c + d * width / 2 + n * .25, c - d * width / 2 + n * .25])
    if b.poly.intersection(outer).area > .8:                    # would run into another wing
        return None
    k = c - n * .07                                             # just behind the wall face: trim ends never share its plane
    q = [c - d * width / 2 + n * out, c + d * width / 2 + n * out, k + d * width / 2,
         c + d * width / 2 - n * dp, c - d * width / 2 - n * dp, k - d * width / 2]
    ring = [(round(float(x), 3), round(float(y), 3)) for x, y in q]
    if not Polygon(ring).exterior.is_ccw:
        ring.reverse()
    return ring


def block(ring, z0, floors, walls, front=None, parapet=.6, roof=None):
    return dict(ring=ring, floors=floors, z0=z0, eave=z0 + sum(f['h'] for f in floors), walls=walls,
                front=dict(front or {}), frieze=False,
                roof=roof or dict(kind='flat', pitch=0, overhang=0, parapet=parapet))


class Extras:
    """Collects kit pieces and hand-made faces; .shell(m, lod) is what a style returns as its 'shell'."""

    def __init__(s):
        s.pieces, s.draw = [], []

    def shell(s, m, lod):
        for f in s.draw:
            f(m, lod)

    def piece(s, name, p, z, yaw, sx=1.0, sz=1.0):
        s.pieces.append([name, round(float(p[0]), 3), round(float(p[1]), 3), round(float(z), 3), round(float(yaw), 5),
                         round(float(sx), 3), round(float(sz), 3)])

    def local(s, build, at, yaw):
        """build(mesh, lod) in a wall frame: x along, -y out."""
        def f(m, lod):
            w = Mesh()
            build(w, lod)
            m.add(w, at=(float(at[0]), float(at[1]), 0.0), yaw=yaw)
        s.draw.append(f)


def yaw_out(n):
    return math.atan2(n[0], -n[1])


def downpipes(x, b, eave, most=6, spare=()):
    """Scupper heads and pipes at the outer corners of the back and side walls (the bay margins keep them clear)."""
    E = list(zip(b.ring, b.ring[1:] + b.ring[:1]))
    spare = [Polygon(r).buffer(.5) for r in spare]
    done = []
    for j, (p0, p1) in enumerate(E):
        a, c = np.array(p0, float), np.array(p1, float)
        L = float(np.linalg.norm(c - a))
        d = (c - a) / max(L, 1e-9)
        n = np.array([d[1], -d[0]])
        if L < 7 or n @ b.front_n > .5:
            continue
        for end, u in enumerate((.4, L - .4)):
            prev = E[j - 1] if end == 0 else E[(j + 1) % len(E)]
            e = np.subtract(prev[1], prev[0])
            turn = (e[0] * d[1] - e[1] * d[0]) if end == 0 else (d[0] * e[1] - d[1] * e[0])
            p = a + d * u
            if turn <= 0 or len(done) >= most or any(np.hypot(*(p - q)) < 9 for q in done) \
                    or any(s_.contains(Point(*(p + n * .1))) for s_ in spare):
                continue
            done.append(p)
            x.piece('downspout_2st', p + n * .01, 0.0, yaw_out(n), 1.0, (eave - .55) / 5.2)

            def head(w, lod, top=eave):
                w.box(-.2, .2, -.2, -.02, top - .55, top - .2, 'metal', '#6f7376', skip='b')
                if lod:
                    w.box(-.05, .05, -.1, -.02, 0, top - .55, 'metal', '#8b8e90', skip='bdu')
            x.local(head, p, math.atan2(d[1], d[0]))
    return done


def louvre(w, x0, x1, z0, z1, lod):
    w.box(x0, x1, -.05, -.012, z0, z1, 'metal', '#80868a', skip='b')
    if not lod:
        k = int((z1 - z0) / .16)
        for i in range(k):
            z = z0 + .06 + i * (z1 - z0 - .1) / max(k, 1)
            w.box(x0 + .08, x1 - .08, -.075, -.05, z, z + .07, 'metal', '#3c4146', skip='bdlr')


def service_block(x, b, finish, height=3.6):
    """A one storey service block on the back wall: steel door, loading door, louvres, canopy, bollards. -> mass or None"""
    for wall in walls_facing(b, -b.front_n, 11.0):
        a, d, n, L = wall
        width = min(9.0, max(6.4, L * .28))
        for f in (.22, .78, .5):
            u = min(max(L * f, width / 2 + 1.2), L - width / 2 - 1.2)
            ring = bay_ring(b, wall, u, width, 2.8, 3.0)
            if not ring:
                continue
            face = a + d * u + n * 2.8
            g = terrain.around(b.rec['origin'], b.rec['ring'])
            if max(g(*(face + d * v + n * .4)) for v in np.linspace(-width / 2, width / 2, 5)) > b.found + .4:
                continue                                  # the hill stands against this wall: no doors into it
            x.piece('service_door', face + d * (-width / 2 + 1.3), b.found, yaw_out(n))

            def front(w, lod, wd=width, z0=b.found, h=height):
                w.box(-wd / 2 + .8, -wd / 2 + 1.8, -.065, -.01, z0, z0 + 2.1, 'paint', '#54585a', skip='bd')
                w.box(0, 2.7, -.075, -.012, z0, z0 + 2.7, 'metal_panel', '#8d9194', skip='bd')
                if not lod:
                    for i in range(1, 9):
                        w.box(.05, 2.65, -.09, -.075, z0 + i * .29, z0 + i * .29 + .03, 'metal', '#6b6f72', skip='b')
                    for bx in (-.22, 2.78):
                        w.box(bx, bx + .14, -.5, -.36, 0, 1.0, 'paint', '#c9a227', skip='d')
                louvre(w, -1.4, -.5, z0 + 1.7, z0 + 2.5, lod)
                w.box(-wd / 2 + .4, 3.0, -.9, -.02, z0 + 2.85, z0 + 2.96, 'metal', '#4c5054', skip='b')
            x.local(front, face, math.atan2(d[1], d[0]))
            return block(ring, b.found, [dict(h=height - .065, use='blank')], dict(finish, window=None, belt=None, margin=.3),
                         parapet=.3)
    return None


def plant(x, b, poly, z, rng, area=None):
    """Grouped roof plant on a flat deck: penthouse with units, ducts and vents beside it, a roof hatch, pipe vents,
    and on big roofs a second group and a row of roof lights."""
    area = area or poly.area
    e = max(zip(b.ring, b.ring[1:] + b.ring[:1]), key=lambda t: math.dist(*t))
    ang = math.atan2(e[1][1] - e[0][1], e[1][0] - e[0][0])
    u = np.array([math.cos(ang), math.sin(ang)])
    v = np.array([-u[1], u[0]])
    if v @ b.front_n > 0:                                       # v points to the back
        u, v, ang = -u, -v, ang + math.pi
    free = poly.buffer(-2.2, join_style=2)
    if free.is_empty:
        return
    taken = []
    groups = 1 if area < 1800 else 2 if area < 4500 else 3
    for g in range(groups):
        r = rect_in(free, ang, 17, 9) if not free.is_empty else None
        if not r or r[1].area < 14:
            break
        R = np.array(r[1].exterior.coords[:-1])
        w = float((R @ u).max() - (R @ u).min())
        d = float((R @ v).max() - (R @ v).min())
        c = np.array(r[1].centroid.coords[0])
        at = lambda s, t: c + u * s + v * t
        taken.append(r[1])
        big = g == 0 and area > 700 and w >= 9 and d >= 5.5
        if big:
            p = at(-w / 2 + 3.2, d / 2 - 2.2)
            x.piece('penthouse', p, z, ang + math.pi)            # its door faces back

            def far(m, lod, p=p, yaw=ang):
                if lod:
                    t = Mesh()
                    t.box(-3, 3, -2, 2, 0, 3.1, 'metal_panel', '#c4c8c5', skip='d')
                    m.add(t, at=(float(p[0]), float(p[1]), z), yaw=yaw)
            x.draw.append(far)
            if w >= 13:
                x.piece('rtu_large', at(-w / 2 + 9.6, d / 2 - 1.4), z, ang)
            x.piece('duct_run', at(-w / 2 + 7.6, -d / 2 + 1.2), z, ang)
            for i in range(int(min(3, (w - 9) // 2.8))):
                x.piece('rtu_small', at(-w / 2 + 11 + i * 2.8, -d / 2 + 1.0), z, ang)
            x.piece('vent_row', at(-w / 2 + 2.2, -d / 2 + .8), z, ang)
            for i in range(3):
                x.piece('exhaust_fan', at(w / 2 - .8 - i * 1.4, d / 2 - .8), z, ang)
        elif w >= 5.5:
            for i in range(int(min(4, (w - 1) // 2.9))):
                x.piece('rtu_small', at(-w / 2 + 1.6 + i * 2.9, .2 * d), z, ang)
            x.piece('duct_run', at(-w / 2 + 2.0, -.25 * d), z, ang)
            for i in range(3):
                x.piece('exhaust_fan', at(w / 2 - .8 - i * 1.4, -.3 * d), z, ang)
        else:
            x.piece('vent_row', at(0, 0), z, ang)
            x.piece('exhaust_fan', at(0, 1.6), z, ang)
        free = free.difference(r[1].buffer(9, join_style=2))
    # a hatch with its rail post, clear of the plant
    open_ = poly.buffer(-2.0, join_style=2)
    for q in taken:
        open_ = open_.difference(q.buffer(2.0, join_style=2))
    spot = rect_in(open_, ang, 2.0, 2.0) if not open_.is_empty else None
    if spot:
        c = np.array(spot[1].centroid.coords[0])

        def hatch(w, lod):
            w.box(-.55, .55, -.55, .55, z, z + .35, 'metal', '#9a9fa3', skip='d')
            if not lod:
                w.box(-.62, .62, -.62, .62, z + .35, z + .45, 'metal', '#73787c')
                w.box(.75, .87, -.05, .07, z, z + .7, 'metal', '#8b9094', skip='d')
        x.local(hatch, c, ang)
        open_ = open_.difference(spot[1].buffer(3))
    if area > 900 and not open_.is_empty:
        r = rect_in(open_, ang, 14, 1.6)
        if r and r[1].area >= 8:
            R = np.array(r[1].exterior.coords[:-1])
            w = float((R @ u).max() - (R @ u).min())
            c = np.array(r[1].centroid.coords[0])
            k = int(min(5, w // 2.8))
            for i in range(k):
                x.piece('skylight_dome', c + u * (i - (k - 1) / 2) * 2.8, z, ang)
            open_ = open_.difference(r[1].buffer(1.5))
    # plumbing vent pipes
    inner = open_
    if not inner.is_empty:
        x0, y0, x1, y1 = inner.bounds
        done = []
        for _ in range(60):
            if len(done) >= min(8, 2 + area // 500):
                break
            p = (rng.uniform(x0, x1), rng.uniform(y0, y1))
            if inner.contains(Point(*p)) and all(math.dist(p, q) > 4.5 for q in done):
                done.append(p)
                x.local(lambda w, lod: None if lod else w.box(-.08, .08, -.08, .08, z - .05, z + .5, 'metal', '#5d6165',
                                                              skip='d'), p, ang)
