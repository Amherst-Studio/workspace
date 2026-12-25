"""The row on South Pleasant Street facing Amherst Common: Bank of America (toa-9503), Savings Bank and Antiques /
Williams Block / A. J. Hastings / Jeffery Amherst Bookshop (toa-9438), Hunt Block (toa-9349).

KNOWN     footprint rings, heights, storey counts, years (records). Bank of America, Fresh Side and Collective Copies
          (OpenStreetMap). Collective Copies at 71 South Pleasant and Hastings on Merchants' Row (web search
          summaries). A LoopNet listing (search summary) says the Hunt brothers built 69 South Pleasant in 1881 and a
          fourth floor was added in 1913; that it is the same building as this footprint is assumed. The same
          summaries mention a rear ell behind Hastings, used for storage.
INFERRED  where the four fronts of toa-9438 divide (12.1 + 22.8 + 15.2 m fill the 50.3 m front edge exactly, the
          bookshop takes the 8.6 m south step); which wings are lower; porches in the record taken as awnings.
INVENTED  (game data, a period blend, or nothing seen) bay and window counts, arches, brick colours, cornices,
          awnings, lamps, the Hunt peak, older shop names, and every side and rear wall, fire escape, service door,
          downpipe and piece of roof plant; the bank's column spacing, window strips and doors; blade signs, goods
          in the windows, lanterns. Laughing Dog as a bicycle shop is from memory, not checked.
SLOPES    the ground is engine/terrain.py's. Each shop has its own threshold and sill; the bookshop (a separate timber
          house at the low end) sits 0.7 m lower than its neighbours; the Hunt Block is set 0.6 m down (SEAT); back
          doors and low windows follow the ground on the uphill side.
"""
import math, os, random, sys
import numpy as np
from shapely.geometry import Polygon, box as sbox
from shapely.geometry.polygon import orient
from mesh import Mesh
from letters import sign, blade, width
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine'))
import terrain

NAME = 'south_pleasant_row'
IDS = ['toa-9503', 'toa-9438', 'toa-9349']
BASE = -1.2
SEAT = {'toa-9503': 0., 'toa-9438': 0., 'toa-9349': -.6}
_G = {}


def ground(w, u, o=.25):
    """Ground height (model z) just outside wall w at u."""
    q = w.P(u, o, 0)
    return float(_G['g'](q[0], q[1])) - _G['seat'] + _G.get('lift', 0.)
GLASS = '#2b3b47'
STONE = '#b4aa97'
CREAM = '#ded4ba'
IRON = '#2c2f30'
DARK = '#26282a'
ROOF = '#57585a'
COPPER = '#4f8a7a'


class W:
    """Wall from p0 to p1 (seen from outside u runs left to right); o is metres out of the wall."""
    def __init__(s, m, p0, p1, lod=0):
        s.m, s.lod = m, lod
        s.p = np.array(p0, float)
        d = np.array(p1, float) - s.p
        s.L = float(np.hypot(*d))
        s.t = d / s.L
        s.n = np.array([s.t[1], -s.t[0]])
        s.yaw = math.atan2(s.t[1], s.t[0])

    def P(s, u, o, z):
        q = s.p + s.t * u + s.n * o
        return (q[0], q[1], z)

    def face(s, pts, o, slot, col):
        s.m.poly([s.P(u, o, z) for u, z in pts], slot, col)

    def quad(s, u0, u1, z0, z1, o, slot, col):
        s.face([(u0, z0), (u1, z0), (u1, z1), (u0, z1)], o, slot, col)

    def box(s, u0, u1, o0, o1, z0, z1, slot, col, skip='b'):
        t = Mesh()
        t.box(u0, u1, -o1, -o0, z0, z1, slot, col, skip)
        s.m.add(t, (s.p[0], s.p[1], 0), s.yaw)

    def text(s, text, u, o, z, h, col, style='sans', depth=.04, fit=None):
        if fit:
            h = min(h, fit / width(text, 1.0, style))
        q = s.P(u, o, 0)
        sign(s.m, text, q[0], q[1], z, h, s.yaw, depth, 'paint', col, style, s.lod)

    def pierced(s, z0, z1, holes, slot, col, u0=0.0, u1=None):
        u1 = s.L if u1 is None else u1
        holes = [h for h in holes if h[1] > u0 and h[0] < u1]
        cuts = sorted({u0, u1, *[h[0] for h in holes], *[h[1] for h in holes]})
        cuts = [c for c in cuts if u0 - 1e-6 <= c <= u1 + 1e-6]
        for a, b in zip(cuts, cuts[1:]):
            if b - a < 1e-4:
                continue
            z = z0
            for h in sorted((h for h in holes if h[0] <= a + 1e-5 and h[1] >= b - 1e-5), key=lambda h: h[2]):
                if h[2] > z + 1e-4:
                    s.quad(a, b, z, min(h[2], z1), 0, slot, col)
                z = max(z, h[3])
            if z1 > z + 1e-4:
                s.quad(a, b, z, z1, 0, slot, col)

    def reveal(s, u0, u1, z0, z1, d, slot, col, top=True):
        m = s.m
        m.poly([s.P(u0, 0, z0), s.P(u0, -d, z0), s.P(u0, -d, z1), s.P(u0, 0, z1)], slot, col)
        m.poly([s.P(u1, -d, z0), s.P(u1, 0, z0), s.P(u1, 0, z1), s.P(u1, -d, z1)], slot, col)
        if top:
            m.poly([s.P(u0, -d, z1), s.P(u1, -d, z1), s.P(u1, 0, z1), s.P(u0, 0, z1)], slot, col)
        m.poly([s.P(u0, 0, z0), s.P(u1, 0, z0), s.P(u1, -d, z0), s.P(u0, -d, z0)], slot, col)


def arc(u, wd, zs, rise, n=8):
    """Points from the left spring to the right spring of an elliptical arch."""
    return [(u - wd / 2 * math.cos(math.pi * i / n), zs + rise * math.sin(math.pi * i / n)) for i in range(n + 1)]


def window(w, holes, u, z0, z1, wd, wall=('brick', '#8a4030'), frame=CREAM, lintel=STONE, rise=0.0, d=.22,
           head='flat', panes=1, rng=None):
    """Cuts its own hole into `holes` and draws reveal, glass, sash, sill and head. z1 is the spring of an arch."""
    a, b = u - wd / 2, u + wd / 2
    if w.lod:
        w.quad(a, b, z0, z1 + rise * .8, .015, 'glass', GLASS)
        return
    top = z1 + rise
    holes.append((a, b, z0, top))
    f = .07
    o = -d + .04
    w.reveal(a, b, z0, z1, d, *wall, top=not rise)
    w.quad(a, b, z0, z1, -d, 'glass', GLASS)
    if rise:
        pts = arc(u, wd, z1, rise)
        half = len(pts) // 2
        w.face([*pts[:half + 1], (a, top)], 0, *wall)
        w.face([*pts[half:], (b, top)], 0, *wall)
        for (ua, za), (ub, zb) in zip(pts, pts[1:]):
            w.m.poly([w.P(ua, -d, za), w.P(ub, -d, zb), w.P(ub, 0, zb), w.P(ua, 0, za)], *wall)
        w.face([(a, z1), (b, z1), *pts[::-1][1:-1]], -d, 'glass', GLASS)
        k = lambda p, s: (u + (p[0] - u) * s, z1 + (p[1] - z1) * s)
        for p, q in zip(pts, pts[1:]):                          # fanlight frame and stone archivolt
            w.face([k(p, .88), k(q, .88), q, p], o, 'paint', frame)
            pi = (u + (p[0] - u) * (1 + .36 / wd), z1 + (p[1] - z1) * (1 + .2 / rise))
            qi = (u + (q[0] - u) * (1 + .36 / wd), z1 + (q[1] - z1) * (1 + .2 / rise))
            w.face([p, q, qi, pi], .06, 'stone', lintel)
            w.m.poly([w.P(pi[0], .06, pi[1]), w.P(qi[0], .06, qi[1]), w.P(qi[0], 0, qi[1]), w.P(pi[0], 0, pi[1])], 'stone', lintel)
        w.box(u - .09, u + .09, 0, .11, top - .04, top + .26, 'stone', CREAM)
        for x in (a - .12, b - .06):
            w.box(x, x + .18, 0, .09, z1 - .12, z1 + .02, 'stone', CREAM)
    else:
        top = z1
        if head == 'hood':
            w.box(a - .14, b + .14, 0, .15, z1 + .14, z1 + .27, 'stone', CREAM, 'b')
            w.box(a - .08, b + .08, 0, .07, z1 - .012, z1 + .14, 'stone', lintel, 'bu')
            for x in (a - .12, b + .02):
                w.box(x, x + .1, 0, .09, z1 - .14, z1 + .14, 'stone', lintel, 'bu')
        else:
            w.box(a - .1, b + .1, 0, .045, z1 - .012, z1 + .24, 'stone', lintel, 'b')
    mid = z0 + (top - z0) * .5
    w.quad(a, a + f, z0, z1, o, 'paint', frame)
    w.quad(b - f, b, z0, z1, o, 'paint', frame)
    w.quad(a + f, b - f, z1 - f, z1, o, 'paint', frame)
    w.quad(a + f, b - f, z0, z0 + f * 1.3, o, 'paint', frame)
    w.box(a + f, b - f, -d, o + .02, mid - .04, mid + .04, 'paint', frame, 'blr')
    for i in range(panes):
        x = a + wd * (i + 1) / (panes + 1)
        w.quad(x - .018, x + .018, z0 + f * 1.3, mid - .04, o - .012, 'paint', frame)
        w.quad(x - .018, x + .018, mid + .04, z1 - f, o - .012, 'paint', frame)
    if rng and rng.random() < .4:
        w.quad(a + f, b - f, z1 - f - rng.uniform(.3, .8), z1 - f, -d + .012, 'paint', rng.choice(['#c9c0a8', '#aaa593', '#848f8b']))
    w.box(a - .1, b + .1, -d + .04, .12, z0 - .13, z0 + .012, 'stone', lintel, 'b')


