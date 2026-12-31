"""Parking-lot light: 6.5 m square steel pole on a concrete base with one flat lamp head."""
from _parts import *
NAME = 'lamp_lot'; KIND = 'prop'; SOLID = [(-.28, .28, -.28, .28)]; SKIRT = .3; HEADS = (-1,)
def lod0(m, heads=(-1,), n=14):
    c = '#3c3f41'; m.lathe([(.28, -.3), (.28, .72), (.25, .76), (0, .76)], n=n, slot='concrete', color='#a9a59c'); m.lathe([(.283, .3), (.283, .5)], n=n, slot='paint', color='#c79a2a'); m.box(-.14, .14, -.14, .14, .765, .79, 'metal', c, 'd')
    m.box(-.06, .06, -.06, .06, .79, 6.6, 'metal', c, 'd'); m.box(-.03, .03, -.066, -.06, 1.0, 1.2, 'metal', '#5b5f61', 'b')
    for s in heads: a, b = sorted((s * .06, s * .4)); m.box(-.03, .03, a, b, 6.4, 6.46, 'metal', c); a, b = sorted((s * .4, s * 1.0)); m.box(-.2, .2, a, b, 6.36, 6.5, 'metal', c, 'd'); m.poly([(-.2, b, 6.36), (.2, b, 6.36), (.2, a, 6.36), (-.2, a, 6.36)], 'lit_glass', '#e9e4cf')
    # Single-head fixture anchored to its plinth on a thin grout bed.
    if heads == HEADS:
        m.box(-.133, .133, -.133, .133, .76, .765, 'concrete', '#86837a', 'du')
        for x in (-.103, .103):
            for y in (-.103, .103):
                m.box(x - .019, x + .019, y - .019, y + .019, .79, .813, 'metal', GALV, 'd')

def lod1(m, heads=(-1,)):
    pole(m, 0, 0, -.3, .76, .28, '#a9a59c', 5, 'concrete'); m.box(-.06, .06, -.06, .06, .76, 6.6, 'metal', '#3c3f41', 'd')
    for s in heads: a, b = sorted((s * .06, s * 1.0)); m.box(-.17, .17, a, b, 6.36, 6.5, 'metal', '#3c3f41')
