"""Downtown Amherst: the Main Street / North Pleasant corner blocks (toa-9583) and the low restaurant building to the
east (toa-9568, Formosa and Balance).

KNOWN     footprint rings and heights (record). Shop names and their positions (OpenStreetMap nodes, read): west to east
          on Main: Subway, Amherst Books, Russell's, Pasta e Basta, Insomnia Cookies, Clay's, Crazy Noodles, Amethyst
          Gems, LimeRed; on North Pleasant south to north: Asian Taste, Kwench, MoMo, The Taste. Cook's Block burned
          in 1881 and was rebuilt (records/facts, search summary). National Register commercial district, mostly brick.
INFERRED  three storeys; where one block ends and the next begins (game widths fitted to the ring: the bend and the
          jog of the south front).
INVENTED  (game data or nothing, no survey or photograph seen) window bay counts, brick colours, Cook's bracket
          cornice and centre gable, Marsh's stone piers, awnings and their colours, lower rear wings, every rear and
          courtyard wall, service doors, roof plant, fire escapes, window lamps and posters, the parapet panel over Formosa, and
          nearly all of the Formosa building's elevations.
SLOPE     the game's ground (engine/terrain.py) falls about 4 m along Main Street. Each front block has its own floor
          offset (DZ), and every door, sill, step and base course follows the ground under it (SEAT is fixed).
"""
import math, os, random, sys
import numpy as np
from shapely.geometry import Polygon, Point, box as sbox
from shapely.geometry.polygon import orient
from mesh import Mesh
from letters import sign, blade, width
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine'))
import terrain

NAME = 'main_street_corner'
IDS = ['toa-9583', 'toa-9568']
SEAT = {'toa-9583': 1.5, 'toa-9568': 0.0}
BASE = -3.3                 # walls go down this far: Main Street falls 4 m from the corner to Lincoln
# Each joined block is its own building and steps down the hill: floor offset in metres.
DZ = dict(cook=1.1, holland=.35, marsh=-.1, nash=-.9, lincoln=-2.3, thompson=.1, rear_w=0.0, rear_e=-.9, south=-.6, north=0.0)
REAR = dict(cook='#96604b', thompson='#8b5646', lincoln='#9a6a52', marsh='#a99c86', holland='#b6a78a', nash='#bcae8e',
            rear_w='#8f6250', rear_e='#a49884', south='#825a45', north='#9a8a76')
_G = {'g': lambda x, y: 0.0, 'dz': 0.0}       # the ground under this record, and the offset of the block being built
GLASS = '#2b3b47'
STONE = '#b9b0a0'
CREAM = '#e6dcc2'
IRON = '#2a2d2e'
BRICK_REAR = '#7d4a3a'


class Wall:
    """A wall from p0 to p1 (ring counter-clockwise, so seen from outside s runs left to right)."""
    def __init__(s, m, p0, p1):
        s.m = m
        s.p = np.array(p0, float)
        d = np.array(p1, float) - s.p
        s.L = float(np.hypot(*d))
        s.t = d / s.L
        s.n = np.array([s.t[1], -s.t[0]])
        s.yaw = math.atan2(s.t[1], s.t[0])

    def P(s, u, o, z):
        q = s.p + s.t * u + s.n * o
        return (q[0], q[1], z)

    def g(s, u, o=0.0):
        """Ground at u along the wall, in the block's own z."""
        q = s.p + s.t * u + s.n * o
        return _G['g'](q[0], q[1]) - _G['dz']

    @property
    def base(s):
        return BASE - _G['dz']

    def quad(s, u0, u1, z0, z1, o, slot, color):
        s.m.poly([s.P(u0, o, z0), s.P(u1, o, z0), s.P(u1, o, z1), s.P(u0, o, z1)], slot, color)

    def box(s, u0, u1, o0, o1, z0, z1, slot, color, skip='b'):
        t = Mesh()
        t.box(u0, u1, -o1, -o0, z0, z1, slot, color, skip)
        s.m.add(t, (s.p[0], s.p[1], 0), s.yaw)

    def text(s, text, u, o, z, h, color, style='sans', depth=.05, sides=False):
        t = Mesh()
        q = s.P(u, o, 0)
        sign(t, text, q[0], q[1], z, h, s.yaw, depth, 'paint', color, style)
        if not sides:
            t.f = [f for f in t.f if len(f[0]) == 3]
        s.m.add(t)

    def pierced(s, z0, z1, holes, slot, color, o=0.0):
        """Wall face with rectangular holes (u0,u1,za,zb)."""
        cuts = sorted({0.0, s.L, *[h[0] for h in holes], *[h[1] for h in holes]})
        cols = []
        for a, b in zip(cuts, cuts[1:]):
            if b - a < 1e-4:
                continue
            z = z0
            spans = []
            for h in sorted((h for h in holes if h[0] <= a + 1e-5 and h[1] >= b - 1e-5), key=lambda h: h[2]):
                if h[2] > z + 1e-4:
                    spans.append((z, min(h[2], z1)))
                z = max(z, h[3])
            if z1 > z + 1e-4:
                spans.append((z, z1))
            if cols and cols[-1][2] == spans and abs(cols[-1][1] - a) < 1e-5:
                cols[-1][1] = b
            else:
                cols.append([a, b, spans])
        for a, b, spans in cols:
            for za, zb in spans:
                s.quad(a, b, za, zb, o, slot, color)

    def reveal(s, u0, u1, z0, z1, d, slot, color):
        m = s.m
        m.poly([s.P(u0, 0, z0), s.P(u0, -d, z0), s.P(u0, -d, z1), s.P(u0, 0, z1)], slot, color)
        m.poly([s.P(u1, -d, z0), s.P(u1, 0, z0), s.P(u1, 0, z1), s.P(u1, -d, z1)], slot, color)
        m.poly([s.P(u0, -d, z1), s.P(u1, -d, z1), s.P(u1, 0, z1), s.P(u0, 0, z1)], slot, color)
        m.poly([s.P(u0, 0, z0), s.P(u1, 0, z0), s.P(u1, -d, z0), s.P(u0, -d, z0)], slot, color)


def check_reveal_winding():
    """reveal faces must look into the opening; verified once on an x-axis wall."""
    m = Mesh()
    Wall(m, (0, 0), (4, 0)).reveal(1, 2, 0, 1, .2, 'brick', '#808080')
    want = [(1, 0, 0), (-1, 0, 0), (0, 0, -1), (0, 0, 1)]
    for f, w in zip(m.f, want):
        p = [np.array(m.v[i]) for i in f[0]]
        n = np.cross(p[1] - p[0], p[2] - p[0])
        assert np.dot(n / np.linalg.norm(n), w) > .9, (n, w)


check_reveal_winding()


