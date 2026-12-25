"""Dry stones: rough blocks, each one different, laid in courses."""
import random
from _parts import *
GREYS = ['#8d8a83', '#7f7c76', '#9a968d', '#74716b', '#88857a', '#a09b90', '#6f706c']
def stone(m, R, x0, x1, y0, y1, z0, z1, j=.035, top=True, back=True, col=None):
    q = [(x + R.uniform(-j, j), y + R.uniform(-j, j), z + R.uniform(-j, j) * (z == z1)) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]; c = col or R.choice(GREYS)
    for f in ((0, 1, 5, 4), (1, 2, 6, 5), (3, 0, 4, 7)) + (((2, 3, 7, 6),) if back else ()) + (((4, 5, 6, 7),) if top else ()):
        a, b, d, e = (q[i] for i in f); m.poly([a, b, d], 'stone', c); m.poly([a, d, e], 'stone', c)