def awning(w, a, b, col, stripe=None, top=3.38, drop=.62, out=1.1):
    n = max(2, round((b - a) / .36)) if stripe else 1
    zf = top - drop
    for i in range(n):
        u0, u1 = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
        c = stripe if (stripe and i % 2) else col
        w.m.poly([w.P(u0, out, zf), w.P(u1, out, zf), w.P(u1, .12, top), w.P(u0, .12, top)], 'paint', c)
        w.quad(u0, u1, zf - .17, zf, out, 'paint', c)
        if w.lod:
            continue
        um = (u0 + u1) / 2
        w.face([(u0, zf - .17), (um, zf - .24), (u1, zf - .17)], out, 'paint', c) if stripe else None
    if w.lod:
        return
    under = '#7f7a6c'
    w.m.poly([w.P(a, .12, top - .012), w.P(b, .12, top - .012), w.P(b, out - .008, zf - .012), w.P(a, out - .008, zf - .012)], 'paint', under)
    w.m.poly([w.P(b, out - .012, zf - .17), w.P(a, out - .012, zf - .17), w.P(a, out - .012, zf - .012), w.P(b, out - .012, zf - .012)], 'paint', under)
    for u, side in ((a, -1), (b, 1)):
        for uu, c, facing in ((u, col, side), (u - .012 * side, under, -side)):
            tri = [w.P(uu, .12, zf - .012), w.P(uu, out - .02, zf - .012), w.P(uu, .12, top - .03)]
            w.m.poly(tri if facing > 0 else tri[::-1], 'paint', c)


def door(w, u, d, col, wd=.95, h=2.15, glazed=True, z0=.0):
    a, b = u - wd / 2, u + wd / 2
    w.quad(a - .08, a, z0, z0 + h + .07, -d, 'paint', CREAM)
    w.quad(b, b + .08, z0, z0 + h + .07, -d, 'paint', CREAM)
    w.quad(a, b, z0 + h, z0 + h + .07, -d, 'paint', CREAM)
    w.quad(a, b, z0, z0 + h, -d - .025, 'wood', col)
    if glazed:
        w.quad(a + .13, b - .13, z0 + .95, z0 + h - .14, -d - .012, 'glass', GLASS)
    w.box(b - .17, b - .11, -d - .02, -d + .05, z0 + .95, z0 + 1.12, 'metal', '#b59d62')


def goods(w, x0, x1, z0, kind, rng):
    """What stands behind the glass: shelves of books, or plinths, frames and lamps. All just in front of the pane."""
    COL = ['#8a5146', '#b59a5e', '#5d7a68', '#54708f', '#c9bfa6', '#7d6a86', '#a8704a']
    w.quad(x0, x1, 2.86, 3.02, -.229, 'lit_glass', '#8d8266')                       # ceiling light seen inside
    if kind == 'books':
        for k, sz in enumerate((z0 + .12, z0 + .66, z0 + 1.2)):
            w.quad(x0 + .05, x1 - .05, sz - .05, sz, -.226, 'wood', '#8a6a48')
            u = x0 + .14
            while u < x1 - .4:
                wd = rng.uniform(.22, .44)
                w.quad(u, u + wd, sz, sz + rng.uniform(.2, .4), -.228 + .003 * (k % 2), 'paint', rng.choice(COL))
                u += wd + (.02 if rng.random() < .75 else .3)
        return
    if kind == 'bikes':
        def bar(a, b, col, o=-.212, t=.022):
            (ua, za), (ub, zb) = a, b
            d = math.hypot(ub - ua, zb - za)
            nu, nz = -(zb - za) / d * t, (ub - ua) / d * t
            w.face([(ua - nu, za - nz), (ub - nu, zb - nz), (ub + nu, zb + nz), (ua + nu, za + nz)], o, 'paint', col)
        n = max(1, int((x1 - x0 - .2) / 1.55))
        for i in range(n):
            u = x0 + (x1 - x0) * (i + .5) / n
            col, z = rng.choice(['#b23b2c', '#d0a52e', '#3f7fa0', '#d9d5c9']), z0 + .36
            for cu in (u - .44, u + .44):
                ring = [(cu + .3 * math.cos(k * math.pi / 5), z + .3 * math.sin(k * math.pi / 5)) for k in range(10)]
                for k in range(10):
                    bar(ring[k], ring[(k + 1) % 10], '#a9aca8', -.216, .02)
            bb, seat_, head = (u - .04, z), (u - .16, z + .36), (u + .27, z + .34)
            for k, (a, b) in enumerate((((u - .44, z), bb), (bb, seat_), (seat_, (u - .44, z)), (bb, head), (seat_, head), (head, (u + .44, z)))):
                bar(a, b, col, -.21 + .0045 * k)
            bar((u - .25, z + .42), (u - .07, z + .42), '#222222', -.202, .03)
            bar((u + .22, z + .46), (u + .36, z + .46), '#222222', -.2, .018)
            w.quad(u - .65, u + .65, z - .35, z - .3, -.224, 'wood', '#8a6a48')
        return
    u = x0 + .16
    while u < x1 - .7:
        wd = rng.uniform(.34, .6)
        h = rng.uniform(.25, .7)
        w.box(u, u + wd, -.232, -.2, z0, z0 + h, 'wood', rng.choice(['#8a6a48', '#6d5b48', '#b0a48a']), 'bdlr')
        t = z0 + h
        for i in range(rng.randint(1, 3)):
            x = u + wd * (i + .5) / 3
            w.face([(x - .08, t), (x + .08, t), (x + .05, t + rng.uniform(.2, .42)), (x - .05, t + rng.uniform(.2, .42))],
                   -.216 + .006 * i, 'paint', rng.choice(COL))
        if rng.random() < .55:
            fz = z0 + rng.uniform(1.25, 1.55)
            w.quad(u, u + wd, fz, fz + .55, -.23, 'paint', '#d9d2bd')
            w.quad(u + .06, u + wd - .06, fz + .06, fz + .49, -.227, 'paint', rng.choice(COL))
        u += wd + rng.uniform(.18, .4)


