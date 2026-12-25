"""Wooden gangway 1.0 x 2.44 m from the bank down to the dock, with cross cleats and one pipe handrail."""
from _parts import *
from dock_wood import GREY, FRAME
NAME = 'dock_gang'; KIND = 'large'; SOLID = []
def Z(y): return .75 + y / 2.44 * .35

def slab(m, x0, x1, ya, yb, dz, t, color, skip=''):
    """Board lying on the slope from y=ya down to y=yb, top dz above the deck line."""
    plate(m, [(x0, yb, Z(yb) + dz - t), (x1, yb, Z(yb) + dz - t), (x1, ya, Z(ya) + dz - t), (x0, ya, Z(ya) + dz - t)], t, 'wood', color, skip)

def rail(m, n):
    x = .455
    for y in (-.12, -1.22, -2.32): rod(m, (x, y, Z(y) - .1), (x, y, Z(y) + .9), .022, n=n)
    rod(m, (x, 0, Z(0) + .9), (x, -2.44, Z(-2.44) + .9), .025, n=n, caps=True)

def lod0(m):
    R = random.Random(5); p = 2.44 / 16; last = None
    for i in range(16):
        c = R.choice([g for g in GREY if g != last]); last = c; slab(m, -.5, .5, -i * p - .004, -(i + 1) * p + .004, 0, .035, c, 'd')
    for i in range(8):
        y = -.19 - i * .29; slab(m, -.43, .40, y, y - .045, .022, .022, '#6a5f50', 'd')
    for x in (-.44, 0, .44): slab(m, x - .025, x + .025, 0, -2.44, -.035, .14, FRAME, 'u')
    m.box(-.5, .5, -.03, .06, .53, .715, 'wood', FRAME)
    rail(m, 7)

def lod1(m):
    for i in range(4): slab(m, -.5, .5, -i * .61, -(i + 1) * .61, 0, .035, GREY[(0, 2, 1, 3)[i]], 'd')
    for i in range(4):
        y = -.3 - i * .6; slab(m, -.43, .40, y, y - .05, .022, .022, '#6a5f50', 'ds')
    for x in (-.44, .44): slab(m, x - .025, x + .025, 0, -2.44, -.035, .14, FRAME, 'u')
    rail(m, 3)
