"""Chain-link double gate 3.6 m wide, one leaf half open, padlock chain hanging."""
from _parts import *
NAME = 'gate_link'; KIND = 'prop'; SOLID = [(-1.85, -1.75, -.05, .05), (1.75, 1.85, -.05, .05), (-1.8, 0, -.05, .05)]; SKIRT = .3
def leaf(m, lod):
    w = 1.72
    for a, b in (((0, 0, .1), (w, 0, .1)), ((0, 0, 1.75), (w, 0, 1.75)), ((0, 0, .1), (0, 0, 1.75)), ((w, 0, .1), (w, 0, 1.75))):
        if not lod: rod(m, a, b, .02, GALV, 6)
        elif a[2] == b[2]: both(m, [(a[0], 0, a[2] - .02), (b[0], 0, a[2] - .02), (b[0], 0, a[2] + .02), (a[0], 0, a[2] + .02)], 'metal', GALV)
    weld(m, .03, w - .03, .13, 1.72, 0, .03 if lod else .011, 1.8 if lod else .2, GALV)
def lod0(m, lod=0):
    for x in (-1.8, 1.8): pole(m, x, 0, -.3, 1.95, .045, GALV, 3 if lod else 8)
    L = Mesh(); leaf(L, lod); m.add(L, (-1.75, 0, 0)); m.add(L, (1.75, 0, 0), math.radians(125))
    if not lod: rod(m, (-.03, -.03, 1.0), (.0, -.04, .72), .012, '#7d8081', 5)
def lod1(m): lod0(m, 1)
