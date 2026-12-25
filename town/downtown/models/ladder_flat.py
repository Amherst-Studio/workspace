"""Aluminium extension ladder lying on its side on two hooks or blocks, chained."""
from _parts import *
NAME = 'ladder_flat'; KIND = 'prop'; LIE = True
def lod0(m):
    for z, y in ((.12, 0), (.52, 0)): beam(m, (-2.4, y, z), (2.4, y, z), .03, .08, 'metal', '#b5b9ba')
    for z, y in ((.16, .06), (.48, .06)): beam(m, (-2.2, y, z), (2.5, y, z), .025, .07, 'metal', '#a9adae')
    for i in range(15): x = -2.25 + i * .32; rod(m, (x, 0, .14), (x, 0, .5), .015, '#b5b9ba', 5)
    for x in (-1.6, 1.5): m.box(x - .1, x + .1, -.12, .16, 0, .08, 'wood', WOODOLD, 'd')
def lod1(m): [beam(m, (-2.4, .02, z), (2.45, .02, z), .06, .08, 'metal', '#b0b4b5', False) for z in (.12, .5)]; [m.box(-2.25 + i * .9, -2.21 + i * .9, .01, .03, .14, .48, 'metal', '#b5b9ba', 'udlr') for i in range(6)]
