"""Rectangular utility cover set flush in the walk: ribbed composite lid in a concrete collar."""
from _parts import *
NAME = 'handhole'; KIND = 'prop'; SOLID = []; LIE = True; SKIRT = .05
def lod0(m):
    m.box(-.42, .42, -.3, .3, 0, .006, 'concrete', '#8f8b83', 'd'); m.box(-.33, .33, -.21, .21, .006, .011, 'metal', '#6d6e6a', 'd')
    for i in range(6):
        for j in range(3): x, y = -.27 + i * .108, -.13 + j * .13; m.poly([(x - .035, y - .012, .0145), (x + .035, y - .012, .0145), (x + .035, y + .012, .0145), (x - .035, y + .012, .0145)], 'metal', '#7d7e79')
def lod1(m): m.box(-.42, .42, -.3, .3, 0, .006, 'concrete', '#8f8b83', 'd'); m.box(-.33, .33, -.21, .21, .006, .011, 'metal', '#6d6e6a', 'd')
