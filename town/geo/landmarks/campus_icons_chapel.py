"""Old Chapel (toa-10709), UMass Amherst. Stephen C. Earle, about 1885.

KNOWN (record; USGS 2015 lidar; Wikipedia and UMass pages): roughly square Romanesque granite building with brownstone
trim and a slate roof; tower at the south-east corner with an open round-arched belfry, gabled peaks with clock faces
above it and a four-sided spire set diagonally; bell tower later rebuilt. Lidar: two roof ridges at about 16 m
crossing each other, tower spire top about 34 m (the record's 15.5 m is the main ridge).
INFERRED: the four equal cross gables drawn from the ridge heights; eave height 8.5 m; two storeys.
INVENTED: the exact window arrangement and sizes, porch, doors, steps, buttresses, pinnacles and all small trim.
"""
import math
import os
import sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from campus_icons_common import Face, place, turn, tone

NAME = 'campus_icons_chapel'
IDS = ['toa-10709']
DEG = 18.0

GRAN = ('#8f8b83', '#86827b', '#98938a')
BROWN, BROWN2, SLATE, DARK = '#7d4f3d', '#6c4335', '#474d58', '#221f1d'
CU, CV, RIDGE, DROP, HA, HB = 0.3, 0.37, 16.0, 7.5, 10.3, 11.37


def z1(u):
    return RIDGE - DROP * abs(u - CU) / HA


def z2(v):
    return RIDGE - DROP * abs(v - CV) / HB


def roofz(u, v):
    return max(z1(u), z2(v))


def gwall(f, m, z0, top, breaks, holes, col, lod):
    """Wall under a gabled top: top(s) is linear between breaks. holes are (a,b,c,d)."""
    cuts = sorted({0.0, f.L, *[s for s in breaks if 0 < s < f.L], *[h[0] for h in holes], *[h[1] for h in holes]})
    for p, q in zip(cuts, cuts[1:]):
        if q - p < 1e-4:
            continue
        z = z0
        for a, b, c, d in sorted((h for h in holes if h[0] <= p + 1e-5 and h[1] >= q - 1e-5), key=lambda h: h[2]):
            f.quad(m, p, q, z, c, 0, 'stone', col)
            z = d
        m.poly([f.pt(p, z), f.pt(q, z), f.pt(q, top(q)), f.pt(p, top(p))], 'stone', col)


def coping(f, m, s0, a, s1, b, out=.14, back=-.3):
    q = lambda P, c=BROWN: m.poly(P, 'stone', c)
    q([f.pt(s0, a - .28, out), f.pt(s1, b - .28, out), f.pt(s1, b + .2, out), f.pt(s0, a + .2, out)])
    q([f.pt(s0, a + .2, out), f.pt(s1, b + .2, out), f.pt(s1, b + .2, back), f.pt(s0, a + .2, back)])
    q([f.pt(s1, b - .28, back), f.pt(s0, a - .28, back), f.pt(s0, a + .2, back), f.pt(s1, b + .2, back)])
    q([f.pt(s0, a - .28, 0), f.pt(s1, b - .28, 0), f.pt(s1, b - .28, out), f.pt(s0, a - .28, out)], BROWN2)


def arched(f, m, x, w, sill, spring, lod, holes, later, **k):
    a, b = x - w / 2, x + w / 2
    holes.append((a, b, sill, spring + w / 2))
    def draw():
        if lod:
            f.quad(m, a, b, sill, spring + w / 2, -.05, 'glass', '#2b323d')
            return
        f.arch(m, a, b, sill, spring, .9 if k.get('open_') else .38, 'stone', k.get('col', GRAN[0]), ring=k.get('ring', BROWN),
               glass='#2b3340', frame=k.get('frame', '#3b302b'), door=k.get('door'), seg=k.get('seg', 8), open_=k.get('open_', False))
        if not k.get('door'):
            f.block(m, a - .18, b + .18, sill - .2, sill + .04, -.1, .12, 'stone', BROWN, '')
    later.append(draw)


def rect(f, m, x, w, sill, head, lod, holes, later, col):
    a, b = x - w / 2, x + w / 2
    holes.append((a, b, sill, head))
    def draw():
        if lod:
            f.quad(m, a, b, sill, head, -.05, 'glass', '#2b323d')
            return
        f.window(m, a, b, sill, head, .32, 'stone', col, frame='#3b302b', mull=1, trans=(sill + (head - sill) * .7,))
        f.block(m, a - .15, b + .15, head - .04, head + .36, -.05, .08, 'stone', BROWN)
        f.block(m, a - .1, b + .1, sill - .18, sill + .04, -.1, .12, 'stone', BROWN)
    later.append(draw)


