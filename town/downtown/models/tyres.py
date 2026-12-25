"""Worn tyres stacked behind a garage: a pile of five, one of three and one leaning."""
from _parts import *
NAME = 'tyres'; KIND = 'prop'; LIE = True
def tyre(m, x, y, z, n, r=.32): m.lathe([(r - .13, z + .02), (r - .02, z), (r, z + .05), (r, z + .15), (r - .02, z + .2), (r - .13, z + .18)], n=n, center=(x, y), slot='metal', color='#1d1e1f')
def lod0(m):
    for i, (dx, dy) in enumerate(((0, 0), (.04, .02), (-.03, .03), (.02, -.04), (-.02, 0))): tyre(m, -.4 + dx, dy, i * .2, 8)
    for i, dx in enumerate((0, .05)): tyre(m, .35 + dx, .02, i * .2, 8)
    m.poly([(-.4 + .2 * math.cos(6.2832 * i / 9), .2 * math.sin(6.2832 * i / 9), .92) for i in range(9)], 'metal', '#0f1011')
def lod1(m): pole(m, -.4, 0, 0, 1.0, .33, '#1d1e1f', 7); pole(m, .37, 0, 0, .4, .33, '#1d1e1f', 7)
