"""Four big stores on Route 9 and University Drive.

  ma-112366_900936  Lowe's, 282 Russell Street, Hadley
  ma-113334_901587  The Home Depot, 350 Russell Street, Hadley
  ma-114506_902252  the Stop & Shop plaza, 440-456 Russell Street, Hadley
  toa-16870         the Big Y plaza, 175 University Drive, Amherst

KNOWN   footprint rings, one storey, years (records); Big Y top height 10.4 m (record) and its west stair (record);
        which store stands on which ring (OpenStreetMap reverse lookup of each centre, read 24 Dec 2026).
        Big Y plaza holds smaller tenants (a thrift shop, a restaurant, hair and nail salons; sale report, snippet).
        T.J.Maxx as a co-tenant of the Stop & Shop (a commercial property listing, snippet).
INFERRED the car-park side as the shop front (ground pages: Lowe's, Depot and Stop & Shop face south, Big Y east);
        the Stop & Shop anchor's place along its plaza (OpenStreetMap point); service backs opposite the fronts.
SLOPE   the Stop & Shop plaza is seated at 0 and each unit, service door and dock stands on engine/terrain.py's
        ground (it falls about 2.5 m from the east end to the west end).
INVENTED every height but Big Y's, all colours and materials, portals, windows, garden centres and which end they
        are on, lumber doors, small unit names and order, docks, carts, fences, roof plant. No photograph was seen.
"""
import math
import os
import random
import sys
import numpy as np
from shapely.geometry import Polygon, Point, box
from shapely.geometry.polygon import orient
from mesh import Mesh
from letters import sign, width
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine'))
import terrain

NAME = 'route9_boxes'
IDS = ['ma-112366_900936', 'ma-113334_901587', 'ma-114506_902252', 'toa-16870']
Z0 = -1.2                 # foot of walls; build() lowers it for the plaza on the slope
SEAT = {'ma-114506_902252': 0.0}
GROUND = None             # game ground under the building being built, relative to its floor
METAL = '#3b4043'


class Wall:
    """An edge as a local frame: u along it (left to right seen from outside), o out from it."""
    def __init__(s, a, b, i=0):
        s.i, s.a, s.b = i, np.array(a, float), np.array(b, float)
        s.L = float(np.linalg.norm(s.b - s.a)); s.d = (s.b - s.a) / s.L; s.n = np.array([s.d[1], -s.d[0]])
        s.yaw = math.atan2(s.d[1], s.d[0])
        s.mid = (s.a + s.b) / 2

    def gz(s, u, o=1.2):
        x, y, _ = s.P(u, o, 0)
        return float(GROUND(x, y))

    def P(s, u, o, z):
        q = s.a + s.d * u + s.n * o
        return (float(q[0]), float(q[1]), float(z))

    def quad(s, m, u0, u1, z0, z1, o, slot, col):
        if u1 - u0 > .01 and z1 - z0 > .01:
            m.poly([s.P(u0, o, z0), s.P(u1, o, z0), s.P(u1, o, z1), s.P(u0, o, z1)], slot, col)

    def box(s, m, u0, u1, o0, o1, z0, z1, slot, col, skip=''):
        if u1 - u0 < .005:
            return
        t = Mesh(); t.box(u0, u1, -o1, -o0, z0, z1, slot, col, skip); m.add(t, (s.a[0], s.a[1], 0), s.yaw)

    def text(s, m, t, u, o, z, cap, ink, lod, style='sans', room=None):
        if room:
            cap = min(cap, room / width(t, 1.0, style))
        x, y, _ = s.P(u, o, 0)
        sign(m, t, x, y, z, cap, s.yaw, .09, 'paint', ink, style, lod)


def edges(poly):
    c = list(orient(poly, 1.0).exterior.coords)[:-1]
    return [Wall(c[i], c[(i + 1) % len(c)], i) for i in range(len(c)) if math.dist(c[i], c[(i + 1) % len(c)]) > .05]


# ------------------------------------------------------------------ pieces of wall
def openings(w, m, u0, u1, z0, z1, ops, slot, col, lod, depth=.3, step=1.8, glass='#2b414b', frame=METAL):
    """Wall u0..u1 with real holes ops=[(a,b,lo,hi)]: reveals, recessed glass, mullions."""
    ops = sorted(ops)
    if lod:
        w.quad(m, u0, u1, z0, z1, 0, slot, col)
        for a, b, lo, hi in ops:
            w.quad(m, a, b, lo, hi, .03, 'glass', glass)
        return
    at = u0
    for a, b, lo, hi in ops:
        w.quad(m, at, a, z0, z1, 0, slot, col); w.quad(m, a, b, z0, lo, 0, slot, col); w.quad(m, a, b, hi, z1, 0, slot, col)
        m.poly([w.P(a, 0, lo), w.P(a, -depth, lo), w.P(a, -depth, hi), w.P(a, 0, hi)], slot, col)
        m.poly([w.P(b, -depth, lo), w.P(b, 0, lo), w.P(b, 0, hi), w.P(b, -depth, hi)], slot, col)
        m.poly([w.P(a, 0, hi), w.P(a, -depth, hi), w.P(b, -depth, hi), w.P(b, 0, hi)], slot, col)
        m.poly([w.P(a, -depth, lo), w.P(a, 0, lo), w.P(b, 0, lo), w.P(b, -depth, lo)], 'concrete', '#8e8b84')
        w.quad(m, a, b, lo, hi, -depth, 'glass', glass)
        n = max(1, round((b - a) / step))
        for k in range(n + 1):
            u = a + (b - a) * k / n
            w.box(m, max(a, u - .035), min(b, u + .035), -depth, -depth + .08, lo, hi, 'metal', frame, 'bdu')
        if hi - lo > 2.6:
            w.box(m, a, b, -depth + .004, -depth + .065, 2.45, 2.54, 'metal', frame, 'blr')
        w.box(m, a, b, -depth + .006, -depth + .1, lo, lo + .11, 'metal', frame, 'bdlr')
        at = b
    w.quad(m, at, u1, z0, z1, 0, slot, col)


def doors(w, m, c, z=.02, depth=.3):
    """Sliding double doors standing in the glazing at u=c."""
    o = -depth + .1
    for u in (c - 1.5, c - .03, c + 1.44):
        w.box(m, u, u + .06, o, o + .08, z, 2.5, 'metal', '#c3c6c4', 'bd')
    w.box(m, c - 1.44, c + 1.44, o + .004, o + .07, 2.34, 2.44, 'metal', '#c3c6c4', 'blr')
    w.box(m, c - 1.44, c + 1.44, o + .006, o + .066, z + .02, z + .2, 'metal', '#c3c6c4', 'bdlr')
    w.box(m, c - 1.0, c + 1.0, o + .1, o + .2, 2.62, 2.74, 'metal', '#4a4d50', 'b')


def parapet(w, m, u0, u1, h, roof, slot, col, cope, lod, ends=True):
    j = (w.i % 5) * .021
    m.poly([w.P(u1, -.3, roof), w.P(u0, -.3, roof), w.P(u0, -.3, h), w.P(u1, -.3, h)], slot, col)
    if lod:
        m.poly([w.P(u0, -.3, h), w.P(u0, 0, h), w.P(u1, 0, h), w.P(u1, -.3, h)], 'metal', cope)
        return
    if ends:
        for u, flip in ((u0 + .008, 1), (u1 - .008, 0)):
            q = [w.P(u, -.3, roof), w.P(u, 0, roof), w.P(u, 0, h), w.P(u, -.3, h)]
            m.poly(q[::-1] if flip else q, slot, col)
    w.box(m, u0, u1, -.37, .11, h + j, h + .18 + j, 'metal', cope)


def panels(w, m, u0, u1, h, slot, tones, lod, band=None, base=None, pil=True, bay=7.6):
    """Blank tilt-up or block wall: bays of close tones, recessed joints, pilaster strips, base and colour band."""
    L = u1 - u0
    if L < .02:
        return
    if lod:
        w.quad(m, u0, u1, Z0, h, 0, slot, tones[0])
    else:
        n = max(1, round(L / bay))
        for k in range(n):
            a, b = u0 + L * k / n, u0 + L * (k + 1) / n
            g = .035 if k < n - 1 else 0
            col = tones[(k + w.i) % len(tones)]
            w.quad(m, a, b - g, Z0, h, 0, slot, col)
            if g:
                w.quad(m, b - g, b, Z0, h, -.035, 'concrete', '#6f6b63')
            if pil and k % 3 == 1:
                w.box(m, a + .1, a + .8, .004, .14, 0, h - .25, slot, tones[0], 'bd')
    if base:
        w.box(m, u0, u1, .006, .07 if lod else .17, Z0 + .02, 1.05, base[0], base[1], 'bdlr' if lod else 'bd')
    if band:
        w.box(m, u0, u1, .008, .2, h - band[0], h - band[1], 'metal_panel', band[2], 'b' if not lod else 'bdlr')


def bollard(m, p, col='#c9a227', h=1.05, r=.11):
    m.tube((p[0], p[1], -.05), (p[0], p[1], h), r, n=7, slot='paint', color=col)


def cart(m, x, y, yaw, col='#8d9396'):
    t = Mesh()
    t.box(-.45, .45, -.27, .27, .55, .98, 'metal', col, 'u')
    t.poly([(-.45, -.25, .93), (.45, -.25, .93), (.45, .25, .93), (-.45, .25, .93)], 'metal', '#53585b')
    t.box(-.56, -.52, -.29, .29, 1.02, 1.07, 'paint', '#a5362b')
    for dx in (-.36, .36):
        for dy in (-.2, .2):
            t.box(dx - .025, dx + .025, dy - .025, dy + .025, .02, .55, 'metal', '#55595c', 'du')
    m.add(t, (x, y, 0), yaw)