def roundel(f, m, x, z, r, lod, glass='#2b3340', ring=BROWN, n=12):
    P = [(x + r * math.cos(2 * math.pi * i / n), z + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    m.poly([f.pt(s, h, .03) for s, h in P], 'glass' if glass.startswith('#2') else 'paint', glass)
    O = [(x + (r + .24) * math.cos(2 * math.pi * i / n), z + (r + .24) * math.sin(2 * math.pi * i / n)) for i in range(n)]
    for i in range(n):
        j = (i + 1) % n
        m.poly([f.pt(*P[i], .09), f.pt(*O[i], .09), f.pt(*O[j], .09), f.pt(*P[j], .09)], 'stone', ring if i % 2 else tone(ring, .9))
        if lod == 0:
            m.poly([f.pt(*O[i], .09), f.pt(*O[i], 0), f.pt(*O[j], 0), f.pt(*O[j], .09)], 'stone', ring)
            m.poly([f.pt(*P[i], .03), f.pt(*P[i], .09), f.pt(*P[j], .09), f.pt(*P[j], .03)], 'stone', ring)


def rockface(f, m, top, holes, rng, z_from=.9, s0=.15, s1=None, bands=((3.6, 4.6),)):
    """Rock-faced ashlar: scattered blocks standing 3-9 cm proud, clear of openings, string courses and copings."""
    s1 = f.L - .15 if s1 is None else s1
    z, course = z_from, 0
    while z < 22:
        x = s0 + rng.random() * 1.2
        while x + .5 < s1:
            w = .5 + rng.random() * .55
            a, c = x, min(x + w, s1)
            x = c + .25 + rng.random() * 1.1
            if z + .34 > min(top(a), top(c)) - .55 or any(z < hi_ and z + .34 > lo_ for lo_, hi_ in bands):
                continue
            if any(a < q + .55 and c > p - .55 and z < v + .6 and z + .34 > u - .35 for p, q, u, v in holes):
                continue
            d = .012 + .03 * rng.random()
            col = GRAN[int(rng.integers(3))]
            f.block(m, a, c, z, z + .34, -.02, d, 'stone', tone(col, .94 + .12 * rng.random()), '')
        z += .42
        course += 1


def quoins(m, x, y, sx, sy, z0, z1):
    """Alternating brownstone corner stones; (sx,sy) points outwards from the corner (x,y)."""
    z, k = z0, 0
    while z + .45 < z1:
        lx, ly = (1.0, .55) if k % 2 else (.55, 1.0)
        m.box(*sorted((x + sx * .083, x - sx * lx)), *sorted((y + sy * .083, y - sy * ly)), z, z + .42, 'stone',
              BROWN if k % 2 else BROWN2, 'd')
        z += .47
        k += 1


def wheel(f, m, x, z, r, lod):
    """Wheel window in a gable: stone ring, glass and eight spokes."""
    roundel(f, m, x, z, r, lod, n=16)
    if lod:
        return
    for i in range(8):
        a = math.pi * i / 4
        dx, dz = math.cos(a), math.sin(a)
        nx, nz = -dz * .05, dx * .05
        m.poly([f.pt(x + dx * .22 + nx, z + dz * .22 + nz, .055), f.pt(x + dx * .22 - nx, z + dz * .22 - nz, .055),
                f.pt(x + dx * r - nx, z + dz * r - nz, .055), f.pt(x + dx * r + nx, z + dz * r + nz, .055)], 'stone', BROWN)
    P = [(x + .24 * math.cos(math.pi * i / 4), z + .24 * math.sin(math.pi * i / 4)) for i in range(8)]
    m.poly([f.pt(s, h_, .065) for s, h_ in P], 'stone', BROWN2)


def build(b, lod, m, pieces):
    from mesh import Mesh
    g = Mesh()
    rng = np.random.default_rng(1885)
    NE, D, I, T = (10.58, 8.77), (7.91, 8.775), (7.35, 8.78), (7.36, 11.74)
    NW, W1, P0, P1, SW = (-9.91, 11.77), (-9.94, -3.46), (-10.52, -7.9), (-10.52, -10.99), (-10.52, -10.99)
    SE = (11.23, -11.0)
    TX0, TX1, TY0, TY1 = 6.4, 11.23, -11.0, -6.1

    def main_face(name, p0, p1, along, centre, col, groups=True):
        """along: 0 for a face running in u, 1 in v; centre: position of the gable peak."""
        f = Face(p0, p1)
        t = f.t[along]
        sc = (centre - f.p[along]) / t
        top = lambda s: roofz(*(f.p + f.t * s))
        holes, later = [], []
        def inside(x, w):
            return x - w / 2 > .5 and x + w / 2 < f.L - .5
        if groups:
            for off, w, sill, spring in ((0, 2.5, 5.0, 9.5), (-2.75, 1.55, 5.0, 8.1), (2.75, 1.55, 5.0, 8.1),
                                         (-6.6, 1.25, 5.3, 6.9), (6.6, 1.25, 5.3, 6.9)):
                if inside(sc + off, w):
                    arched(f, g, sc + off, w, sill, spring, lod, holes, later, col=col)
            for off in (-6.6, -5.1, -2.2, 0, 2.2, 5.1, 6.6):
                if inside(sc + off, .9) and not (name == 'W' and off > 3):
                    rect(f, g, sc + off, .95, 1.15, 3.25, lod, holes, later, col)
        gwall(f, g, -1.2, top, [sc], holes, col, lod)
        for d in later:
            d()
        if groups and inside(sc, 2.0):
            wheel(f, g, sc, 13.0, .95, lod)
        if lod == 0:
            rockface(f, g, top, holes + ([(sc - .95, sc + .95, 12.05, 13.95)] if groups else []), rng)
            for off in (-4.55, 4.55):          # stepped buttresses either side of the great window group
                if inside(sc + off, 1.0):
                    s = sc + off
                    f.block(g, s - .34, s + .34, .75, 4.15, -.05, .5, 'stone', GRAN[2], 'd')
                    f.block(g, s - .4, s + .4, 4.05, 4.55, -.05, .58, 'stone', BROWN)
                    f.block(g, s - .28, s + .28, 4.55, 8.4, -.05, .3, 'stone', GRAN[0], 'd')
                    g.poly([f.pt(s - .34, 8.4, .36), f.pt(s + .34, 8.4, .36), f.pt(s + .34, 9.2, 0), f.pt(s - .34, 9.2, 0)], 'stone', BROWN)
                    for t_ in (-.34, .34):
                        tri = [f.pt(s + t_, 8.4, 0), f.pt(s + t_, 8.4, .36), f.pt(s + t_, 9.2, 0)]
                        g.poly(tri if t_ > 0 else tri[::-1], 'stone', BROWN2)
        return f, sc, top

    faces = [main_face('S', P1, (TX0, TY0), 0, CU, GRAN[0]),
             main_face('E', (10.56, TY1), NE, 1, CV, GRAN[0]),
             main_face('N', T, NW, 0, CU, GRAN[0]),
             main_face('W', NW, W1, 1, CV, GRAN[0])]
    # the west face steps out in its southern part; NE notch
    for p, q in ((W1, P0), (P0, P1), (NE, I), (I, T)):
        f = Face(p, q)
        top = lambda s, f=f: roofz(*(f.p + f.t * s))
        holes, later = [], []
        if p == P0:
            rect(f, g, f.L / 2, .95, 1.15, 3.25, lod, holes, later, GRAN[0])
            arched(f, g, f.L / 2, 1.25, 5.3, 6.9, lod, holes, later)
        gwall(f, g, -1.2, top, [], holes, GRAN[0] if p in (W1, P0) else GRAN[1], lod)
        for d in later:
            d()
        f.block(g, 0, f.L, -1.2, .7, -.1, .12, 'stone', '#6f6b65', 'd')
        if lod == 0:
            rockface(f, g, top, holes, rng)
            f.block(g, 0, f.L, 4.17, 4.43, -.05, .08, 'stone', BROWN)

    # plinth, string courses and copings
    runs = [(f, sc, top) for f, sc, top in faces]
    for f, sc, top in runs:
        f.block(g, -.02, f.L + .02, -1.2, .75, -.1, .14, 'stone', '#6f6b65', 'd')
        f.block(g, 0, f.L, 4.15, 4.45, -.05, .1, 'stone', BROWN)
        if lod == 0:
            f.block(g, 0, f.L, 3.7, 3.82, -.05, .05, 'stone', BROWN2)
        if 0 < sc < f.L:
            coping(f, g, 0, top(0), sc, RIDGE)
            coping(f, g, sc, RIDGE, f.L, top(f.L))
            if lod == 0:                       # apex finial
                f.block(g, sc - .22, sc + .22, RIDGE + .1, RIDGE + .75, -.3, .16, 'stone', BROWN, 'd', back=True)
                x, y, _ = f.pt(sc, 0, -.07)
                g.tube((x, y, RIDGE + .75), (x, y, RIDGE + 1.5), .2, 0, n=6, slot='stone', color=BROWN)

    if lod == 0:
        quoins(g, -10.52, -10.99, -1, -1, .8, 7.4)
        quoins(g, 10.58, 8.77, 1, 1, .8, 7.9)
        for x, y in ((10.58, -5.8), (7.6, 9.0)):          # rainwater heads and pipes
            sx = -1 if x < 0 else 1
            g.tube((x + sx * .2, y, .1), (x + sx * .2, y, 8.0), .07, n=6, slot='metal', color='#46584f', caps=False)
            g.box(x + sx * .2 - .18, x + sx * .2 + .18, y - .18, y + .18, 8.0, 8.4, 'metal', '#46584f')

    # slate roofs: two gabled roofs crossing
    C = (CU, CV)
    P = lambda p: (p[0], p[1], roofz(*p))
    mS, mE, mN, mW = (CU, -11.0), (10.58, CV), (CU, 11.76), (-9.93, CV)
    for pts in ([C, P1, mS], [C, mS, SE], [C, SE, mE], [C, mE, NE, D], [C, D, I, T, mN], [C, mN, NW],
                [C, NW, mW], [C, mW, W1, P0, P1]):
        g.poly([P(p) for p in pts], 'roof_slate', SLATE)
    if lod == 0:                               # ridge tiles
        for a, c in (((CU, -10.7), (CU, 11.45)), ((-9.6, CV), (10.3, CV))):
            f = Face(a, c)
            f.block(g, 0, f.L, RIDGE - .05, RIDGE + .14, -.09, .09, 'roof_slate', '#33373f', 'd', back=True)

    # corner buttresses with little caps
    for x, y, h in ((-10.3, -10.75, 7.6), (-9.7, 11.5, 8.1), (10.35, 8.55, 8.1)):
        g.box(x - .55, x + .55, y - .55, y + .55, -1.2, h, 'stone', GRAN[2], 'd')
        g.box(x - .7, x + .7, y - .7, y + .7, h, h + .35, 'stone', BROWN)
        if lod == 0:
            g.box(x - .42, x + .42, y - .42, y + .42, h + .35, h + 1.4, 'stone', GRAN[0], 'd')
        g.lathe([(.6, h + 1.4), (0, h + 2.8)], n=4, center=(x, y), slot='stone', color=BROWN, smooth=False)

    # west porch in the south-west bay: gabled, with an arched doorway
    pn, pf, ps = (-9.94, -3.46), (-11.34, -3.45), (-11.34, -7.89)
    f = Face(pf, ps)
    mid = f.L / 2
    ptop = lambda s: 6.6 - 2.2 * abs(s - mid) / mid
    holes, later = [], []
    arched(f, g, mid, 2.1, .3, 2.75, lod, holes, later, door='#4b2f22', ring=BROWN)
    gwall(f, g, -1.2, ptop, [mid], holes, GRAN[2], lod)
    for d in later:
        d()
    coping(f, g, 0, 4.4, mid, 6.6, .1, -.25)
    coping(f, g, mid, 6.6, f.L, 4.4, .1, -.25)
    Face(pn, pf).wall(g, -1.2, 4.4, 'stone', GRAN[2])
    Face(ps, (-10.52, -7.9)).wall(g, -1.2, 4.4, 'stone', GRAN[2])
    vm = (-3.45 - 7.89) / 2
    g.poly([(-11.34, -3.45, 4.4), (-11.34, vm, 6.6), (-9.9, vm, 6.6), (-9.9, -3.45, 4.4)][::-1], 'roof_slate', SLATE)
    g.poly([(-11.34, vm, 6.6), (-11.34, -7.89, 4.4), (-9.9, -7.89, 4.4), (-9.9, vm, 6.6)][::-1], 'roof_slate', SLATE)
    if lod == 0:
        for k in range(2):
            f.block(g, mid - 1.6, mid + 1.6, -.3, .28 - .14 * k, k * .36, .36 + k * .36, 'stone', tone('#8a867e', 1 - .06 * k), 'd')
        for s in (mid - 1.55, mid + 1.55):
            f.block(g, s - .09, s + .09, 2.0, 2.45, 0, .22, 'lit_glass', '#eed59a')

    # tower
    tc = ((TX0 + TX1) / 2, (TY0 + TY1) / 2)
    corners = [(TX0, TY0), (TX1, TY0), (TX1, TY1), (TX0, TY1)]
    for i in range(4):
        f = Face(corners[i], corners[(i + 1) % 4])
        mid = f.L / 2
        holes, later = [], []
        if i in (0, 1):                        # south and east: doorway and stair lights
            arched(f, g, mid, 1.7, .3, 2.5, lod, holes, later, door='#4b2f22', ring=BROWN, col=GRAN[2])
            for z in (5.4, 8.6):
                rect(f, g, mid, .6, z, z + 1.7, lod, holes, later, GRAN[2])
        for x in (mid - .5, mid + .5):
            arched(f, g, x, .7, 11.8, 13.6, lod, holes, later, col=GRAN[2], seg=6)
            arched(f, g, x * 1.0 + (x - mid) * .55, 1.15, 16.3, 18.35, lod, holes, later, col=GRAN[2], frame=None, seg=8, open_=True)
        f.wall(g, -1.2, 20.0, 'stone', GRAN[2], holes)
        for d in later:
            d()
        if lod == 0:
            rockface(f, g, lambda s: 20.0, holes, rng, s0=.5, s1=f.L - .5,
                     bands=((3.6, 4.6), (10.8, 11.3), (15.45, 16.15), (19.3, 20.0)))
            f.block(g, mid - 1.5, mid + 1.5, 16.95, 17.15, -.75, -.6, 'wood', '#3a2a20', '')
            for x in (mid - .776, mid + .776):              # bells hanging in the open arches
                p_ = f.pt(x, 0, -.62)
                g.lathe([(.5, 16.95 - 1.0), (.36, 16.95 - .82), (.28, 16.95 - .3), (.1, 16.95)], n=10,
                        center=(p_[0], p_[1]), slot='metal', color='#4a4332', smooth=True)
        for z, h, out in ((-1.2, 1.95, .14), (4.15, .3, .1), (10.9, .3, .1), (15.6, .45, .16), (19.8, .45, .24)):
            f.block(g, -out, f.L - .05, z, z + h, -.05, out, 'stone', '#6f6b65' if z < 0 else BROWN, 'd' if z < 0 else '')
        # gablet with a clock face
        g.poly([f.pt(0, 20.25), f.pt(f.L, 20.25), f.pt(mid, 25.0)], 'stone', GRAN[0])
        coping(f, g, 0, 20.3, mid, 25.0, .12, -.18)
        coping(f, g, mid, 25.0, f.L, 20.3, .12, -.18)
        roundel(f, g, mid, 22.2, .82, lod, glass='#d9d3bd', n=12)
        if lod == 0:
            for ang, ln, w in ((60, .66, .06), (-50, .48, .08)):
                dx, dz = math.sin(math.radians(ang)), math.cos(math.radians(ang))
                nx, nz = dz * w / 2, -dx * w / 2
                g.poly([f.pt(mid + nx, 22.2 + nz, .11), f.pt(mid + dx * ln + nx, 22.2 + dz * ln + nz, .11),
                        f.pt(mid + dx * ln - nx, 22.2 + dz * ln - nz, .11), f.pt(mid - nx, 22.2 - nz, .11)][::-1], 'metal', DARK)
        # gablet roof back to the middle
        a, c, md = f.pt(0, 20.25), f.pt(f.L, 20.25), f.pt(mid, 25.0)
        o = (tc[0], tc[1], 25.0)
        g.poly([a, md, o], 'roof_slate', SLATE)
        g.poly([md, c, o], 'roof_slate', SLATE)
    g.box(TX0 + .95, TX1 - .95, TY0 + .95, TY1 - .95, 15.4, 19.9, 'wood', '#1b1816', 'ud')   # dark bell chamber
    g.box(TX0 + .1, TX1 - .1, TY0 + .1, TY1 - .1, 15.5, 16.25, 'stone', GRAN[2], 'd')

    # spire set diagonally, corners over the four clock gablets
    r, zb, zt = 2.3, 22.5, 33.4
    Q = [(tc[0], tc[1] - r, zb), (tc[0] + r, tc[1], zb), (tc[0], tc[1] + r, zb), (tc[0] - r, tc[1], zb)]
    for i in range(4):
        g.poly([Q[i], Q[(i + 1) % 4], (tc[0], tc[1], zt)], 'roof_slate', '#3f454f' if i % 2 else SLATE)
    g.tube((tc[0], tc[1], zt - .45), (tc[0], tc[1], zt + .6), .1, .03, n=6, slot='metal', color='#4e5a52')
    for x, y in corners:                        # pinnacles
        x += .3 if x < tc[0] else -.3
        y += .3 if y < tc[1] else -.3
        g.box(x - .28, x + .28, y - .28, y + .28, 20.2, 22.0, 'stone', GRAN[0], 'd')
        g.lathe([(.46, 22.0), (0, 24.0)], n=4, center=(x, y), slot='stone', color=BROWN, smooth=False)
    place(m, g, DEG)