def shop(w, holes, a, b, name, rng, frame, ink=CREAM, band=None, awn=None, door_at=.5, serif=False, awn_at=None,
         kind='goods', sill=None):
    """One tenant between u=a and u=b. The threshold and each window's sill follow the ground; the sign stays level."""
    a2, b2 = a + .34, b - .34
    if w.lod:
        w.quad(a2, b2, .5, 3.3, .02, 'glass', GLASS)
        w.quad(a2, b2, 3.46, 4.08, .03, 'paint', band or frame)
        if awn:
            awning(w, *(awn_at or (a2, b2)), *awn)
        return
    dw = 1.45
    du = a2 + dw / 2 + (b2 - a2 - dw) * door_at
    d0 = ground(w, du) + .06
    holes.append((du - dw / 2, du + dw / 2, d0, 3.35))
    di = .85
    w.reveal(du - dw / 2, du + dw / 2, d0, 3.35, di, 'paint', frame)
    door(w, du, di, frame, z0=d0 + .02)
    w.quad(du - dw / 2, du - .555, d0, 3.35, -di - .004, 'paint', frame)
    w.quad(du + .555, du + dw / 2, d0, 3.35, -di - .004, 'paint', frame)
    w.quad(du - .555, du + .555, d0 + 2.24, 3.35, -di - .012, 'glass', GLASS)
    w.box(du - dw / 2, du + dw / 2, -di + .02, .12, d0 - .3, d0 + .016, 'stone', '#8f877a', 'bd')
    w.quad(du - .2, du + .2, d0 + 1.35, d0 + 1.55, -di - .008, 'paint', '#d9d2bd')          # OPEN card
    w.text('OPEN', du, -di - .006, d0 + 1.41, .08, '#8a2d22', depth=.004)
    for x0, x1 in ((a2, du - dw / 2 - .14), (du + dw / 2 + .14, b2)):
        if x1 - x0 < .5:
            continue
        g = max(ground(w, x0 + .2), ground(w, (x0 + x1) / 2), ground(w, x1 - .2))
        low = min(ground(w, x0), ground(w, x1))
        z0 = g + .52 if sill is None else sill
        holes.append((x0, x1, z0, 3.35))
        w.reveal(x0, x1, z0, 3.35, .24, 'paint', frame)
        w.quad(x0, x1, z0, 3.35, -.24, 'glass', GLASS)
        goods(w, x0, x1, z0, kind, rng)
        n = max(1, round((x1 - x0) / 1.35))
        for i in range(n + 1):
            u = x0 + (x1 - x0) * i / n
            u0, u1 = max(x0, u - .035), min(x1, u + .035)
            w.box(u0, u1, -.23, -.12, z0, 3.35, 'metal', frame, 'bud')
        w.box(x0 + .035, x1 - .035, -.225, -.13, 2.62, 2.72, 'metal', frame, 'blr')
        w.box(x0 - .06, x1 + .06, -.04, .08, z0 - .11, z0 + .012, 'stone', STONE, 'b')
        w.quad(x0, x1, low - .2, z0 - .11, .012, 'paint', frame)                          # stall riser
        if z0 - .11 - g > .25:
            for i in range(n):
                u0 = x0 + (x1 - x0) * i / n
                w.box(u0 + .1, u0 + (x1 - x0) / n - .1, .012, .032, g + .1, z0 - .2, 'paint', frame, 'b')
    w.box(a2 - .06, b2 + .06, 0, .13, 3.46, 4.08, 'paint', band or frame)
    w.text(name, (a2 + b2) / 2, .135, 3.6, .36, ink, 'serif' if serif else 'sans', .035, fit=b2 - a2 - .35)
    w.box(a2 - .12, b2 + .12, 0, .22, 4.08, 4.172, 'paint', CREAM)
    if awn:
        au = awn_at or (a2, b2)
        clear = max(ground(w, au[0], 1.0), ground(w, au[1], 1.0)) + 2.32          # head height under the valance
        drop = min(.62, max(.3, 3.38 - .24 - clear))
        awning(w, *au, *awn, drop=drop)


def hang(w, u, text, band, ink='#f0e6c6'):
    """A board on an iron bracket, read from along the pavement."""
    if w.lod:
        return
    q = w.P(u, 0, 0)
    blade(w.m, text, q[0], q[1], 4.62, .24, w.yaw, .008, 'paint', ink, 'sans', 0, band, standoff=.16)


def cornice(w, z, col, out=.45, brackets=1.2, h=.62, a=0.0, b=None, dent=False, trim=None):
    b = w.L if b is None else b
    trim = trim or col
    if w.lod:
        w.box(a, b, 0, out * .7, z - h, z, 'paint', col, 'b')
        return
    w.box(a, b, 0, out * .3, z - h, z - h * .62, 'paint', trim, 'b')
    w.box(a, b, 0, out * .5, z - h * .42, z - h * .24, 'paint', col, 'b')
    w.box(a, b, 0, out, z - h * .24, z - h * .08, 'paint', col, 'b')
    w.box(a, b, 0, out * 1.12, z - h * .08, z, 'paint', trim, 'b')
    n = max(2, round((b - a) / brackets))
    for i in range(n + 1):
        u = a + .14 + (b - a - .28) * i / n
        w.box(u - .075, u + .075, out * .3 - .02, out * .86, z - h * .62, z - h * .244, 'wood', trim, 'bu')
        w.box(u - .055, u + .055, 0, out * .44, z - h - .28, z - h * .62, 'wood', trim, 'bu')
    if dent:
        u = a + .42
        while u < b - .42:
            if min(abs(u - (a + .14 + (b - a - .28) * i / n)) for i in range(n + 1)) > .18:
                w.box(u - .06, u + .06, out * .28, out * .48, z - h * .6, z - h * .424, 'wood', trim, 'bu')
            u += .27


def corner_ends(ring, p0, p1, L):
    """(a, b) for a parapet on edge p0-p1: run 0.3 m past a concave corner so the two inner faces meet."""
    P = [tuple(q) for q in ring]
    a, b = 0.0, L

    def concave(i):
        x, y, z = np.array(P[i - 1]), np.array(P[i]), np.array(P[(i + 1) % len(P)])
        u, v = y - x, z - y
        return u[0] * v[1] - u[1] * v[0] < -.1

    if tuple(p0) in P and concave(P.index(tuple(p0))):
        a = -.3
    if tuple(p1) in P and concave(P.index(tuple(p1))):
        b = L + .3
    return a, b


def parapet(w, roof, top, col, k=0, a=0.0, b=None, cope=STONE):
    """Back face of the wall above the roof, and a stone coping."""
    b = w.L if b is None else b
    j = .006 * (k % 5)
    w.m.poly([w.P(b, -.3, roof), w.P(a, -.3, roof), w.P(a, -.3, top), w.P(b, -.3, top)], 'brick', col)
    w.box(a, b, -.34, .08, top + j, top + .13 + j, 'stone', cope, '')


def flatroof(m, poly, z, col=ROOF):
    for g in getattr(poly, 'geoms', [poly]):
        if g.geom_type == 'Polygon' and g.area > .5:
            c = list(orient(g, 1.).exterior.coords)[:-1]
            m.poly([(x, y, z) for x, y in c], 'roof_membrane', col)


def lamp(w, u, z):
    """Copper gooseneck lamp over a shop sign."""
    w.m.tube(w.P(u, 0, z), w.P(u, .34, z + .2), .025, n=5, slot='metal', color=COPPER, caps=False)
    w.m.tube(w.P(u, .34, z + .2), w.P(u, .52, z + .05), .025, n=5, slot='metal', color=COPPER, caps=False)
    w.m.tube(w.P(u, .52, z - .12), w.P(u, .52, z + .07), .17, .04, n=8, slot='metal', color=COPPER)


def pipe(w, u, z1, col='#4a4d4c'):
    w.box(u - .06, u + .06, .02, .14, -.6, z1, 'metal', col, 'bd')
    w.box(u - .15, u + .15, 0, .24, z1, z1 + .3, 'metal', col)


def service(w, holes, u, col='#4f5a55', wall=None, z0=0.):
    """Steel back door with a step, a light and a little hood."""
    holes.append((u - .58, u + .58, z0, z0 + 2.3))
    w.reveal(u - .58, u + .58, z0, z0 + 2.3, .2, *wall)
    w.quad(u - .58, u + .58, z0, z0 + 2.3, -.2, 'metal', col)
    w.box(u - .5, u + .5, -.2, -.17, z0 + .03, z0 + 2.15, 'metal', col)
    w.box(u + .3, u + .4, -.17, -.12, z0 + 1.0, z0 + 1.06, 'metal', '#b9bbb8')
    w.box(u - .8, u + .8, 0, .7, z0 + 2.38, z0 + 2.48, 'metal', '#45484a')
    w.box(u - .12, u + .12, 0, .14, z0 + 2.55, z0 + 2.75, 'glass', '#cfc9a8')
    w.box(u - .85, u + .85, 0, .75, z0 - .35, z0 + .05, 'concrete', '#97948c', 'bd')


def meters(w, u):
    g = max(0., ground(w, u + .6))
    w = Raised(w, g) if g else w
    for i in range(3):
        x = u + i * .42
        w.box(x, x + .3, 0, .16, 1.15, 1.6, 'metal', '#878b89')
        w.box(x + .13, x + .17, .02, .06, 1.6, 3.2, 'metal', '#6b6f6e', 'bud')
    w.box(u - .05, u + 1.2, .02, .09, 3.2, 3.3, 'metal', '#6b6f6e')


class Raised:
    """A wall view whose boxes are lifted by dz (for things that stand on higher ground)."""
    def __init__(s, w, dz):
        s.w, s.dz = w, dz

    def box(s, u0, u1, o0, o1, z0, z1, *a):
        s.w.box(u0, u1, o0, o1, z0 + s.dz, z1 + s.dz, *a)


def backwall(w, z1, col, floors, step=3.0, doors=(), pipes=(), met=None, wd=.95, rng=None, slot='brick', base=True, lin=STONE):
    """A side or rear wall: segment-headed sash in rows, service doors, pipes and meters."""
    holes = []
    if w.L > 2.2:
        n = max(1, int((w.L - .8) / step))
        us = [.4 + (w.L - .8) * (i + .5) / n for i in range(n)]
        for fi, (z0, za) in enumerate(floors):
            for i, u in enumerate(us):
                if fi == 0 and z0 < 2 and (not base or any(abs(u - d) < 1.5 for d in doors) or (met is not None and met - .8 < u < met + 2)):
                    continue
                zz = z0
                if z0 < 2:
                    zz = max(z0, ground(w, u) + .3)
                    if za - zz < .7:
                        continue
                window(w, holes, u, zz, za, wd, (slot, col), '#c6c0ae', lin, d=.16, panes=0 if i % 3 else 1, rng=rng)
    if not w.lod:
        for d in doors:
            service(w, holes, d, wall=(slot, col), z0=max(0., ground(w, d) + .05) if ground(w, d) > -.15 else 0.)
        for u in pipes:
            pipe(w, u, z1 - .7)
        if met is not None:
            meters(w, met)
    w.pierced(BASE, z1, holes, slot, col)