def sash(w, u, z0, z1, wd, d=.2, frame=CREAM, rng=None, lintel=STONE, hood=False, simple=False):
    """A sash window filling a hole already cut in the wall."""
    a, b = u - wd / 2, u + wd / 2
    if simple:                                               # backs: glass, one meeting rail, sill and lintel
        w.quad(a, b, z0, z1, -d, 'glass', GLASS)
        w.quad(a, b, (z0 + z1) / 2 - .04, (z0 + z1) / 2 + .04, -d + .03, 'paint', frame)
        w.box(a - .09, b + .09, -d + .05, .09, z0 - .12, z0 + .015, 'stone', lintel, 'blr')
        w.quad(a - .08, b + .08, z1 - .012, z1 + .2, .025, 'stone', lintel)
        return
    w.quad(a, b, z0, z1, -d, 'glass', GLASS)
    f = .07
    o = -d + .045
    mid = (z0 + z1) / 2
    w.quad(a, a + f, z0, z1, o, 'paint', frame)
    w.quad(b - f, b, z0, z1, o, 'paint', frame)
    w.quad(a + f, b - f, z1 - f, z1, o, 'paint', frame)
    w.quad(a + f, b - f, z0, z0 + f * 1.3, o, 'paint', frame)
    w.quad(a + f, b - f, mid - .04, mid + .04, o, 'paint', frame)
    if not simple:
        w.quad(u - .02, u + .02, z0 + f * 1.3, z1 - f, o - .01, 'paint', frame)
        if rng and rng.random() < .45:                      # a blind, part way down
            w.quad(a + f, b - f, z1 - f - rng.uniform(.3, .9), z1 - f, -d + .012, 'paint', rng.choice(['#cfc6b0', '#b9b4a4', '#8f9a96']))
    w.box(a - .09, b + .09, -d + .05, .11, z0 - .12, z0 + .015, 'stone', lintel, 'blr')
    if hood is True:
        w.box(a - .14, b + .14, 0, .13, z1 + .06, z1 + .22, 'stone', lintel, 'blr')
        w.quad(a - .08, b + .08, z1 - .012, z1 + .06, .08, 'stone', lintel)
    elif hood == 'arch':                                     # segmental brick arch with a stone keystone
        pts = [(a - .12, z1 - .012), (a, z1 - .012), (u, z1 + .1), (b, z1 - .012), (b + .12, z1 - .012), (b + .08, z1 + .22),
               (u, z1 + .36), (a - .08, z1 + .22)]
        for q in ((0, 1, 7), (1, 2, 7), (2, 6, 7), (2, 5, 6), (2, 3, 5), (3, 4, 5)):
            w.m.poly([w.P(pts[i][0], .04, pts[i][1]) for i in q], 'brick', '#a4533c')
        w.box(u - .09, u + .09, 0, .08, z1 + .08, z1 + .42, 'stone', lintel, 'blr')
    else:
        w.box(a - .08, b + .08, 0, .045, z1 - .012, z1 + .24, 'stone', lintel, 'blr')


def awning(w, a, b, col, stripe, top=3.42, drop=.62, out=1.15):
    n = max(2, round((b - a) / .42))
    zf = top - drop
    for i in range(n):
        u0, u1 = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
        c = stripe if (stripe and i % 2) else col
        w.m.poly([w.P(u0, out, zf), w.P(u1, out, zf), w.P(u1, .08, top), w.P(u0, .08, top)], 'paint', c)
        w.quad(u0, u1, zf - .2, zf, out, 'paint', c)
    under = '#8d877a' if stripe else col
    w.m.poly([w.P(a, .08, top - .012), w.P(b, .08, top - .012), w.P(b, out - .006, zf - .012), w.P(a, out - .006, zf - .012)], 'paint', under)
    w.m.poly([w.P(b, out - .012, zf - .2), w.P(a, out - .012, zf - .2), w.P(a, out - .012, zf - .012), w.P(b, out - .012, zf - .012)], 'paint', under)
    for u, side in ((a, -1), (b, 1)):                       # end cheeks: both faces, a centimetre apart
        for uu, c, facing in ((u, col, side), (u - .012 * side, under, -side)):
            tri = [w.P(uu, .08, zf - .012), w.P(uu, out - .02, zf - .012), w.P(uu, .08, top - .03)]
            w.m.poly(tri if facing > 0 else tri[::-1], 'paint', c)


def shelves(w, a, b, z0, z1, rng, gems=False):
    """An unglazed-looking display bay: dark back, shelves of books (or small wares) just behind the mullions."""
    w.quad(a, b, z0, z1, -.5, 'wood', '#3a2c22')
    pal = ['#8c3b30', '#2f4f6b', '#c7a95a', '#3e6246', '#d8d1bd', '#6b3f63', '#b8673a', '#274049']
    if gems:
        pal = ['#8d63b8', '#c9b8e0', '#5f9c9a', '#e2d8c4', '#a86a8c', '#7a8fc4']
    n = 3
    step = (z1 - z0 - .15) / n
    for k in range(n):
        z = z0 + .08 + k * step
        w.box(a + .03, b - .03, -.5, -.22, z, z + .05, 'wood', '#7b5a3c', 'blr')
        u = a + .1
        while u < b - .25:
            wd = rng.uniform(.14, .34)
            if rng.random() < (.45 if gems else .1):
                u += wd
                continue
            h = rng.uniform(.14, .26) if gems else rng.uniform(.56, .86) * (step - .08)
            w.quad(u, min(u + wd - .02, b - .1), z + .05, z + .05 + h, -.3, 'paint', rng.choice(pal))
            u += wd


def door(w, u, d, col, z0=0.0, wd=.98, h=2.15, glazed=True):
    """Door leaf set d behind the wall face, in a hole u±(wd/2+.08) wide."""
    a, b = u - wd / 2, u + wd / 2
    w.quad(a - .08, a, z0, z0 + h + .06, -d, 'paint', CREAM)
    w.quad(b, b + .08, z0, z0 + h + .06, -d, 'paint', CREAM)
    w.quad(a, b, z0 + h, z0 + h + .06, -d, 'paint', CREAM)
    w.quad(a, b, z0, z0 + h, -d - .02, 'wood', col)
    if glazed:
        w.quad(a + .13, b - .13, z0 + .95, z0 + h - .15, -d - .01, 'glass', GLASS)
    w.box(b - .18, b - .1, -d - .02, -d + .05, z0 + 1.0, z0 + 1.06, 'metal', '#b7a064')


def shopfront(w, a, b, name, rng, frame='#2f3b36', ink=CREAM, band=None, awn=None, books=False, gems=False,
              door_at=.5, serif=False, lamps=True):
    """One tenant between u=a and u=b, standing on the sloping pavement: the door has its own threshold and each window
    its own sill, the fascia stays level. Returns the holes to cut; draws everything that goes in them."""
    a2, b2 = a + .28, b - .28
    dw = 1.35
    du = a2 + dw / 2 + (b2 - a2 - dw) * door_at
    t = min(max(max(w.g(du - .6), w.g(du + .6)) + .05, -1.6), .75)
    holes = []
    d_in = .75
    holes.append((du - dw / 2, du + dw / 2, t, 3.3))
    w.reveal(du - dw / 2, du + dw / 2, t, 3.3, d_in, 'paint', frame)
    door(w, du, d_in, '#4a3527' if rng.random() < .5 else frame, z0=t + .01)
    w.quad(du - dw / 2, du - .57, t + .01, 3.3, -d_in - .026, 'paint', frame)
    w.quad(du + .57, du + dw / 2, t + .01, 3.3, -d_in - .026, 'paint', frame)
    top_door = t + 2.22
    w.quad(du - .57, du + .57, top_door, 3.3, -d_in - .008, 'glass', GLASS)
    gd = min(w.g(du - .7), w.g(du + .7))
    w.box(du - .72, du + .72, -.02, .24, min(gd, t) - .15, t - .007, 'concrete', '#9b978e', 'bd')       # the step
    for x0, x1 in ((a2, du - dw / 2 - .12), (du + dw / 2 + .12, b2)):
        if x1 - x0 < .55:
            continue
        g0, g1 = w.g(x0), w.g(x1)
        sl = min(max(max(g0, g1) + .55, -1.0), 1.2)
        holes.append((x0, x1, sl, 3.3))
        w.reveal(x0, x1, sl, 3.3, .16, 'paint', frame)
        if books or gems:
            shelves(w, x0, x1, sl, 2.82, rng, gems)
            w.quad(x0, x1, 2.82, 3.3, -.16, 'glass', GLASS)
        else:
            w.quad(x0, x1, sl, 3.3, -.16, 'glass', GLASS)
            # the room behind, painted on the glass: a counter or table line, shaded lamps, a poster
            w.quad(x0 + .12, x1 - .12, sl + .05, sl + .5, -.155, 'paint', rng.choice(['#4a3d33', '#3d4744', '#55413a']))
            for k in range(max(1, int((x1 - x0) / 1.1))):
                u = x0 + .45 + 1.1 * k
                if u + .25 < x1:
                    w.m.poly([w.P(u - .16, -.15, 2.3), w.P(u + .16, -.15, 2.3), w.P(u + .07, -.15, 2.47), w.P(u - .07, -.15, 2.47)],
                             'paint', '#c9a768')
            if x1 - x0 > 1.2:
                u = rng.uniform(x0 + .2, x1 - .8)
                w.quad(u, u + .55, sl + .75, sl + 1.5, -.15, 'paint', rng.choice(['#d8cfb4', '#b95f45', '#6f94a0', '#cfa64c']))
        n = max(1, round((x1 - x0) / 1.45))
        for i in range(n + 1):
            u = x0 + (x1 - x0) * i / n
            u0, u1 = max(x0, u - .035), min(x1, u + .035)
            w.box(u0, u1, -.15, -.07, sl, 3.3, 'metal', frame, 'bud')
        w.box(x0 + .035, x1 - .035, -.145, -.075, 2.78, 2.88, 'metal', frame, 'blr')
        w.box(x0 - .05, x1 + .05, -.03, .08, sl - .1, sl + .016, 'stone', STONE, 'blr')          # sill on the stallriser
        w.m.poly([w.P(x0, .012, g0 + .05), w.P(x1, .012, g1 + .05), w.P(x1, .012, sl - .13), w.P(x0, .012, sl - .13)],
                 'paint', frame)                                                                  # panelled stallriser
    plinth(w, a2, du - dw / 2 - .02)
    plinth(w, du + dw / 2 + .02, b2)
    if name:
        fz0, fz1 = 3.5, 4.12
        w.box(a2, b2, 0, .11, fz0, fz1, 'paint', band or frame)
        cap = min(.4, (b2 - a2 - .35) / max(width(name, 1.0, 'serif' if serif else 'sans'), 1e-6))
        low = .26 * cap if any(c in 'gjpqy' for c in name) else 0
        w.text(name, (a2 + b2) / 2, .11, (fz0 + fz1) / 2 - cap / 2 + low / 2, cap, ink, 'serif' if serif else 'sans', .035)
        w.box(a2 - .04, b2 + .04, 0, .18, fz1, fz1 + .1, 'paint', CREAM)
        if lamps and not awn:                                        # goosenecks over the fascia
            for u in (a2 + (b2 - a2) * .2, a2 + (b2 - a2) * .8):
                w.box(u - .02, u + .02, 0, .34, 4.3, 4.34, 'metal', IRON, 'bud')
                w.box(u - .1, u + .1, .28, .46, 4.19, 4.3, 'metal', IRON, 'b')
    if awn:
        gm = max(w.g(a2, 1.0), w.g(b2, 1.0))
        top = awn[2] if len(awn) > 2 else 3.42
        drop = awn[3] if len(awn) > 3 else .62
        drop = min(drop, max(.28, top - .2 - gm - 2.25))
        awning(w, a2, b2, awn[0], awn[1], top, drop, awn[4] if len(awn) > 4 else 1.15)
    return holes


