"""White three-step plant stand with autumn mums and hanging baskets."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop import *
NAME = 'flower_rack'; KIND = 'prop'; SKIRT = .15; SOLID = [(-1.2, 1.2, -.45, .45)]
W = '#d6d4ca'
MUMS = (('#a8571f', '#bd6a28'), ('#8c2f2a', '#a23a30'), ('#c29a2c', '#d1ab3a'), ('#6d3552', '#7d4262'))
STEPS = ((-.45, -.15, .3), (-.15, .15, .62), (.15, .45, .94))
def lod0(m):
    R = random.Random(17)
    for y0, y1, z in STEPS: m.box(-1.14, 1.14, y0 + .01, y1 - .01, z - .045, z, 'wood', W)
    for x in (-1.12, 0, 1.12):
        for y, z in ((-.41, .26), (-.11, .58), (.19, .9)): m.box(x - .03, x + .03, y, y + .06, -.15, z, 'wood', W, 'ud')
    for x in (-1.17, 1.17): m.box(x - .03, x + .03, .39, .45, -.15, 1.7, 'wood', W, 'd')
    m.box(-1.205, 1.205, .385, .455, 1.64, 1.706, 'wood', W)
    k = 0
    for (y0, y1, z), xs in zip(STEPS, ((-.82, -.28, .27, .82), (-.58, .02, .6), (-.8, .05, .78))):
        for x in xs:
            y = (y0 + y1) / 2; c = MUMS[k % 4]; k += 1
            m.tube((x, y, z), (x, y, z + .11), .09, .12, n=5, slot='paint', color='#8a5138', caps=False)
            blob(m, R, x, y, z + .09, .17, .14, .17, c + ('#4b5a32',) if k % 3 == 0 else c, n=5, rings=((.85, 0), (1.0, .45)), jit=.12)
    for x in (-.65, .05, .72):
        y = .34
        for a in (0, 2.09, 4.19): strip(m, (x + .15 * math.cos(a), y + .1 * math.sin(a), 1.34), (x, .41, 1.64), (.006, .006, 0), DARK)
        m.tube((x, y, 1.2), (x, y, 1.33), .08, .14, n=6, slot='wood', color='#6e5034', caps=False)
        blob(m, R, x, y, 1.31, .18, .12, .13, (MUMS[k % 4][0], '#56663a', MUMS[k % 4][1]), n=5, rings=((1.0, 0), (.75, .6)), jit=.2); k += 1
def lod1(m):
    for i, (y0, y1, z) in enumerate(STEPS):
        m.box(-1.14, 1.14, y0, y1, z - .045, z, 'wood', W, 'd')
        m.box(-1.0, 1.0, y0 + .05, y1 - .03, z, z + .22, 'paint', MUMS[i][0], 'dlr')
    for x in (-1.17, 1.17): strip(m, (x, .42, -.15), (x, .42, 1.7), (.06, 0, 0), W)
