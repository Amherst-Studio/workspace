"""Emerson House, UMass Southwest.
MEASURED (USGS 2015 scan) an L of two bars, deck 8.45, parapet 8.9, a stair end of 11.0 (11.5 at its edges) at the tip
of each bar, ground 0 in the court and east, -2.7 west and south-west.
FOUND (the hall page photograph, umass.edu/living) the stair end: two board-formed concrete blades with four storeys
of dark framed glazing wrapping the bay between them; beside it two concrete storeys of strip windows between square
piers on the low side, with dark brown brick floors above. The record gives the south porch and the north steps.
INFERRED which tip the photograph shows (north, from the ground), the same design on the east tip, two brick floors
from the deck height, window order and court ground floor from the sister halls.
MADE UP the entrances' detail, the court, south and east elevations, roof units, hardware. See research.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import cloud_umass_halls_southwest_common as s
from old_campus_common import face, q, bx, lamp
from mesh import Mesh

NAME = 'cloud_umass_halls_emerson'
IDS = ['toa-10425']
SEAT = {'toa-10425': 1.41}
C = dict(zb=3.0, fh=2.75, nfl=2, top=8.9, deck=8.45)

RING = [(29.9, -14.2), (33.7, -14.2), (33.7, -7.1), (29.9, -7.1), (29.9, -4.3), (-2.7, -4.3), (-2.7, -2.7),
        (-4.4, -2.7), (-4.4, 30.0), (-7.1, 30.0), (-7.1, 33.6), (-14.2, 33.6), (-14.2, 30.0), (-17.0, 30.0),
        (-17.0, -4.5), (-14.4, -4.5), (-14.4, -7.4), (-17.1, -7.4), (-17.1, -13.2), (-16.1, -13.2), (-16.1, -16.1),
        (-13.2, -16.1), (-13.2, -17.2), (-7.1, -17.3), (-7.1, -14.4), (-4.5, -14.4), (-4.5, -16.9), (29.9, -16.9)]
HIDDEN = (0, 1, 2, 9, 10, 11)   # the two stair ends draw these
LINES = (.2, 3.0, 5.75, 8.45)


def interp(x, pts):
    if x <= pts[0][0]:
        return pts[0][1]
    for (a, p), (b, r) in zip(pts, pts[1:]):
        if x <= b:
            return p + (r - p) * (x - a) / (b - a)
    return pts[-1][1]


def ground(u, v):
    """Scanned ground round the outline."""
    if u > 29.5 and v > -17.5:
        return .1
    if v < -14:
        return interp(u, [(14, -2.5), (17, -.3), (30, -.2)])
    if v > 29:
        return interp(u, [(-17, -2.7), (-14, -2.3), (-7, -1.6), (-4, -.3)])
    return -2.7


def tower(m, p0, p1, z0, lod):
    """Stair end: two concrete blades and a glazed bay between them. p0-p1 is the front of the bay, y runs back."""
    def draw(f, L):
        b0, b1, back, top, high = 1.5, L - 1.5, 6.0, 10.95, 11.5
        # blades: front, outer side, inner side, lid, and their backs above the roof
        for a, b in ((0, b0), (b1, L)):
            face(f, (a, 1.0), (b, 1.0), lambda g, w: s.concrete(g, w, z0, high, lod, LINES))
            f.poly([(a, 1.0, high), (b, 1.0, high), (b, back, high), (a, back, high)], 'concrete', s.CONC2)
            face(f, (b, back), (a, back), lambda g, w: s.concrete(g, w, C['deck'], high, lod))
        face(f, (0, back), (0, 1.0), lambda g, w: s.concrete(g, w, z0, high, lod, LINES))
        face(f, (L, 1.0), (L, back), lambda g, w: s.concrete(g, w, z0, high, lod, LINES))
        for x, right in ((b0, True), (b1, False)):
            pts = [(x, 1.0, top), (x, back, top), (x, back, high), (x, 1.0, high)]
            f.poly(pts if right else pts[::-1], 'concrete', s.CONC2)
        f.poly([(b0, 0, top), (b1, 0, top), (b1, back, top), (b0, back, top)], 'roof_membrane', '#8f8e88')
        face(f, (b1, back), (b0, back), lambda g, w: s.concrete(g, w, C['deck'], top, lod))
        # the glazed bay: front and both short returns, storey by storey
        z = zr = z0
        for k, base in enumerate((-2.55, .2, 3.0, 5.75)):
            sill, head = base + .72, base + 2.35
            if head < z0 + 1.0:
                continue
            sill = max(sill, z0 + .35)
            q(f, b0, b1, z, sill, 0, s.CONC, 'concrete')
            for x, right in ((b0, False), (b1, True)):
                for a, b, d, mat, col in ((zr, sill, 0, 'concrete', s.CONC), (sill, head, 0, 'glass', s.GLASS[(k + 1) % 4])):
                    pts = [(x, 0, a), (x, 1.0, a), (x, 1.0, b), (x, 0, b)]
                    f.poly(pts if right else pts[::-1], mat, col)
                if not lod:
                    u = x + (.02 if right else -.06)
                    for y in (.45, .93):
                        f.box(u, u + .04, y, y + .07, sill, head, 'metal', s.FRAME, 'bdu')
            if lod:
                q(f, b0, b1, sill, head, 0, s.GLASS[(k + 1) % 4], 'glass')
            else:
                q(f, b0, b1, sill, head, -.09, s.GLASS[k % 4], 'glass')
                f.poly([(b0, 0, sill), (b1, 0, sill), (b1, .09, sill), (b0, .09, sill)], 'concrete', s.CONC2)
                f.poly([(b0, .09, head), (b1, .09, head), (b1, 0, head), (b0, 0, head)], 'concrete', s.CONC2)
                w = (b1 - b0 - .07) / 6
                for j in range(7):
                    q(f, b0 + j * w, b0 + j * w + .07, sill, head, -.06, s.FRAME, 'metal')
                for j in range(6):
                    a, b = b0 + j * w + .07, b0 + (j + 1) * w
                    q(f, a, b, sill, sill + .07, -.06, s.FRAME, 'metal')
                    q(f, a, b, head - .07, head, -.06, s.FRAME, 'metal')
                    if (j + k) % 3 == 0:
                        q(f, a, b, sill + .5, head - .07, -.075, s.BLIND, 'paint')
                # shadow line under the next spandrel panel
                q(f, b0, b1, head + .06, head + .09, .006, s.JOINT, 'concrete')
            z = head if lod else (head + .09)
            zr = head
            if not lod:
                q(f, b0, b1, head, head + .06, 0, s.CONC, 'concrete')
        q(f, b0, b1, z, top, 0, s.CONC, 'concrete')
        for x, right in ((b0, False), (b1, True)):
            last = 5.75 + 2.35
            pts = [(x, 0, last), (x, 1.0, last), (x, 1.0, top), (x, 0, top)]
            f.poly(pts if right else pts[::-1], 'concrete', s.CONC)
        if not lod:
            f.box(b0, b1, -.06, .18, top, top + .08, 'metal', '#a7a49a', 'd')
    face(m, p0, p1, draw)


def build(b, lod, m, pieces):
    g = Mesh()
    c = C
    n = len(RING)

    def wall(i, fn):
        face(g, RING[i], RING[(i + 1) % n], fn)

    def gfun(i):
        a, d = RING[i], RING[(i + 1) % n]
        L = math.dist(a, d)
        return lambda x: ground(a[0] + (d[0] - a[0]) * x / L, a[1] + (d[1] - a[1]) * x / L)

    def courtface(i, seed, doorx=None):
        def fn(f, L):
            s.brickwork(f, L, c, s.BRICK[seed % 3], lod, seed)
            s.court(f, L, c, lambda x: .05, lod, None if doorx is None else L - doorx)
        wall(i, fn)

    courtface(4, 1, doorx=2.2)      # south bar, court side: the entrance by the inner corner
    courtface(7, 0)                 # west bar, court side

    def outerface(i, seed, sdoor=None, porch=False):
        def fn(f, L):
            gf = gfun(i)
            s.brickwork(f, L, c, s.BRICK[seed % 3], lod, seed)
            s.lower(f, L, c, gf, lod, (-2.55, .2), sdoor)
            if porch and not lod:
                # the record's porch: a slab on two posts over the lower door
                n_, p = s.bays(L)
                k = int(sdoor // p)
                x = (k + .5) * p
                z = gf(x)
                f.box(x - 1.8, x + 1.8, -1.3, .0, z + 2.4, z + 2.56, 'concrete', s.CONC)
                for u in (x - 1.65, x + 1.65):
                    f.box(u - .1, u + .1, -1.2, -1.0, z - .5, z + 2.4, 'concrete', s.CONC, 'du')
                bx(f, x - 1.6, x + 1.6, .0, 1.35, z - .4, z - .02, '#8f8b80', 'concrete', 'd')
        wall(i, fn)

    outerface(13, 2)                        # west
    outerface(26, 0, sdoor=15.3, porch=True)  # south

    def brickend(i, seed, z0):
        def fn(f, L):
            s.brickwork(f, L, c, s.BRICK[seed % 3], lod, seed, z0)
        wall(i, fn)

    brickend(17, 1, -3.3)

    def conc(i, z0, slot=None):
        def fn(f, L):
            s.concrete(f, L, z0, c['top'] - .12, lod, LINES)
            if slot is not None:
                s.stairlight(f, slot, z0 + 1.4, c['top'] - .9, lod)
        wall(i, fn)

    for i, z0 in ((3, -.6), (5, -.4), (6, -.4), (8, -1.8), (12, -3.2), (14, -3.3), (15, -3.3), (16, -3.3),
                  (18, -3.3), (19, -3.3), (20, -3.3), (21, -3.3), (23, -3.2), (24, -3.2), (25, -3.2), (27, -.7)):
        conc(i, z0)
    conc(22, -3.3, slot=3.0)        # stair glazing on the south-west core

    tower(g, (-7.1, 33.6), (-14.2, 33.6), -3.0, lod)
    tower(g, (33.7, -14.2), (33.7, -7.1), -.7, lod)

    s.roof(g, RING, c, lod, HIDDEN)
    for x, y, w, d, h in ((-10.5, -10.0, 2.0, 1.6, .7), (22.0, -13.8, .9, 1.4, 1.1)):
        s.unit(g, x, y, c['deck'], w, d, h, lod)
    if not lod:
        for x, y in ((-11, 3), (-11, 18), (4, -10.5), (16, -10.5)):
            g.tube((x, y, c['deck']), (x, y, c['deck'] + .45), .16, n=8, slot='metal', color='#77766e')
        for y in (-1.0, 14.0, 26.0):
            g.tube((-17.08, y, -2.7), (-17.08, y, 2.6), .055, n=6, slot='metal', color=s.FRAME, caps=False)
        # the steps at the north tip, from the court down to the lower ground
        for k in range(9):
            y0 = 30.0 + k * .3
            g.box(-6.2, -4.2, y0, y0 + .3, -2.1, -.02 - k * .178, 'concrete', '#a7a398' if k % 2 else '#aeaa9e', 'd')
        for x in (-6.12, -4.28):
            g.tube((x, 30.1, .93), (x, 32.55, -.5), .03, n=6, slot='metal', color=s.FRAME)
            for y, z in ((30.15, -.05), (31.3, -.73), (32.5, -1.43)):
                g.tube((x, y, z), (x, y, z + .95), .025, n=5, slot='metal', color=s.FRAME)
    m.add(g, yaw=s.TURN)