def rtu(m, x, y, z, sx, sy, h, col='#a3a6a2'):
    m.box(x - sx / 2, x + sx / 2, y - sy / 2, y + sy / 2, z - .02, z + .2, 'metal', '#5d605f', 'd')
    m.box(x - sx / 2 - .08, x + sx / 2 + .08, y - sy / 2 - .08, y + sy / 2 + .08, z + .2, z + h, 'metal_panel', col)
    m.box(x - sx * .3, x + sx * .1, y - sy / 2 - .14, y - sy / 2 - .08, z + .35, z + h - .15, 'metal', '#55585a', 'b')
    m.lathe([(min(sx, sy) * .28, z + h), (min(sx, sy) * .28, z + h + .12), (0, z + h + .14)], 10, (x + sx * .18, y), 'metal', '#4b4e50')


def vent(m, x, y, z, h=.7):
    m.tube((x, y, z), (x, y, z + h), .11, n=6, slot='metal', color='#7f8381', caps=False)
    m.lathe([(.2, z + h), (0, z + h + .14)], 6, (x, y), 'metal', '#6b6f6e')


def chimney(m, x, y, z0, z1, col):
    m.box(x - .45, x + .45, y - .32, y + .32, z0, z1, 'brick', col, 'd')
    m.box(x - .53, x + .53, y - .4, y + .4, z1, z1 + .14, 'stone', STONE)
    for d in (-.2, .2):
        m.lathe([(.11, z1 + .14), (.1, z1 + .42), (0, z1 + .42)], 6, (x + d, y), 'brick', '#8d5034')


def mitre(ring, d):
    """Each corner of a counter-clockwise ring moved d metres outward along both its edges."""
    P = np.array(ring, float)
    out = []
    for i in range(len(P)):
        a, b, c = P[i - 1], P[i], P[(i + 1) % len(P)]
        t0 = (b - a) / np.linalg.norm(b - a)
        t1 = (c - b) / np.linalg.norm(c - b)
        n0 = np.array([t0[1], -t0[0]])
        n1 = np.array([t1[1], -t1[0]])
        out.append(b + d * (n0 + n1) / max(1 + n0 @ n1, .25))
    return out


def ringband(m, ring, di, do, z0, z1, slot, col, under=True):
    A, B = mitre(ring, di), mitre(ring, do)
    n = len(ring)
    for i in range(n):
        j = (i + 1) % n
        m.poly([(*B[i], z0), (*B[j], z0), (*B[j], z1), (*B[i], z1)], slot, col)
        m.poly([(*A[j], z0), (*A[i], z0), (*A[i], z1), (*A[j], z1)], slot, col)
        m.poly([(*B[i], z1), (*B[j], z1), (*A[j], z1), (*A[i], z1)], slot, col)
        if under:
            m.poly([(*A[i], z0), (*A[j], z0), (*B[j], z0), (*B[i], z0)], slot, col)


# ---------------------------------------------------------------------------------------------- Bank of America
def bank(ring, lod, m):
    brick, white, bronze = '#6e332a', '#d9d5c9', '#4d4136'
    BLUE = '#17357a'
    Z0, TOP, ROOFZ = 6.05, 8.5, 7.9
    n = len(ring)
    PORCH = 8                                    # the long north-east face
    for i in range(n):
        w = W(m, ring[i], ring[(i + 1) % n], lod)
        holes = []
        if i == PORCH:
            portico(w, white, bronze, brick, Z0)
            continue
        if i == 1:                               # against the Savings Bank
            w.quad(0, w.L, BASE, Z0, 0, 'brick', brick)
            continue
        strips = []
        if i == 14:                              # long back, to the car park
            strips = [(u, .75, 1.0, 5.3) for u in (4.2, 9.0, 13.8, 18.6)]
        elif i == 2:                             # east, facing the Common
            strips = [(1.35, .72, .55, Z0), (3.0, .72, .55, Z0), (8.4, .72, .55, Z0)]
        elif w.L > 7.0:
            strips = [(w.L * (k + .5) / 3, .72, .55, Z0) for k in range(3)]
        elif w.L > 3.0:
            strips = [(w.L / 2 if i % 2 == 0 else w.L - 1.0, .72, .55, Z0)]
        for u, wd, z0, z1 in strips:
            a, b = u - wd / 2, u + wd / 2
            if lod:
                w.quad(a, b, z0, z1, .02, 'glass', GLASS)
                continue
            holes.append((a, b, z0, z1))
            w.reveal(a, b, z0, z1, .34, 'brick', '#5a2821', top=z1 < Z0)
            w.quad(a, b, z0, z1, -.34, 'glass', GLASS)
            for x in (a, b - .06):
                w.box(x, x + .06, -.33, -.24, z0, z1, 'metal', bronze, 'bud')
            for z in (z0, 2.45, 3.55, z1 - .08):
                w.box(a + .06, b - .06, -.33, -.25, z, z + .08, 'metal', bronze, 'blr')
            w.box(a + .06, b - .06, -.338, -.29, 2.53, 3.55, 'metal_panel', '#3d342c', 'blr')
            w.box(a - .08, b + .08, -.1, .09, z0 - .14, z0 + .012, 'concrete', white, 'b')
        if i == 14 and not lod:
            service(w, holes, 24.2, '#6b5a47', ('brick', brick), z0=max(0., ground(w, 24.2) + .05))
            meters(w, 26.6)
            for u in (1.0, 29.0):
                pipe(w, u, 5.6)
        if not lod and i != 1:                   # soldier course, and lanterns and vents on the plain faces
            w.box(.008, w.L - .008, 0, .025 + .004 * (i % 2), 5.62, 5.86, 'brick', '#571f1a', 'b') if not strips else None
            if not strips:
                x = w.L / 2
                w.box(x - .09, x + .09, 0, .16, 2.35, 2.75, 'metal', '#3a3d3e')
                w.box(x - .06, x + .06, .16, .19, 2.4, 2.66, 'lit_glass', '#d8cc9c', 'b')
        if i == 14 and not lod:
            for u in (6.6, 16.2):
                w.box(u - .55, u + .55, 0, .06, 3.9, 4.6, 'metal', '#77736b')
                for k in range(5):
                    w.box(u - .5, u + .5, .06, .09, 3.97 + k * .12, 4.02 + k * .12, 'metal', '#4f4c46', 'b')
        if i == 2 and not lod:                   # night deposit and cash machine
            w.box(4.3, 6.2, 0, .1, .85, 2.35, 'metal_panel', '#8c8f90')
            w.box(4.55, 5.35, .1, .13, 1.35, 1.95, 'glass', '#1f3350', 'b')
            w.box(4.5, 5.45, .1, .24, 1.1, 1.22, 'metal', '#565a5c', 'b')
            w.box(5.55, 6.0, .1, .15, 1.2, 1.9, 'metal', '#6d7173', 'b')
            w.box(4.1, 6.4, 0, .55, 2.55, 2.68, 'metal', bronze)
            w.text('24 Hour Banking', 5.25, .02, 2.82, .2, white, depth=.025)
        w.pierced(BASE, Z0, holes, 'brick', brick)
        if not lod and i != 1:
            w.box(.006, w.L - .006, 0, .07, -.75, .42 + .006 * (i % 3), 'concrete', '#9b968a', 'bd')
    # the deep white fascia, with its shadow line, joint and cap
    ringband(m, ring, -.3, .34, Z0, 8.3, 'concrete', white)
    ringband(m, ring, -.34, .44, 8.3 + .006, TOP, 'concrete', '#bcb8ac')
    if not lod:
        ringband(m, ring, .345, .39, Z0 + .012, Z0 + .2, 'concrete', '#a8a498', under=True)
        for i in range(n):
            w = W(m, ring[i], ring[(i + 1) % n])
            k = int(w.L / 2.4)
            for j in range(1, k + 1):
                u = w.L * j / (k + 1)
                if i not in (2, PORCH):
                    w.quad(u - .012, u + .012, Z0 + .22, 8.28, .346, 'paint', '#7d7a72')
    flatroof(m, Polygon(mitre(ring, -.3)), ROOFZ)
    for i in (2, PORCH):
        w = W(m, ring[i], ring[(i + 1) % n], lod)
        w.text('BANK OF AMERICA', w.L / 2, .35, 6.85, .72, BLUE, depth=.07, fit=w.L - .9)
    if not lod:
        rtu(m, -3.0, 3.5, ROOFZ, 2.2, 1.6, 1.15)
        rtu(m, 1.5, -5.5, ROOFZ, 1.6, 1.3, .9)
        m.box(-9.6, -7.4, 4.4, 6.6, ROOFZ, ROOFZ + .5, 'metal', '#767a79', 'd')
        for x, y in ((4, 3), (6.5, 0), (-6, -0.5), (3, -10)):
            vent(m, x, y, ROOFZ, .45)