def corral(m, x, y, yaw, n=4):
    """A cart bay: two rails on posts with nested carts and a sign."""
    t = Mesh()
    for s in (-.72, .72):
        for u in (-1.9, 0, 1.9):
            t.box(u - .035, u + .035, s - .035, s + .035, -.05, 1.0, 'metal', '#b9bdbf', 'd')
        for z in (.45, .95):
            t.box(-1.95, 1.95, s - .03, s + .03, z, z + .06, 'metal', '#c4c8ca')
    t.box(1.92, 1.98, -.66, .66, .93, 1.02, 'metal', '#c4c8ca')
    t.box(1.93, 1.99, -.04, .04, 1.02, 2.1, 'metal', '#8f9497', 'd')
    t.box(1.90, 2.02, -.5, .5, 2.1, 2.55, 'paint', '#2d4f7c')
    for k in range(n):
        cart(t, -1.3 + k * .62, 0, math.pi)
    m.add(t, (x, y, 0), yaw)


def rtu(m, x, y, roof, yaw, a, b, h, lod, col='#a7aaa7'):
    t = Mesh()
    if lod:
        t.box(-a, a, -b, b, -.05, h + .2, 'metal', col, 'd')
    else:
        t.box(-a - .14, a + .14, -b - .14, b + .14, -.02, .24, 'metal', '#5f6265', 'd')
        t.box(-a, a, -b, b, .24, .24 + h, 'metal', col, 'd')
        t.box(a, a + 1.0, -b * .5, b * .5, .26, .26 + h * .6, 'metal', '#8a8e90', 'dl')
        for f in (-.45, .45):
            r = min(.55, b * .7)
            t.poly([(f * a + r * math.cos(q), r * math.sin(q), h + .247) for q in np.arange(7) * 2 * math.pi / 7], 'metal', '#43474a')
        t.box(-a * .8, -a * .2, -b - .03, -b - .004, .45, h * .8, 'metal', '#6b6f72', 'b')
    m.add(t, (x, y, roof), yaw)


def ducts(m, poly, roof, yaw, R):
    inner = poly.buffer(-6)
    c, s = math.cos(yaw), math.sin(yaw)
    x0, y0, x1, y1 = poly.bounds
    n = 0
    for _ in range(200):
        x, y, L = R.uniform(x0, x1), R.uniform(y0, y1), R.uniform(7, 15)
        ends = [Point(x + k * L * c, y + k * L * s) for k in (-.5, 0, .5)]
        if not all(inner.contains(q) for q in ends):
            continue
        t = Mesh()
        z = .35 + .012 * n
        t.box(-L / 2, L / 2, -.35, .35, z, z + .6, 'metal', '#9fa4a6')
        t.box(L / 2 - .7, L / 2 + .02, -.36, .36, -.03, z - .006, 'metal', '#8b9092', 'du')
        for u in np.arange(-L / 2 + .8, L / 2 - 1.2, 2.6):
            t.box(u, u + .2, -.3, .3, -.03, z - .004, 'metal', '#5f6265', 'du')
        m.add(t, (x, y, roof), yaw)
        n += 1
        if n == 6:
            return


def roofscape(m, poly, roof, yaw, lod, sky=True, seed=3, col='#8a877f'):
    pts = list(orient(poly, 1.0).exterior.coords)[:-1]
    m.poly([(x, y, roof) for x, y in pts], 'roof_membrane', col)
    R = random.Random(seed)
    if not lod and not sky:
        ducts(m, poly, roof, yaw, random.Random(seed + 1))
    inner = poly.buffer(-5)
    c, s = math.cos(yaw), math.sin(yaw)
    cx, cy = poly.centroid.x, poly.centroid.y
    U, V = 160, 80
    k = 0
    for j, v in enumerate(np.arange(-V, V, 11.0)):
        for i, u in enumerate(np.arange(-U, U, 12.0)):
            x, y = cx + u * c - v * s, cy + u * s + v * c
            if not inner.contains(Point(x, y)):
                continue
            k += 1
            H = random.Random(seed * 101 + i * 37 + j)
            x += H.uniform(-1.6, 1.6) * c; y += H.uniform(-1.6, 1.6) * c
            if j % 3 == 1 and i % 2 == 0 and H.random() < .14 and inner.contains(Point(x, y).buffer(5)):
                screen(m, x, y, roof, yaw, lod, H)
                continue
            if j % 3 == 1 and i % 2 == 0 and H.random() < .8:
                if not lod or k % 3 == 0:
                    big = i % 4 == 0
                    rtu(m, x + R.uniform(-1, 1), y + R.uniform(-.8, .8), roof, yaw, 2.3 if big else 1.4, 1.2 if big else .9,
                        1.45 if big else 1.0, lod, '#b0b3b0' if i % 4 else '#989b95')
            elif sky and not lod and (j % 3 != 1) and (i + j) % 2 == 0 and H.random() < .7:
                t = Mesh()
                t.box(-.95, .95, -.95, .95, -.02, .22, 'metal', '#9a9d9e', 'du')
                top = [(-.6, -.6, .55), (.6, -.6, .55), (.6, .6, .55), (-.6, .6, .55)]
                low = [(-.95, -.95, .22), (.95, -.95, .22), (.95, .95, .22), (-.95, .95, .22)]
                for q in range(4):
                    t.poly([low[q], low[(q + 1) % 4], top[(q + 1) % 4], top[q]], 'glass', '#b9c7c9')
                t.poly(top, 'glass', '#cbd6d6')
                m.add(t, (x, y, roof), yaw)
            elif not lod and j % 3 == 2 and i % 3 == 1:
                m.tube((x, y, roof - .02), (x, y, roof + .6), .2, n=6, slot='metal', color='#5a5e61')
                m.tube((x, y, roof + .6), (x, y, roof + .75), .34, n=6, slot='metal', color='#6d7174')


def screen(m, x, y, roof, yaw, lod, R):
    """Louvred screen round a cluster of plant."""
    a, b = R.uniform(3.6, 5.2), R.uniform(2.4, 3.2)
    t = Mesh()
    for q in ((-a, a, -b, -b + .12), (-a, a, b - .12, b), (-a, -a + .12, -b + .13, b - .13), (a - .12, a, -b + .13, b - .13)):
        t.box(*q, .25, 1.9, 'metal', '#8c928f', 'd')
    if not lod:
        for z in (.6, 1.05, 1.5):
            t.box(-a - .04, a + .04, -b - .04, -b - .005, z, z + .1, 'metal', '#6f7572', 'b')
            t.box(-a - .04, a + .04, b + .005, b + .04, z, z + .1, 'metal', '#6f7572', 'f')
        for u in (-a, 0, a - .14):
            for v in (-b, b - .14):
                t.box(u, u + .14, v + .01, v + .13, -.02, .25, 'metal', '#5f6265', 'du')
        t.box(-a * .7, -.2, -b * .5, b * .5, -.02, 1.6, 'metal', '#b0b3b0', 'd')
        t.box(.3, a * .75, -b * .4, b * .55, -.02, 2.3, 'metal', '#9a9e9b', 'd')
        t.tube((a * .5, 0, 2.3), (a * .5, 0, 2.9), .4, n=8, slot='metal', color='#5a5e61')
    m.add(t, (x, y, roof), yaw)


