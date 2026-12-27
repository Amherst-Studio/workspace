"""Pierpont House, UMass Southwest.
MEASURED (USGS 2015 scan) three bars in a U round a court that opens north, deck 11.6, parapet 12.05, two heads of
14.3 on the link between the west and south bars, ground 0.2 in the court, -2.4 west and south-west, 2.3 east.
FOUND dark brown brick in three floors, wide and narrow dark framed windows with stone sills, a concrete beam, a
recessed glazed ground floor between square columns, the brown entrance door in the court near the link, tan
board-formed concrete at the link and the west wing (the hall page photograph of the court, umass.edu/living).
INFERRED the window order from the sister halls Patterson and Prince on the same site; the lower storey on the low
sides (concrete frame and strip windows) from the same family.
MADE UP all outer elevations, the service door, roof units, rails on the heads, door hardware. See research.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import cloud_umass_halls_southwest_common as s
from old_campus_common import face, lamp
from mesh import Mesh

NAME = 'cloud_umass_halls_pierpont'
IDS = ['toa-10215']
SEAT = {'toa-10215': 1.29}
C = dict(zb=3.1, fh=2.82, nfl=3, top=12.05, deck=11.6)

# The record outline squared up in the building frame, counter-clockwise.
RING = [(-13.6, -14.1), (-12.7, -14.1), (-12.7, -15.1), (-6.5, -15.1), (-6.5, -13.9), (-5.7, -13.9), (-5.7, -16.9),
        (31.4, -16.9), (31.4, -14.3), (34.0, -14.3), (34.0, 15.5), (31.4, 15.5), (31.4, 18.1), (23.7, 18.1),
        (23.7, 15.5), (21.1, 15.5), (21.1, -3.9), (-5.7, -3.9), (-5.7, -6.8), (-6.6, -6.8), (-6.6, -5.6),
        (-12.7, -5.6), (-12.7, -6.6), (-13.6, -6.6), (-13.6, 16.0), (-8.9, 16.0), (-8.9, 18.7), (-6.2, 18.7),
        (-6.2, 26.4), (-8.9, 26.4), (-8.9, 28.9), (-26.45, 28.9), (-26.45, -21.6), (-13.6, -21.6)]
HIDDEN = (1, 2, 3, 19, 20, 21)   # edges inside the two raised heads
LINES = (.2, 3.1, 5.92, 8.74)


def interp(x, pts):
    if x <= pts[0][0]:
        return pts[0][1]
    for (a, p), (b, r) in zip(pts, pts[1:]):
        if x <= b:
            return p + (r - p) * (x - a) / (b - a)
    return pts[-1][1]


def ground(u, v):
    """Scanned ground round the outside (not the court)."""
    if u > 32.5:
        return interp(v, [(-17, 1.6), (-10, 2.1), (16, 2.4)])
    if v < -14:
        return interp(u, [(-6, -2.4), (5, -2.15), (22, -1.65), (26, -.3), (30, 1.3), (34, 2.0)])
    if v > 27:
        return interp(u, [(-27, -2.4), (-18, -1.6), (-9, -.6)])
    return -2.4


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

    def flat(z):
        return lambda x: z

    # court faces: recessed glazed ground floor under three brick floors
    def courtface(i, seed, doorx=None, ramp=None):
        def fn(f, L):
            gf = ramp(L) if ramp else flat(.2)
            s.brickwork(f, L, c, s.BRICK[seed % 3], lod, seed)
            s.court(f, L, c, gf, lod, None if doorx is None else (L - 2.0 if doorx < 0 else doorx))
        wall(i, fn)

    courtface(16, 1, doorx=-1)                                      # south bar, north face: the entrance
    courtface(15, 0, ramp=lambda L: (lambda x: interp(x, [(0, .5), (6, .2)])))  # east bar, west face
    courtface(23, 0)                                                # west bar, east face

    # outer faces: brick over a concrete lower storey that follows the fall of the ground
    def outerface(i, seed, levels=(-2.5, .2), sdoor=None):
        def fn(f, L):
            s.brickwork(f, L, c, s.BRICK[seed % 3], lod, seed)
            s.lower(f, L, c, gfun(i), lod, levels, sdoor)
        wall(i, fn)

    outerface(6, 0)                      # south
    outerface(31, 2, sdoor=23.0)         # west
    outerface(30, 1)                     # north end of the west bar
    outerface(32, 1)                     # south end of the west bar

    # plain brick ends and returns, with windows where the wall is long enough
    def brickend(i, seed, z0):
        def fn(f, L):
            s.brickwork(f, L, c, s.BRICK[seed % 3], lod, seed, z0)
        wall(i, fn)

    brickend(9, 2, 1.6)                  # east face, the ground is 2.3 there
    brickend(33, 2, -2.9)                # inner face of the south tail of the west bar
    brickend(5, 0, -2.9)                 # west end of the south bar below the link
    brickend(8, 1, 1.0)
    brickend(10, 1, 1.6)
    brickend(7, 1, 1.0)
    brickend(14, 0, .0)
    brickend(24, 0, -.3)
    brickend(29, 0, -1.2)

    # concrete: link returns, the east bar's end core and the west bar's wing
    def conc(i, z0, slot=None, tint=s.CONC):
        def fn(f, L):
            s.concrete(f, L, z0, c['top'] - .12, lod, LINES, tint)
            if slot is not None:
                s.stairlight(f, slot, z0 + 3.4, c['top'] - 1.0, lod)
        wall(i, fn)

    for i, z0 in ((0, -2.9), (4, -2.9), (17, -.3), (18, -.3), (22, -.3)):
        conc(i, z0)
    conc(11, 1.6)
    conc(12, .35, slot=3.85)
    conc(13, .1)
    conc(25, -.6)
    conc(26, -.8)
    conc(27, -1.0, slot=1.6)
    conc(28, -1.2)

    # the two raised heads of the link
    s.block(g, -12.7, -6.5, -15.1, -12.0, -2.9, 14.3, lod, LINES + (11.56,), rail=True)
    s.block(g, -12.7, -6.6, -8.6, -5.6, -.3, 14.3, lod, LINES + (11.56,), rail=True)
    # tall stair glazing on the south head, the pale recess the sister halls show there
    face(g, (-12.7, -15.1), (-6.5, -15.1), lambda f, L: s.stairlight(f, 3.1, -1.2, 13.2, lod))

    s.roof(g, RING, c, lod, HIDDEN)
    for x, y, w, d, h in ((-22.5, -18.0, 2.8, 2.8, 1.7), (-22.6, -9.0, 2.8, 2.8, 1.8), (-12.0, 16.0, 2.2, 3.6, .7)):
        s.unit(g, x, y, c['deck'], w, d, h, lod)
    if not lod:
        for x, y in ((-20, 5), (-20, 20), (6, -10.5), (19, -10.5), (27.5, -2), (27.5, 8)):
            g.tube((x, y, c['deck']), (x, y, c['deck'] + .45), .16, n=8, slot='metal', color='#77766e')
        # downpipes on the west face
        for y in (-12.0, 14.0, 23.0):
            g.tube((-26.53, y, -2.4), (-26.53, y, 2.7), .055, n=6, slot='metal', color=s.FRAME, caps=False)
    m.add(g, yaw=s.TURN)