def portico(w, white, bronze, brick, Z0):
    """Glass lobby set back behind four square white columns."""
    D = 1.45
    L = w.L
    if w.lod:
        w.quad(0, L, 0, Z0, -.3, 'glass', GLASS)
        for u in (.3, L / 3 + .1, 2 * L / 3 - .1, L - .3):
            w.box(u - .28, u + .28, -.3, .1, 0, Z0, 'concrete', white, 'bud')
        return
    w.reveal(0, L, .12, Z0, D, 'brick', brick, top=False)
    w.m.poly([w.P(0, -D, Z0 - .006), w.P(L, -D, Z0 - .006), w.P(L, 0, Z0 - .006), w.P(0, 0, Z0 - .006)], 'concrete', white)
    w.quad(0, L, BASE, .12, 0, 'concrete', '#8f8b81')
    w.m.poly([w.P(0, 0, .126), w.P(L, 0, .126), w.P(L, -D, .126), w.P(0, -D, .126)], 'concrete', '#8f8b81')
    w.quad(0, L, .12, Z0, -D, 'glass', GLASS)
    ps = [.3, L / 3 + .1, 2 * L / 3 - .1, L - .3]
    for u in ps:
        w.box(u - .28, u + .28, -.56, -.004, .12, Z0, 'concrete', white, 'du')
        w.box(u - .35, u + .35, -.63, .06, .12, .42, 'concrete', '#b5b1a5', 'd')
    for i in range(9):
        x = .045 + (L - .09) * i / 8
        w.box(x - .035, x + .035, -D, -D + .1, .12, Z0 - .02, 'metal', bronze, 'bud')
    for z in (.125, 2.7, 3.6, Z0 - .115):
        w.box(.01, L - .01, -D, -D + .075, z, z + .1, 'metal', bronze, 'blrd')
    w.box(0, L, -D, -D + .085, 2.8, 3.6, 'metal_panel', '#43392f', 'blr')
    g = max(ground(w, u, .7) for u in (1.0, L / 2, L - 1.0))
    low = min(ground(w, u, .7) for u in (1.0, L / 2, L - 1.0))
    z, o, k = .12, .0, 0                                        # steps down to the pavement
    while z - .17 > low - .1 and k < 4:
        z, o, k = z - .17, o + .3, k + 1
        w.box(.95 + .004 * k, L - .95 - .004 * k, 0, .45 + o, z - .3, z, 'concrete', '#a5a197', 'bd')
    for u in (1.5, L - 1.5):                                   # handrails
        w.m.tube(w.P(u, .05, 1.05), w.P(u, .45 + o, z + .92), .028, n=5, slot='metal', color=bronze, caps=True)
        for oo, zz in ((.1, .12), (.4 + o, z)):
            w.m.tube(w.P(u, oo, zz - .05), w.P(u, oo, zz + .92), .022, n=4, slot='metal', color=bronze, caps=False)
    for u in (L / 2 - .5, L / 2 + .5):                         # pair of glass doors
        w.box(u - .49, u - .42, -D, -D + .14, .12, 2.7, 'metal', '#8d7a5c', 'bd')
        w.box(u + .42, u + .49, -D, -D + .14, .12, 2.7, 'metal', '#8d7a5c', 'bd')
        w.box(u - .42, u + .42, -D, -D + .13, .12, .34, 'metal', '#8d7a5c', 'blr')
        w.box(u - .3, u + .3, -D + .1, -D + .18, 1.05, 1.12, 'metal', '#c2b291')
    for u in (L * .2, L * .5, L * .8):
        w.box(u - .18, u + .18, -.95, -.6, Z0 - .05, Z0 - .006, 'lit_glass', '#e8ddb8', 'u')
    for u in (1.6, L - 1.6):                                   # planters
        w.box(u - .45, u + .45, -.9, -.35, .12, .65, 'concrete', '#8d897f', 'd')
        w.box(u - .38, u + .38, -.83, -.42, .65, .9, 'paint', '#40573a', 'd')


