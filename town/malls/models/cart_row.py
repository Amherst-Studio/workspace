"""Nine carts nested in a line, 2.9 m."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop import *
NAME = 'cart_row'; KIND = 'prop'; SKIRT = .03; SOLID = [(-.31, .31, -1.45, 1.45)]
Y = [-.98 + i * .24 for i in range(9)]
def lod0(m):
    cart(m, Y[0], full=False)
    for y in Y[1:]: nested(m, y)
    y = Y[-1]
    for s in (-1, 1): strip(m, (s * .22, y - .05, .945), (s * .23, y + .5, .92), (0, 0, .022), CHROME); strip(m, (s * .19, y + .44, .63), (s * .23, y + .5, .92), (.02, 0, 0), CHROME); wheel(m, s * .2, y + .39, .065, .035, 6); strip(m, (s * .19, y - .2, .575), (s * .19, y + .44, .63), (0, 0, .02), CHROME); strip(m, (s * .2, y + .4, .1), (s * .2, y + .17, .59), (0, .025, 0), CHROME)
    strip(m, (-.23, y + .5, .92), (.23, y + .5, .92), (0, 0, .025), CHROME)
def lod1(m): cart_far(m, Y[0], Y[-1], Y[::4])