def plinth(w, a, b):
    """Granite base course raking with the pavement."""
    if b - a < .1:
        return
    ga, gb = w.g(a), w.g(b)
    w.m.poly([w.P(a, .04, ga - .25), w.P(b, .04, gb - .25), w.P(b, .04, gb + .2), w.P(a, .04, ga + .2)], 'stone', '#8b867c')
    w.m.poly([w.P(a, .04, ga + .2), w.P(b, .04, gb + .2), w.P(b, 0, gb + .2), w.P(a, 0, ga + .2)], 'stone', '#8b867c')


def cornice(w, z, col, out=.42, brackets=0.0, h=.55, a=None, b=None):
    a = 0 if a is None else a
    b = w.L if b is None else b
    w.box(a, b, 0, out * .35, z - h, z - h * .6, 'paint', col, 'blr')
    w.box(a, b, 0, out * .55, z - h * .6, z - h * .25, 'paint', col, 'blr')
    w.box(a, b, 0, out, z - h * .25, z, 'paint', col, 'b')
    if brackets:
        n = max(2, round((b - a) / brackets))
        for i in range(n + 1):
            u = a + .14 + (b - a - .28) * i / n
            w.box(u - .07, u + .07, out * .35 - .02, out * .82, z - h * .62, z - h * .25 - .004, 'wood', col, 'bu')
            w.box(u - .055, u + .055, 0, out * .42, z - h - .28, z - h * .62, 'wood', col, 'bu')


def parapet(w, roof, top, col, cope=STONE):
    """The wall above the roof line seen from behind, and its coping."""
    w.m.poly([w.P(w.L, -.3, roof), w.P(0, -.3, roof), w.P(0, -.3, top), w.P(w.L, -.3, top)], 'brick', col)
    top += .006 * (len(w.m.f) % 3)                         # copings that meet at a corner never share a plane
    w.m.poly([w.P(0, .07, top + .12), w.P(w.L, .07, top + .12), w.P(w.L, -.36, top + .12), w.P(0, -.36, top + .12)], 'stone', cope)
    w.quad(0, w.L, top, top + .12, .07, 'stone', cope)
    w.m.poly([w.P(w.L, -.36, top), w.P(0, -.36, top), w.P(0, -.36, top + .12), w.P(w.L, -.36, top + .12)], 'stone', cope)


def bays(a, b, n):
    return [a + (b - a) * (i + .5) / n for i in range(n)]


def upper_windows(w, us, floors, wd, rng, holes, d=.2, **k):
    for z0, z1 in floors:
        for u in us:
            holes.append((u - wd / 2, u + wd / 2, z0, z1))
            w.reveal(u - wd / 2, u + wd / 2, z0, z1, d, 'brick', k.get('jamb', '#5d3a30'))
            sash(w, u, z0, z1, wd, d, k.get('frame', CREAM), rng, k.get('lintel', STONE), k.get('hood', False), k.get('simple', False))


def pilaster(w, u, z0, z1, wd, col, slot='brick', out=.14):
    w.box(u - wd / 2, u + wd / 2, 0, out, z0, z1, slot, col, 'bd')


# ---------------------------------------------------------------- front blocks of toa-9583
def front_cook(w, rng, part):
    top = 14.3
    col = '#93402f'
    holes = []
    if part == 'main':
        holes += shopfront(w, 0, 8.8, 'Subway', rng, '#1f5a3c', '#f3e9b8', awn=('#236b43', None), door_at=.78)
        holes += shopfront(w, 8.8, 21.0, 'Amherst Books', rng, '#27433a', CREAM, awn=('#2e5446', '#ded5bb'), books=True, door_at=.3, serif=True)
        holes += shopfront(w, 21.0, w.L, None, rng, '#3b3a36', door_at=.55)
        us = bays(.5, w.L - .5, 10)
    else:
        holes += shopfront(w, 0, 7.4, None, rng, '#3b3a36', door_at=.3)
        holes += shopfront(w, 7.4, w.L, 'Subway', rng, '#1f5a3c', '#f3e9b8', awn=('#236b43', None), door_at=.25)
        us = bays(.35, w.L - .35, 5)
    upper_windows(w, us, [(5.25, 7.75), (9.05, 11.75)], 1.28, rng, holes, hood=True, jamb='#6e3025', lintel=CREAM)
    w.pierced(w.base, top, holes, 'brick', col)
    w.box(0, w.L, 0, .2, 4.3, 4.55, 'stone', STONE, 'blr')                    # belt over the shops
    w.box(0, w.L, 0, .08, 8.42, 8.6, 'stone', STONE, 'blr')
    w.box(0, w.L, 0, .055, 12.3, 12.55, 'brick', '#7c3226', 'blr')
    cornice(w, top + .1, '#d9cdb0', .55, 1.33, .9)
    for u in [.3, w.L - .3] + ([w.L / 2 - 5.3, w.L / 2 + 5.3] if part == 'main' else []):
        pilaster(w, u, 4.56, 13.0, .52, '#863726', out=.13)
    for u in ([.22, 8.8, 21.0, w.L - .22] if part == 'main' else [.22, 7.4, w.L - .22]):
        pilaster(w, u, w.base, 4.3, .44, '#7e3527', out=.16)
    if part == 'main':
        gable(w, w.L / 2, 9.0, top + .1, 18.0, col)
        blade(w.m, 'BOOKS', *w.P(9.05, 0, 0)[:2], 4.75, .28, w.yaw, color=CREAM, band='#27433a')
    return top, col


