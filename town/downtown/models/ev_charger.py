"""Electric car charger with two cables looped on its sides."""
from _parts import *
NAME = 'ev_charger'; KIND = 'prop'; SOLID = [(-.25, .25, -.25, .25)]; SKIRT = .15
def lod0(m):
    m.box(-.3, .3, -.3, .3, -.15, .08, 'concrete', CONC, 'd'); m.box(-.14, .14, -.1, .1, .08, 1.7, 'metal_panel', '#e4e6e2', 'd'); m.box(-.14, .14, -.104, -.1, 1.3, 1.6, 'glass', '#16272b', 'b'); m.box(-.14, .14, -.105, -.1, 1.18, 1.27, 'paint', '#3d9a5c', 'b')
    for s in (-1, 1):
        r = [(s * .17, -.02 + .12 * math.sin(6.2832 * k / 9), .75 + .28 * math.cos(6.2832 * k / 9)) for k in range(10)]
        for a, b in zip(r, r[1:]): rod(m, a, b, .015, BLACK, 5)
        m.box(*sorted((s * .14, s * .2)), -.05, .05, 1.0, 1.14, 'metal', DARK)
def lod1(m): m.box(-.3, .3, -.3, .3, -.15, .08, 'concrete', CONC, 'd'); m.box(-.14, .14, -.1, .1, .08, 1.7, 'metal_panel', '#e4e6e2', 'd'); m.box(-.14, .14, -.105, -.1, 1.2, 1.6, 'glass', '#16272b', 'b'); m.box(-.17, .17, -.06, .06, .5, 1.1, 'metal', DARK, 'fb')
