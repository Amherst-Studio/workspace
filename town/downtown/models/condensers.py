"""Three air-conditioning condensers in a row on one slab, lines run in a grey cover."""
from _parts import *
NAME = 'condensers'; KIND = 'prop'; SKIRT = .25
def lod0(m):
    m.box(-1.6, 1.6, -.5, .55, -.25, .09, 'concrete', CONC, 'd'); m.box(-1.5, 1.5, .44, .52, .2, .3, 'metal_panel', '#8d9291')
    for x, s, c in ((-1.05, 1, '#c9c9c0'), (0, 1, '#bcbdb5'), (1.02, .86, '#d3d2c8')):
        w, h = .38 * s, .85 * s; m.box(x - w, x + w, -w, w, .09, .09 + h, 'metal_panel', c, 'd'); m.lathe([(.3 * s, .09 + h), (.3 * s, .15 + h), (.27 * s, .15 + h), (.25 * s, .1 + h), (0, .1 + h)], n=12, center=(x, 0), slot='metal', color='#33373a')
        for i in range(5): z = .2 + i * h * .16; m.box(x - w + .05, x + w - .05, -w - .012, -w, z, z + .06, 'metal', '#6a6f70', 'b')
        rod(m, (x + .15, w, .3), (x + .15, .45, .27), .02, BLACK)
def lod1(m): m.box(-1.6, 1.6, -.5, .55, -.25, .09, 'concrete', CONC, 'd'); [m.box(x - w, x + w, -w, w, .09, h, 'metal_panel', c, 'd') for x, w, h, c in ((-1.05, .38, .98, '#b9bab2'), (0, .38, .98, '#aeb0a9'), (1.02, .33, .85, '#c3c3ba'))]