def gable(w, u, wd, z0, z1, col):
    """Cook's centre gable: a thick pediment standing on the parapet, with the name."""
    a, b = u - wd / 2, u + wd / 2
    m = w.m
    base = z0 + .25
    m.poly([w.P(a, .1, base), w.P(b, .1, base), w.P(u, .1, z1 - .15)], 'brick', col)
    m.poly([w.P(b, -.35, z0), w.P(a, -.35, z0), w.P(a, -.35, base), w.P(u, -.35, z1 - .15), w.P(b, -.35, base)], 'brick', col)
    w.quad(a, b, z0, base, .1, 'brick', col)
    for x0, x1, za, zb in ((a, u, base, z1 - .15), (u, b, z1 - .15, base)):     # raking cornice
        m.poly([w.P(x0, .42, za), w.P(x1, .42, zb), w.P(x1, .42, zb + .28), w.P(x0, .42, za + .28)], 'paint', '#d9cdb0')
        m.poly([w.P(x0, .42, za + .28), w.P(x1, .42, zb + .28), w.P(x1, -.4, zb + .28), w.P(x0, -.4, za + .28)], 'paint', '#d9cdb0')
        m.poly([w.P(x0, -.4, za), w.P(x1, -.4, zb), w.P(x1, .42, zb), w.P(x0, .42, za)], 'paint', '#bcb096')
        m.poly([w.P(x1, -.4, zb), w.P(x0, -.4, za), w.P(x0, -.4, za + .28), w.P(x1, -.4, zb + .28)], 'paint', '#d9cdb0')
    for x, flip in ((a, 0), (b, 1)):
        p = [w.P(x, -.4, base), w.P(x, .42, base), w.P(x, .42, base + .28), w.P(x, -.4, base + .28)]
        m.poly(p if not flip else p[::-1], 'paint', '#d9cdb0')
    w.box(a + 1.9, b - 1.9, .1, .17, z0 + .3, z0 + 1.2, 'stone', CREAM)
    for r, o, slot, c in ((.62, .13, 'stone', CREAM), (.45, .15, 'glass', GLASS)):               # oculus
        w.m.poly([w.P(u + r * math.cos(k * math.pi / 5), o, z0 + 2.05 + r * math.sin(k * math.pi / 5)) for k in range(10)], slot, c)
    w.box(u - .03, u + .03, .15, .17, z0 + 1.62, z0 + 2.48, 'paint', CREAM, 'bud')
    for x in (a + .1, b - .1):                                                                     # end piers and balls
        w.box(x - .22, x + .22, -.3, .3, z0 - .2, z0 + .8, 'brick', col, 'd')
        w.box(x - .29, x + .29, -.37, .37, z0 + .8, z0 + .95, 'stone', CREAM, 'd')
        q = w.P(x, 0, 0)
        w.m.lathe([(.08, z0 + .95), (.2, z0 + 1.15), (.14, z0 + 1.33), (0, z0 + 1.4)], 6, q[:2], 'stone', CREAM, False)
    w.text("Cook's Block", u, .17, z0 + .77, .34, '#4a2a20', 'serif', .025)
    w.text('1881', u, .17, z0 + .39, .27, '#4a2a20', 'serif', .025)
    w.box(u - .12, u + .12, -.1, .2, z1 + .1, z1 + .55, 'stone', STONE, 'd')


def front_holland(w, rng):
    top, col = 13.55, '#cdbf9a'
    holes = shopfront(w, 0, w.L, "Russell's", rng, '#5a2320', CREAM, door_at=.5, serif=True)
    upper_windows(w, bays(.45, w.L - .45, 3), [(5.15, 7.45), (8.6, 10.8)], 1.25, rng, holes, hood=True, jamb='#a3987c', lintel='#e8e0ca', frame='#5a2320')
    w.pierced(w.base, top, holes, 'brick', col)
    w.box(0, w.L, 0, .17, 4.32, 4.55, 'stone', STONE, 'blr')
    cornice(w, top - .35, '#e3d9bd', .36, 0, .6)
    for i in range(round(w.L / .45)):
        u = .12 + i * .45
        w.box(u, u + .2, 0, .09, top - 1.25, top - .95, 'brick', col, 'bu')
    for u in (.22, w.L - .22):
        pilaster(w, u, w.base, 4.3, .44, '#b9aa85', out=.15)
    return top, col


def front_marsh(w, rng):
    top, col = 13.0, '#6c4a36'
    holes = shopfront(w, 0, w.L, 'Pasta e Basta', rng, '#3a2a1e', '#f0dfae', awn=('#7a2b25', None), door_at=.5, serif=True)
    c = w.L / 2
    side = [c - 2.75, c + 2.75]
    upper_windows(w, side, [(5.15, 7.45), (8.55, 10.75)], 1.05, rng, holes, jamb='#4d3427', frame=IRON)
    # dark recessed middle between the stone piers
    holes.append((c - 1.45, c + 1.45, 4.85, 11.25))
    w.reveal(c - 1.45, c + 1.45, 4.85, 11.25, .3, 'stone', '#9d9484')
    sub = Wall(w.m, w.P(c - 1.45, -.3, 0)[:2], w.P(c + 1.45, -.3, 0)[:2])
    inner = []
    for z0, z1 in ((5.15, 7.55), (8.35, 10.95)):
        for u in (.78, 2.12):
            inner.append((u - .56, u + .56, z0, z1))
            sub.reveal(u - .56, u + .56, z0, z1, .12, 'paint', '#2c2724')
            sash(sub, u, z0, z1, 1.12, .12, IRON, rng, lintel='#8d8576')
    sub.pierced(4.85, 11.25, inner, 'paint', '#3a2f29')
    w.pierced(w.base, top, holes, 'brick', col)
    for u in (c - 1.72, c + 1.72):
        pilaster(w, u, 4.56, 11.5, .5, STONE, 'stone', .2)
        w.box(u - .33, u + .33, 0, .28, 11.5, 11.78, 'stone', CREAM, 'b')
    w.box(c - 1.97, c + 1.97, 0, .2, 11.78, 12.15, 'stone', STONE)
    w.box(0, w.L, 0, .19, 4.32, 4.55, 'stone', STONE, 'blr')
    cornice(w, top, '#a59c8a', .3, 0, .42)
    w.text('Marsh Block', c, .2, 11.84, .24, '#3b2c22', 'serif', .02, False)
    for u in (.22, w.L - .22):
        pilaster(w, u, w.base, 4.3, .44, STONE, 'stone', .16)
    return top, col


def front_nash(w, rng):
    top, col = 12.5, '#d6c9a6'
    s = w.L / 3
    holes = []
    holes += shopfront(w, 0, s, 'Insomnia Cookies', rng, '#35234a', '#f3e6c4', awn=('#4b2f6b', None), door_at=.6)
    holes += shopfront(w, s, 2 * s, "Clay's", rng, '#21384c', CREAM, door_at=.5, serif=True)
    holes += shopfront(w, 2 * s, w.L, 'Crazy Noodles', rng, '#7c2a20', '#fbe9b5', awn=('#a8362a', '#e6dcc0'), door_at=.35)
    upper_windows(w, bays(.4, w.L - .4, 8), [(5.05, 7.3), (8.35, 10.45)], 1.3, rng, holes, jamb='#a89c7f', lintel='#9d5a44', frame='#49524c')
    w.pierced(w.base, top, holes, 'brick', col)
    w.box(0, w.L, 0, .17, 4.32, 4.55, 'stone', STONE, 'blr')
    w.box(0, w.L, 0, .07, 7.82, 7.98, 'brick', '#a9624a', 'blr')
    cornice(w, top, '#8f5a45', .34, 2.65, .7)
    for u in (.22, s, 2 * s, w.L - .22):
        pilaster(w, u, w.base, 4.3, .44, '#bdae89', out=.15)
    for u in (.28, w.L / 2, w.L - .28):
        pilaster(w, u, 4.56, top - .99, .46, '#cbbd99', out=.1)
    return top, col