# ------------------------------------------------------------------ service sides
def service(w, m, pieces, h, roof, slot, tones, cope, lod, docks=0, band=None, base=('concrete', '#807c73'), dock_at=.5):
    panels(w, m, 0, w.L, h, slot, tones, lod, band=band, base=base)
    parapet(w, m, 0, w.L, h, roof, slot, tones[0], cope, lod)
    L = w.L
    if lod:
        for k in range(docks):
            u = L * dock_at + (k - (docks - 1) / 2) * 4.4
            w.quad(m, u - 1.5, u + 1.5, .9, 4.1, .2, 'metal', '#5c6163')
        return
    used = []
    if docks and L > docks * 4.4 + 2:
        a, b = L * dock_at - docks * 2.2, L * dock_at + docks * 2.2
        used.append((a - 1, b + 1))
        g = max(-.7, min(.9, w.gz((a + b) / 2, 1.8)))
        t = Mesh(); first = len(pieces)
        real, m = m, t
        for k in range(docks):
            u = a + 2.2 + k * 4.4
            pieces.append(('dock_door', *w.P(u, .2, 1.1), w.yaw, 1, 1, 1))
            # the door itself, also in the mesh so that it reads from across the lot
            w.box(m, u - 1.45, u + 1.45, .175, .19, 1.1, 4.1, 'metal', '#71777a', 'bd')
            for z in (1.7, 2.3, 2.9, 3.5):
                w.box(m, u - 1.4, u + 1.4, .19, .197, z, z + .06, 'metal', '#5b6164', 'bdlr')
            for v in (u - 1.75, u + 1.55):
                w.box(m, v, v + .22, .175, .55, 1.0, 4.35, 'metal', '#2c2f31', 'bd')          # dock shelter
                w.box(m, v, v + .2, 1.15, 1.32, .45, 1.12, 'paint', '#232527', 'd')           # bumper
            w.box(m, u - 1.75, u + 1.77, .175, .62, 4.355, 4.65, 'metal', '#2c2f31', 'b')
        w.box(m, a, b, .18, 1.3, -.3, 1.096, 'concrete', '#8b877e', 'bd')
        w.box(m, a - .3, b + .3, .2, 2.1, 5.15, 5.32, 'metal_panel', '#777c7e', 'b')
        for v in (a - .35, b + .35):
            bollard(m, w.P(v, 1.6, 0), h=1.2)
        for k in range(5):                                                             # steps up to the dock
            w.box(m, b + .6 + k * .3, b + .9 + k * .3, .2, 1.3, -.1, 1.08 - k * .22, 'concrete', '#97938a', 'bd')
        for v in (b + .62, b + 2.05):
            w.box(m, v, v + .05, 1.22, 1.27, .0, 1.95 - (v - b - .6) * .7, 'metal', '#c9a227', 'd')
        w.box(m, a, b + 2.1, .2, 1.28, -1.0, -.09, 'concrete', '#817d74', 'd')
        m = real; m.add(t, (0, 0, g))
        for i in range(first, len(pieces)):
            q = pieces[i]; pieces[i] = (*q[:3], q[3] + g, *q[4:])
    n = int(L // 19)
    for i in range(n + (1 if L > 8 and not n else 0)):
        u = L * (i + .5) / max(1, n)
        if any(a - 1 < u < b + 1 for a, b in used):
            continue
        g = max(-1.3, min(1.45, w.gz(u))) + .03
        pieces.append(('service_door', *w.P(u, .2, g), w.yaw, 1, 1, 1))
        t = Mesh()
        w.box(t, u - .55, u + .55, .175, .19, 0, 2.15, 'metal', '#5d6468', 'bd')
        w.box(t, u + .3, u + .4, .19, .23, 1.0, 1.08, 'metal', '#c9ccce', 'b')
        w.box(t, u - .8, u + .8, .175, 1.0, -.6, .025, 'concrete', '#8b877e', 'bd')
        w.box(t, u - .7, u + .7, .175, .6, 2.42, 2.52, 'metal', '#565b5e', 'b')
        w.box(t, u - .12, u + .12, .175, .36, 2.7, 2.86, 'lit_glass', '#f0dca4', 'b')
        for side in (-1.0, 1.0):
            bollard(t, w.P(u + side, .8, 0), h=.95, r=.08)
        m.add(t, (0, 0, g))
        v = u + 4.0
        if v < L - 2:
            w.box(m, v - .9, v + .9, .175, .24, h - 2.4, h - 1.3, 'metal', '#5d6264', 'b')
            for z in np.arange(h - 2.33, h - 1.45, .22):
                w.box(m, v - .82, v + .82, .24, .29, z, z + .08, 'metal', '#8d9294', 'blr')
            pieces.append(('electric_meter' if i % 2 else 'gas_meter', *w.P(v - 1.8, .2, 0), w.yaw, 1, 1, 1))
        v = u - 4.2
        if v > 1:
            w.box(m, v - .07, v + .07, .2, .34, .15, h - .3, 'metal', '#6c7072', 'bd')    # downpipe
            w.box(m, v - .2, v + .2, .175, .42, h - .55, h - .28, 'metal', '#6c7072', 'b')


def yard_stuff(w, m, u, lod):
    """Compactor, pallets and a transformer pad behind the store."""
    w.box(m, u, u + 5.6, .5, 2.9, .12, 2.5, 'metal', '#3f5a46', 'd' if not lod else 'db')
    if lod:
        return
    for k in range(5):
        w.box(m, u + .5 + k * 1.1, u + .68 + k * 1.1, 2.9, 2.98, .25, 2.4, 'metal', '#355040', 'b')
    w.box(m, u + 5.6, u + 7.0, .8, 2.4, .3, 1.8, 'metal', '#35473b', 'd')
    for k, (du, n) in enumerate(((8.2, 8), (9.6, 5), (11.0, 11))):
        for i in range(n):
            w.box(m, u + du, u + du + 1.15, .5 + .03 * (i % 2), 1.5 + .03 * (i % 2), .15 * i, .15 * i + .11, 'wood', '#a2845c' if i % 3 else '#8a6f4b')
    w.box(m, u - 4.2, u - 1.8, .6, 2.4, -.1, .18, 'concrete', '#9a968d', 'd')
    w.box(m, u - 3.9, u - 2.1, .8, 2.2, .18, 1.55, 'metal', '#4f6353', 'd')


# ------------------------------------------------------------------ portals
def portal(w, m, c, W, h, lod, wall, trim, text, ink, cap, depth=3.6, gable=0.0, sub=None, roofcol='#47584f', style='sans'):
    """Projecting entrance frontispiece: stone-footed piers carrying a deep head with the name."""
    a, b = c - W / 2, c + W / 2
    head = 4.3
    top = h + (1.5 if not gable else .5)
    pier = 1.5
    for u0 in (a, b - pier):
        w.box(m, u0, u0 + pier, depth - 1.3, depth, -.1 if lod else 1.15, head, wall[0], wall[1], 'du')
        if not lod:
            w.box(m, u0 - .1, u0 + pier + .1, depth - 1.4, depth + .1, -.2, 1.15, 'stone', '#8f877a', 'd')
            w.box(m, u0 - .06, u0 + pier + .06, depth - 1.36, depth + .06, head - .35, head - .007, 'concrete', trim, 'u')
    w.box(m, a, b, .01, depth, head, top, wall[0], wall[1], 'b')
    w.box(m, a, b, -.35, .01, h + .2, top, wall[0], wall[1], 'fdu')
    if not lod:
        w.box(m, a - .2, b + .2, -.45, depth + .22, top - .007, top + .3, 'concrete', trim)
        w.box(m, a - .08, b + .08, depth - .1, depth + .12, head + .003, head + .24, 'concrete', trim, 'b')
        for k in range(int((W - 2) // 2.6)):                                           # soffit lights
            u = a + 1.8 + k * 2.6
            m.poly([w.P(u, depth - 1.2, head - .012), w.P(u, depth - .8, head - .012), w.P(u + .5, depth - .8, head - .012), w.P(u + .5, depth - 1.2, head - .012)][::-1], 'lit_glass', '#f5e6b8')
    peak = top
    if gable:
        peak = top + gable
        e, o = .35, depth + .3
        gw = min(W, W * .92)
        g0, g1 = c - gw / 2, c + gw / 2
        base = top + .31
        m.poly([w.P(g0, depth, base), w.P(g1, depth, base), w.P(c, depth, peak)], wall[0], wall[1])
        m.poly([w.P(g1, -.4, base), w.P(g0, -.4, base), w.P(c, -.4, peak)], wall[0], wall[1])
        for u0, u1, z0, z1 in ((g0 - e, c, base + .02, peak + .14), (c, g1 + e, peak + .14, base + .02)):
            m.poly([w.P(u0, o, z0), w.P(u1, o, z1), w.P(u1, -.55, z1), w.P(u0, -.55, z0)], 'roof_seam', roofcol)
            if not lod:
                m.poly([w.P(u0, o, z0 - .24), w.P(u1, o, z1 - .24), w.P(u1, o, z1), w.P(u0, o, z0)], 'paint', trim)
                m.poly([w.P(u1, o, z1 - .24), w.P(u0, o, z0 - .24), w.P(u0, depth, z0 - .24), w.P(u1, depth, z1 - .24)], 'paint', trim)
        if not lod:
            r = min(.8, gable * .28); zc = base + gable * .38
            m.poly([w.P(c + r * math.cos(t), depth + .04, zc + r * math.sin(t)) for t in np.arange(10) * math.pi / 5], 'glass', '#33474f')
    z0, z1 = head + .45, top - .3
    lines = [(text, cap)] + ([(sub, cap * .42)] if sub else [])
    cs = [min(cp, (W - 1.6) / width(t, 1.0, style)) for t, cp in lines]
    total = sum(cs) + (.4 * cs[-1] if sub else 0)
    scale = min(1.0, (z1 - z0) / total)
    z = (z0 + z1) / 2 + total * scale / 2
    for (t, _), cp in zip(lines, cs):
        cp *= scale
        w.text(m, t, c, depth + .14, z - cp, cp, ink, lod, style)
        z -= cp * 1.4
    return peak


def flat_canopy(w, m, u0, u1, lod, col, z=3.55, out=1.9):
    j = (w.i % 4) * .016
    w.box(m, u0 + .1, u1 - .1, .012, out, z + j, z + .32 + j, 'metal_panel', col, 'b')
    if not lod:
        w.box(m, u0 + .14, u1 - .14, out + .004, out + .03, z + .06 + j, z + .14 + j, 'paint', '#d9d2bf', 'b')
        n = max(2, int((u1 - u0) // 4) + 1)
        for k in range(n):
            u = u0 + .4 + (u1 - u0 - .8) * k / (n - 1)
            m.tube(w.P(u, out - .15, z + .32), w.P(u, .03, z + 1.25), .025, n=4, slot='metal', color='#3b4043')


def walk(w, m, u0, u1, lod, col, z=3.7, out=2.6, roofslot='roof_seam', posts=True):
    """Shed roof over the front walk on steel posts."""
    if u1 - u0 < 1.5:
        return
    j = (w.i % 4) * .016
    m.poly([w.P(u0, out, z + .25 + j), w.P(u1, out, z + .25 + j), w.P(u1, .01, z + 1.05 + j), w.P(u0, .01, z + 1.05 + j)], roofslot, col)
    w.box(m, u0, u1, out - .14, out - .004, z + j, z + .244 + j, 'paint', '#d9d2bf', 'u')
    if lod:
        return
    m.poly([w.P(u0, .01, z + .06 + j), w.P(u1, .01, z + .06 + j), w.P(u1, out - .14, z + .06 + j), w.P(u0, out - .14, z + .06 + j)][::-1], 'paint', '#c9c3b2')
    for u, f in ((u0, 1), (u1, 0)):
        q = [w.P(u, .01, z + .06 + j), w.P(u, out - .14, z + .06 + j), w.P(u, out - .14, z + .24 + j), w.P(u, .01, z + 1.04 + j)]
        m.poly(q[::-1] if f else q, 'paint', '#d9d2bf')
    if posts:
        n = max(1, round((u1 - u0) / 5.8))
        for k in range(n):
            u = u0 + (u1 - u0) * (k + .5) / n
            w.box(m, u - .09, u + .09, out - .42, out - .24, .1, z + .06 + j, 'metal', '#4c5254', 'du')
            w.box(m, u - .2, u + .2, out - .53, out - .13, -.1, .55, 'concrete', '#a7a296', 'd')


def pavement(w, m, u0, u1, out, lod):
    if not lod:
        w.box(m, u0, u1, .005 + (w.i % 3) * .006, out + (w.i % 3) * .011, -.55, .06 + (w.i % 5) * .007, 'concrete', '#a9a59a', 'bd')


def trim_bits(w, m, u, lod):
    """A bench and a litter bin by a doorway."""
    w.box(m, u, u + 1.8, .55, 1.0, .42, .5, 'wood', '#7a5b3d')
    w.box(m, u, u + 1.8, .5, .57, .5, .95, 'wood', '#7a5b3d', 'd')
    for v in (u + .12, u + 1.6):
        w.box(m, v, v + .08, .58, .96, 0, .42, 'metal', METAL, 'du')
    m.tube(w.P(u + 2.4, .75, 0), w.P(u + 2.4, .75, .95), .28, n=8, slot='metal', color='#40484b')


# ------------------------------------------------------------------ garden centre
def garden(m, gpoly, ring, main, lod, h, cope, seed):
    R = random.Random(seed)
    pts = list(orient(gpoly, 1.0).exterior.coords)[:-1]
    m.poly([(x, y, .045) for x, y in pts], 'concrete', '#99958c')
    outer = Polygon(ring).exterior
    south = [w for w in edges(gpoly) if w.n[1] < -.8 and outer.distance(Point(*w.mid)) < .1]
    sign_edge = max(south, key=lambda w: w.L).i if south else -1
    for w in edges(gpoly):
        if outer.distance(Point(*w.mid)) > .1:
            continue
        L = w.L
        n = max(1, round(L / 3.2))
        if lod:
            w.quad(m, 0, L, Z0, .9, 0, 'block', '#a59d8d')
            w.box(m, 0, L, -.12, 0, h - .25, h, 'metal', '#3f4a44')
            for k in range(n + 1):
                u = min(L - .2, L * k / n)
                w.box(m, u, u + .2, -.14, -.02, .9, h - .25, 'metal', '#3f4a44', 'du')
            continue
        w.quad(m, 0, L, Z0, .9, 0, 'block', '#a59d8d')
        m.poly([w.P(L, -.18, 0), w.P(0, -.18, 0), w.P(0, -.18, .9), w.P(L, -.18, .9)], 'block', '#968f80')
        w.box(m, 0, L, -.21, .04, .9, 1.02 + (w.i % 3) * .011, 'concrete', '#b4aea0', 'd')
        for k in range(n + 1):
            u = min(L - .312, max(.012, L * k / n - .15))
            w.box(m, u, u + .3, -.24, .07, -.1, h + .25 + (w.i % 3) * .013, 'block', '#8b8476', 'd')
        for z in (1.25, h - .5, h - .08):
            w.box(m, 0, L, -.12, -.07, z, z + .07, 'metal', '#2f3a35', 'lr')
        nb = int(L / .42)
        for k in range(nb):
            u = (k + .5) * L / nb
            m.poly([w.P(u - .025, -.065, 1.0), w.P(u + .025, -.065, 1.0), w.P(u + .025, -.065, h), w.P(u - .025, -.065, h)], 'metal', '#2f3a35')
        if L > 12 and w.n[1] < -.8 and w.i == sign_edge:
            w.box(m, L / 2 - 4.2, L / 2 + 4.2, -.02, .14, h - .1, h + 1.0, 'metal_panel', '#35523f')
            w.text(m, 'GARDEN CENTER', L / 2, .16, h + .15, .62, '#f1ecdd', lod, room=7.8)
    x0, y0, x1, y1 = gpoly.bounds
    inner = gpoly.buffer(-3.0)
    # shade house: the largest rectangle of the north half that stays inside the yard
    best = None
    for a in np.arange(x0 + 3, x1 - 9, 3.0):
        for b in np.arange(a + 9, x1 - 2.9, 3.0):
            for d in np.arange(y1 - 3, y0 + 12, -3.0):
                c = max(d - 18, (y0 + y1) / 2 - 4)
                if d - c > 7 and (not best or (b - a) * (d - c) > best[0]) and inner.buffer(.01).contains(box(a, c, b, d)):
                    best = ((b - a) * (d - c), a, b, c, d)
    if best:
        _, a, b, c, d = best
        xs = np.linspace(a, b, max(2, int((b - a) // 6) + 1))
        ys = np.linspace(c, d, max(2, int((d - c) // 6) + 1))
        for i in range(len(xs) - 1):
            m.box(xs[i] + .02, xs[i + 1] - .02, c, d, 4.0 + .05 * (i % 2), 4.1 + .05 * (i % 2), 'metal_panel', '#4f6b55' if i % 2 else '#5b7660')
        if not lod:
            for x in xs:
                for y in ys:
                    m.box(x - .06, x + .06, y - .06, y + .06, 0, 4.0, 'metal', '#8d9294', 'du')
    if lod:
        return
    greens = ['#3f6b32', '#567d38', '#2f5a35', '#6b7f3a']
    blooms = ['#a8434a', '#c7a02f', '#7b4f8f', '#d9d4c4']
    y = y0 + 3.2
    row = 0
    while y < y1 - 3:
        x = x0 + 3
        while x < x1 - 5:
            if gpoly.buffer(-2).contains(box(x, y - .6, x + 3.4, y + .6)):
                kind = R.random()
                if kind < .72:                                                       # bench table of pots
                    m.box(x, x + 3.4, y - .55, y + .55, .72, .8, 'wood', '#8b7152')
                    for lx in (x + .15, x + 3.17):
                        m.box(lx, lx + .08, y - .45, y + .45, .045, .72, 'metal', '#5d6264', 'du')
                    for k in range(4):
                        px = x + .15 + k * .82
                        ht = .8 + R.uniform(.18, .55)
                        m.box(px, px + .62, y - .4, y + .4, .8, ht, 'paint', R.choice(greens), 'd')
                        if row % 2 == 0:
                            m.box(px + .1, px + .5, y - .25, y + .25, ht, ht + .09, 'paint', R.choice(blooms), 'd')
                elif kind < .9:                                                      # soil bags on a pallet
                    m.box(x, x + 1.3, y - .6, y + .6, .045, .18, 'wood', '#9a7d55')
                    for k in range(4):
                        o = .04 * (k % 2)
                        m.box(x + .06 + o, x + 1.22 + o, y - .55, y + .55, .18 + k * .2, .365 + k * .2, 'paint', '#6b4a33' if k < 3 else '#b9a06a')
                else:                                                                # young trees in tubs
                    for k in range(3):
                        px = x + .4 + k * 1.1
                        m.tube((px, y, .04), (px, y, .55), .3, n=6, slot='paint', color='#2d2f30')
                        m.lathe([(0.02, .55), (.48, 1.05), (.34, 1.8), (0.0, 2.5)], n=6, center=(px, y), slot='paint', color=R.choice(greens), smooth=False)
            x += 4.6
        y += 3.4
        row += 1


# ------------------------------------------------------------------ the two home stores
HOME = {
    'ma-112366_900936': dict(name="LOWE'S", h=9.0, slot='stucco', tones=['#c1b8a4', '#bdb4a0', '#c4bca9'], accent='#23457a',
                             base=('block', '#7d776c'), cope='#2b4a7a', ink='#f4f4ee', garden=box(-200, -200, -31.5, -3),
                             main_x=-12.0, pro_x=64.0, pro='LUMBER', tag='HOME IMPROVEMENT', words=['APPLIANCES', 'PAINT', 'FLOORING', 'KITCHENS', 'TOOLS', 'MILLWORK']),
    'ma-113334_901587': dict(name='THE HOME DEPOT', h=8.8, slot='block', tones=['#bfb6a3', '#bab19e', '#c3bbaa'], accent='#d8681f',
                             base=('block', '#86807a'), cope='#c2601f', ink='#f6f1e6', garden=box(47.5, -200, 200, 8),
                             main_x=24.0, pro_x=-58.0, pro='PRO ENTRANCE', tag=None, words=['RENTALS', 'LUMBER', 'HARDWARE', 'APPLIANCES', 'FLOORING', 'PAINT']),
}


def home_store(b, lod, m, pieces, st):
    ring = b['ring']; poly = Polygon(ring)
    gpoly = poly.intersection(st['garden'])
    gpoly = max(getattr(gpoly, 'geoms', [gpoly]), key=lambda g: g.area)
    main = poly.difference(st['garden'])
    main = max(getattr(main, 'geoms', [main]), key=lambda g: g.area)
    h = st['h']; roof = h - .9; slot = st['slot']; tones = st['tones']; acc = st['accent']
    W = edges(main)
    fronts = [w for w in W if w.n[1] < -.8 and w.L > 10 and w.mid[1] < -25]
    backs = sorted([w for w in W if w.n[1] > .8], key=lambda w: -w.L)
    west = sorted([w for w in W if w.n[0] < -.8], key=lambda w: -w.L)
    out = Polygon(ring).exterior
    for w in W:
        if w in fronts:
            front_wall(w, m, pieces, st, lod, h, roof, gpoly)
        elif out.distance(Point(*w.mid)) > .1:                     # the wall the garden centre leans on
            panels(w, m, 0, w.L, h, slot, tones, lod, pil=False)
            parapet(w, m, 0, w.L, h, roof, slot, tones[0], st['cope'], lod)
            if not lod and w.L > 20:
                for k, f in enumerate((.18, .52, .86)):
                    if f * w.L + 3.4 < w.L and f * w.L > 3.4:
                        racks(w, m, w.L * f - 3.0, w.L * f + 3.0, k + w.i)
                for f in (.02, .5, .98):
                    u = min(w.L - .8, max(.8, w.L * f))
                    w.box(m, u - .55, u + .55, .005, .3, -.1, h + .3, slot, '#a9a08c', 'bd')
                    w.box(m, u - .66, u + .66, -.3, .38, h + .3, h + .48, 'metal', st['cope'])
            if w.L > 8:
                ops = [(w.L * f - 1.8, w.L * f + 1.8, .06, 3.2) for f in (.35, .7)]
                for a, bb, lo, hi in ops:
                    w.quad(m, a, bb, lo, hi, .2, 'glass', '#2b414b')
                    w.box(m, a - .1, bb + .1, .005, .26, hi, hi + .18, 'metal', METAL, 'b')
        else:
            docks = 4 if w is backs[0] else 1 if (west and w is west[0]) else 0
            service(w, m, pieces, h, roof, slot, tones, st['cope'], lod, docks=docks,
                    band=(1.7, 1.0, acc) if w.L > 25 else None, dock_at=.3 if w is backs[0] else .6)
            if not lod and w not in backs and w.L > 30:            # buttress piers break the long sides
                n = int(w.L // 15)
                for k in range(1, n):
                    u = w.L * k / n + (2.2 if k % 2 else -1.4)
                    if not (w.n[0] > .8 and abs(u - w.L / 2) < 10.5):
                        w.box(m, u - .7, u + .7, .006, .38, -.2, h + .5, slot, '#a79e8a', 'bd')
                        w.box(m, u - .8, u + .8, -.3, .46, h + .5, h + .68, 'metal', st['cope'])
            if w is backs[0] and w.L > 40:
                t = Mesh(); yard_stuff(w, t, w.L * .62, lod); m.add(t, (0, 0, w.gz(w.L * .62 + 4)))
            if w.n[0] > .8 and w.L > 60:                           # tall name on the long side wall
                w.box(m, w.L / 2 - 9.5, w.L / 2 + 9.5, .006, .18, h - 5.0, h - 2.4, 'stucco', '#ded7c5', 'b')
                w.text(m, st['name'], w.L / 2, .2, h - 4.6, 1.7, acc, lod, room=17.5)
    garden(m, gpoly, ring, main, lod, 3.9, st['cope'], 11)
    roofscape(m, main, roof, fronts[0].yaw, lod, seed=len(ring))


def at_x(w, x):
    return (x - w.a[0]) / w.d[0]


def front_wall(w, m, pieces, st, lod, h, roof, gpoly):
    slot, tones, acc = st['slot'], st['tones'], st['accent']
    L = w.L
    uc = at_x(w, st['main_x']); up = at_x(w, st['pro_x'])
    ops = []; holes_u = []
    if 0 < uc < L:
        c = min(max(uc, 12.5), L - 12.5)
        ops = [(c - 10.5, c - 6.9, .9, 3.5), (c - 6.2, c - 2.4, .04, 3.7), (c - 1.6, c + 1.6, .9, 3.5), (c + 2.4, c + 6.2, .04, 3.7), (c + 6.9, c + 10.5, .9, 3.5)]
        holes_u = [(c - 11.6, c + 11.6)]
    pro = 0 < up < L
    if pro:
        p = min(max(up, 6.5), L - 6.5)
        ops += [(p - 1.6, p + 1.6, .04, 3.2)]
    ops = [o for o in ops if o[0] > .3 and o[1] < L - .3]
    lo_h = 4.6
    panels_front(w, m, 0, L, lo_h, h, slot, tones, lod, ops)
    parapet(w, m, 0, L, h, roof, slot, tones[0], st['cope'], lod)
    pavement(w, m, 0, L, 3.9, lod)
    w.box(m, 0, L, .006, .2, h - 1.55, h - .85, 'metal_panel', acc, 'b' if not lod else 'bdlr')
    for k, u in enumerate(np.arange(3.8, L - 2, 7.6)):
        if not any(a - .9 < u < b + .9 for a, b in holes_u) and not (pro and abs(u - p) < 6.4):
            top = h + (.75 if k % 3 == 0 else .25)                                # piers break the skyline
            w.box(m, u - .6, u + .6, .004, .34, -.2 if lod else 1.06, top, slot, '#a9a08c', 'bd')
            w.box(m, u - .72, u + .72, -.3, .44, top, top + .2, 'metal', st['cope'])
            if not lod:
                w.box(m, u - .7, u + .7, .006, .42, -.2, 1.06, st['base'][0], st['base'][1], 'bd')
                w.box(m, u - .18, u + .18, .34, .56, 4.3, 4.5, 'metal', METAL, 'b')
                w.box(m, u - .14, u + .14, .37, .53, 4.24, 4.296, 'lit_glass', '#f0dca4', 'u')
    base_gaps(w, m, ops, st['base'])
    # department names high on the blank bays, and sheds and pallets standing on the walk
    free = []
    for u in np.arange(7.6, L - 6, 7.6):
        if not any(a - 4.5 < u < b + 4.5 for a, b in holes_u) and not (pro and abs(u - p) < 9):
            free.append(float(u))
    for k, u in enumerate(free):
        if k % 2 == 0:
            t = st['words'][(w.i + k // 2) % len(st['words'])]
            cap = min(1.05, 6.0 / width(t, 1.0, 'sans'))
            half = width(t, 1.0, 'sans') * cap / 2 + .4
            w.box(m, u - half, u + half, .01, .15, 5.0, 6.45, 'metal_panel', acc, 'b')
            w.text(m, t, u, .16, 5.72 - cap / 2, cap, '#f4f0e4', lod)
        if lod:
            continue
        j = (k + w.i) % 5
        if j == 0:
            shed(w, m, u - 1.6, 3.0, ['#9a4a38', '#b9a57f', '#6f7f74'][k % 3])
        elif j == 1:
            seasonal(w, m, u - 2.8, u + 3.0, 0)
        elif j == 2:
            racks(w, m, u - 2.8, u + 2.8, k)
        elif j == 3:
            seasonal(w, m, u - 2.0, u + 2.2, 1)
        else:
            propane(w, m, u - 2.4)
            vending(w, m, u + .8, acc)
    if holes_u:
        c = (holes_u[0][0] + holes_u[0][1]) / 2
        gabled = st['name'] == "LOWE'S"
        portal(w, m, c, 22.0, h + (0 if gabled else .6), lod, ('stucco', acc), '#ddd6c4', st['name'], st['ink'], 2.3,
               depth=3.8, sub=st['tag'], gable=2.4 if gabled else 0.0, roofcol='#1d3760')
        if not gabled:                                                   # stepped crown over the orange head
            top = h + 2.4
            w.box(m, c - 7.0, c + 7.0, 1.2, 3.55, top - .1, top + 1.0, 'stucco', acc, 'd')
            w.box(m, c - 7.25, c + 7.25, 1.0, 3.75, top + 1.0, top + 1.25, 'concrete', '#ddd6c4')
        for side in (-1, 1):                                             # wings step down either side of the head
            u = c + side * 12.4
            w.box(m, u - 1.1, u + 1.1, .009, 1.1, -.2, h + .9, 'stucco', '#d3cab5', 'bd')
            w.box(m, u - 1.25, u + 1.25, -.3, 1.25, h + .9, h + 1.15, 'metal', st['cope'])
        for a, bb, lo, hi in ops:                                        # glazed vestibules standing out of the wall
            mid = (a + bb) / 2
            if lo < .1 and abs(mid - c) < 8:
                vestibule(w, m, mid, lod, acc)
        if not lod:
            for u in np.arange(c - 10.0, c + 10.1, 2.0):
                bollard(m, w.P(u, 4.35, 0), '#b4342a' if st['name'] != "LOWE'S" else '#2b4a7a')
            w.text(m, 'ENTRANCE', c - 4.3, .03, 3.82, .34, '#2b2f31', lod)
            w.text(m, 'EXIT', c + 4.3, .03, 3.82, .34, '#2b2f31', lod)
            seasonal(w, m, c - 19.6, c - 14.0, 0)
            racks(w, m, c + 14.0, min(L - 1, c + 19.6), 1)
            trim_bits(w, m, c - 1.4, lod)
            if not gabled:                                               # a rental trailer and a pickup-load of boards
                trailer(w, m, c - 24.0, acc)
        for k, du in enumerate((-13.0, 5.0)):
            x, y, _ = w.P(c + du, 5.0, 0)
            if not lod:
                corral(m, x, y, w.yaw, 4 - k)
    if pro:
        portal(w, m, p, 11.0, h - .6, lod, ('stucco', acc), '#ddd6c4', st['pro'], st['ink'], 1.15, depth=2.6)
        if not lod:
            doors(w, m, p, z=.07)
            for u in (p - 4.2, p + 2.4):                            # stacked lumber and blocks beside the door
                for k in range(4):
                    w.box(m, u, u + 1.8, .3 + .02 * k, 1.3 - .02 * k, .065 + k * .24, .285 + k * .24, 'wood', '#b9976a' if k % 2 else '#a8865b')
            for u in (p - 1.9, p + 1.9):
                bollard(m, w.P(u, 3.2, 0))


def base_gaps(w, m, ops, base):
    """The base course, broken at every door."""
    at = 0
    for a, b in [(a, b) for a, b, lo, hi in sorted(ops) if lo < 1.0] + [(w.L, w.L)]:
        if a - at > .05:
            w.box(m, at, a, .008, .14, -.2, 1.047, base[0], base[1], 'bd')
        at = b


def panels_front(w, m, u0, u1, mid, h, slot, tones, lod, ops):
    """Front wall: openings in the lower storey, toned bays above."""
    openings(w, m, u0, u1, Z0, mid, ops, slot, tones[0], lod, depth=.4, step=1.3)
    n = 1 if lod else max(1, round((u1 - u0) / 7.6))
    for k in range(n):
        a, b = u0 + (u1 - u0) * k / n, u0 + (u1 - u0) * (k + 1) / n
        w.quad(m, a, b, mid, h, 0, slot, tones[k % 3])
    if not lod:
        w.box(m, u0, u1, .007, .12, mid, mid + .16, 'concrete', '#d8d1c0', 'b')


def seasonal(w, m, u0, u1, kind):
    """Goods set out along the front: mowers or grills, then bagged mulch."""
    u = u0; k = 0
    while u + 1.5 < u1:
        if kind == 0:
            col = ['#2f6b3a', '#b5482c', '#2d3033'][k % 3]
            w.box(m, u, u + 1.0, .7, 1.7, .25, .62, 'paint', col)
            w.box(m, u + .25, u + .75, .9, 1.45, .62, .95, 'paint', '#2a2c2e', 'd')
            w.box(m, u + .1, u + .9, .45, .5, .95, 1.02, 'metal', METAL)
            for v in (u - .02, u + .9):
                for o in (.75, 1.55):
                    w.box(m, v, v + .12, o - .14, o + .14, 0, .28, 'paint', '#1f2123')
        else:
            for i in range(5):
                w.box(m, u + .03 * (i % 2), u + 1.25 + .03 * (i % 2), .5, 1.5, .065 + i * .2, .25 + i * .2, 'paint', '#7c3b2a' if i < 4 else '#c9a227')
        u += 1.55; k += 1


def vestibule(w, m, c, lod, acc):
    a, b, o = c - 2.3, c + 2.3, 2.2
    if lod:
        w.box(m, a, b, .02, o, 0, 3.75, 'glass', '#324a55', 'fd')
        return
    for u, f in ((a, 1), (b, 0)):
        q = [w.P(u, .02, 0), w.P(u, o, 0), w.P(u, o, 3.3), w.P(u, .02, 3.3)]
        m.poly(q[::-1] if f else q, 'glass', '#3a545f')
    w.quad(m, a, b, .0, 3.3, o, 'glass', '#324a55')
    for u in (a, c - 1.55, c + 1.55, b):
        w.box(m, u - .07, u + .07, o - .08, o + .1, 0, 3.3, 'metal', '#c3c6c4', 'd')
    for v in (.8, 1.55):
        for u in (a, b - .09):
            w.box(m, u - .02, u + .11, .02, o - .09, v, v + .07, 'metal', '#c3c6c4')
    w.box(m, a - .2, b + .2, .01, o + .35, 3.3, 3.75, 'metal_panel', '#d9d4c6', 'b')
    doors(w, m, c, z=.07, depth=-(o - .04))


def racks(w, m, u0, u1, seed):
    """Pallet racking of bagged and boxed goods against the wall."""
    R = random.Random(seed * 7 + 3)
    n = max(1, int((u1 - u0) // 1.45))
    for k in range(n + 1):
        u = u0 + (u1 - u0) * k / n
        for o in (.55, 1.45):
            w.box(m, u - .04, u + .04, o, o + .06, 0, 2.55, 'metal', '#2f5a8c', 'd')
    for z in (1.0, 2.05):
        w.box(m, u0 - .05, u1 + .05, 1.47, 1.55, z, z + .1, 'metal', '#c9752a')
        w.box(m, u0, u1, .5, 1.46, z + .02, z + .08, 'wood', '#9a7d55', 'b')
    for z in (.08, 1.1, 2.15):
        for k in range(n):
            a = u0 + (u1 - u0) * k / n
            if R.random() < .85:
                hh = R.uniform(.35, .85)
                w.box(m, a + .12, a + (u1 - u0) / n - R.uniform(.1, .35), .62, 1.4, z, z + hh, 'paint',
                      R.choice(['#8a7458', '#b9a06a', '#7c3b2a', '#c4c0b4', '#4f6353']), 'd')


def propane(w, m, u):
    """Cylinder exchange cage."""
    for z in (0, .9, 1.8):
        w.box(m, u + .01, u + 2.19, .3, 1.135, z + .02, z + .08, 'metal', '#8d9396')
    for v in (u, u + .72, u + 1.45, u + 2.16):
        w.box(m, v, v + .04, 1.11, 1.15, 0, 1.86, 'metal', '#8d9396', 'du')
    for z in (.08, .96):
        for k in range(5):
            m.tube(w.P(u + .25 + k * .42, .72, z), w.P(u + .25 + k * .42, .72, z + .55), .17, n=6, slot='paint', color='#c9ccc8')


def vending(w, m, u, acc):
    for k, col in enumerate(('#2c5a8a', '#9a2f2a')):
        v = u + k * 1.15
        w.box(m, v, v + 1.0, .2, 1.05, -.05, 1.95, 'paint', col, 'd')
        w.box(m, v + .1, v + .68, 1.05, 1.07, .75, 1.75, 'lit_glass', '#d8e4e8', 'b')


def trailer(w, m, u, acc):
    """Hire trailer parked nose-in beside the walk."""
    w.box(m, u, u + 3.4, 2.0, 3.7, .55, .72, 'metal', '#35383a')
    for o0, o1 in ((2.0, 2.08), (3.62, 3.7)):
        w.box(m, u, u + 3.4, o0, o1, .72, 1.25, 'paint', acc, 'd')
    for v in (u, u + 3.32):
        w.box(m, v, v + .08, 2.08, 3.62, .72, 1.25, 'paint', acc, 'd')
    w.box(m, u + 3.4, u + 4.5, 2.78, 2.92, .55, .65, 'metal', '#35383a')
    for o in (1.82, 3.72):
        m.tube(w.P(u + 1.5, o, .36), w.P(u + 1.5, o + .16, .36), .36, n=10, slot='paint', color='#1f2123')


def shed(w, m, u, W, col):
    """A display garden shed with a gable roof."""
    a, b, c = u, u + W, u + W / 2
    w.box(m, a, b, .35, 2.45, .06, 2.0, 'board_batten', col, 'du')
    m.poly([w.P(a, 2.45, 2.0), w.P(b, 2.45, 2.0), w.P(c, 2.45, 2.75)], 'board_batten', col)
    m.poly([w.P(b, .35, 2.0), w.P(a, .35, 2.0), w.P(c, .35, 2.75)], 'board_batten', col)
    for u0, u1, z0, z1 in ((a - .15, c, 1.96, 2.81), (c, b + .15, 2.81, 1.96)):
        m.poly([w.P(u0, 2.6, z0), w.P(u1, 2.6, z1), w.P(u1, .24, z1), w.P(u0, .24, z0)], 'roof_asphalt', '#55504a')
    w.box(m, c - .55, c + .55, 2.45, 2.49, .1, 1.82, 'paint', '#e6e0cf', 'b')


# ------------------------------------------------------------------ the two plazas
def unit(name, a, b, h, wall, roofcol='#47584f', ink='#f1ecdd', kind='shop', gable=0.0, sub=None, portal_w=None, awn=None, at=None, style='sans'):
    return dict(name=name, a=a, b=b, h=h, wall=wall, roof=roofcol, ink=ink, kind=kind, gable=gable, sub=sub, pw=portal_w, awn=awn, at=at, style=style)


def shopfront(w, m, u0, u1, U, lod, roof, sign_here, portal_here):
    """The unit stands on its own piece of ground: drawn with its floor at 0, then moved up or down."""
    global Z0
    mid = portal_here if portal_here is not None else (u0 + u1) / 2
    dz = round(w.gz(mid, 1.0) + .02, 2)
    if abs(dz) < .2:
        dz = 0.0
    H = U['h'] + max(0.0, dz) * .8
    t = Mesh(); keep = Z0; Z0 = keep - dz
    unit_front(w, t, u0, u1, dict(U, h=H - dz), lod, roof - dz, sign_here, portal_here)
    Z0 = keep
    m.add(t, (0, 0, dz))


def unit_front(w, m, u0, u1, U, lod, roof, sign_here, portal_here):
    slot, col = U['wall']; h = U['h']; L = u1 - u0
    ops = []
    cpos = (u0 + u1) / 2
    if portal_here is not None:
        cpos = portal_here
    if L > 2.6:
        nb = max(1, round((L - .8) / 4.6))
        for i in range(nb):
            a, b = u0 + .4 + (L - .8) * i / nb + .28, u0 + .4 + (L - .8) * (i + 1) / nb - .28
            ops.append((a, b, .06 if i == nb // 2 else .6, 3.35))
    if portal_here is not None and U['pw']:
        half = U['pw'] / 2
        ops = [o for o in ops if o[1] < cpos - half - .3 or o[0] > cpos + half + .3]
        step = U['pw'] / 5.0
        ops += [(cpos - half + .2 + i * step, cpos - half - .2 + (i + 1) * step, .06 if i in (1, 3) else .6, 3.9) for i in range(5)]
    openings(w, m, u0, u1, Z0, h, ops, slot, col, lod, depth=.34, step=1.5)
    parapet(w, m, u0, u1, h, roof, slot, col, '#8d877a', lod)
    pavement(w, m, u0, u1, 3.5, lod)
    if not lod:
        w.box(m, u0, u1, .006, .16, h - .5, h - .22, 'concrete', '#d6cfbd', 'b')
        for u in (u0 + .012, u1 - .332):
            w.box(m, u, u + .32, .008, .15 + (w.i % 3) * .009, .065, h - .51, slot, col, 'bdu')
        R = random.Random(int(abs(U['a']) * 10) + w.i)
        for a, b, lo, hi in ops:
            if lo < .3:
                doors(w, m, (a + b) / 2, z=.07, depth=.34) if b - a > 3.1 else None
                continue
            r = R.random()                                                     # something in every window
            if r < .4:
                for q in range(R.randint(2, 3)):
                    v = a + .25 + q * min(1.1, (b - a - .5) / 3)
                    z = R.uniform(1.1, 1.9)
                    w.box(m, v, v + .65, -.335, -.3, z, z + R.uniform(.55, .9), 'paint', R.choice(['#d8d2c0', '#c9a227', '#a8434a', '#3f7a9a', '#e6e2d4']), 'bdu')
            elif r < .75:
                w.box(m, a + .15, b - .15, -.336, -.27, lo + .12, lo + .55, 'wood', '#8b6a48', 'bd')
                v = a + .3
                while v < b - .7:
                    w.box(m, v, v + .45, -.335, -.28, lo + .55, lo + .55 + R.uniform(.25, .8), 'paint', R.choice(['#6a7f46', '#b9936b', '#7b4f8f', '#d9d4c4', '#9a4a38']), 'bd')
                    v += R.uniform(.6, 1.0)
            else:
                w.box(m, (a + b) / 2 - .5, (a + b) / 2 + .5, -.25, -.2, 2.5, 2.92, 'lit_glass', R.choice(['#f07a5a', '#7ac0e8', '#f0d27a']), 'b')
                w.text(m, 'OPEN', (a + b) / 2, -.19, 2.58, .26, '#22262a', lod)
    if U['pw'] and portal_here is not None:
        half = U['pw'] / 2
        walk(w, m, u0 + .02, cpos - half - .02, lod, U['roof'])
        walk(w, m, cpos + half + .02, u1 - .02, lod, U['roof'])
        peak = portal(w, m, cpos, U['pw'], h, lod, U['wall'], '#e2dbc8', U['name'], U['ink'], 2.0 if U['pw'] > 14 else 1.25,
                      depth=3.3, gable=U['gable'], sub=U['sub'], roofcol=U['roof'], style=U['style'])
        if not lod:
            for u in np.arange(cpos - half + 1.8, cpos + half - 1.7, 2.1):
                bollard(m, w.P(u, 3.9, 0), '#8c2f2b')
            trim_bits(w, m, cpos - half + 1.8, lod)
            x, y, _ = w.P(cpos + half + 3.0, 5.0, 0)
            if U['pw'] > 14:
                corral(m, x, y, w.yaw, 4)
                for k in range(3):                                   # racks of goods by the doors
                    u = cpos + half - 6.5 + k * 1.3
                    for z in (.35, .8, 1.25):
                        w.box(m, u, u + 1.1, .25, .85, z, z + .06, 'metal', METAL)
                        w.box(m, u + .08, u + 1.02, .3, .8, z + .06, z + .3, 'paint', ['#7a9a3a', '#c9832c', '#a8434a'][(k + int(z * 2)) % 3], 'd')
                    for v in (u, u + 1.06):
                        w.box(m, v, v + .04, .25, .29, 0, 1.5, 'metal', METAL, 'du')
                w.box(m, cpos + half + .5, cpos + half + 2.1, .2, 1.0, .06, 1.9, 'paint', '#dfe3e6', 'd')      # ice chest
                w.text(m, 'ICE', cpos + half + 1.3, 1.02, 1.25, .34, '#24508a', lod)
        return peak
    style = (int(abs(U['a'])) // 3 + len(U['name'])) % 3
    if style == 0 and U['awn']:
        flat_canopy(w, m, u0, u1, lod, U['awn'])
    elif style == 1 and U['awn'] and u1 - u0 > 4:                       # one deep fabric awning per bay
        nb = max(1, round((u1 - u0 - .8) / 4.6))
        for i in range(nb):
            a, b = u0 + .4 + (u1 - u0 - .8) * i / nb + .12, u0 + .4 + (u1 - u0 - .8) * (i + 1) / nb - .12
            m.poly([w.P(a, 1.35, 3.1), w.P(b, 1.35, 3.1), w.P(b, .02, 4.25), w.P(a, .02, 4.25)], 'paint', U['awn'])
            w.box(m, a, b, 1.31, 1.352, 2.82, 3.096, 'paint', U['awn'])
            if not lod:
                for q, f in ((a, 1), (b, 0)):
                    tri = [w.P(q, .02, 3.1), w.P(q, 1.31, 3.1), w.P(q, .02, 4.22)]
                    m.poly(tri if not f else tri[::-1], 'paint', U['awn'])
    else:
        walk(w, m, u0 + .02, u1 - .02, lod, U['roof'], posts=False)
        if not lod:
            for u in (u0 + .35, u1 - .35) if u1 - u0 > 1.6 else ():
                w.box(m, u - .09, u + .09, 2.18, 2.36, -.1, 3.76, 'metal', '#4c5254', 'du')
    if U['gable'] and sign_here:                                     # a pediment over the middle of the unit
        half = min(L / 2 - .5, 6.0)
        a, c, b = cpos - half, cpos, cpos + half
        top = h + .2 + (w.i % 5) * .021
        m.poly([w.P(a, .02, top), w.P(b, .02, top), w.P(c, .02, top + U['gable'])], slot, col)
        m.poly([w.P(b, -.3, top), w.P(a, -.3, top), w.P(c, -.3, top + U['gable'])], slot, col)
        for x0, x1, z0, z1 in ((a - .2, c, top, top + U['gable'] + .12), (c, b + .2, top + U['gable'] + .12, top)):
            m.poly([w.P(x0, .28, z0), w.P(x1, .28, z1), w.P(x1, -.45, z1), w.P(x0, -.45, z0)], 'roof_seam', U['roof'])
            if not lod:
                m.poly([w.P(x0, .28, z0 - .18), w.P(x1, .28, z1 - .18), w.P(x1, .28, z1), w.P(x0, .28, z0)], 'paint', '#e2dbc8')
    if not lod and L > 8:
        for k, u in enumerate((u0 + 1.0, u1 - 2.4)):
            if (w.i + int(u)) % 3 == 0:
                trim_bits(w, m, u, lod) if u + 2.8 < u1 else None
            else:
                w.box(m, u, u + 1.2, .25, .9, .02, .55, 'concrete', '#8f887a', 'd')
                w.box(m, u + .12, u + 1.08, .34, .82, .55, .95 + .1 * k, 'paint', '#46683a', 'd')
    if sign_here and U['name']:
        room = min(L - 1.4, 13.0)
        cap = min(1.1, room / width(U['name'], 1.0, U['style']))
        bw = width(U['name'], 1.0, U['style']) * cap / 2 + .35
        z = 4.95
        if not lod:
            w.box(m, cpos - bw - .1, cpos + bw + .1, .012, .1, z - .2, z + .1 + cap + .3, 'paint', '#e2dbc8', 'b')
            for u in (cpos - bw * .6, cpos + bw * .6):
                m.tube(w.P(u, .5, z + cap + .5), w.P(u, .03, z + cap + .5), .025, n=4, slot='metal', color='#3b4043')
                w.box(m, u - .12, u + .12, .45, .62, z + cap + .43, z + cap + .55, 'metal', '#2b2f31')
        w.box(m, cpos - bw, cpos + bw, .01, .14, z - .1, z + .1 + cap + .2, 'metal_panel', U['awn'] or '#3d4446', 'b')
        w.text(m, U['name'], cpos, .15, z + .1, cap, U['ink'], lod, U['style'])
    return h


def endwall(w, m, st, lod):
    """The side the car park sees: brick piers, a cornice, a raised middle bay carrying the name, shop windows low down."""
    L, H = w.L, st['backh']
    n = max(3, int(L // 7))
    if n % 2 == 0:
        n += 1
    step = L / n
    mid = n // 2
    for k in range(n + 1):
        u = min(L - .46, max(.46, k * step))
        top = H + (1.5 if k in (mid, mid + 1) else .45)
        w.box(m, u - .45, u + .45, .006, .36, -.2, top, 'brick', '#7c3f31', 'bd')
        w.box(m, u - .56, u + .56, -.3, .46, top, top + .18, 'concrete', '#cfc7b3')
    a, b = mid * step + .46, (mid + 1) * step - .46
    w.box(m, a, b, -.3, .2, H + .03, H + 1.2, 'stucco', '#d8cdb2')
    w.box(m, a, b, -.34, .28, H + 1.2, H + 1.4, 'concrete', '#cfc7b3')
    name = st['endname']
    cap = min(.95, (step - 1.5) / width(name, 1.0, 'serif'))
    w.text(m, name, (a + b) / 2, .22, H + .62 - cap / 2, cap, st['endink'], lod, 'serif')
    w.box(m, 0, L, .008, .2, 4.45, 4.75, 'concrete', '#cfc7b3', 'b')
    for k in range(n):
        u = (k + .5) * step
        kind = (0, 1, 0, 2)[(k + w.i) % 4] if k != mid else 1
        half = min(2.0, step / 2 - 1.0)
        w.quad(m, u - half, u + half, .9 if kind != 2 else 1.9, 3.3, .14, 'glass', '#2b414b')
        if lod:
            continue
        lo = .9 if kind != 2 else 1.9
        w.box(m, u - half - .12, u + half + .12, .12, .3, lo - .16, lo, 'concrete', '#cfc7b3', 'b')
        w.box(m, u - half - .12, u + half + .12, .12, .24, 3.3, 3.52, 'concrete', '#cfc7b3', 'b')
        for v in np.linspace(u - half, u + half - .06, 4):
            w.box(m, v, v + .06, .14, .2, lo, 3.3, 'metal', METAL, 'bdu')
        if kind == 1:
            m.poly([w.P(u - half - .25, 1.0, 3.25), w.P(u + half + .25, 1.0, 3.25), w.P(u + half + .25, .03, 3.95), w.P(u - half - .25, .03, 3.95)], 'paint', st['endawn'])
            w.box(m, u - half - .25, u + half + .25, .96, 1.002, 3.02, 3.246, 'paint', st['endawn'])


def plaza(b, lod, m, pieces, st):
    ring = b['ring']; poly = Polygon(ring)
    W = edges(poly)
    longrear = max((w for w in W if w.n @ np.array(st['front'], float) < -.3), key=lambda w: w.L)
    axis = st['axis']; fdir = np.array(st['front'], float)
    fronts = [w for w in W if w.n @ fdir > .9 and w.L > 5]
    roof = st['roof']
    for w in W:
        lo, hi = w.a[axis], w.b[axis]
        if w in fronts:
            for U in st['units']:
                ua = (U['a'] - w.a[axis]) / w.d[axis]; ub = (U['b'] - w.a[axis]) / w.d[axis]
                u0, u1 = max(0, min(ua, ub)), min(w.L, max(ua, ub))
                if u1 - u0 < .4:
                    continue
                here = None
                if U['pw']:
                    at = (U['at'] - w.a[axis]) / w.d[axis]
                    if u0 <= at <= u1:
                        here = min(max(at, U['pw'] / 2 + .1), w.L - U['pw'] / 2 - .1)
                # sign on the unit's longest stretch
                best = max(fronts, key=lambda f: max(0, min(f.b[axis], U['b']) - max(f.a[axis], U['a'])))
                shopfront(w, m, u0, u1, U, lod, roof, best is w, here)
        else:
            rear = w.n @ fdir < -.3
            if rear:
                docks = 3 if w is longrear else 0
                service(w, m, pieces, st['backh'], roof, 'block', ['#a59c8d', '#9b9283', '#afa696'], '#77736a', lod, docks=docks, dock_at=.4)
                if w.L > 40:
                    t = Mesh(); yard_stuff(w, t, w.L * .7, lod); m.add(t, (0, 0, w.gz(w.L * .7 + 4)))
                elif w.L > 11 and not lod:
                    u = w.L * .7; g = w.gz(u)
                    w.box(m, u - 1.1, u + 1.1, .4, 1.9, g - .2, g + .14, 'concrete', '#8b877e', 'd')
                    w.box(m, u - 1.1, u + 1.1, .4, 1.9, .14 + g, 1.5 + g, 'metal', '#3f5a46' if w.i % 2 else '#5a4a3f', 'd')
                    w.box(m, u - 1.16, u + 1.16, .36, 1.96, 1.5 + g, 1.62 + g, 'metal', '#2c302e')
            else:                                                # side walls: seen from the car park
                brick = ['#8f4f3d', '#87493a', '#965746']
                panels(w, m, 0, w.L, st['backh'], 'brick', brick, lod, base=('stone', '#8f877a'), bay=6.0, pil=w.L <= 18)
                parapet(w, m, 0, w.L, st['backh'], roof, 'brick', brick[0], '#cfc7b3', lod)
                if w.L > 18:
                    endwall(w, m, st, lod)
    roofscape(m, poly, roof, fronts[0].yaw, lod, sky=st['sky'], seed=len(ring), col=st.get('roofcol', '#77756f'))


STOP = dict(axis=0, front=(.15, -.99), roof=6.0, backh=6.7, sky=False, endname='STOP & SHOP', endink='#4f2a66', endawn='#4f3656', units=[
    unit('PIZZA', -138, -126, 7.0, ('brick', '#8f4f3d'), awn='#7a2a26'),
    unit('NAILS', -126, -115.3, 6.7, ('stucco', '#cdbf9f'), awn='#35564a'),
    unit('WIRELESS', -115.3, -99.9, 7.1, ('clapboard', '#c9c6b4'), awn='#2b4468'),
    unit('LIQUORS', -99.9, -80, 6.9, ('stucco', '#b9936b'), awn='#4a2a1e'),
    unit('PHARMACY', -80, -56, 7.4, ('brick', '#9b5a41'), awn='#5b2a55', gable=1.5),
    unit('STOP & SHOP', -56, 2.0, 8.7, ('stucco', '#d8cdb2'), '#4f3656', '#5a2460', gable=3.0, portal_w=26.0, at=-28.0),
    unit('CARDS & GIFTS', 2.0, 30.6, 7.0, ('brick', '#87463a'), awn='#2f4a3c', style='serif', gable=1.4),
    unit('T.J.MAXX', 30.6, 75, 8.0, ('stucco', '#ddd6c4'), '#5a2a2a', '#8c2025', gable=1.6, portal_w=17.0, at=53.0),
    unit('BANK', 75, 90, 7.1, ('brick', '#8f4f3d'), awn='#2b4468', style='serif'),
    unit('HAIR SALON', 90, 108, 6.7, ('stucco', '#cdbf9f'), awn='#6e3b30', gable=1.2),
    unit('DELI', 108, 148, 7.2, ('clapboard', '#c9c6b4'), awn='#35564a'),
])

BIGY = dict(axis=1, front=(1.0, -.08), roof=7.3, backh=8.0, sky=True, endname='BIG Y', endink='#8c2025', endawn='#33503f', roofcol='#8a877f', units=[
    unit('GOODWILL', -80, -55.5, 7.5, ('stucco', '#cdbf9f'), awn='#2b4468', gable=1.3),
    unit('RESTAURANT', -55.5, -40, 7.9, ('brick', '#8f4f3d'), awn='#7a2a26', style='serif'),
    unit('HAIR SALON', -40, -24.0, 7.5, ('clapboard', '#c9c6b4'), awn='#35564a', gable=1.4),
    unit('NAILS', -24.0, -11.0, 7.7, ('stucco', '#b9936b'), awn='#5b2a55'),
    unit('BIG Y', -11.0, 36.4, 8.3, ('brick', '#9b4f3a'), '#33503f', '#f4efe2', gable=1.55, portal_w=20.0, at=12.0, sub='WORLD CLASS MARKET', style='serif'),
    unit('PHARMACY', 36.4, 58.5, 8.0, ('stucco', '#d8cdb2'), awn='#33503f', gable=1.6),
])


def build(b, lod, m, pieces):
    global GROUND, Z0
    i = b['id']
    g = terrain.around(b['origin'], b['ring']); up = SEAT.get(i, 0.0)
    GROUND = lambda x, y: g(x, y) - up
    Z0 = -1.8 if i == 'ma-114506_902252' else -1.2
    if i in HOME:
        home_store(b, lod, m, pieces, HOME[i])
        return
    if i == 'toa-16870':
        plaza(b, lod, m, pieces, BIGY)
        if not lod:
            west_stairs(b, m)
        return
    plaza(b, lod, m, pieces, STOP)


def west_stairs(b, m):
    """The two flights the record draws against the west wall: steps up to a staff door, with a rail."""
    for k in range(7):
        x0 = -35.55 + k * .46
        m.box(x0, x0 + .46, -6.4, -5.1, -.2, .14 * (k + 1), 'concrete', '#97938a', 'd')
    m.box(-33.2, -32.0, -3.5, -.35, -.2, .98, 'concrete', '#8b877e', 'd')
    for x, y in ((-33.14, -3.4), (-33.14, -1.9), (-33.14, -.45)):
        m.box(x, x + .05, y, y + .05, .98, 2.0, 'metal', '#c9a227', 'd')
    m.box(-33.15, -33.08, -3.42, -.38, 2.0, 2.07, 'metal', '#c9a227')