# ---------------------------------------------------------------------------------- the four fronts of toa-9438
def row(ring, lod, m, pieces):
    R = ring
    n = len(R)
    poly = Polygon(R)
    rng = random.Random(1880)
    front = W(m, R[11], R[12], lod)
    H, S = R[0][1] - R[11][1], 38.15                     # Hastings ends at the rear ell's north face; Savings begins (u)
    fx = lambda y: R[11][0] + (R[12][0] - R[11][0]) * (y - R[11][1]) / (R[12][1] - R[11][1])
    yH = R[11][1] + H
    yS = R[11][1] + S
    TH, TW, TS, TE, TN = 12.1, 13.3, 12.6, 7.4, 8.2
    c_has, c_wil, c_sav = '#c3ac7e', '#6b2b25', '#923c2c'

    # ----- A. J. Hastings: cream brick, eight bays
    w, holes = front, []
    bays = [H * (i + .5) / 8 for i in range(8)]
    for u in bays:
        window(w, holes, u, 4.85, 6.95, 1.05, ('brick', c_has), '#4b5a4c', '#e3dac2', head='hood', rng=rng)
        window(w, holes, u, 8.15, 10.1, 1.05, ('brick', c_has), '#4b5a4c', '#e3dac2', rise=.28, rng=rng)
    shop(w, holes, 0, H, 'A. J. Hastings', rng, '#24453a', '#f0e6c6', serif=True, door_at=.5,
         awn=('#2f5e4a', '#e4dcc4'), awn_at=(.5, 5.2), kind='books')
    if not lod:
        awning(w, 8.3, 14.85, '#2f5e4a', '#e4dcc4')
        for u in (1.7, 4.55, 10.7, 13.55):
            lamp(w, u, 4.32)
        hang(w, H - .9, 'Books', '#24453a')
        w.box(.0, H, 0, .12, 7.55, 7.75, 'stone', '#e3dac2', 'blr')
        for u in (.14, H / 2, H - .14):
            w.box(u - .13, u + .13, 0, .112, 4.19, TH - .95, 'brick', '#b7a074', 'bd')
        for k in range(24):                              # corbel table under the cornice
            u = .55 + k * (H - 1.1) / 23
            w.box(u - .11, u + .11, 0, .08, TH - 1.22, TH - .98, 'brick', '#ad966c', 'bu')
    w.pierced(BASE, TH, holes, 'brick', c_has, 0, H)
    cornice(w, TH + .05, '#e0d6ba', .42, 1.55, .66, 0, H - .02, trim='#8b7d60')

    # ----- Williams Block: dark red, ten bays, arched top floor
    holes = []
    wl = S - H
    bays = [H + .35 + (wl - .7) * (i + .5) / 10 for i in range(10)]
    for u in bays:
        window(w, holes, u, 4.85, 7.0, 1.2, ('brick', c_wil), '#d6ccb2', '#bfb4a0', head='hood', rng=rng)
        window(w, holes, u, 8.25, 10.35, 1.2, ('brick', c_wil), '#d6ccb2', '#bfb4a0', rise=.6, rng=rng)
    a, b = H, H + wl * .406
    c = b + wl * .29
    shop(w, holes, a, b, 'Fresh Side', rng, '#8a2d22', '#f3dfa8', awn=('#8f2f25', None), awn_at=(16.1, 20.5), door_at=.55, serif=True)
    shop(w, holes, b, c, 'Pleasant Gifts', rng, '#2f3b46', CREAM, door_at=.3)
    shop(w, holes, c, S, 'Amherst Shoes', rng, '#3c3a2f', '#e8dcb0', door_at=.6)
    if not lod:
        awning(w, 21.2, 25.4, '#33506b', '#d9d3c0', drop=.52)
        hang(w, S - .8, 'Shoes', '#3c3a2f')
        for z in (4.55, 7.62):
            w.box(H, S, 0, .13 if z < 5 else .1, z, z + .22, 'stone', '#bfb4a0', 'blr')
        for u in [H + .2, H + .35 + (wl - .7) * .5, S - .2]:
            w.box(u - .17, u + .17, 0, .15, 4.19, TW - 1.0 if abs(u - H - wl / 2) > 1 else 11.38, 'brick', '#5f2520', 'bd')
        for u0, u1 in zip(bays, bays[1:]):                # impost band between the arches
            w.box(u0 + .72, u1 - .72, 0, .07, 10.23, 10.37, 'stone', '#bfb4a0', 'blr')
        for k in range(26):
            u = H + .6 + k * (wl - 1.2) / 25
            w.box(u - .1, u + .1, 0, .09, TW - 1.3, TW - 1.02, 'brick', '#5f2520', 'bu')
        mid = H + wl / 2
        w.box(mid - 1.9, mid + 1.9, 0, .14, 11.45, 12.0, 'stone', '#cfc5ae')
        w.text('Williams Block', mid, .145, 11.6, .26, '#4a2a22', 'serif', .02, fit=3.4)
    w.pierced(BASE, TW, holes, 'brick', c_wil, H, S)
    cornice(w, TW + .05, '#cbbf9f', .55, 1.25, .82, H + .02, S - .02, dent=True, trim='#4e3b30')

    # ----- Savings Bank and Antiques: red, five tall arched windows
    holes = []
    sl = front.L - S
    for i in range(5):
        u = S + .3 + (sl - .6) * (i + .5) / 5
        window(w, holes, u, 4.9, 6.8, 1.25, ('brick', c_sav), CREAM, STONE, rise=.45, rng=rng)
        window(w, holes, u, 8.3, 9.95, 1.25, ('brick', c_sav), CREAM, STONE, rise=.62, panes=2, rng=rng)
    shop(w, holes, S, S + sl * .56, 'Savings Bank', rng, '#39433b', '#efe3bb', band='#2e3a33', door_at=.7, serif=True, kind='goods')
    shop(w, holes, S + sl * .56, front.L, 'Antiques', rng, '#4b2e22', '#e9d8a6', awn=('#6d3326', None), door_at=.3, serif=True)
    if not lod:
        w.box(S, front.L, 0, .12, 4.5, 4.72, 'stone', STONE, 'blr')
        w.box(S, front.L, 0, .08, 7.75, 7.93, 'stone', STONE, 'blr')
        for u in (S + .18, front.L - .18):
            z = 4.19
            while z < TS - 1.1:                           # stone quoins
                k = .2 if int((z - 4.19) / .4) % 2 else .15
                w.box(u - k, u + k, 0, .08, z + .03, z + .37, 'stone', '#c2b8a2', 'b')
                z += .4
    w.pierced(BASE, TS, holes, 'brick', c_sav, S, front.L)
    cornice(w, TS + .05, '#d8ccac', .5, 1.45, .74, S + .02, None, trim='#77583f')
    if not lod:
        hang(w, front.L - .75, 'Antiques', '#4b2e22')
        for u, col in ((.22, '#a8946c'), (H, '#541f1b'), (S, '#7c3125'), (front.L - .22, '#7c3125')):
            g = ground(w, u)
            w.box(u - .24, u + .24, 0, .2, BASE, 4.14, 'stone', '#a99f8c', 'bd')
            w.box(u - .3, u + .3, 0, .26, g - .25, g + .5, 'stone', '#8f8675', 'bd')
            w.box(u - .29, u + .29, 0, .25, 3.95, 4.212, 'stone', CREAM, 'b')
    parapet(w, TH - .7, TH + .05, c_has, 1, 0, H)
    parapet(w, TW - .7, TW + .05, c_wil, 2, H, S)
    parapet(w, TS - .7, TS + .05, c_sav, 3, S, front.L)

    # ----- other walls of the three brick blocks and their wings
    def seg(p0, p1, top, col, k, floors, roof=None, **kw):
        ww = W(m, p0, p1, lod)
        backwall(ww, top, col, floors, rng=rng, **kw)
        if not lod:
            parapet(ww, roof or top - .7, top, col, k, *corner_ends(R, p0, p1, ww.L))

    low = [(1.0, 2.9), (4.7, 6.4)]
    tall = [(1.0, 2.9), (4.8, 6.7), (8.2, 10.1)]
    xr = R[0][0] + .2                                     # rear face of the front blocks
    cEll, cN = '#855040', '#8e4636'
    xe = R[12][0] + (R[13][0] - R[12][0]) * .652
    pn = [R[12], (xr, R[12][1] + (R[13][1] - R[12][1]) * .66), R[13]]
    seg(pn[0], pn[1], TS, c_sav, 4, tall, step=3.4, base=False)             # north end, over the bank
    seg(pn[1], pn[2], TN, cN, 0, low, doors=[4.0])
    seg(R[13], R[14], TN, cN, 1, low, met=3.0)
    seg(R[14], R[15], TN, cN, 2, low)
    seg(R[15], R[16], TN, cN, 3, low)
    seg(R[16], R[17], TN, cN, 4, low, doors=[2.0], pipes=[7.6])
    pm = (R[17][0], yS)
    seg(R[17], pm, TS, c_sav, 0, tall, roof=TS - .7, base=True)
    seg(pm, R[0], TW, c_wil, 1, tall, doors=[4.5, 15.0], pipes=[.5, 10.0, 22.0], met=18.0)
    if not lod:
        fire_escape(W(m, pm, R[0]), 7.6, 12.4, (4.75, 8.15))
    seg(R[0], R[1], TE, cEll, 2, low, doors=[13.0], pipes=[.6, 22.4], step=3.3)
    seg(R[1], R[2], TE, cEll, 3, low, doors=[3.0], met=5.5)
    seg(R[2], R[3], TE, cEll, 4, low, doors=[8.0])
    seg(R[3], R[4], TE, cEll, 0, low)
    seg(R[4], R[5], TE, cEll, 1, low, pipes=[.4])
    seg(R[5], R[6], TE, cEll, 2, low, met=5.0)
    seg(R[6], R[7], TE, cEll, 3, low, doors=[2.5])

    # steps between the roofs (walls that rise from a lower roof)
    def step(p0, p1, z0, z1, col, k):
        ww = W(m, p0, p1, lod)
        ww.quad(0, ww.L, z0, z1, 0, 'brick', col)
        if not lod:
            parapet(ww, z1 - .7, z1, col, k)
        return ww
    step((xr, R[12][1] - .02), (xr, R[17][1]), TN - .7, TS, c_sav, 0)          # Savings back, over the north wing
    step((R[7][0], R[7][1]), (xr, R[7][1]), 2.6, TE, cEll, 2)                 # ell end, over the lean-to
    hs = step((xr, yH - .02), (xr, R[11][1]), TE - .7, TH, c_has, 1)          # Hastings back, over the ell
    gable_end = step((xr, R[11][1]), (fx(R[11][1]), R[11][1]), 2.6, TH, c_has, 2)
    step((R[0][0], yH), (fx(yH), yH), TH - .7, TW, c_wil, 3)
    step((R[0][0], yH), (xr, yH), TE - .7, TH - .7, c_wil, 0)
    step((fx(yS), yS), (xr, yS), TS - .7, TW, c_wil, 4)
    if not lod:
        for ww, us, z in ((hs, [3.0, 7.5, 12.0], 8.3), (gable_end, [5.0, 8.5], 9.9)):
            for u in us:
                ww.box(u - .55, u + .55, 0, .1, z, z + 1.5, 'stone', STONE)
                ww.box(u - .46, u + .46, .1, .12, z + .09, z + 1.41, 'glass', GLASS, 'b')
                ww.box(u - .46, u + .46, .12, .14, z + .72, z + .79, 'paint', CREAM, 'b')

    # roofs
    flatroof(m, poly.intersection(sbox(xr, R[11][1], 40, yH)), TH - .7)
    flatroof(m, poly.intersection(sbox(-4.6, yH, 40, yS)), TW - .7, '#4e5052')
    flatroof(m, poly.intersection(sbox(xr, yS, 40, 40)), TS - .7)
    flatroof(m, poly.intersection(sbox(-40, yS - 3, xr, 40)), TN - .7, '#65645f')
    flatroof(m, poly.intersection(sbox(-40, R[7][1], xr, R[0][1] + .3)), TE - .7, '#65645f')
    if not lod:
        for x, y, ch in ((-1.5, -12, '#7e4637'), (5, -4.6, '#6b2b25'), (-1, 5, '#6b2b25'), (5, 18.4, '#6b2b25'), (-2.5, 25, '#923c2c')):
            chimney(m, x, y, 10.6, 14.1 if abs(y - 8) < 12 else 13.4, ch)
        rtu(m, 4.0, 2.0, TW - .7, 2.4, 1.8, 1.2)
        rtu(m, 3.0, 12.0, TW - .7, 1.8, 1.4, 1.0)
        rtu(m, 4.0, -11.0, TH - .7, 2.0, 1.5, 1.0)
        rtu(m, -14, -9.0, TE - .7, 1.8, 1.4, 1.0)
        rtu(m, -9, 25.0, TN - .7, 1.8, 1.4, 1.0)
        for x, y in ((1, -8), (8, 9), (0, 16), (7, 24), (-20, -8), (-8, -15)):
            vent(m, x, y, (TE if x < xr else TH) - .7)
        m.box(-.5, 1.6, 7.0, 9.6, TW - .7, TW + 1.1, 'board_batten', '#5b5e5c', 'd')        # roof hatch house
        m.box(-.65, 1.75, 6.85, 9.75, TW + 1.1, TW + 1.22, 'roof_membrane', DARK)

    t = Mesh()
    drop = .7
    _G['lift'] = drop                          # ground as the bookshop sees it, before it is lowered
    bookshop(R, lod, t, rng)
    _G['lift'] = 0.
    t.v = [(x, y, z if z <= BASE + .01 else max(z - drop, BASE)) for x, y, z in t.v]
    m.add(t)