def front_lincoln(w, rng, part):
    top, col = 11.0, '#8d4535'
    holes = []
    floors = [(4.85, 6.65), (7.55, 9.35)]
    if part == 'stub':                                       # the upstairs door, on its own threshold
        u = w.L / 2
        t = min(max(max(w.g(u - .5), w.g(u + .5)) + .05, -.8), .7)
        holes.append((u - .65, u + .65, t, 3.0))
        w.reveal(u - .65, u + .65, t, 3.0, .45, 'brick', '#5e2c22')
        door(w, u, .45, '#33443a', z0=t + .005)
        w.quad(u - .65, u - .57, t, 3.0, -.46, 'paint', CREAM)
        w.quad(u + .57, u + .65, t, 3.0, -.46, 'paint', CREAM)
        w.quad(u - .57, u + .57, t + 2.22, 3.0, -.455, 'glass', GLASS)
        w.box(u - .85, u + .85, 0, .5, 3.05, 3.22, 'paint', CREAM)
        w.box(u - .75, u + .75, -.02, .24, min(w.g(u - .7), w.g(u + .7)) - .15, t - .007, 'concrete', '#9b978e', 'bd')
        us = bays(.1, w.L - .1, 2)
        wd = .95
    else:
        holes += shopfront(w, 0, w.L / 2, 'Amethyst Gems', rng, '#43305c', '#efe4c8', gems=True, door_at=.7, serif=True)
        holes += shopfront(w, w.L / 2, w.L, 'LimeRed', rng, '#48633a', '#f4f0dc', awn=('#a5342c', None), door_at=.3)
        us = bays(.35, w.L - .35, 7)
        wd = 1.15
    upper_windows(w, us, floors, wd, rng, holes, jamb='#6a3328', lintel='#cfc3a6')
    w.pierced(w.base, top, holes, 'brick', col)
    w.box(0, w.L, 0, .15, 4.3, 4.5, 'stone', STONE, 'blr')
    cornice(w, top, '#cbbd9d', .3, 0, .45)
    for i in range(int((w.L - .1) / .5)):
        u = .12 + i * .5
        w.box(u, u + .24, 0, .12, top - .8, top - .45, 'brick', '#7b3a2c', 'bu')
    for u in (.2, w.L - .2):
        pilaster(w, u, w.base, 4.3, .4, '#7b3a2c', out=.13)
    return top, col


def front_thompson(w, rng):
    top, col = 13.15, '#70302a'
    fr = [0, .238, .488, .741, 1.0]
    holes = []
    for i, (name, f, ink, awn, serif) in enumerate((
            ('The Taste', '#2c4438', '#f1e3b4', ('#2f5a44', None), True),
            ('MoMo', '#8a2c22', '#f6e7bd', ('#8a2c22', '#d9c9a0'), False),
            ('Kwench', '#3f6d3a', '#f5f3df', None, False),
            ('Asian Taste', '#23282c', '#eac46a', ('#2b3440', None), True))):
        holes += shopfront(w, fr[i] * w.L, fr[i + 1] * w.L, name, rng, f, ink, awn=awn, door_at=(.3, .65, .5, .72)[i], serif=serif)
    upper_windows(w, bays(.45, w.L - .45, 11), [(5.1, 7.4), (8.55, 10.85)], 1.2, rng, holes, jamb='#4e201c', lintel='#b9ae9a', frame='#ded6c2', hood='arch')
    w.pierced(w.base, top, holes, 'brick', col)
    w.box(0, w.L, 0, .18, 4.3, 4.52, 'stone', STONE, 'blr')
    w.box(0, w.L, 0, .06, 11.45, 11.62, 'stone', STONE, 'blr')
    cornice(w, top, '#3e332e', .45, 1.25, .75)
    u = w.L / 2                                                    # raised centre of the parapet
    for half, z0, z1 in ((3.4, top, top + .5),):
        w.box(u - half, u + half, -.28, .06, z0, z1, 'brick', col, 'd')
        w.box(u - half - .14, u + half + .14, -.36, .16, z1, z1 + .15, 'stone', '#b9ae9a', 'd')
    blade(w.m, 'MoMo', *w.P(fr[1] * w.L + .05, 0, 0)[:2], 4.72, .28, w.yaw, color='#f6e7bd', band='#8a2c22')
    for i, f in enumerate(fr):
        u = min(max(f * w.L, .23), w.L - .23)
        pilaster(w, u, w.base, 4.3, .46, '#5f2823', out=.16)
        if i in (0, 4):                                    # upper piers only at the ends: the windows run through
            pilaster(w, u, 4.53, top - 1.04, .44, '#66291f', out=.09)
    return top, col


