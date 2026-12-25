"""Four strapped bales of pressed cardboard, two high."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop import *
NAME = 'bales'; KIND = 'prop'; LIE = True; SKIRT = .06
def bale(m, R, x0, z0, c, dy):
    x1, z1 = x0 + 1.48, z0 + 1.08; y0, y1 = -.37 + dy, .37 + dy
    m.box(x0, x1, y0, y1, z0, z1, 'stucco', c, 'fd')
    # front: a slightly bulging, ragged face of pressed sheets
    xs = [x0, x0 + .35 + R.uniform(-.1, .1), x0 + .75, x0 + 1.12 + R.uniform(-.1, .1), x1]; zs = [z0, z0 + .1, z0 + .27, z0 + .36, z0 + .55, z0 + .63, z0 + .84, z0 + .93, z1]        # layers of flattened boxes
    P = [[(x, y0 - (R.uniform(.0, .05) if 0 < i < 4 and 0 < k < 8 else 0), z + (R.uniform(-.03, .03) if 0 < i < 4 and 0 < k < 8 else 0)) for i, x in enumerate(xs)] for k, z in enumerate(zs)]
    for k in range(8):
        col = R.choice(('#9c7f58', '#8d714e', '#a58a63', '#94784f', '#b09772', '#6f5939', '#c2ab86'))
        for i in range(4): quad(m, [P[k][i], P[k][i + 1], P[k + 1][i + 1], P[k + 1][i]], 'stucco', col if (i + k) % 3 else R.choice(('#a08660', '#8a704c')))
    for x in (x0 + .24, x0 + .72, x0 + 1.2):
        strip(m, (x, y0 - .056, z0 + .01), (x, y0 - .056, z1 - .01), (.028, 0, 0), '#3b3d3e')
        m.poly([(x - .014, y0, z1 + .006), (x + .014, y0, z1 + .006), (x + .014, y1, z1 + .006), (x - .014, y1, z1 + .006)], 'metal', '#3b3d3e')
        m.poly([(x + .014, y1 + .006, z0), (x - .014, y1 + .006, z0), (x - .014, y1 + .006, z1), (x + .014, y1 + .006, z1)], 'metal', '#3b3d3e')
def lod0(m):
    R = random.Random(14)
    for x0, z0, c, dy in ((-1.49, 0, '#8f734e', 0), (.01, 0, '#9a8059', .02), (-1.47, 1.09, '#a08660', .03), (.03, 1.09, '#887049', -.01)): bale(m, R, x0, z0, c, dy)
def lod1(m):
    m.box(-1.49, -.002, -.37, .37, 0, 2.17, 'stucco', '#94794f', 'd'); m.box(.002, 1.5, -.37, .37, 0, 2.17, 'stucco', '#8f744c', 'd')
