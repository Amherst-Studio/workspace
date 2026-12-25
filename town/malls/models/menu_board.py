"""Drive-through menu board, three panels of blocks and lines under a small roof."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop import *
NAME = 'menu_board'; KIND = 'prop'; SKIRT = .25; SOLID = [(-1.25, 1.25, -.12, .12)]
FR = '#3a3f41'
def sheet(m, x0, x1, z0, z1, y, c): m.poly([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], 'paint', c)
def lod0(m):
    R = random.Random(31)
    for x in (-.85, .77): m.box(x, x + .08, -.02, .06, -.25, .9, 'metal', FR, 'du')
    m.box(-1.2, 1.2, -.08, .08, .85, 2.05, 'metal_panel', FR)
    for x in (-1.2, 1.15): m.box(x, x + .05, -.02, .02, 2.05, 2.17, 'metal', FR, 'du')
    m.extrude([(-.3, 2.15), (.14, 2.15), (.14, 2.22), (-.3, 2.19)], -1.3, 1.3, 'metal', '#535a5c')
    for x0 in (-1.14, -.37, .4):
        sheet(m, x0, x0 + .74, .92, 1.99, -.084, '#d9d4c2'); sheet(m, x0 + .03, x0 + .71, 1.86, 1.95, -.089, R.choice(('#8c3a2e', '#8c3a2e', '#9a6a2c')))
        for i, z in enumerate((1.5, 1.14)):
            sheet(m, x0 + .04, x0 + .33, z, z + .3, -.089, R.choice(('#a5653a', '#b08a3c', '#7b4632', '#6f7a44')))
            sheet(m, x0 + .09, x0 + .28, z + .06, z + .18, -.094, R.choice(('#c9a25a', '#a84a32', '#d3b574')))
            for k in range(3): sheet(m, x0 + .38, x0 + .38 + R.uniform(.2, .32), z + .22 - k * .08, z + .25 - k * .08, -.089, '#77746c')
        for z in (.97, 1.04): sheet(m, x0 + .05, x0 + R.uniform(.5, .69), z, z + .025, -.089, '#77746c')
def lod1(m):
    for x in (-.85, .77): strip(m, (x + .04, 0, -.25), (x + .04, 0, .9), (.08, 0, 0), FR)
    m.box(-1.2, 1.2, -.08, .08, .85, 2.05, 'metal_panel', FR); m.box(-1.3, 1.3, -.3, .14, 2.15, 2.2, 'metal', '#535a5c')
    for x0 in (-1.14, -.37, .4): sheet(m, x0, x0 + .74, .92, 1.99, -.084, '#cfc6ae')
