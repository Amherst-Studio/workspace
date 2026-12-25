"""Bicycle rack: five steel hoops on two rails, room for ten."""
from _parts import *
NAME = 'rack_hoops'; KIND = 'prop'; SKIRT = .06; SOLID = [(-1.62, 1.62, -.42, .42)]
def lod0(m, n=6):
    c = '#7d8386'
    for y in (-.38, .38): m.box(-1.62, 1.62, y - .025, y + .025, -.06, .035, 'metal', c, 'd')
    for i in range(5):
        x = -1.4 + i * .7; p = [(x, -.38, .0), (x, -.38, .62), (x, -.28, .8), (x, -.1, .87), (x, .1, .87), (x, .28, .8), (x, .38, .62), (x, .38, .0)] if n == 6 else [(x, -.38, 0), (x, -.3, .86), (x, .3, .86), (x, .38, 0)]
        for a, b in zip(p, p[1:]): rod(m, a, b, .025, c, n)
def lod1(m):
    for i in range(5): x = -1.4 + i * .7; both(m, [(x, -.38, .8), (x, .38, .8), (x, .38, .86), (x, -.38, .86)], 'metal', '#7d8386'); m.poly([(x - .02, -.38, 0), (x + .02, -.38, 0), (x + .02, -.38, .86), (x - .02, -.38, .86)], 'metal', '#7d8386'); m.poly([(x + .02, .38, 0), (x - .02, .38, 0), (x - .02, .38, .86), (x + .02, .38, .86)], 'metal', '#7d8386')
