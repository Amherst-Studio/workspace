"""Three pallets of bagged soil and mulch wrapped in film."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop import *
NAME = 'soil_pallets'; KIND = 'prop'; LIE = True; SKIRT = .08
def sack(m, x, y, z, w, d, h, c, R, top):
    a, b, k = w / 2, d / 2, .07
    o = [(-a + k, -b), (a - k, -b), (a, -b + k), (a, b - k), (a - k, b), (-a + k, b), (-a, b - k), (-a, -b + k)]
    lo = [(x + px * .95, y + py * .95, z) for px, py in o]; hi = [(x + px * (1 + R.uniform(-.03, .03)), y + py * (1 + R.uniform(-.03, .03)), z + h) for px, py in o]
    for i in range(8): j = (i + 1) % 8; m.poly([lo[i], lo[j], hi[j], hi[i]], 'metal_panel', c)
    if top: m.poly(hi, 'metal_panel', c)
def lod0(m):
    R = random.Random(12)
    for x, c, label in ((-1.45, ('#4a3628', '#523c2c', '#443224'), '#c9bd96'), (0, ('#7a3b2b', '#834331', '#6f3527'), '#d2c7a8'), (1.45, ('#c6c5bd', '#d2d1c8', '#b9b9b1'), '#4f7048')):
        pallet(m, x, 0, 1.25, 1.05, foot=.06)
        for l in range(4):
            z = .135 + l * .27
            for s in (-1, 1):
                if l % 2: p = (x, s * .25, 1.16, .49)
                else: p = (x + s * .295, 0, .575, .98)
                sack(m, p[0] + R.uniform(-.015, .015), p[1] + R.uniform(-.015, .015), z, p[2], p[3], .268, R.choice(c), R, l == 3)
                if s == -1 or not l % 2:
                    yy = p[1] - p[3] / 2 * 1.035 - .006; cx = p[0]
                    m.poly([(cx - .16, yy, z + .07), (cx + .16, yy, z + .07), (cx + .16, yy, z + .2), (cx - .16, yy, z + .2)], 'paint', label)
def lod1(m):
    for x, c in ((-1.45, '#4a3628'), (0, '#7a3b2b'), (1.45, '#c6c5bd')):
        m.box(x - .59, x + .59, -.5, .5, -.06, 1.2, 'metal_panel', c, 'd')