def bookshop(R, lod, m, rng):
    """Two storeys of brown boards under a pitched roof, ridge along the street."""
    col, trim, roofc = '#5b4130', '#d5c8a6', '#4a4844'
    E, RIDGE = 6.3, 9.7
    x1, y0, y1 = R[9][0], R[9][1], R[10][1]
    back = 2.0
    mid = (back + x1) / 2
    w = W(m, R[9], R[10], lod)
    holes = []
    for i in range(4):
        u = w.L * (i + .5) / 4
        window(w, holes, u, 4.45, 5.75, .95, ('clapboard', col), trim, trim, d=.12, panes=1, rng=rng)
    shop(w, holes, 0, w.L, 'Jeffery Amherst Bookshop', rng, '#2b3b33', '#ecdfb6', serif=True, door_at=.5, kind='books')
    w.pierced(BASE, E, holes, 'clapboard', col)
    if not lod:
        for u in (.09, w.L - .09):
            w.box(u - .1, u + .1, 0, .09, 4.19, E - .2, 'wood', trim, 'bd')
        w.box(0, w.L, 0, .1, E - .22, E - .02, 'wood', trim, 'b')
        for u in (1.3, w.L - 1.3):
            lamp(w, u, 4.3)
    # south side and the lean-to behind
    s = W(m, R[8], R[9], lod)
    ub = back - R[8][0]
    holes = []
    for u in (ub + 2.2, ub + 5.6, ub + 9.0):
        for z0, z1 in ((1.0, 2.8), (4.3, 5.7)):
            window(s, holes, u, z0, z1, .9, ('clapboard', col), trim, trim, d=.12, panes=1, rng=rng)
    for u in (2.0, 5.2):
        z0 = max(1.0, ground(s, u) + .35)
        window(s, holes, u, z0, 2.7 if z0 < 1.5 else 3.0, .9, ('clapboard', col), trim, trim, d=.12, rng=rng)
    s.pierced(BASE, 3.6, holes, 'clapboard', col, 0, ub)
    s.pierced(BASE, E, holes, 'clapboard', col, ub, s.L)
    s.face([(ub, E), (s.L, E), ((ub + s.L) / 2, RIDGE - .12)], 0, 'clapboard', col)
    window_u = (ub + s.L) / 2
    if not lod:
        s.box(window_u - .45, window_u + .45, 0, .07, 7.0, 8.1, 'wood', trim)
        s.box(window_u - .36, window_u + .36, .07, .09, 7.09, 8.01, 'glass', GLASS, 'b')
        s.box(ub - .1, ub + .1, 0, .1, BASE, E, 'wood', trim, 'bd')
    wr = W(m, R[7], R[8], lod)
    holes = []
    n = 2
    for i in range(n):
        u = wr.L * (i + .5) / n + 1.0
        window(wr, holes, u, max(1.0, ground(wr, u) + .35), 2.9, .9, ('clapboard', col), trim, trim, d=.12, rng=rng)
    if not lod:
        service(wr, holes, 1.3, '#4a3527', ('clapboard', col), z0=ground(wr, 1.3) + .06)
    wr.pierced(BASE, 3.6, holes, 'clapboard', col)
    flatroof(m, sbox(R[7][0] - .15, y0 - .15, back, y1), 3.6, '#55524c')
    if not lod:
        m.box(R[7][0] - .15, back, y0 - .19, y0 - .15, 3.38, 3.66, 'wood', trim)
        m.box(R[7][0] - .19, R[7][0] - .15, y0 - .19, y1, 3.38, 3.66, 'wood', trim)
    # west wall of the two-storey part, above the lean-to
    bk = W(m, (back, y1), (back, y0), lod)
    holes = []
    for u in (2.2, bk.L - 2.2):
        window(bk, holes, u, 4.3, 5.7, .9, ('clapboard', col), trim, trim, d=.12, rng=rng)
    bk.pierced(3.6, E, holes, 'clapboard', col)
    # the roof
    ya, yb = y0 - .28, y1
    ex, bx = x1 + .42, back - .35
    ze = E - .06
    for p, q in (((ex, ze), (mid, RIDGE)), ((mid, RIDGE), (bx, ze))):
        m.poly([(p[0], ya, p[1]), (p[0], yb, p[1]), (q[0], yb, q[1]), (q[0], ya, q[1])], 'roof_asphalt', roofc)
        m.poly([(q[0], ya, q[1] - .13), (q[0], yb, q[1] - .13), (p[0], yb, p[1] - .13), (p[0], ya, p[1] - .13)], 'wood', trim)
        a, b = sorted((p, q))
        m.poly([(a[0], ya, a[1] - .13), (b[0], ya, b[1] - .13), (b[0], ya, b[1]), (a[0], ya, a[1])], 'wood', trim)
    m.poly([(ex, ya, ze - .13), (ex, yb, ze - .13), (ex, yb, ze), (ex, ya, ze)], 'wood', trim)
    m.poly([(bx, yb, ze - .13), (bx, ya, ze - .13), (bx, ya, ze), (bx, yb, ze)], 'wood', trim)
    if not lod:
        m.box(mid - .09, mid + .09, ya, yb, RIDGE - .03, RIDGE + .08, 'metal', '#3d3f40')
        chimney(m, mid - 1.6, y0 + 2.0, 7.6, 10.2, '#7e4637')
        # one front dormer
        dy, dz = (y0 + y1) / 2, 7.15
        fxd = mid + (ex - mid) * (RIDGE - dz) / (RIDGE - ze)
        dw = W(m, (fxd + .05, dy - .75), (fxd + .05, dy + .75), lod)
        dw.quad(0, 1.5, dz - .25, dz + 1.05, 0, 'clapboard', col)
        dw.box(.3, 1.2, 0, .06, dz + .02, dz + .95, 'wood', trim)
        dw.box(.38, 1.12, .06, .08, dz + .1, dz + .87, 'glass', GLASS, 'b')
        dw.face([(0, dz + 1.05), (1.5, dz + 1.05), (.75, dz + 1.62)], 0, 'clapboard', col)
        xb = mid + .5
        xf = fxd + .25
        for sy in (-1, 1):
            e = (dy + sy * .92, dz + 1.0)
            r = (dy, dz + 1.72)
            p = [(xf, e[0], e[1]), (xb, e[0], e[1]), (xb, r[0], r[1]), (xf, r[0], r[1])]
            m.poly(p if sy > 0 else p[::-1], 'roof_asphalt', roofc)
            c = [(fxd + .05, dy + sy * .75, dz - .25), (xb, dy + sy * .75, dz - .25), (xb, dy + sy * .75, dz + 1.05), (fxd + .05, dy + sy * .75, dz + 1.05)]
            m.poly(c[::-1] if sy < 0 else c, 'clapboard', col)


