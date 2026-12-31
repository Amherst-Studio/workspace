"""Packaged rooftop-size heating and cooling unit standing on the ground on a pad, ducts boxed in behind."""
from _parts import *
NAME = 'hvac_pad'; KIND = 'prop'; SKIRT = .25
def lod0(m):
    c = '#bfc1ba'; m.box(-1.3, 1.3, -.8, .8, -.25, .1, 'concrete', CONC, 'd'); m.box(-1.15, 1.15, -.65, .65, .16, 1.35, 'metal_panel', c, 'd'); m.box(-1.1, 1.1, -.6, .6, .1, .16, 'metal', DARK, 'ud')
    for x0, x1 in ((-1.08, -.42), (-.36, .3)):
        for i in range(8): z = .28 + i * .12; m.box(x0, x1, -.665, -.65, z, z + .06, 'metal', '#5d6263', 'b')
    m.box(.38, 1.08, -.662, -.65, .25, 1.28, 'metal_panel', '#b3b5ae', 'b'); m.box(.95, .99, -.69, -.662, .7, .85, 'metal', DARK, 'b')
    for x in (-.6, .2): m.lathe([(.36, 1.35), (.36, 1.46), (.33, 1.46), (.31, 1.38), (0, 1.375)], n=14, center=(x, 0), slot='metal', color='#3d4142')
    # The rear ducts and disconnect cabinet stay within the concrete pad.
    m.box(-1.01, -.24, .65, .77, .1, 1.16, 'metal', GALV, 'fd')
    m.box(-.16, .47, .65, .755, .1, .97, 'metal_panel', '#92999a', 'fd')
    m.box(1.15, 1.245, -.53, -.25, .73, 1.05, 'metal_panel', STEEL, 'l')

def lod1(m): m.box(-1.3, 1.3, -.8, .8, -.25, .1, 'concrete', CONC, 'd'); m.box(-1.15, 1.15, -.65, .65, .1, 1.35, 'metal_panel', '#b7b9b2', 'd'); [pole(m, x, 0, 1.35, 1.46, .36, '#3d4142', 6) for x in (-.6, .2)]