# ---------------------------------------------------------------- backs, courtyards and party walls
def rear_wall(w, top, col, rng, floors=((1.15, 2.75), (4.95, 6.75), (8.25, 9.9)), extras=True):
    holes = []
    floors = [f for f in floors if f[1] < top - .55]
    n = int(w.L / 3.1)
    us = bays(.3, w.L - .3, n) if n else []
    door_i = rng.randrange(n) if n and extras and w.L > 5 else -1
    if n:
        floors = [(-1.55, -.45)] + floors                     # a basement row shows where the ground has fallen away
    for k, (z0, z1) in enumerate(floors):
        for i, u in enumerate(us):
            if z0 - .25 < max(w.g(u - .5), w.g(u + .5)):      # buried: no window
                continue
            if z0 < 3 and i == door_i:
                continue
            if rng.random() < .1:
                continue
            upper_windows(w, [u], [(z0, z1)], 1.0, rng, holes, d=.16, simple=True, jamb='#5a362b', lintel='#b0a89a', frame='#cfc9b8')
            if z0 > 3 and rng.random() < .12:                 # window air conditioner
                w.box(u - .35, u + .35, -.1, .28, z0 + .02, z0 + .42, 'metal', '#b4b6b0', 'b')
    if door_i >= 0:
        u = us[door_i]
        t = min(max(w.g(u - .5), w.g(u + .5)) + .05, .9)
        holes.append((u - .57, u + .57, t, t + 2.3))
        w.reveal(u - .57, u + .57, t, t + 2.3, .2, 'brick', '#4a2f27')
        door(w, u, .2, rng.choice(['#4c5a55', '#6d2f28', '#55585c']), z0=t + .005, glazed=False)
        w.quad(u - .57, u + .57, t + 2.21, t + 2.3, -.21, 'paint', '#4c5052')
        w.box(u - .85, u + .85, 0, .7, t + 2.45, t + 2.55, 'metal', '#565b5e', 'b')
        w.box(u - .8, u + .8, 0, .75, t - .8, t - .008, 'concrete', '#97948c', 'bd')
        w.box(u + .72, u + .86, 0, .12, t + 1.9, t + 2.15, 'metal', '#2f3234')
    w.pierced(w.base, top, holes, 'brick', col)
    if extras and w.L > 3:
        w.box(0, w.L, 0, .07, top - .55, top - .4, 'brick', '#6e3a2e', 'blr')      # corbel courses under the coping
        w.box(0, w.L, 0, .035, top - .72, top - .55, 'brick', '#7f4636', 'blr')
        cuts = [0.0, w.L / 2, w.L] if door_i < 0 else [0.0, us[door_i] - .85, us[door_i] + .85, w.L]
        for j, (a, b) in enumerate(zip(cuts, cuts[1:])):
            if door_i < 0 or j != 1:
                plinth(w, a, b)
        x = .22
        foot = w.g(x) + .15
        w.box(x, x + .11, 0, .1, foot, top - .15, 'metal', '#3f4446', 'bd')
        w.box(x - .08, x + .19, 0, .17, top - .35, top - .05, 'metal', '#3f4446')
        for i in range(int(w.L // 6)):
            u = 1.6 + 6 * i + rng.uniform(0, 1.5)
            if u + .9 < w.L and (door_i < 0 or abs(u - us[door_i]) > 1.6):
                w.box(u, u + .7, 0, .08, 3.2, 3.75, 'metal', '#73787a')          # louvre
                for j in range(3):
                    w.quad(u + .05, u + .65, 3.28 + .15 * j, 3.34 + .15 * j, .085, 'metal', '#4a4e50')
        if door_i >= 0 and us[door_i] + 2.1 < w.L:
            u = us[door_i] + 1.0
            t = w.g(u + .5)
            for j in range(3):
                w.box(u + .34 * j, u + .34 * j + .24, 0, .16, t + 1.2, t + 1.55, 'metal', '#8b8f8d')
                w.box(u + .34 * j + .1, u + .34 * j + .14, 0, .05, t + 1.55, t + 3.1, 'metal', '#666b6d', 'bud')


def fire_escape(w, u0, u1, levels):
    """Steel balconies with stairs between them and a drop ladder."""
    iron = '#26292b'
    for i, z in enumerate(levels):
        w.box(u0, u1, .02, 1.05, z - .07, z, 'metal', '#3a3e40', 'b')
        w.box(u0, u1, 1.0, 1.05, z + .95, z + 1.0, 'metal', iron, 'lr')
        n = int((u1 - u0) / .45)
        for k in range(n + 1):
            u = u0 + (u1 - u0 - .04) * k / n
            w.quad(u, u + .035, z + .006, z + .95, 1.03, 'metal', iron)
        for u in (u0 + .2, u1 - .25):                        # brackets
            w.m.poly([w.P(u, .01, z - .7), w.P(u, 1.0, z - .075), w.P(u, .01, z - .075)], 'metal', iron)
            w.m.poly([w.P(u + .03, .01, z - .075), w.P(u + .03, 1.0, z - .075), w.P(u + .03, .01, z - .7)], 'metal', iron)
        if i:
            z0 = levels[i - 1]
            for o in (.35, .9):
                w.m.tube(w.P(u0 + .5, o, z0 + .05), w.P(u1 - .7, o, z), .035, None, 4, 'metal', iron)
            for k in range(1, 11):
                u = u0 + .5 + (u1 - u0 - 1.2) * k / 11
                zz = z0 + (z - z0) * k / 11
                w.box(u - .12, u + .12, .35, .9, zz - .02, zz + .01, 'metal', '#4a4e50', 'blr')
    foot = max(w.g(u1 - .4) + 2.3, levels[0] - 2.6)
    for u in (u1 - .55, u1 - .15):
        w.box(u, u + .04, .95, .99, foot, levels[0] - .08, 'metal', iron, 'ud')
    for k in range(int((levels[0] - foot) / .32)):
        w.box(u1 - .51, u1 - .15, .955, .985, foot + .1 + .32 * k, foot + .13 + .32 * k, 'metal', iron, 'blr')


# ---------------------------------------------------------------- massing
def roof_poly(m, g, z, col):
    c = list(orient(g, 1.0).exterior.coords)[:-1]
    m.poly([(x, y, z) for x, y in c], 'roof_membrane', col)


def pieces_of(g):
    return [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and q.area > .3]


def edges_of(g):
    c = list(orient(g, 1.0).exterior.coords)
    # drop collinear corners the zone cuts leave behind
    pts = c[:-1]
    out = []
    for i, p in enumerate(pts):
        a, b = pts[i - 1], pts[(i + 1) % len(pts)]
        cr = (p[0] - a[0]) * (b[1] - p[1]) - (p[1] - a[1]) * (b[0] - p[0])
        if abs(cr) > .02:
            out.append(p)
    return [(out[i], out[(i + 1) % len(out)]) for i in range(len(out))]


def unit(m, x, y, z, a, b, h, col='#9a9d98', detail=True):
    m.box(x - a / 2, x + a / 2, y - b / 2, y + b / 2, z + .15, z + h, 'metal', col, 'd')
    if detail:
        m.box(x - a / 2 + .1, x + a / 2 - .1, y - b / 2 + .1, y + b / 2 - .1, z - .02, z + .15, 'metal', '#55595b', 'ud')
        m.lathe([(min(a, b) * .28, z + h), (min(a, b) * .28, z + h + .12), (0, z + h + .14)], 8, (x, y), 'metal', '#63686a', False)
        for i in range(3):
            m.box(x - a / 2 + .15, x + a / 2 - .15, y - b / 2 - .03, y - b / 2, z + .35 + i * .18, z + .43 + i * .18, 'metal', '#5d6163', 'b')


def chimney(m, x, y, z, h, detail=True):
    m.box(x - .35, x + .35, y - .5, y + .5, z - .1, z + h, 'brick', '#7e4334', 'd')
    if detail:
        m.box(x - .42, x + .42, y - .57, y + .57, z + h, z + h + .14, 'stone', STONE, 'd')
        for dy in (-.25, .25):
            m.tube((x, y + dy, z + h + .14), (x, y + dy, z + h + .5), .13, .11, 6, 'brick', '#8d5140')


ZONES = {  # name: (region, parapet top, colour)
    'cook': ([(-60, -60, -8.5, -4), (-13.4, -4, -8.5, 4)], 14.3, '#93402f'),
    'thompson': ([(-60, -4, -13.4, 40)], 13.15, '#70302a'),
    'holland': ([(-8.5, -40, -.49, 4)], 13.55, '#cdbf9a'),
    'marsh': ([(-.49, -40, 7.25, 4)], 13.0, '#6c4a36'),
    'nash': ([(7.25, -40, 27.5, 4)], 12.5, '#d6c9a6'),
    'lincoln': ([(27.5, -40, 60, 40)], 11.0, '#8d4535'),
    'rear_w': ([(-13.4, 4, -.49, 40)], 9.4, BRICK_REAR),
    'rear_e': ([(-.49, 4, 27.5, 40)], 8.6, '#8a5a45'),
}
MEMBRANE = dict(cook='#5c5c5a', thompson='#4f4d4b', holland='#77756f', marsh='#56524e', nash='#8a877f', lincoln='#615e5a', rear_w='#47474a', rear_e='#6d6a66')


def zones_of(ring):
    R = Polygon(ring)
    out = {}
    for name, (rects, top, col) in ZONES.items():
        g = None
        for r in rects:
            q = R.intersection(sbox(*r))
            g = q if g is None else g.union(q)
        out[name] = (pieces_of(g), top, col)
    return R, out


def front_kind(name, a, b):
    """Which street elevation an exterior edge of a zone is, or None for a back."""
    d = np.subtract(b, a)
    L = float(np.hypot(*d))
    n = (d[1] / L, -d[0] / L)
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    if n[1] < -.9 and my < -8 and L > 2.5:
        if name == 'lincoln':
            return 'lincoln_stub' if L < 6 else 'lincoln'
        return name if name in ('cook', 'holland', 'marsh', 'nash') else None
    if n[0] < -.9 and mx < -30 and L > 10:
        return 'thompson' if name == 'thompson' else 'cook_return' if name == 'cook' else None
    return None


def corner_block(b, lod, m, pieces):
    R, Z = zones_of(b['ring'])
    rng = random.Random(9583)
    escapes = 0
    for name, (polys, top, col) in Z.items():
        roof = top - .75
        dz = _G['dz'] = DZ[name]
        zm = Mesh()
        for g in polys:
            roof_poly(zm, g, roof, MEMBRANE[name])
            for a, c in edges_of(g):
                d = np.subtract(c, a)
                L = float(np.hypot(*d))
                if L < .05:
                    continue
                n = np.array([d[1], -d[0]]) / L
                mid = (np.add(a, c)) / 2
                w = Wall(zm, a, c)
                if R.exterior.distance(Point(mid)) < .06:
                    kind = front_kind(name, a, c)
                    if lod:
                        far_wall(w, kind, top, col if kind or L < 2.5 else REAR[name])
                        continue
                    if kind == 'cook':
                        front_cook(w, rng, 'main')
                    elif kind == 'cook_return':
                        front_cook(w, rng, 'return')
                    elif kind == 'holland':
                        front_holland(w, rng)
                    elif kind == 'marsh':
                        front_marsh(w, rng)
                    elif kind == 'nash':
                        front_nash(w, rng)
                    elif kind in ('lincoln', 'lincoln_stub'):
                        front_lincoln(w, rng, 'stub' if kind == 'lincoln_stub' else 'main')
                    elif kind == 'thompson':
                        front_thompson(w, rng)
                    else:
                        rear_wall(w, top, col if L < 2.5 else REAR[name], rng)
                        if (name == 'thompson' and n[1] > .9 and L > 12) or (name == 'lincoln' and n[0] > .9 and L > 14):
                            fire_escape(w, L * .5 - 2.3, L * .5 + 2.3, [4.85, 8.15] if name == 'thompson' else [4.75, 7.45])
                            escapes += 1
                    parapet(w, roof, top, col)
                else:
                    # party wall: only where this block stands above its neighbour
                    probe = Point(mid + n * .15)
                    low = None
                    for other, (op, ot, _) in Z.items():
                        if other != name and any(q.contains(probe) for q in op):
                            low = ot - .75 + DZ[other] - dz
                    if low is None or low >= top - .1:
                        continue
                    w.quad(0, w.L, low, top, 0, 'brick', col if name.startswith('rear') else '#855040')
                    if not lod:
                        parapet(w, roof, top, col)
        m.add(zm, (0, 0, dz))
    _G['dz'] = 0.0
    roofscape(m, lod)
    if lod:
        far_extras(m, Z)
    else:
        court_stair(m)
        assert escapes, 'fire escape found no wall'


def court_stair(m):
    """The record's outside stair in the eastern light well, up to the first floor."""
    w = Wall(m, (5.75, 19.76), (9.46, .34))
    u1 = w.L - 1.6
    z1 = 4.1 + DZ['rear_e']
    n = 24
    u0 = u1 - n * .29
    z0 = w.g(u0)
    for i in range(n):
        z = z0 + (i + 1) * (z1 - z0) / n
        u = u0 + i * .29
        w.box(u, u + .29, .05, 1.15, z - .2, z, 'metal', '#555a5c', 'b')
        if i % 4 == 0:
            w.box(u + .1, u + .15, 1.1, 1.15, z + .007, z + 1.0, 'metal', IRON, 'd')
    w.box(u1, w.L - .1, .05, 1.15, z1 - .15, z1, 'metal', '#555a5c')
    m.tube(w.P(u0, 1.12, z0 + 1.1), w.P(u1, 1.12, z1 + 1.02), .03, None, 5, 'metal', IRON)
    for u in (u1 + .1, w.L - .25):
        w.box(u, u + .1, 1.0, 1.1, w.g(u), z1 - .15, 'metal', IRON, 'd')


def roofscape(m, lod):
    d = not lod
    R = {k: v[1] - .75 + DZ[k] for k, v in ZONES.items()}
    for x, y, a, c, h, z in ((-27, -13, 2.6, 1.8, 1.5, 'cook'), (-19, -11, 1.4, 1.2, 1.0, 'cook'), (-27, 8, 2.2, 1.6, 1.3, 'thompson'),
                             (-20, 17, 1.6, 1.4, 1.1, 'thompson'), (13, -8, 2.0, 1.5, 1.2, 'nash'), (21, -5, 1.3, 1.1, .9, 'nash'),
                             (37, 2, 3.0, 2.0, 1.5, 'lincoln'), (39, 9, 1.5, 1.3, 1.0, 'lincoln'), (-7, 12, 1.8, 1.4, 1.1, 'rear_w'),
                             (10, 12, 2.4, 1.7, 1.3, 'rear_e'), (22, 6, 1.2, 1.0, .8, 'rear_e')):
        unit(m, x, y, R[z], a, c, h, detail=d)
    for x, y, z, other in ((-31, -8, 'cook', None), (-13, -12, 'cook', None), (-8.5, -8, 'holland', 'cook'), (7.25, -4, 'marsh', None),
                           (27.5, 0, 'lincoln', 'nash'), (-15, 3, 'thompson', None), (-15, 20, 'thompson', None)):
        top = max(R[z], R[other] if other else -99)
        chimney(m, x, y, top, 1.7, d)
    # stair bulkheads with doors
    for x, y, z in ((-17, -5, 'cook'), (41, -2, 'lincoln'), (3, 14, 'rear_e')):
        m.box(x - 1.4, x + 1.4, y - 1.6, y + 1.6, R[z] - .05, R[z] + 2.6, 'brick', '#7f4b3b', 'du')
        m.box(x - 1.55, x + 1.55, y - 1.75, y + 1.75, R[z] + 2.6, R[z] + 2.78, 'metal', '#4b4e50', '')
        if d:
            m.box(x - .5, x + .5, y - 1.65, y - 1.6, R[z] - .02, R[z] + 2.1, 'metal', '#5f6a66', 'b')
    if d:
        rng = random.Random(3)
        for _ in range(14):
            x, y, z = rng.choice(((-24, -15, 'cook'), (-26, 3, 'thompson'), (-4, -8, 'holland'), (3, -6, 'marsh'), (17, -3, 'nash'), (33, 8, 'lincoln'), (0, 9, 'rear_e')))
            x += rng.uniform(-4, 4)
            y += rng.uniform(-3, 3)
            m.tube((x, y, R[z] - .05), (x, y, R[z] + rng.uniform(.35, .7)), .08, None, 5, 'metal', '#73777a')
        for x, y, z in ((-23, -6, 'cook'), (32, -2, 'lincoln'), (17, -8, 'nash')):
            m.box(x, x + .9, y, y + .9, R[z] - .02, R[z] + .28, 'metal', '#8c908d', 'd')
        m.box(14, 14.5, 3.0, 3.5, R['nash'] - .05, R['nash'] + 1.5, 'metal', '#9a9e9b', 'd')
        m.box(14, 14.5, 3.5, 9.5, R['rear_e'] + .9, R['rear_e'] + 1.35, 'metal', '#9a9e9b', '')
        # downpipes where one front block meets the next, down to the pavement
        for x, y, z in ((-8.5, -20.08, 'holland'), (7.25, -18.3, 'nash'), (27.5, -14.45, 'lincoln')):
            _G['dz'] = 0.0
            foot = _G['g'](x, y - .3) + .2
            m.box(x - .06, x + .06, y - .3, y - .18, foot, R[z] + .3, 'metal', '#41464a', 'd')


# ---------------------------------------------------------------- far model
FAR = dict(cook=(10, [(5.25, 7.75), (9.05, 11.75)], 1.28, 14.3, '#d9cdb0'), cook_return=(5, [(5.25, 7.75), (9.05, 11.75)], 1.28, 14.3, '#d9cdb0'),
           holland=(3, [(5.15, 7.45), (8.6, 10.8)], 1.25, 13.2, '#e3d9bd'), marsh=(3, [(5.15, 7.45), (8.55, 10.75)], 1.1, 13.0, '#a59c8a'),
           nash=(8, [(5.05, 7.3), (8.35, 10.45)], 1.3, 12.5, '#8f5a45'), lincoln=(7, [(4.85, 6.65), (7.55, 9.35)], 1.15, 11.0, '#cbbd9d'),
           lincoln_stub=(2, [(4.85, 6.65), (7.55, 9.35)], .95, 11.0, '#cbbd9d'), thompson=(11, [(5.1, 7.4), (8.55, 10.85)], 1.2, 13.15, '#3e332e'))


def far_wall(w, kind, top, col):
    w.quad(0, w.L, w.base, top, 0, 'brick', col)
    if kind:
        n, floors, wd, cz, cc = FAR[kind]
        for z0, z1 in floors:
            for u in bays(.4, w.L - .4, n):
                w.quad(u - wd / 2, u + wd / 2, z0, z1, .03, 'glass', GLASS)
        w.m.poly([w.P(.45, .03, w.g(.45) + .55), w.P(w.L - .45, .03, w.g(w.L - .45) + .55), w.P(w.L - .45, .03, 3.3),
                  w.P(.45, .03, 3.3)], 'glass', '#27323a')
        w.quad(.3, w.L - .3, 3.5, 4.12, .04, 'paint', '#3b3f3a')
        w.box(0, w.L, 0, .45, cz - .55, cz, 'paint', cc, 'bdlr')
    elif w.L > 5:
        for z0, z1 in ((1.15, 2.75), (4.95, 6.75)):
            if z1 < top - .5:
                for u in bays(.3, w.L - .3, int(w.L / 3.1)):
                    w.quad(u - .5, u + .5, z0, z1, .03, 'glass', GLASS)


def far_extras(m, Z):
    w = Wall(m, (-35.11, -21.24), (-8.5, -20.08))
    u, dz = w.L / 2, DZ['cook']
    a, b, z0, z1 = u - 4.5, u + 4.5, 14.4 + dz, 18.0 + dz
    m.poly([w.P(a, .1, z0), w.P(b, .1, z0), w.P(u, .1, z1)], 'brick', '#93402f')
    m.poly([w.P(b, -.35, z0), w.P(a, -.35, z0), w.P(u, -.35, z1)], 'brick', '#93402f')
    for x0, x1, za, zb in ((a, u, z0, z1), (u, b, z1, z0)):
        m.poly([w.P(x0, .1, za), w.P(x1, .1, zb), w.P(x1, -.35, zb), w.P(x0, -.35, za)], 'paint', '#d9cdb0')
    w.quad(a + 1.9, b - 1.9, z0 + .15, z0 + 1.0, .13, 'stone', CREAM)


# ---------------------------------------------------------------- toa-9568
def low_block(b, lod, m, pieces):
    R = Polygon(b['ring'])
    rng = random.Random(9568)
    Z = {'south': (pieces_of(R.intersection(sbox(-40, -40, 40, 3.0))), 7.9, '#76503b'),
         'north': (pieces_of(R.intersection(sbox(-40, 3.0, 40, 40))), 6.6, '#6e4a39')}
    for name, (polys, top, col) in Z.items():
        roof = top - .65
        dz = _G['dz'] = DZ[name]
        m, zm0 = Mesh(), m
        for g in polys:
            roof_poly(m, g, roof, '#56534f' if name == 'south' else '#6a665f')
            for a, c in edges_of(g):
                w = Wall(m, a, c)
                L = w.L
                mid = np.add(a, c) / 2
                if R.exterior.distance(Point(mid)) > .06:
                    if name == 'south':
                        w.quad(0, L, 6.6 - .65 - dz, top, 0, 'brick', col)
                        if not lod:
                            parapet(w, roof, top, col)
                    continue
                nx, ny = w.n
                south = ny < -.6 and L > 5
                east = nx > .9 and L > 9
                north = ny > .8 and L > 9
                if lod:
                    w.quad(0, L, w.base, top, 0, 'brick', col)
                    if south or east or north:
                        w.quad(.5, L - .5, .55, 2.95, .03, 'glass', '#27323a')
                        w.quad(.3, L - .3, 3.25, 3.85, .04, 'paint', '#8c2a22' if south else '#3b4a3a')
                        for u in bays(.4, L - .4, max(1, int(L / 3))):
                            if top > 7:
                                w.quad(u - .55, u + .55, 4.7, 6.1, .03, 'glass', GLASS)
                    continue
                holes = []
                if south or east or north:
                    if south and L > 12:
                        holes += shopfront(w, 0, L * .6, 'Formosa', rng, '#7e2a22', '#f4dc9a', awn=('#9a2f26', None, 3.38, .6, 1.0), door_at=.5, serif=True)
                        holes += shopfront(w, L * .6, L, 'Balance', rng, '#33483a', '#eee8d2', door_at=.4)
                    elif south:
                        holes += shopfront(w, 0, L, 'Formosa', rng, '#7e2a22', '#f4dc9a', door_at=.3, serif=True)
                    elif north:
                        holes += shopfront(w, 0, L, 'Balance', rng, '#33483a', '#eee8d2', awn=('#3d5a45', None), door_at=.6)
                    else:
                        holes += shopfront(w, 0, L, 'Formosa', rng, '#7e2a22', '#f4dc9a', door_at=.75, serif=True)
                    if name == 'south':
                        upper_windows(w, bays(.5, L - .5, max(2, round(L / 3.4))), [(4.75, 6.35)], 1.1, rng, holes, jamb='#553829', frame='#d9d0ba')
                    elif north:
                        upper_windows(w, bays(.5, L - .5, 3), [(4.4, 5.6)], 1.0, rng, holes, jamb='#553829', frame='#d9d0ba')
                    w.pierced(w.base, top, holes, 'brick', col)
                    cornice(w, top, '#c4b596', .26, 0, .42)
                    w.box(0, L, 0, .12, 4.22, 4.38, 'stone', STONE, 'blr')
                    for u in (.18, L - .18):
                        pilaster(w, u, w.base, 4.2, .36, '#684432', out=.12)
                else:
                    rear_wall(w, top, REAR[name], rng, floors=((1.15, 2.6), (4.35, 5.6)), extras=L > 5)
                if south and L > 12:                  # a shallow pediment over the Formosa door
                    u = L * .3
                    w.box(u - 2.6, u + 2.6, -.28, .02, top + .1, top + .55, 'brick', col, 'd')
                    w.box(u - 2.75, u + 2.75, -.36, .14, top + .55, top + .7, 'stone', STONE, 'd')
                    w.m.poly([w.P(u - 1.5, .02, top + .7), w.P(u + 1.5, .02, top + .7), w.P(u, .02, top + 1.35)], 'brick', col)
                    w.m.poly([w.P(u + 1.5, -.28, top + .7), w.P(u - 1.5, -.28, top + .7), w.P(u, -.28, top + 1.35)], 'brick', col)
                    for x0, x1, za, zb in ((u - 1.65, u, top + .7, top + 1.42), (u, u + 1.65, top + 1.42, top + .7)):
                        w.m.poly([w.P(x0, .1, za), w.P(x1, .1, zb), w.P(x1, -.34, zb), w.P(x0, -.34, za)], 'stone', STONE)
                        w.m.poly([w.P(x0, .1, za - .1), w.P(x1, .1, zb - .1), w.P(x1, .1, zb), w.P(x0, .1, za)], 'stone', STONE)
                parapet(w, roof, top, col)
        zm0.add(m, (0, 0, dz))
        m = zm0
    _G['dz'] = 0.0
    d = not lod
    ds, dn = DZ['south'], DZ['north']
    unit(m, 5.5, -3.5, 7.25 + ds, 2.2, 1.6, 1.2, detail=d)
    unit(m, -6, 6.5, 5.95 + dn, 1.8, 1.4, 1.0, detail=d)
    unit(m, -1, -6, 7.25 + ds, 1.2, 1.2, .8, detail=d)
    chimney(m, -5.5, -8.5, 7.25 + ds, 1.3, d)
    # kitchen exhaust, the highest thing on the building
    m.box(.2, 1.0, .6, 1.4, 7.2 + ds, 8.45 + ds, 'metal', '#a2a6a3', 'd')
    m.lathe([(.55, 8.45 + ds), (.55, 8.62 + ds), (0, 8.8 + ds)], 8, (.6, 1.0), 'metal', '#8b8f8d', False)
    if d:
        w = Wall(m, (-2.32, 14.47), (-11.35, 11.95))
        for i in range(3):                       # the record's step at the north door
            z = w.g(1.0)
            w.box(.1, 2.0, .02 + .001 * i, .9 - .28 * i, z - .15 + .1 * i, z + .1 * (i + 1) - .004 * (2 - i), 'concrete', '#99958c', 'bd')


def build(b, lod, m, pieces):
    g, seat = terrain.around(b['origin'], b['ring']), SEAT[b['id']]
    _G['g'], _G['dz'] = (lambda x, y: g(x, y) - seat), 0.0
    (corner_block if b['id'] == 'toa-9583' else low_block)(b, lod, m, pieces)
