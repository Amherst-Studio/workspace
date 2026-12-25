"""West side of North Pleasant Street, Amherst, street fronts facing east:
toa-9611 AmherstWorks (former First National Bank, Amity corner) with DP Dough, McMurphy's and The Drake to the north,
toa-9643 The Works / Ten One block, toa-9683 Central Fire Station.

KNOWN (records): footprint rings, heights 10.7 / 11.6 / 11.0 m, years 1928 / 1984 / record 1950.
KNOWN (web): fire station built 1929-30, bell displayed at the front, old civil defence siren on the roof, one-storey
rear addition (Digital Amherst); AmherstWorks is the 1920s First National Bank building at 11 Amity St (Gazette).
The ring matches the job note's widths: east face of the bank 11.3 m, shops 16.4 m, Drake 8.4 m, a 10.6 m central
projection on the Amity face, three stepped 5.6 m fronts on toa-9643, a 14.2 m engine-door front.
FROM GAME DATA / SCREENSHOTS (not surveyed): names of the shop fronts, bay counts, brick and door colours, red engine
doors with glazed rows and low stone arches, five sashes above, hooded windows, striped awnings.
INVENTED: column orders, cornices, sign joinery, date stone, bell frame, siren shape, parapet steps, side and rear
elevations, roof plant, rear heights, fire escape, blinds, window signs and posters, the words on DP Dough's side boards.
SLOPES: SEAT puts each street floor on engine/terrain.py's ground; the 9611 shops step about 3 m down North Pleasant
(floors and parapets step with them) and side and rear walls take their plinth, windows and door sills from it.
"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine'))
import terrain
from mesh import Mesh
from letters import sign

NAME = 'north_pleasant_west'
IDS = ['toa-9611', 'toa-9643', 'toa-9683']
SEAT = {'toa-9611': 1.96, 'toa-9643': -.55, 'toa-9683': -.6}
GROUND = None                              # height of the ground at local (x, y north), 0 = model floor

GLASS, STONE, CREAM, DARK, METAL, GALV = '#2b3944', '#b3ab99', '#c9c2b1', '#2b2c2e', '#565b5f', '#8d9498'
Z0 = -1.2


def shade(c, k):
    return '#' + ''.join(f'{max(0, min(255, int(int(c[i:i+2], 16) * k))):02x}' for i in (1, 3, 5))


# ---------------------------------------------------------------- wall frame: u along the wall, o = proud of it
class Wall:
    def __init__(s, p0, p1):
        s.p0, s.L = p0, math.dist(p0, p1)
        s.yaw = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
        s.t = Mesh()

    def ground(s, u):
        return GROUND(s.p0[0] + u * math.cos(s.yaw), s.p0[1] + u * math.sin(s.yaw))

    def done(s, m):
        m.add(s.t, (s.p0[0], s.p0[1], 0), s.yaw)


def quad(t, u0, u1, z0, z1, o, slot, col):
    if u1 - u0 > 1e-3 and z1 - z0 > 1e-3:
        t.poly([(u0, -o, z0), (u1, -o, z0), (u1, -o, z1), (u0, -o, z1)], slot, col)


def box(t, u0, u1, o0, o1, z0, z1, slot, col, skip='b'):
    t.box(u0, u1, -o1, -o0, z0, z1, slot, col, skip)


def pierced(t, u0, u1, z0, z1, holes, slot, col):
    """Wall plane with rectangular holes [(a,b,zb,zt)]."""
    xs = sorted({u0, u1, *[h[0] for h in holes], *[h[1] for h in holes]})
    for a, b in zip(xs, xs[1:]):
        if a < u0 - 1e-6 or b > u1 + 1e-6:
            continue
        z = z0
        for h in sorted([h for h in holes if h[0] <= a + 1e-6 and h[1] >= b - 1e-6], key=lambda h: h[2]):
            quad(t, a, b, z, min(h[2], z1), 0, slot, col)
            z = max(z, h[3])
        quad(t, a, b, z, z1, 0, slot, col)


def reveal(t, a, b, zb, zt, d, slot, col, floor=True, head=True):
    t.poly([(a, 0, zb), (a, d, zb), (a, d, zt), (a, 0, zt)], slot, col)
    t.poly([(b, d, zb), (b, 0, zb), (b, 0, zt), (b, d, zt)], slot, col)
    if head:
        t.poly([(a, 0, zt), (a, d, zt), (b, d, zt), (b, 0, zt)], slot, col)
    if floor:
        t.poly([(a, 0, zb), (b, 0, zb), (b, d, zb), (a, d, zb)], slot, col)


def prism(t, pts, o0, o1, slot, col):
    """Polygon in (u,z), counter-clockwise, standing from o0 to o1 proud."""
    t.poly([(u, -o1, z) for u, z in pts], slot, col)
    for a, b in zip(pts, pts[1:] + pts[:1]):
        t.poly([(a[0], -o0, a[1]), (b[0], -o0, b[1]), (b[0], -o1, b[1]), (a[0], -o1, a[1])], slot, col)


def bays(L, n, w, margin=.35):
    p = (L - 2 * margin) / n
    return [(margin + p * (i + .5) - w / 2, margin + p * (i + .5) + w / 2) for i in range(n)]


def sash(t, a, b, zb, zt, wcol, frame=CREAM, d=.2, sill=True, hood=None, hoodcol=STONE, cols=2, slot='brick'):
    """Joinery for an opening already cut."""
    reveal(t, a, b, zb, zt, d, slot, shade(wcol, .82))
    quad(t, a, b, zb, zt, -d, 'glass', GLASS)
    f = .07
    for x in (a, b - f):
        box(t, x, x + f, -d, -d + .07, zb, zt, 'paint', frame)
    for z in (zb, zt - f):
        box(t, a + f, b - f, -d, -d + .07, z, z + f, 'paint', frame, 'blr')
    mz = zb + (zt - zb) * .52
    box(t, a + f, b - f, -d, -d + .09, mz - .035, mz + .035, 'paint', frame, 'blr')
    for i in range(1, cols):
        x = a + (b - a) * i / cols
        for z0, z1 in ((zb + f, mz - .035), (mz + .035, zt - f)):
            box(t, x - .016, x + .016, -d, -d + .03, z0, z1, 'paint', frame, 'bdu')
    k = int(abs(a * 37.7 + zb * 91.3 + (b + zt) * 13.1 + wcol.__len__() + int(wcol[1:], 16) % 97)) % 7
    if k < 4 and zt - zb > 1.2:                                   # drawn blinds, each at its own height
        h = (zt - zb) * (.16, .3, .46, .22)[k]
        quad(t, a + f, b - f, zt - f - h, zt - f, -d + .012, 'paint', ('#b4ab97', '#9d9a90', '#c2bba8', '#8e8272')[(k + int(a)) % 4])
    if sill:
        box(t, a - .1, b + .1, -.03, .11, zb - .13, zb - .005, 'stone', STONE, '')
    if hood == 'arch':
        n = 6
        lo = [(a - .14 + (b - a + .28) * i / n, zt + .02 + .17 * math.sin(math.pi * i / n)) for i in range(n + 1)]
        for p, q in zip(lo, lo[1:]):
            prism(t, [p, q, (q[0], q[1] + .17), (p[0], p[1] + .17)], 0, .12, 'stone', hoodcol)
        for x in (a - .14, b + .02):
            box(t, x, x + .12, 0, .095, zt - .2, zt + .015, 'stone', hoodcol)
        k = (a + b) / 2
        prism(t, [(k - .08, zt + .15), (k + .08, zt + .15), (k + .12, zt + .43), (k - .12, zt + .43)], .12, .17, 'stone', shade(hoodcol, 1.07))
    elif hood == 'lintel':
        box(t, a - .12, b + .12, 0, .05, zt + .004, zt + .19, 'stone', shade(STONE, .93))
    elif hood == 'flat':                     # splayed lintel with keystone
        prism(t, [(a - .06, zt + .005), (b + .06, zt + .005), (b + .2, zt + .3), (a - .2, zt + .3)], 0, .055, 'stone', hoodcol)
        k = (a + b) / 2
        prism(t, [(k - .09, zt - .04), (k + .09, zt - .04), (k + .14, zt + .38), (k - .14, zt + .38)], .055, .1, 'stone', shade(hoodcol, 1.08))


def service_door(t, u, col='#5a6066', z=0.0):
    if z:
        d = Mesh()
        service_door(d, u, col)
        t.add(d, (0, 0, z), 0)
        return
    box(t, u - .57, u + .57, 0, .05, 0, 2.22, 'metal', '#3d4143')
    box(t, u - .48, u + .48, .05, .08, .03, 2.13, 'metal', col)
    box(t, u + .28, u + .38, .08, .14, 1.0, 1.07, 'metal', '#c3c7c9')
    box(t, u - .75, u + .75, 0, .55, -.3, .025, 'concrete', '#8d8a83')
    box(t, u - .7, u + .7, 0, .55, 2.36, 2.44, 'metal', DARK)
    box(t, u - .1, u + .1, 0, .14, 2.55, 2.72, 'lit_glass', '#e8d9a8')


def downpipe(t, u, ztop):
    t.tube((u, -.1, .15), (u, -.1, ztop), .055, n=6, slot='metal', color='#474b4e')
    box(t, u - .13, u + .13, 0, .2, ztop, ztop + .26, 'metal', '#474b4e')


def meters(t, u):
    for i in range(3):
        a = u + i * .34
        box(t, a, a + .26, 0, .14, 1.15, 1.6, 'metal', GALV)
        box(t, a + .06, a + .2, .14, .18, 1.32, 1.5, 'glass', GLASS)
        box(t, a + .11, a + .15, 0, .05, 1.6, 2.7, 'metal', METAL)
    box(t, u, u + .95, 0, .1, 2.7, 2.82, 'metal', METAL)


def louvre(t, u, z, w=.9, h=.6):
    box(t, u - w / 2, u + w / 2, 0, .04, z, z + h, 'metal', '#43474a')
    for i in range(5):
        zz = z + .06 + i * (h - .1) / 5
        box(t, u - w / 2 + .05, u + w / 2 - .05, .04, .09, zz, zz + .045, 'metal', GALV)


def side(m, lod, p0, p1, z0, H, col, floors, n=None, w=1.0, hood=None, extras=(), piers=0, string=None, cornice=None):
    """A plain side or rear wall with rows of sashes [(sill,head)] and service items [(kind,u_fraction)].
    Ground-standing walls get a stone plinth that follows the slope; windows too near the ground are left out."""
    wl = Wall(p0, p1)
    t, L = wl.t, wl.L
    n = n if n is not None else max(1, int(L / 2.9))
    foot = z0 <= Z0 + .01
    g = lambda u: wl.ground(min(max(u, 0), L))
    holes = []
    doors = [u * L for k, u in extras if k == 'door']
    for zb, zt in floors:
        if zt > H - .7 or L < w + .5:
            continue
        for a, b in bays(L, n, w, .4):
            if zb < z0 + .1 or foot and zb < max(g(a - .1), g(b + .1)) + .55:
                continue
            if any(a - .9 < d < b + .9 and zb < g(d) + 2.6 for d in doors):
                continue
            holes.append((a, b, zb, zt))
    if lod:
        quad(t, 0, L, z0, H, 0, 'brick', col)
        for a, b, zb, zt in holes:
            quad(t, a, b, zb, zt, .03, 'glass', GLASS)
    else:
        pierced(t, 0, L, z0, H, holes, 'brick', col)
        for i, h in enumerate(holes):
            sash(t, *h, col, d=.16, hood='lintel' if hood else None)
            if (i * 7 + int(L)) % 11 == 3:                     # a window air conditioner here and there
                a, b, zb, zt = h
                box(t, a + .14, b - .14, -.14, .28, zb + .02, zb + .44, 'metal', '#a9aca8', '')
                box(t, a + .2, b - .2, .28, .29, zb + .09, zb + .37, 'metal', '#6e7376')
        if foot:
            k = max(1, round(L / 3))
            for i in range(k):
                a, b = L * i / k, L * (i + 1) / k
                top = min(max(g(a), g(b)) + .42, H - .9)
                if top > z0 + .1:
                    box(t, a, b, 0, .08, z0, top, 'stone', '#817a6f', 'bd')
        for j in sorted({round(n * i / piers) for i in range(1, piers)} - {0, n}):   # brick piers break up a long wall
            u = .4 + (L - .8) / n * j                             # on a line between two windows
            box(t, u - .24, u + .24, 0, .11, max(z0, g(u) + .27) if foot else z0, H - .62, 'brick', shade(col, 1.09))
        if string is not None and L > 1.5:
            box(t, 0, L, 0, .07, string, string + .14, 'stone', shade(STONE, .9))
        if cornice is not None:
            band(t, 0, L, cornice, lod, STONE, .2)
        for k, u in extras:
            u *= L
            if k == 'door':
                service_door(t, u, z=g(u) + .05 if foot else 0)
            elif k in ('meters', 'louvre'):
                d = Mesh()
                meters(d, u) if k == 'meters' else louvre(d, u, 2.55)
                t.add(d, (0, 0, max(0, g(u))), 0)
            elif k == 'pipe':
                downpipe(t, u, H - .9)
    wl.done(m)


# ---------------------------------------------------------------- flat roofs with parapets
def inset(P, d):
    out, n = [], len(P)
    for i in range(n):
        a, b, c = P[i - 1], P[i], P[(i + 1) % n]
        def nrm(p, q):
            L = math.dist(p, q)
            return ((q[1] - p[1]) / L, -(q[0] - p[0]) / L)
        n1, n2 = nrm(a, b), nrm(b, c)
        k = max(.3, 1 + n1[0] * n2[0] + n1[1] * n2[1])
        out.append((b[0] + d * (n1[0] + n2[0]) / k, b[1] + d * (n1[1] + n2[1]) / k))
    return out


def inside(p, P):
    c = False
    for i in range(len(P)):
        a, b = P[i - 1], P[i]
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < a[0] + (p[1] - a[1]) / (b[1] - a[1]) * (b[0] - a[0]):
            c = not c
    return c


def runs(masses, k, i):
    """Exposed parts of edge i of mass k: [(f0,f1,zbottom)] as fractions of the edge."""
    P, H = masses[k][:2]
    a, b = P[i], P[(i + 1) % len(P)]
    L = math.dist(a, b)
    nx, ny = (b[1] - a[1]) / L, -(b[0] - a[0]) / L
    n = max(1, int(L / .25))
    out = []
    for j in range(n):
        s = (j + .5) / n
        p = (a[0] + (b[0] - a[0]) * s + nx * .25, a[1] + (b[1] - a[1]) * s + ny * .25)
        z = Z0
        for o, M in enumerate(masses):
            if o != k and inside(p, M[0]):
                z = max(z, M[1] - .6)
        if out and abs(out[-1][2] - z) < 1e-6:
            out[-1] = (out[-1][0], (j + 1) / n, z)
        else:
            out.append((j / n, (j + 1) / n, z))
    return [r for r in out if r[2] < H - .65]


def lerp(a, b, f):
    return (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)


def roofs(m, lod, masses, custom=(), sides=None):
    """masses [(polygon,H,brick)]; custom = {(k,i)} walls drawn by the caller; sides {(k,i):kwargs for side()}."""
    sides = sides or {}
    for k, (P, H, col) in enumerate(masses):
        O, I = inset(P, .08), inset(P, -.28)
        n = len(P)
        for i in range(n):
            j = (i + 1) % n
            vis = runs(masses, k, i)
            if not vis:
                continue
            if (k, i) not in custom:
                for f0, f1, z in vis:
                    kw = dict(sides.get((k, i), dict(floors=[])))
                    side(m, lod, lerp(P[i], P[j], f0), lerp(P[i], P[j], f1), z, H, col, **kw)
            m.poly([(*I[j], H - .6), (*I[i], H - .6), (*I[i], H), (*I[j], H)], 'brick', shade(col, .75))
            zc = H + .11
            m.poly([(*O[i], zc), (*O[j], zc), (*I[j], zc), (*I[i], zc)], 'stone', STONE)
            m.poly([(*O[i], H - .02), (*O[j], H - .02), (*O[j], zc), (*O[i], zc)], 'stone', STONE)
            if not lod:
                m.poly([(*I[j], H), (*I[i], H), (*I[i], zc), (*I[j], zc)], 'stone', shade(STONE, .82))
                m.poly([(*O[j], H - .02), (*O[i], H - .02), (*P[i], H - .02), (*P[j], H - .02)], 'stone', shade(STONE, .7))
        m.poly([(*p, H - .6) for p in P], 'roof_membrane', ['#4b4b4e', '#57544f', '#45484c'][k % 3])


def rtu(m, x, y, z, sx, sy, sz, lod):
    m.box(x - sx / 2, x + sx / 2, y - sy / 2, y + sy / 2, z + .14, z + .14 + sz, 'metal_panel', GALV)
    if lod:
        return
    m.box(x - sx / 2 + .1, x + sx / 2 - .1, y - sy / 2 + .1, y + sy / 2 - .1, z - .02, z + .14, 'metal', DARK, 'ud')
    m.tube((x, y, z + .14 + sz), (x, y, z + .22 + sz), min(sx, sy) * .3, n=12, slot='metal', color='#3b4043')
    for i in range(4):
        zz = z + .3 + i * (sz - .3) / 4
        m.box(x - sx / 2 + .12, x + sx / 2 - .12, y - sy / 2 - .03, y - sy / 2 - .006, zz, zz + .06, 'metal', METAL, 'b')


def vent(m, x, y, z, r=.15, h=.5):
    m.tube((x, y, z - .05), (x, y, z + h), r, n=8, slot='metal', color=GALV, caps=False)
    m.lathe([(0, z + h - .02), (r * 1.7, z + h), (r * 1.5, z + h + .1), (0, z + h + .2)], n=8, center=(x, y), slot='metal', color=METAL)


def band(t, u0, u1, z, lod, col=STONE, out=.16):
    """Two-step stone cornice, underside at z, 0.36 m tall."""
    if lod:
        box(t, u0, u1, 0, out, z, z + .36, 'stone', col)
        return
    box(t, u0, u1, 0, out * .45, z, z + .14, 'stone', shade(col, .9))
    box(t, u0, u1, 0, out, z + .14, z + .27, 'stone', col, '')
    box(t, u0, u1, 0, out * 1.25, z + .27, z + .36, 'stone', shade(col, 1.06), '')


def dentils(t, u0, u1, z, o, col, pitch=.42):
    n = int((u1 - u0) / pitch)
    w = (u1 - u0) / n
    for i in range(n):
        a = u0 + i * w + w * .28
        box(t, a, a + w * .44, 0, o, z, z + .13, 'stone', col, 'bu')


def lamp(t, u, z):
    box(t, u - .018, u + .018, 0, .36, z, z + .03, 'metal', DARK)
    box(t, u - .09, u + .09, .26, .44, z - .08, z + .005, 'metal', DARK, '')
    quad(t, u - .06, u + .06, z - .075, z - .06, .45, 'lit_glass', '#f0d9a0')


def shopfront(t, u0, u1, ztop, door_at, col, lod, door_col=None, pane=1.3, z=0.0, base=True, seed=0):
    """Recessed glazed front filling the hole u0..u1, 0..ztop. door_at = left edge of a 1.1 m door."""
    if z:
        q = Mesh()
        shopfront(q, u0, u1, ztop, door_at, col, lod, door_col, pane, 0.0, False, seed)
        t.add(q, (0, 0, z), 0)
        return
    if lod:
        quad(t, u0, u1, .6, ztop, .03, 'glass', GLASS)
        quad(t, u0, u1, 0, .6, .02, 'paint', col)
        if base:
            quad(t, u0, u1, Z0, 0, .02, 'paint', col)
        return
    d, head = .24, 2.42
    door = door_at is not None
    D0, D1 = (door_at, door_at + 1.1) if door else (u1, u1)
    reveal(t, u0, u1, 0, ztop, d, 'paint', col, floor=False)
    if base:
        quad(t, u0, u1, Z0, 0, 0, 'concrete', '#77736c')
    k = seed
    for a, b in ((u0, D0), (D1, u1)):
        if b - a < .15:
            continue
        t.poly([(a, 0, 0), (b, 0, 0), (b, d, 0), (a, d, 0)], 'stone', '#6f6b64')
        quad(t, a, b, 0, .52, -d, 'wood', shade(col, 1.15))
        quad(t, a, b, .62, head, -d, 'glass', GLASS)
        n = max(1, round((b - a) / pane))
        w = (b - a) / n
        for i in range(n):
            box(t, a + i * w + .12, a + (i + 1) * w - .12, -d, -d + .05, .1, .42, 'wood', col)
        box(t, a, b, -d, -d + .14, .52, .62, 'wood', col)
        for i in range(n):                       # inside the glass: menu cards, posters, pendant lamps
            x0, k = a + i * w, k + 1
            if w < .75:
                continue
            if k % 3 == 0:
                box(t, x0 + .14, x0 + .62, -d, -d + .012, 1.05, 1.72, 'paint', ('#d9cfae', '#b9533f', '#d8d6cc', '#4f7a86')[k % 4])
                for zz in (1.56, 1.38, 1.24):
                    box(t, x0 + .2, x0 + .56, -d + .012, -d + .016, zz, zz + .06, 'paint', '#3a342e')
            elif k % 3 == 1:
                box(t, x0 + w / 2 - .004, x0 + w / 2 + .004, -d, -d + .008, 2.08, head, 'metal', DARK)
                box(t, x0 + w / 2 - .11, x0 + w / 2 + .11, -d, -d + .02, 1.94, 2.08, 'lit_glass', '#e9c77e')
            else:
                quad(t, x0 + .1, x0 + w - .1, .66, 1.12, -d + .006, 'wood', '#5d4030')
                box(t, x0 + w / 2 - .24, x0 + w / 2 + .24, -d, -d + .02, 1.62, 1.86, 'lit_glass', ('#d8604a', '#7fc0b0', '#e6b85c')[k % 3])
        for i in range(n + 1):
            x = min(max(a + i * w, a + .04), b - .04)
            box(t, x - .035, x + .035, -d, -d + .09, .62, head, 'wood', col)
    quad(t, u0, u1, head + .1, ztop, -d, 'glass', shade(GLASS, 1.25))
    box(t, u0, u1, -d, -d + .12, head, head + .1, 'wood', col, 'blr')
    n = max(2, round((u1 - u0) / .6))
    for i in range(1, n):
        x = u0 + (u1 - u0) * i / n
        box(t, x - .02, x + .02, -d, -d + .05, head + .1, ztop, 'wood', col, 'bdu')
    if not door:
        return
    # door set further back
    e, dc = .6, door_col or col
    for x, xi in ((D0, D0 + .08), (D1, D1 - .08)):
        pts = [(x, d, 0), (xi, e, 0), (xi, e, head), (x, d, head)]
        t.poly(pts if xi > x else pts[::-1], 'wood', col)
    a, b = D0 + .08, D1 - .08
    t.poly([(D0, d, head), (a, e, head), (b, e, head), (D1, d, head)], 'wood', shade(col, .8))
    t.poly([(D0, 0, .025), (D1, 0, .025), (D1, d, .025), (b, e, .025), (a, e, .025), (D0, d, .025)], 'stone', '#8b857a')
    box(t, D0, D1, 0, .3, -.15, .018, 'stone', '#8b857a')
    quad(t, a, b, 2.2, head, -e, 'glass', GLASS)
    quad(t, a + .11, b - .11, .9, 2.08, -e - .03, 'glass', GLASS)
    for x in (a, b - .11):
        box(t, x, x + .11, -e, -e + .05, .02, 2.2, 'wood', dc)
    for z0, z1 in ((.02, .9), (2.08, 2.2)):
        box(t, a + .11, b - .11, -e, -e + .05, z0, z1, 'wood', dc, 'blr')
    box(t, b - .22, b - .17, -e + .05, -e + .11, 1.0, 1.35, 'metal', '#b59a5a')


def awning(t, u0, u1, ztop, out, drop, col, lod, stripe=None):
    n = 1 if (lod or not stripe) else max(2, round((u1 - u0) / .3))
    zf = ztop - drop
    for i in range(n):
        a, b = u0 + (u1 - u0) * i / n, u0 + (u1 - u0) * (i + 1) / n
        c = stripe if (stripe and i % 2) else col
        top = [(a, -out, zf), (b, -out, zf), (b, -.01, ztop), (a, -.01, ztop)]
        t.poly(top, 'paint', c)
        t.poly([(x, y, z - .025) for x, y, z in top[::-1]], 'paint', shade(c, .65))
        quad(t, a, b, zf - .22, zf, out + .006, 'paint', c)
    for u, s in ((u0, -1), (u1, 1)):
        tri = [(u, -.01, zf - .025), (u, -.01, ztop), (u, -out, zf)]
        t.poly(tri if s < 0 else tri[::-1], 'paint', shade(col, .85))


def fascia(t, text, u0, u1, z0, z1, board, ink, lod, h=None, style='sans', lamps=True):
    """Framed sign board with letters fitted inside."""
    box(t, u0, u1, 0, .11, z0, z1, 'wood', board, 'b')
    if not lod:
        box(t, u0 - .04, u1 + .04, 0, .15, z1, z1 + .07, 'wood', shade(board, 1.3), '')
        box(t, u0 - .02, u1 + .02, 0, .13, z0 - .06, z0, 'wood', shade(board, .8), '')
    if text:
        h = h or min((z1 - z0) * .62, (u1 - u0) * .9 / (len(text) * .72))
        sign(t, text, (u0 + u1) / 2, -.118, (z0 + z1) / 2 - h / 2, h, color=ink, style=style, depth=.025, lod=lod)
    if lamps and not lod:
        for u in (u0 + (u1 - u0) * .22, u1 - (u1 - u0) * .22):
            lamp(t, u, z1 + .3)


def panel(t, a, c, z0, z1, col):
    """Sunk brick panel inside a proud brick frame."""
    for x0, x1 in ((a, a + .1), (c - .1, c)):
        box(t, x0, x1, 0, .07, z0 + .1, z1 - .1, 'brick', shade(col, 1.1))
    for q in (z0, z1 - .1):
        box(t, a, c, 0, .07, q, q + .1, 'brick', shade(col, 1.1))


# ---------------------------------------------------------------- toa-9611 AmherstWorks and the shops
def tall_window(t, a, b, zb, zt, wcol, lod, surround=True):
    """Two-storey bank window with a metal spandrel at the upper floor."""
    if lod:
        quad(t, a, b, zb, zt, .03, 'glass', GLASS)
        quad(t, a, b, 3.75, 4.45, .05, 'metal_panel', '#3c4a46')
        return
    d, fr = .3, '#d5cdb8'
    reveal(t, a, b, zb, zt, d, 'stone', shade(STONE, .85))
    quad(t, a, b, zb, zt, -d, 'glass', GLASS)
    box(t, a, b, -d, -d + .09, 3.75, 4.45, 'metal_panel', '#3c4a46', 'blr')
    box(t, a + .22, b - .22, -d + .09, -d + .12, 3.87, 4.33, 'metal', '#566560')
    for x in (a, b - .08):
        box(t, x, x + .08, -d, -d + .13, zb, zt, 'paint', fr)
    w = b - a
    for k in (1, 2):
        x = a + w * k / 3
        for z0, z1 in ((zb + .08, 3.75), (4.45, zt - .08)):
            box(t, x - .022, x + .022, -d, -d + .05, z0, z1, 'paint', fr, 'bdu')
    for z in (zb, 1.95, 2.85, 5.3, 6.0, zt - .08):
        box(t, a + .08, b - .08, -d, -d + .07, z, z + .08 if z in (zb, zt - .08) else z + .045, 'paint', fr, 'blr')
    box(t, a - .14, b + .14, -.03, .14, zb - .15, zb - .005, 'stone', STONE, '')
    if surround:
        for x in (a - .2, b + .005):
            box(t, x, x + .195, 0, .05, zb, zt, 'stone', STONE)
        box(t, a - .26, b + .26, 0, .09, zt + .005, zt + .26, 'stone', STONE, '')
        k = (a + b) / 2
        prism(t, [(k - .1, zt - .02), (k + .1, zt - .02), (k + .16, zt + .36), (k - .16, zt + .36)], .09, .14, 'stone', shade(STONE, 1.08))


def bank_door(t, a, b, lod):
    zt = 3.45
    if lod:
        quad(t, a, b, 0, zt, .03, 'wood', '#3a2c22')
        return
    d = .45
    reveal(t, a, b, 0, zt, d, 'stone', shade(STONE, .82), floor=False)
    quad(t, a, b, Z0, 0, 0, 'stone', '#77716a')
    t.poly([(a, 0, .012), (b, 0, .012), (b, d, .012), (a, d, .012)], 'stone', '#8b857a')
    quad(t, a, b, .02, zt, -d, 'glass', GLASS)
    br = '#4a3a2a'
    k = (a + b) / 2
    for x0, x1 in ((a, a + .14), (k - .09, k + .09), (b - .14, b)):
        box(t, x0, x1, -d, -d + .09, .02, 2.4, 'metal', br)
    for z0, z1 in ((.028, .32), (1.02, 1.1), (2.4, 2.58), (zt - .09, zt)):
        box(t, a, b, -d, -d + .1, z0, z1, 'metal', br, 'blr')
    for x in (a + (b - a) * .25, a + (b - a) * .5, a + (b - a) * .75):
        box(t, x - .02, x + .02, -d, -d + .05, 2.58, zt - .09, 'metal', br, 'bdu')
    for x in (k - .2, k + .14):
        box(t, x, x + .06, -d + .09, -d + .15, .95, 1.45, 'metal', '#b79a57')
    for x in (a - .28, b + .02):
        box(t, x, x + .26, 0, .09, 0, zt + .1, 'stone', STONE)
    box(t, a - .42, b + .42, 0, .22, zt + .1, zt + .34, 'stone', shade(STONE, 1.05), '')


def entablature(t, u0, u1, lod, o=0.0):
    """Architrave, frieze (z 7.25-8.05) and cornice; o = how far the frieze face stands out."""
    box(t, u0, u1, 0, o + .09, 7.0, 7.25, 'stone', STONE, 'b')
    box(t, u0, u1, 0, o + .05, 7.25, 8.05, 'stone', CREAM, 'b')
    if not lod:
        dentils(t, u0, u1, 8.05, o + .17, STONE)
    box(t, u0, u1, 0, o + .26, 8.18, 8.36, 'stone', STONE, '')
    box(t, u0, u1, 0, o + .34, 8.36, 8.48, 'stone', shade(STONE, 1.07), '')


def amherstworks(b, lod, m, masses):
    red = masses[0][2]
    south_left = Wall((-8.11, -18.66), (-3.65, -18.61))
    centre = Wall((-3.64, -19.54), (7.0, -19.42))
    south_right = Wall((6.99, -18.59), (11.26, -18.54))
    east = Wall((11.26, -18.54), (11.13, -7.21))
    H = 10.0
    for wl in (south_left, south_right):
        t, L = wl.t, wl.L
        h = (L / 2 - 1.0, L / 2 + 1.0, 1.0, 6.45)
        if lod:
            quad(t, 0, L, Z0, H, 0, 'brick', red)
        else:
            pierced(t, 0, L, Z0, H, [h], 'brick', red)
        tall_window(t, *h, red, lod)
        u = .06 if wl is south_left else L - .7
        box(t, u, u + .64, 0, .14, .55, 6.75, 'stone', STONE)
        box(t, u - .04, u + .68, 0, .19, -.1, .55, 'stone', '#8a8378')
        box(t, u - .05, u + .69, 0, .2, 6.75, 7.0, 'stone', shade(STONE, 1.06), '')
        entablature(t, 0, L, lod)
        if not lod:
            panel(t, .5, L - .5, 8.75, 9.6, red)
        box(t, .12 if wl is south_left else 0, L if wl is south_left else L - .12, 0, .08, Z0, .543, 'stone', '#8a8378', 'bd')
        wl.done(m)
    # the central projection: three bays behind four columns
    t, L = centre.t, centre.L
    cx = [.45, L / 3 + .15, 2 * L / 3 - .15, L - .45]
    w1, w2 = (cx[0] + cx[1]) / 2, (cx[2] + cx[3]) / 2
    holes = [(w1 - .95, w1 + .95, 1.0, 6.45), (w2 - .95, w2 + .95, 1.0, 6.45)]
    door = (L / 2 - .95, L / 2 + .95)
    upper = (L / 2 - .95, L / 2 + .95, 4.45, 6.45)
    if lod:
        quad(t, 0, L, Z0, H, 0, 'brick', red)
        quad(t, upper[0], upper[1], upper[2], upper[3], .03, 'glass', GLASS)
    else:
        pierced(t, 0, L, 0, H, holes + [(*door, 0, 3.45), upper], 'brick', red)
        quad(t, 0, door[0], Z0, 0, 0, 'brick', red)
        quad(t, door[1], L, Z0, 0, 0, 'brick', red)
        sash(t, *upper, red, d=.3, cols=3, hood='flat')
    for h in holes:
        tall_window(t, *h, red, lod, surround=False)
    bank_door(t, *door, lod)
    for u in cx:
        o = .42
        if lod:
            box(t, u - .3, u + .3, .12, .72, 0, 7.0, 'stone', CREAM)
            continue
        box(t, u - .46, u + .46, 0, .9, -.3, .42, 'stone', '#8a8378', 'bd')
        t.lathe([(.40, .42), (.42, .52), (.34, .62), (.345, 2.4), (.30, 6.55), (.33, 6.62), (.42, 6.82)], n=14, center=(u, -o), slot='stone', color=CREAM)
        box(t, u - .44, u + .44, 0, .88, 6.82, 7.0, 'stone', STONE, 'b')
    entablature(t, -.05, L + .05, lod, o=.78)
    sign(t, 'AmherstWorks', L / 2, -.84, 7.36, .58, color='#3a3128', style='serif', depth=.03, lod=lod)
    # raised attic over the centre
    box(t, 1.0, L - 1.0, -.28, .1, H + .12, H + .55, 'brick', red, 'd')
    box(t, .92, L - .92, -.34, .16, H + .55, H + .7, 'stone', STONE, '')
    if not lod:
        for a, c in bays(L, 3, 2.3, .5):
            box(t, a, c, 0, .05, 8.8, 9.65, 'stone', STONE)
            box(t, a + .12, c - .12, .05, .07, 8.92, 9.53, 'stone', shade(STONE, .88))
        for u in (w1 - 1.45, w2 + 1.45):
            box(t, u - .1, u + .1, 0, .2, 2.3, 2.8, 'lit_glass', '#f0d9a0')
            box(t, u - .14, u + .14, 0, .25, 2.8, 2.88, 'metal', DARK, '')
        for x0, x1 in ((0, door[0] - .42), (door[1] + .42, L)):
            box(t, x0, x1, 0, .08, Z0, .543, 'stone', '#8a8378', 'bd')
        # front steps
        for i, z in enumerate((-.05, -.2)):
            box(t, door[0] - .5 - .32 * i, door[1] + .5 + .32 * i, 0, .5 + .34 * i, z - .4, z + .08 - .001 * i, 'stone', '#96918a', 'bd')
    centre.done(m)
    # east face, three tall windows
    t, L = east.t, east.L
    holes = [(a, c, 1.0, 6.45) for a, c in bays(L, 3, 1.7, .6)]
    if lod:
        quad(t, 0, L, Z0, H, 0, 'brick', red)
    else:
        pierced(t, 0, L, Z0, H, holes[:2] + [(*holes[2][:2], 4.45, 6.45)], 'brick', red)
    for h in holes[:2]:
        tall_window(t, *h, red, lod)
    a, c = holes[2][:2]                      # third bay: side door at the outside stair, window over it
    if lod:
        quad(t, a, c, 4.45, 6.45, .03, 'glass', GLASS)
    else:
        sash(t, a, c, 4.45, 6.45, red, d=.3, cols=3, hood='flat')
    for u in (.02, L - .66):
        box(t, u, u + .62, 0, .13, .55, 6.75, 'stone', STONE)
        box(t, u - .02, u + .64, 0, .18, -.2, .55, 'stone', '#8a8378')
        box(t, u - .02, u + .64, 0, .19, 6.75, 7.0, 'stone', shade(STONE, 1.06), '')
    entablature(t, 0, L + .05, lod)
    if not lod:
        for a, c in bays(L, 3, 2.6, .6):
            panel(t, a, c, 8.75, 9.6, red)
        for x0, x1 in ((.006, 8.45), (9.65, L - .006)):
            top = .543
            box(t, x0, x1, 0, .08, Z0, top, 'stone', '#8a8378', 'bd')
        downpipe(t, L - .9, 6.6)
    east.done(m)


def unit_base(t, a, c, z, lod):
    """Stone base under a stepped shop window, down to below the pavement."""
    box(t, a - .02, c + .02, 0, .07 if not lod else .03, Z0, z + .015, 'stone', '#7d766b', 'bd')


def shops(b, lod, m, masses):
    navy, green = '#222c45', '#1f352d'
    # DP Dough: three bays stepping down the hill, the door in the middle one
    brick = masses[2][2]
    w = Wall((13.72, -7.19), (13.625, 2.76))
    t, L = w.t, w.L
    H = masses[2][1]
    units = [(.45, 3.45, -.95, None), (3.75, 6.65, -1.35, 3.95), (6.95, 9.6, -2.15, None)]
    holes = [(a, c, z, z + 3.05) for a, c, z, _ in units]
    if lod:
        quad(t, 0, L, Z0, H, 0, 'brick', brick)
    else:
        pierced(t, 0, L, Z0, H, holes, 'brick', brick)
    for i, (a, c, z, door) in enumerate(units):
        shopfront(t, a, c, 3.05, door, navy, lod, pane=1.25, z=z, base=False, seed=i * 5)
        unit_base(t, a, c, z, lod)
        if not lod:
            box(t, a - .05, c + .05, 0, .14, z + 3.05, z + 3.2, 'stone', STONE, '')
            if i != 1:
                box(t, a, c, 0, .09, z + 3.2, z + 3.95, 'wood', navy, 'b')
        awning(t, a + .03, c - .03, z + 3.18, 1.0, .5, '#4f6d66', lod, stripe='#cfc9b6')
    fascia(t, 'DP Dough', 3.55, 6.85, -1.35 + 3.3, -1.35 + 4.0, '#1a2136', '#eee6d0', lod)
    for (a, c, z, _), word in zip(units[::2], ('Calzones', 'Late Night')):
        if not lod:
            sign(t, word, (a + c) / 2, -.092, z + 3.42, .3, color='#d9d3bd', style='sans', depth=.012, lod=lod)
            if z < -1.5:
                panel(t, a + .2, c - .2, z + 4.2, H - 1.05, brick)
    if not lod:
        for u, z in ((.02, -.95), (3.45, -1.35), (6.65, -2.15), (9.6, -2.15)):
            box(t, u, u + .33, 0, .11, Z0, z + 3.4, 'brick', shade(brick, .88), 'bd')
        for a, c in bays(L, 3, 2.3, .35):
            panel(t, a, c, H - .44, H - .06, brick)
    band(t, 0, L, H - .86, lod)
    w.done(m)
    # McMurphy's, one step lower again, with its own lower parapet
    brick = masses[3][2]
    w = Wall((13.625, 2.76), (13.53, 9.22))
    t, L = w.t, w.L
    H = masses[3][1]
    z = -2.78
    if lod:
        quad(t, 0, L, Z0, H, 0, 'brick', brick)
    else:
        pierced(t, 0, L, Z0, H, [(.4, L - .4, z, z + 3.05)], 'brick', brick)
        for u in (.02, L - .36):
            box(t, u, u + .34, 0, .11, Z0, z + 3.4, 'brick', shade(brick, .86), 'bd')
        box(t, .35, L - .35, 0, .14, z + 3.05, z + 3.2, 'stone', STONE, '')
    shopfront(t, .4, L - .4, 3.05, .9, '#2a201c', lod, pane=1.2, door_col='#6b2a20', z=z, base=False, seed=2)
    unit_base(t, .4, L - .4, z, lod)
    fascia(t, "McMurphy's", .8, L - .8, z + 3.45, z + 4.2, '#231b17', '#d9b870', lod, style='serif')
    awning(t, .45, L - .45, z + 3.18, .85, .46, '#5a2b24', lod)
    band(t, 0, L, H - .86, lod)
    w.done(m)
    # The Drake, two bays at the foot of the run
    brick = masses[4][2]
    w = Wall((16.93, 9.26), (16.84, 17.68))
    t, L = w.t, w.L
    H = masses[4][1]
    units = [(.45, 3.95, -2.97, .75), (4.45, L - .45, -3.17, L - 1.85)]
    if lod:
        quad(t, 0, L, Z0, H, 0, 'brick', brick)
    else:
        pierced(t, 0, L, Z0, H, [(a, c, z, z + 3.0) for a, c, z, _ in units], 'brick', brick)
        for u, z in ((.03, -2.97), (4.02, -3.17), (L - .39, -3.17)):
            box(t, u, u + .36, 0, .11, Z0, z + 3.3, 'brick', shade(brick, .85), 'bd')
    for i, (a, c, z, door) in enumerate(units):
        shopfront(t, a, c, 3.0, door, green, lod, door_col='#14231d', pane=1.15, z=z, base=False, seed=i * 4 + 1)
        unit_base(t, a, c, z, lod)
    fascia(t, 'The Drake', 1.5, L - 1.5, .02, .77, green, '#e3d8b9', lod, style='serif')
    awning(t, 4.45, L - .45, -.05, .95, .48, '#3d4247', lod)
    band(t, 0, L, H - .86, lod)
    w.done(m)


def build_9611(b, lod, m):
    red, ann, shop, drake = '#8b4034', '#7f3b30', '#7a3a2e', '#855040'
    mc = '#94543f'
    masses = [
        ([(-12.67, -18.7), (-8.11, -18.66), (-3.65, -18.61), (-3.64, -19.54), (7.0, -19.42), (6.99, -18.59), (11.26, -18.54), (11.13, -7.21), (-12.8, -7.35)], 10.0, red),
        ([(-12.61, -23.31), (-8.06, -23.26), (-8.11, -18.66), (-12.67, -18.7)], 7.4, ann),
        ([(-12.8, -7.35), (11.13, -7.21), (13.72, -7.19), (13.625, 2.76), (-12.93, 2.6)], 4.7, shop),
        ([(-12.93, 2.6), (13.625, 2.76), (13.53, 9.22), (-12.98, 8.9)], 3.0, mc),
        ([(-15.01, 8.88), (-12.98, 8.9), (13.53, 9.22), (16.93, 9.26), (16.84, 17.68), (13.06, 17.64), (10.16, 17.72), (-15.11, 17.44)], 2.35, drake),
        ([(10.16, 17.72), (13.06, 17.64), (13.04, 19.69), (10.13, 19.66)], 1.2, drake),
    ]
    custom = {(0, 1), (0, 3), (0, 5), (0, 6), (2, 2), (3, 1), (4, 3)}
    two = [(1.0, 2.9), (4.5, 6.5)]
    low = [(-1.7, -.1), (1.0, 2.6)]
    sides = {
        (0, 0): dict(floors=two, w=.95, hood=1, string=3.55),
        (0, 7): dict(floors=[(6.6, 8.4)], w=1.1, hood=1),
        (0, 8): dict(floors=two, w=1.0, hood=1, piers=4, string=3.55, extras=[('pipe', .03)]),
        (1, 0): dict(floors=two, n=1, hood=1),
        (1, 1): dict(floors=two, n=1, hood=1),
        (1, 3): dict(floors=two, n=1, extras=[('door', .5)]),
        (2, 4): dict(floors=low, n=3, w=.95, hood=1, extras=[('door', .3), ('meters', .62), ('pipe', .97)]),
        (3, 3): dict(floors=low, n=2, w=.9, hood=1, extras=[('louvre', .5)]),
        (4, 2): dict(floors=low, n=1, extras=[('pipe', .9)]),
        (4, 4): dict(floors=low, n=1, w=.9, hood=1),
        (4, 6): dict(floors=low, n=8, hood=1, piers=4, extras=[('door', .3), ('louvre', .8), ('pipe', .02)]),
        (4, 7): dict(floors=low, n=2, hood=1, extras=[('door', .5)]),
        (5, 2): dict(floors=[], extras=[('door', .5)]),
    }
    roofs(m, lod, masses, custom, sides)
    amherstworks(b, lod, m, masses)
    shops(b, lod, m, masses)
    # side door at the record's outside stair: landing at the floor, steps falling to the street
    w = Wall((11.26, -18.54), (11.13, -7.21))
    if not lod:
        service_door(w.t, 9.05, '#3a3f45')
    w.done(m)
    m.box(11.15, 13.3, -10.1, -8.1, Z0, -.001, 'concrete', '#918d85', 'dl')
    for i in range(3):
        m.box(13.3 + i * .42, 13.72 + i * .42, -10.05, -8.15, Z0, -.17 * (i + 1), 'concrete', '#98948c', 'dl')
    if not lod:
        for y in (-10.04, -8.16):
            for x, z in ((14.5, -.51), (13.3, -.001)):
                m.tube((x, y, z), (x, y, z + .95), .028, n=6, slot='metal', color=DARK)
            m.tube((14.5, y, .44), (13.3, y, .95), .03, n=6, slot='metal', color=DARK)
            m.tube((13.3, y, .95), (11.2, y, .95), .03, n=6, slot='metal', color=DARK)
    # roof plant
    rtu(m, -2.0, -11.5, 9.4, 2.6, 1.9, 1.0, lod)
    rtu(m, -8.5, -14.0, 9.4, 1.6, 1.3, .8, lod)
    rtu(m, 2.0, -2.0, 4.1, 2.8, 1.9, 1.0, lod)
    rtu(m, -7.0, -2.5, 4.1, 1.8, 1.4, .8, lod)
    rtu(m, 3.0, 13.0, 1.75, 2.2, 1.7, .9, lod)
    rtu(m, -5.0, 5.8, 2.4, 1.5, 1.2, .7, lod)
    m.box(-9.6, -7.4, -11.0, -9.0, 9.38, 10.5, 'brick', '#70342b')
    m.box(-9.75, -7.25, -11.15, -8.85, 10.5, 10.62, 'metal', DARK, '')
    if not lod:
        for x, y, z in ((3, -15, 9.4), (6, -10, 9.4), (-4, -9, 9.4), (8, 5, 2.4), (-9, 6, 2.4), (7, -3, 4.1), (-10, 14, 1.75), (10, 12, 1.75), (-10.5, -21, 6.8)):
            vent(m, x, y, z)
        m.box(-5.4, -.5, .2, .9, 4.12, 4.5, 'metal_panel', GALV)
        m.box(-3.5, -1.8, 4.6, 6.2, 2.38, 2.7, 'glass', '#6b8694')
        m.box(-7, -6, 12, 13, 1.73, 2.0, 'metal', METAL)


# ---------------------------------------------------------------- toa-9643 The Works and Ten One
def front9643(m, lod, p0, p1, H, brick, name, shopcol, ink, hood, cornice_col, doorleft, awn=None, z=0.0):
    w = Wall(p0, p1)
    t, L = w.t, w.L
    up = [(a, c, zb, zt) for zb, zt in ((4.55, 6.55), (7.75, 9.55)) for a, c in bays(L, 2, 1.1, .45)]
    sf = (.45, L - .45, z, z + 3.15)
    if lod:
        quad(t, 0, L, Z0, H, 0, 'brick', brick)
        for a, c, zb, zt in up:
            quad(t, a, c, zb, zt, .03, 'glass', GLASS)
    else:
        pierced(t, 0, L, Z0, H, up + [sf], 'brick', brick)
        for h in up:
            sash(t, *h, brick, d=.22, hood=hood, hoodcol=STONE)
        for u in (.03, L - .42):
            box(t, u, u + .39, 0, .11, z + .4, 3.15, 'brick', shade(brick, .85))
            box(t, u - .02, u + .41, 0, .15, Z0, z + .4, 'stone', '#77716a', 'bd')
            box(t, u - .02, u + .41, 0, .15, 3.15, 3.35, 'stone', STONE, '')
        box(t, .02, L - .02, 0, .1, 7.3, 7.42, 'stone', STONE, '')
        n = int(L / .3)
        for i in range(n):
            a = .02 + (L - .04) * i / n
            box(t, a + .06, a + .2, 0, .09, H - 1.02, H - .82, 'brick', shade(brick, .82), 'bu')
        box(t, .02, L - .02, 0, .13, H - .82, H - .68, 'brick', brick, '')
    shopfront(t, sf[0], sf[1], 3.15, (sf[0] + .2) if doorleft else (sf[1] - 1.3), shopcol, lod, pane=1.2, z=z, base=False, seed=int(H * 20))
    unit_base(t, sf[0], sf[1], z, lod)
    if name:
        fascia(t, name, .4, L - .4, 3.4, 4.1, shopcol, ink, lod, h=.36, style='serif' if name == 'Ten One' else 'sans')
    else:                                    # no tenant name known: a plain stone band
        box(t, .42, L - .42, 0, .07, 3.45, 3.72, 'stone', STONE)
    if awn:
        awning(t, .45, L - .45, 3.2, .9, .45, awn, lod)
    band(t, 0, L, H - .48, lod, cornice_col, .22)
    w.done(m)


def fire_escape(m, lod):
    """Iron stair and balconies on the south wall, across two window bays."""
    w = Wall((-16.87, -8.58), (16.58, -7.93))
    t, L = w.t, w.L
    p = (L - .8) / 11
    u0, u1 = .4 + 7 * p + .35, .4 + 9 * p - .35
    iron = '#2e2f31'
    for k, z in enumerate((4.38, 7.58)):
        box(t, u0, u1, 0, .95, z - .07, z, 'metal', iron, '')
        if lod:
            box(t, u0, u1, .92, .95, z, z + 1.0, 'metal', iron)
            continue
        box(t, u0, u1, .9, .95, z + .98, z + 1.03, 'metal', iron, '')
        for u in (u0, u1 - .04):
            box(t, u, u + .04, 0, .9, z + .98, z + 1.03, 'metal', iron, '')
        n = 16
        for i in range(n + 1):
            u = u0 + (u1 - u0 - .03) * i / n
            box(t, u, u + .025, .91, .935, z, z + .98, 'metal', iron, 'bdu')
        for u in (u0 + .1, u1 - .14):
            t.tube((u, -.02, z - .8), (u, -.85, z - .07), .025, n=4, slot='metal', color=iron, caps=False)
    if not lod:
        a, b = u0 + .5, u1 - .6
        for o in (-.55, -.88):
            t.tube((a, o, 4.38), (b, o, 7.58), .03, n=4, slot='metal', color=iron, caps=False)
            t.tube((a, o, 5.3), (b, o, 8.5), .022, n=4, slot='metal', color=iron, caps=False)
        for i in range(1, 13):
            u, z = a + (b - a) * i / 13, 4.38 + 3.2 * i / 13
            box(t, u - .11, u + .11, .55, .88, z - .02, z, 'metal', iron, '')
        for u in (u0 + .25, u0 + .75):                     # drop ladder
            box(t, u, u + .04, .95, .99, 2.6, 5.4, 'metal', iron)
        for i in range(9):
            box(t, u0 + .29, u0 + .75, .955, .985, 2.7 + i * .3, 2.73 + i * .3, 'metal', iron)
    w.done(m)


def build_9643(b, lod, m):
    br = ['#7e3b30', '#70322a', '#8b4a3a']
    masses = [
        ([(-16.87, -8.58), (16.58, -7.93), (16.47, -2.38), (-16.99, -2.6)], 10.8, br[0]),
        ([(-16.99, -2.6), (16.47, -2.38), (17.44, -2.36), (17.34, 3.17), (16.37, 3.15), (-17.09, 2.9)], 11.45, br[1]),
        ([(-17.09, 2.9), (16.37, 3.15), (16.26, 8.77), (-6.44, 8.34), (-6.43, 7.69), (-17.18, 7.48)], 11.05, br[2]),
    ]
    custom = {(0, 1), (1, 2), (2, 1)}
    three = [(1.1, 2.8), (4.55, 6.45), (7.75, 9.55)]
    sides = {
        (0, 0): dict(floors=three, n=11, hood=1, piers=4, string=3.55, cornice=10.25, extras=[('door', .5), ('meters', .72), ('louvre', .27), ('pipe', .015), ('pipe', .985)]),
        (0, 3): dict(floors=three, n=2, hood=1),
        (1, 5): dict(floors=three, n=2, hood=1),
        (2, 2): dict(floors=three, n=7, hood='flat', extras=[('door', .22), ('door', .7), ('louvre', .45), ('pipe', .02)]),
        (2, 4): dict(floors=three, n=3, hood='flat', extras=[('meters', .6), ('pipe', .95)]),
        (2, 5): dict(floors=three, n=2, extras=[('door', .5)]),
    }
    roofs(m, lod, masses, custom, sides)
    front9643(m, lod, (16.58, -7.93), (16.47, -2.38), 10.8, br[0], 'Ten One', '#1f1d22', '#e8c77c', 'flat', STONE, True)
    front9643(m, lod, (17.44, -2.36), (17.34, 3.17), 11.45, br[1], 'The Works', '#24473a', '#f1e8cc', 'arch', CREAM, False, awn='#2f5a48', z=-.4)
    front9643(m, lod, (16.37, 3.15), (16.26, 8.77), 11.05, br[2], '', '#3b3f52', '#ddd6c2', 'arch', STONE, True, awn='#6e2f2a', z=-.5)
    fire_escape(m, lod)
    # middle front's small raised tablet
    w = Wall((17.44, -2.36), (17.34, 3.17))
    box(w.t, w.L / 2 - 1.1, w.L / 2 + 1.1, -.26, .06, 11.57, 11.95, 'brick', br[1], 'd')
    box(w.t, w.L / 2 - 1.18, w.L / 2 + 1.18, -.32, .12, 11.95, 12.08, 'stone', STONE, '')
    w.done(m)
    for x, y, z, s in ((-9, -5.4, 10.2, 2.4), (4, -5.4, 10.2, 1.7), (-6, .3, 10.85, 2.8), (7, .3, 10.85, 1.6), (-10, 5.3, 10.45, 1.8), (5, 5.6, 10.45, 2.2)):
        rtu(m, x, y, z, s, s * .7, s * .42, lod)
    m.box(-2.4, .2, -1.6, 1.8, 10.83, 12.3, 'brick', br[1])             # stair head
    m.box(-2.55, .35, -1.75, 1.95, 12.3, 12.42, 'metal', DARK, '')
    if not lod:
        for x, y, z in ((-14, -5, 10.2), (10, -4, 10.2), (-13, 0, 10.85), (12, 1, 10.85), (-2, 6, 10.45), (11, 5, 10.45)):
            vent(m, x, y, z)
        m.box(-5, 1.5, -5.8, -5.1, 10.22, 10.55, 'metal_panel', GALV)
        m.box(-12.4, -11.0, -.8, .6, 10.83, 11.15, 'glass', '#6b8694')


# ---------------------------------------------------------------- toa-9683 Central Fire Station
RED_DOOR, FBRICK = '#99261f', '#8c392d'
SPRING, RISE = 3.85, .55


def arc(a, c, n=10):
    """Low segmental arch from (a,SPRING) to (c,SPRING)."""
    half = (c - a) / 2
    R = (half * half + RISE * RISE) / (2 * RISE)
    th = math.asin(half / R)
    k = a + half
    return [(k + R * math.sin(-th + 2 * th * i / n), SPRING + RISE - R + R * math.cos(-th + 2 * th * i / n)) for i in range(n + 1)]


def engine_door(t, a, c, lod):
    top = SPRING + RISE
    n = 3 if lod else 10
    A = arc(a, c, n)
    for p, q in zip(A, A[1:]):                                    # brick above the arch
        pts = [(p[0], 0, p[1]), (q[0], 0, q[1]), (q[0], 0, top), (p[0], 0, top)]
        if top - p[1] < 1e-6:
            pts = pts[:3]
        elif top - q[1] < 1e-6:
            pts = [pts[0], pts[1], pts[3]]
        t.poly(pts, 'brick', FBRICK)
    d = .03 if lod else .4
    if lod:
        quad(t, a, c, 0, SPRING, .02, 'wood', RED_DOOR)
        quad(t, a + .2, c - .2, 1.7, 2.9, .05, 'glass', GLASS)
        t.poly([(a, -.02, SPRING), (c, -.02, SPRING)] + [(x, -.02, z) for x, z in A[::-1][1:-1]], 'glass', GLASS)
    else:
        for x, s in ((a, 1), (c, -1)):
            pts = [(x, 0, 0), (x, d, 0), (x, d, SPRING), (x, 0, SPRING)]
            t.poly(pts if s > 0 else pts[::-1], 'brick', shade(FBRICK, .8))
        for p, q in zip(A, A[1:]):
            t.poly([(p[0], 0, p[1]), (p[0], d, p[1]), (q[0], d, q[1]), (q[0], 0, q[1])], 'stone', shade(STONE, .8))
        t.poly([(a, 0, .02), (c, 0, .02), (c, d, .02), (a, d, .02)], 'concrete', '#817d76')
        # fanlight
        t.poly([(a, d, SPRING), (c, d, SPRING)] + [(x, d, z) for x, z in A[::-1][1:-1]], 'glass', GLASS)
        for i in (2, 4, 5, 6, 8):
            x, z = A[i]
            box(t, x - .025, x + .025, -d, -d + .05, SPRING, z - .02, 'wood', CREAM, 'b')
        box(t, a, c, -d, -d + .14, SPRING - .09, SPRING + .07, 'wood', CREAM, 'b')
        # sectional leaf: five rows of four panels, the third and fourth glazed
        quad(t, a, c, .02, SPRING - .09, -d + .02, 'wood', RED_DOOR)
        rows, h = 5, (SPRING - .11) / 5
        w = (c - a) / 4
        for r in range(rows):
            z = .02 + r * h
            for i in range(4):
                u0, u1 = a + i * w + .12, a + (i + 1) * w - .12
                if r in (2, 3):
                    quad(t, u0, u1, z + .1, z + h - .09, -d + .03, 'glass', '#5a6f7c')
                    for zz in (z + .05, z + h - .09):
                        box(t, u0 - .04, u1 + .04, -d + .02, -d + .065, zz, zz + .05, 'wood', shade(RED_DOOR, 1.15))
                    for xx in (u0 - .04, u1):
                        box(t, xx, xx + .04, -d + .02, -d + .065, z + .1, z + h - .09, 'wood', shade(RED_DOOR, 1.15), 'bdu')
                else:
                    box(t, u0, u1, -d + .02, -d + .055, z + .1, z + h - .1, 'wood', shade(RED_DOOR, .86))
            if r:
                box(t, a, c, -d + .02, -d + .035, z - .012, z + .012, 'metal', '#4a1612', 'blr')
        box(t, (a + c) / 2 - .12, (a + c) / 2 + .12, -d + .02, -d + .09, .95, 1.03, 'metal', DARK)
    # stone voussoirs, keystone, imposts and jamb blocks
    O = []
    for i, (x, z) in enumerate(A):
        f = i / n * 2 - 1
        O.append((x + f * .24, z + .36))
    for i in range(n):
        p, q = A[i], A[i + 1]
        prism(t, [p, q, O[i + 1], O[i]], 0, .1 if i % 2 else .07, 'stone', STONE if i % 2 else shade(STONE, .9))
    if not lod:
        k = (a + c) / 2
        prism(t, [(k - .11, top - .05), (k + .11, top - .05), (k + .18, top + .46), (k - .18, top + .46)], .1, .16, 'stone', shade(STONE, 1.1))
        for x0, x1 in ((a - .26, a - .004), (c + .004, c + .26)):
            box(t, x0, x1, 0, .12, SPRING - .24, SPRING + .02, 'stone', STONE, '')
            box(t, x0, x1, 0, .09, -.2, .75, 'stone', '#8a8378')
        for x, s in ((a, 1), (c, -1)):                             # steel guard posts
            t.lathe([(.11, 0), (.11, .85), (.08, .94), (0, .97)], n=8, center=(x - .12 * s, -.34), slot='metal', color='#c9a227')


def bell(m, lod, x, y):
    """The 1888 bell in a frame on a brick plinth."""
    m.box(x - .55, x + .55, y - .75, y + .75, -.4, .55, 'brick', shade(FBRICK, .9), 'd')
    m.box(x - .63, x + .63, y - .83, y + .83, .55, .68, 'stone', STONE, '')
    for s in (-1, 1):
        m.box(x - .08, x + .08, y + s * .52 - .07, y + s * .52 + .07, .68, 1.85, 'metal', DARK, 'd')
    m.box(x - .1, x + .1, y - .65, y + .65, 1.85, 2.0, 'metal', DARK, '')
    bronze = '#8a7445'
    prof = [(.43, .85), (.41, .93), (.31, 1.08), (.25, 1.4), (.21, 1.58), (.1, 1.68), (0, 1.7)]
    m.lathe(prof, n=8 if lod else 16, center=(x, y), slot='metal', color=bronze)
    if not lod:
        m.poly([(x + .40 * math.cos(-i * math.pi / 8), y + .40 * math.sin(-i * math.pi / 8), .9) for i in range(16)], 'metal', '#3d3322')
        m.tube((x, y, 1.69), (x, y, 1.87), .06, n=6, slot='metal', color=DARK)


def siren(m, lod, x, y, zr):
    top = zr + 2.0
    for dx, dy in ((-.45, -.45), (.45, -.45), (.45, .45), (-.45, .45)):
        m.tube((x + dx, y + dy, zr - .03), (x + dx * .25, y + dy * .25, top), .045, n=5, slot='metal', color=METAL)
    m.box(x - .28, x + .28, y - .28, y + .28, top - .03, top + .08, 'metal', METAL, '')
    m.lathe([(0, top + .08), (.3, top + .08), (.3, top + .55), (0, top + .55)], n=8 if lod else 12, center=(x, y), slot='metal', color='#a8a89c')
    m.lathe([(0, top + .55), (.62, top + .6), (.66, top + .68), (.12, top + .86), (0, top + .9)], n=8 if lod else 14, center=(x, y), slot='metal', color='#8f928a')
    if not lod:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            m.tube((x + dx * .26, y + dy * .26, top + .3), (x + dx * .66, y + dy * .66, top + .3), .07, .22, n=10, slot='metal', color='#8f928a', caps=False)
            m.tube((x + dx * .66, y + dy * .66, top + .3), (x + dx * .3, y + dy * .3, top + .3), .2, .055, n=10, slot='metal', color='#33352f', caps=False)
        for k in range(1, 3):
            z = zr + k * .66
            s = .45 * (1 - .75 * (z - zr) / 2.0)
            C = [(x - s, y - s, z), (x + s, y - s, z), (x + s, y + s, z), (x - s, y + s, z)]
            for p, q in zip(C, C[1:] + C[:1]):
                m.tube(p, q, .022, n=4, slot='metal', color=METAL, caps=False)


def station_front(m, lod, H):
    w = Wall((15.51, -5.82), (14.13, 8.27))
    t, L = w.t, w.L
    dw = 3.45
    pier = (L - 3 * dw) / 4
    doors = [(pier + i * (dw + pier), pier + i * (dw + pier) + dw) for i in range(3)]
    ups = [(a, c, 6.05, 8.15) for a, c in bays(L, 5, 1.25, .55)]
    top = SPRING + RISE
    holes = [(a, c, 0, top) for a, c in doors]
    if lod:
        pierced(t, 0, L, 0, H, holes, 'brick', FBRICK)
        x = 0
        for a, c in doors:
            quad(t, x, a, Z0, 0, 0, 'brick', FBRICK)
            x = c
        quad(t, x, L, Z0, 0, 0, 'brick', FBRICK)
        for a, c, zb, zt in ups:
            quad(t, a, c, zb, zt, .03, 'glass', GLASS)
            box(t, a - .1, c + .1, 0, .06, zt, zt + .25, 'stone', STONE)
    else:
        pierced(t, 0, L, 0, H, holes + ups, 'brick', FBRICK)
        x = 0
        for a, c in doors + [(L, L)]:
            quad(t, x, a, Z0, 0, 0, 'brick', FBRICK)
            x = c
        for h in ups:
            sash(t, *h, FBRICK, frame=CREAM, d=.24, cols=3, hood='flat')
    for a, c in doors:
        engine_door(t, a, c, lod)
    # name frieze
    box(t, .55, L - .55, 0, .1, 5.02, 5.66, 'stone', CREAM, 'b')
    if not lod:
        box(t, .5, L - .5, 0, .14, 5.66, 5.76, 'stone', STONE, '')
        box(t, .5, L - .5, 0, .13, 4.93, 5.02, 'stone', STONE, '')
    sign(t, 'Amherst Fire Department', L / 2, -.11, 5.17, .36, color='#2e2a26', style='serif', depth=.025, lod=lod)
    band(t, 0, L, 8.75, lod, STONE, .26)
    if not lod:
        dentils(t, .1, L - .1, 8.62, .12, STONE)
        for u in (0.0, L - .46):                                   # brick quoins at the corners
            z = .75
            while z < 8.4:
                box(t, u, u + .46, 0, .045, z, z + .36, 'brick', shade(FBRICK, 1.12))
                z += .48
        for a, c in bays(L, 5, 1.7, .55):
            panel(t, a, c, 9.24, 9.8, FBRICK)
        for u in (pier + dw + pier / 2, 2 * (pier + dw) + pier / 2):
            box(t, u - .1, u + .1, 0, .18, 2.6, 3.05, 'lit_glass', '#f0d9a0')
            box(t, u - .14, u + .14, 0, .24, 3.05, 3.13, 'metal', DARK, '')
    # raised centre of the parapet with the date
    k = L / 2
    box(t, k - 2.2, k + 2.2, -.28, .08, H + .12, 10.62, 'brick', FBRICK, 'd')
    box(t, k - 2.3, k + 2.3, -.34, .16, 10.62, 10.78, 'stone', STONE, '')
    box(t, k - .75, k + .75, .08, .12, H + .14, 10.55, 'stone', STONE)
    sign(t, '1929', k, -.13, H + .2, .28, color='#3a342c', style='serif', depth=.02, lod=lod)
    w.done(m)


def build_9683(b, lod, m):
    masses = [
        ([(6.82, -6.66), (15.51, -5.82), (14.13, 8.27), (13.54, 8.22), (13.45, 9.14), (6.14, 8.42), (6.23, 7.46)], 10.15, FBRICK),
        ([(-3.74, -4.77), (-3.36, -8.62), (-.9, -8.38), (-.81, -9.3), (7.01, -8.54), (6.82, -6.66), (6.23, 7.46), (-3.81, 6.48)], 9.2, '#85372c'),
        ([(-17.49, -6.12), (-3.74, -4.77), (-3.81, 6.48), (-3.96, 8.03), (-18.33, 2.46)], 4.7, '#7d392e'),
    ]
    two = [(1.1, 3.0), (5.2, 7.3)]
    custom = {(0, 1)}
    sides = {
        (0, 0): dict(floors=[(1.1, 3.1), (6.05, 8.15)], n=3, w=1.15, hood=1, string=5.1, cornice=8.75, extras=[('pipe', .03)]),
        (0, 4): dict(floors=two, n=1, hood='flat'),
        (0, 6): dict(floors=two, n=1),
        (0, 5): dict(floors=[], n=1),
        (1, 0): dict(floors=two, n=1, w=.9),
        (1, 1): dict(floors=two, n=1, w=.9),
        (1, 3): dict(floors=two, n=3, hood=1, string=4.1, extras=[('door', .84), ('pipe', .03)]),
        (1, 4): dict(floors=two, n=1, w=.7),
        (1, 6): dict(floors=two, n=4, hood=1, string=4.1, piers=2, extras=[('meters', .06), ('pipe', .97)]),
        (1, 7): dict(floors=[(5.6, 7.3)], n=4, hood='flat'),
        (2, 0): dict(floors=[(1.7, 3.1)], n=5, extras=[('door', .72), ('louvre', .9), ('pipe', .02)]),
        (2, 3): dict(floors=[(1.7, 3.1)], n=5, extras=[('door', .3), ('meters', .84)]),
        (2, 4): dict(floors=[(1.7, 3.1)], n=2, extras=[('door', .5)]),
    }
    roofs(m, lod, masses, custom, sides)
    station_front(m, lod, 10.15)
    # apron slab under the engine doors
    w = Wall((15.51, -5.82), (14.13, 8.27))
    box(w.t, .4, w.L - .4, 0, 1.5, -.35, .012, 'concrete', '#8f8b83', 'bd')
    w.done(m)
    bell(m, lod, 16.35, -5.55)
    siren(m, lod, 12.6, -2.4, 9.55)
    # chimney, hose drying hatch and units
    m.box(.2, 1.3, 3.6, 4.8, 8.58, 10.7, 'brick', '#7a332a')
    m.box(.08, 1.42, 3.48, 4.92, 10.7, 10.84, 'stone', STONE, '')
    rtu(m, 2.5, -3.0, 8.6, 2.2, 1.6, .9, lod)
    rtu(m, 9.5, 4.5, 9.55, 1.4, 1.1, .65, lod)
    rtu(m, -10.5, -1.5, 4.1, 2.4, 1.7, .95, lod)
    if not lod:
        for x, y, z in ((8, -3, 9.55), (-1.5, 2, 8.6), (4.5, 1.5, 8.6), (-7, 2, 4.1), (-13, -3, 4.1), (-14.5, 1, 4.1)):
            vent(m, x, y, z)
        m.box(-9, -7.6, 2.2, 3.4, 4.08, 4.42, 'glass', '#6b8694')
        m.box(3.6, 4.8, -.6, .6, 8.58, 8.9, 'metal', METAL)
        m.tube((-2.6, -6.4, 8.6), (-2.6, -6.4, 10.9), .03, n=5, slot='metal', color=METAL)


def build(b, lod, m, pieces):
    global GROUND, Z0
    g, up = terrain.around(b['origin'], b['ring']), SEAT[b['id']]
    GROUND = lambda x, y: float(g(x, y)) - up
    Z0 = -3.8 if b['id'] == 'toa-9611' else -1.2
    {'toa-9611': build_9611, 'toa-9643': build_9643, 'toa-9683': build_9683}[b['id']](b, lod, m)
