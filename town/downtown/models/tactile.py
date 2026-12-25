"""Detectable warning plate 1.2 x 0.6 m with raised domes, brick-red, set into a curb ramp (long side along the curb)."""
from _parts import *
NAME = 'tactile'; KIND = 'prop'; SOLID = []; LIE = True; SKIRT = .05
def lod0(m):
    c, d = '#96402f', '#a54c39'; m.box(-.6, .6, -.3, .3, 0, .006, 'paint', c, 'd')
    for i in range(15):
        for j in range(7):
            x, y, r = -.553 + i * .079, -.24 + j * .08, .019; q = [(x - r, y - r, .006), (x + r, y - r, .006), (x + r, y + r, .006), (x - r, y + r, .006)]
            for k in range(4): m.poly([q[k], q[(k + 1) % 4], (x, y, .015)], 'paint', d)
def lod1(m): m.box(-.6, .6, -.3, .3, 0, .01, 'paint', '#99432f', 'd')