# -------------------------------------------------------------------------------------------------- Hunt Block
def hunt(R, lod, m):
    rng = random.Random(1881)
    col, side, rear = '#98432e', '#8e4634', '#85503f'
    TOP = 13.75
    n = len(R)
    w = W(m, R[13], R[14], lod)
    L = w.L
    split = L * .43
    holes = []
    pu = [.28]
    groups = [3, 2, 2, 2, 3]
    unit = (L - .56) / 12
    for g in groups:
        pu.append(pu[-1] + unit * g)
    floors = [(4.85, 6.85, 0.0), (7.9, 9.9, 0.0), (10.85, 12.3, .42)]
    for gi, g in enumerate(groups):
        a, b = pu[gi] + .24, pu[gi + 1] - .24
        cell = (b - a) / g
        for i in range(g):
            u = a + cell * (i + .5)
            for z0, z1, rise in floors:
                window(w, holes, u, z0, z1, min(1.22, cell - .24), ('brick', col), CREAM, STONE, rise=rise, rng=rng,
                       head='hood' if z0 < 6 else 'flat')
        if not lod:
            w.box(a, b, 0, .1, 4.55, 4.72, 'stone', STONE, 'blr')
            for z in (7.33, 10.3):
                w.box(a + .08, b - .08, 0, .05, z, z + .34, 'stone', '#a99c86', 'b')
    shop(w, holes, 0, split, 'Collective Copies', rng, '#27445a', '#f1e8cc', door_at=.62, awn_at=None, kind='books')
    shop(w, holes, split, L, 'Laughing Dog', rng, '#6b3a22', '#f4dfa0', door_at=.3, awn=('#a45d28', None), awn_at=(18.6, 23.6), kind='bikes')
    w.pierced(BASE, TOP, holes, 'brick', col)
    for u in pu:
        a, b = max(u - .23, 0), min(u + .23, L)
        if lod:
            w.box(a, b, 0, .12, 4.3, TOP - .8, 'brick', '#7d3626', 'bd')
            continue
        w.box(a, b, 0, .17, 4.19, TOP - .95, 'brick', '#83392a', 'bd')
        if u in (pu[0], pu[-1]):                      # ground-floor piers only at the ends and between tenants
            ground_pier(w, u)
        for z in (3.95, 10.3) if u in (pu[0], pu[-1]) else (10.3,):
            w.box(max(a - .1, 0), min(b + .1, L), 0, .34, z, z + .25, 'stone', STONE, 'b')
        w.box(max(a - .05, 0), min(b + .05, L), 0, .3, TOP - .94, TOP - .72, 'stone', CREAM, 'b')
    if not lod:
        ground_pier(w, split)
        w.box(0, L, 0, .12, 4.19, 4.35, 'metal', IRON, 'blr')
        for u in (split / 2 - 2.6, split / 2 + 2.6, split + (L - split) / 2 - 3.2, split + (L - split) / 2 + 3.2):
            lamp(w, u, 4.3)
        hang(w, split - .85, 'Copies', '#27445a')
        hang(w, L - .85, 'Bikes', '#6b3a22')
    cornice(w, TOP + .06, '#cdbfa0', .52, 1.25, .78, dent=True, trim='#57463a')
    parapet(w, TOP - .75, TOP + .06, col, 2)
    # the central peak with its name stone
    c, hw, apex = L / 2, 3.0, 15.35
    z = TOP + .19
    w.face([(c - hw, z), (c + hw, z), (c, apex)], .14, 'brick', col)
    m.poly([w.P(c + hw, -.3, z), w.P(c - hw, -.3, z), w.P(c, -.3, apex)], 'brick', col)
    for u0, u1, za, zb in ((c - hw - .25, c, z - .03, apex), (c, c + hw + .25, apex, z - .03)):
        m.poly([w.P(u0, .5, za), w.P(u1, .5, zb), w.P(u1, .5, zb + .26), w.P(u0, .5, za + .26)], 'paint', '#d8ccac')
        m.poly([w.P(u0, .5, za + .26), w.P(u1, .5, zb + .26), w.P(u1, -.36, zb + .26), w.P(u0, -.36, za + .26)], 'metal', '#5b5f5c')
        m.poly([w.P(u0, -.36, za), w.P(u1, -.36, zb), w.P(u1, .5, zb), w.P(u0, .5, za)], 'paint', '#b3a78b')
        m.poly([w.P(u1, -.36, zb), w.P(u0, -.36, za), w.P(u0, -.36, za + .26), w.P(u1, -.36, zb + .26)], 'paint', '#b3a78b')
    for u, zz, flip in ((c - hw - .25, z - .03, False), (c + hw + .25, z - .03, True)):
        p = [w.P(u, -.36, zz), w.P(u, .5, zz), w.P(u, .5, zz + .26), w.P(u, -.36, zz + .26)]
        m.poly(p[::-1] if flip else p, 'paint', '#d8ccac')
    if not lod:
        w.box(c - 1.45, c + 1.45, .14, .2, z + .12, z + .74, 'stone', CREAM)
        w.text('Hunt Block', c, .205, z + .29, .34, '#4a2a20', 'serif', .025, fit=2.6)
        w.box(c - .12, c + .12, -.12, .2, apex + .18, apex + .5, 'stone', STONE, 'd')
        for u in (.3, L - .3):
            w.box(u - .24, u + .24, -.25, .3, TOP + .19, TOP + .42, 'stone', '#a99f8c', 'd')
            q = w.P(u, .02, 0)
            m.lathe([(.26, TOP + .42), (0, TOP + .78)], 4, (q[0], q[1]), 'stone', '#8f877a', smooth=False)
        for t in range(8):                                        # round window in the peak
            p0, p1 = (math.cos(t * math.pi / 4), math.sin(t * math.pi / 4)), (math.cos((t + 1) * math.pi / 4), math.sin((t + 1) * math.pi / 4))
            w.face([(c + .2 * p0[0], 14.9 + .2 * p0[1]), (c + .2 * p1[0], 14.9 + .2 * p1[1]), (c, 14.9)], .152, 'glass', GLASS)
    # sides and back
    tall = [(1.0, 2.9), (4.8, 6.7), (7.9, 9.8), (10.9, 12.5)]
    spec = {10: dict(step=3.4, doors=[9.0], pipes=[.5, 26.7], col=side),
            9: dict(step=3.2, doors=[3.5], pipes=[], col=rear, met=5.0),
            5: dict(step=2.6, pipes=[5.0], col=rear),
            16: dict(step=3.8, doors=[14.0], pipes=[18.3], col=side, base=False),
            14: dict(col=col, step=9), 12: dict(col=col, step=9)}
    for i in range(n):
        if i == 13:
            continue
        ww = W(m, R[i], R[(i + 1) % n], lod)
        kw = dict(spec.get(i, dict(step=2.4, col=rear)))
        cc = kw.pop('col')
        backwall(ww, TOP - .25, cc, tall, rng=rng, **kw)
        if not lod:
            parapet(ww, TOP - .75, TOP - .25, cc, i, *corner_ends(R, R[i], R[(i + 1) % n], ww.L))
            if ww.L > 3:
                ww.box(0, ww.L, 0, .09, TOP - .66 - .004 * (i % 3), TOP - .5, 'brick', '#70301f', 'b')
    flatroof(m, Polygon(R), TOP - .75)
    if not lod:
        south = W(m, R[10], R[11])                                # the long side seen from up the street
        for z in (4.45, 7.5, 10.45):
            south.box(.006, south.L - .006, 0, .05, z, z + .14, 'stone', '#a99f8c', 'b')
        for k in range(1, 7):
            u = .4 + (south.L - .8) * k / 7
            south.box(u - .17, u + .17, 0, .1, BASE, TOP - .72, 'brick', '#7f3b2b', 'bd')
        fire_escape(W(m, R[9], R[10]), 1.0, 6.0)
        chimney(m, -6.0, 10.9, TOP - .8, 14.6, side)
        chimney(m, -6.0, -9.3, TOP - .8, 14.6, side)
        chimney(m, 4.0, -9.8, TOP - .8, 14.5, side)
        rtu(m, 2.0, 2.0, TOP - .75, 2.2, 1.7, 1.1)
        rtu(m, -9.0, -5.0, TOP - .75, 1.8, 1.4, 1.0)
        for x, y in ((7, 6), (7, -5), (-4, 6), (-12, 0)):
            vent(m, x, y, TOP - .75)
        m.box(-3.0, -.8, -8.0, -5.2, TOP - .75, TOP + 1.3, 'board_batten', '#6a6d69', 'd')
        m.box(-3.15, -.65, -8.15, -5.05, TOP + 1.3, TOP + 1.42, 'roof_membrane', DARK)


def ground_pier(w, u):
    a, b = u - .3, u + .3
    lo, hi = -.008, w.L + .008
    w.box(max(a, lo), min(b, hi), 0, .28, BASE, 4.212, 'stone', '#c2b69b', 'bd')
    g = ground(w, u)
    w.box(max(a - .04, lo - .008), min(b + .04, hi + .008), 0, .33, g - .25, g + .55, 'stone', STONE, 'bd')


def fire_escape(w, a, b, zs=(4.65, 7.75, 10.7)):
    """Iron landings and stairs down the back wall."""
    iron = '#2b2d2e'
    for k, z in enumerate(zs):
        w.box(a, b, .02, 1.1, z - .06, z, 'metal', iron, '')
        for u in np.arange(a, b + .01, (b - a) / 8):
            w.box(u - .015, u + .015, 1.06, 1.09, z, z + 1.0, 'metal', iron, 'du')
        w.box(a, b, 1.05, 1.1, z + 1.0, z + 1.05, 'metal', iron, '')
        for u in (a, b - .04):
            w.box(u, u + .04, .02, 1.05, z + 1.0, z + 1.04, 'metal', iron, '')
        for u in (a + .2, b - .2):
            w.m.tube(w.P(u, .02, z - .7), w.P(u, .95, z - .06), .025, n=4, slot='metal', color=iron, caps=False)
        if k < len(zs) - 1:
            u0, u1 = (a + .7, b - .7) if k % 2 == 0 else (b - .7, a + .7)
            for o in (.45, 1.02):
                w.m.tube(w.P(u0, o, z), w.P(u1, o, zs[k + 1] - .06), .035, n=4, slot='metal', color=iron, caps=False)
            for i in range(1, 12):
                u = u0 + (u1 - u0) * i / 12
                w.box(u - .12, u + .12, .45, 1.02, z + (zs[k + 1] - z) * i / 12 - .03, z + (zs[k + 1] - z) * i / 12, 'metal', iron, '')
    for u in (a + .25, a + .65):                               # drop ladder
        w.box(u - .02, u + .02, 1.0, 1.04, 2.5, 4.6, 'metal', iron, '')
    for z in np.arange(2.65, 4.6, .3):
        w.box(a + .27, a + .63, 1.0, 1.03, z, z + .03, 'metal', iron, 'lr')


def build(b, lod, m, pieces):
    ring = b['ring']
    _G.update(g=terrain.around(b['origin'], ring), seat=SEAT[b['id']], lift=0.)
    if b['id'] == 'toa-9503':
        bank(ring, lod, m)
    elif b['id'] == 'toa-9438':
        row(ring, lod, m, pieces)
    else:
        hunt(ring, lod, m)
