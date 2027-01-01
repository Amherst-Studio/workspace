"""Striped sawhorse barricade left by the works department."""
from _parts import *
NAME = 'barricade'; KIND = 'prop'; LIE = True
def lod0(m, n=8):
    for x in (-.52, .52):
        for s in (-1, 1): beam(m, (x, s * .3, 0), (x, s * .03, 1.0), .04, .06, 'wood', '#a08c6b', False)
    for z, y in ((.72, -.135), (.42, -.215)):
        w = 1.4 / n
        m.box(-.7, .7, y + .003, y + .025, z, z + .2, 'wood', '#cfc9ba')
        for i in range(0, n, 2): x = -.7 + i * w; m.poly([(x, y - .002, z), (x + w, y - .002, z), (x + w, y - .002, z + .2), (x, y - .002, z + .2)] if 0 else [(x, y - .002, z), (x + w * .7, y - .002, z), (min(.7, x + w * 1.4), y - .002, z + .2), (x + w * .7, y - .002, z + .2)], 'paint', '#dc6a24')
    m.box(-.08, .08, -.04, .04, 1.0, 1.12, 'metal_panel', '#e0932c')

    # Bridge the gap between the upper plank and the amber beacon.
    m.extrude([(-.13, .92), (-.112, .92), (.04, 1.0), (-.04, 1.0)], -.048, .048, 'metal', DARK)
    for side in (-1, 1):
        x = side * .52
        m.box(x + side * .02, x + side * .028, -.228, .228, .32, .354, 'metal', GALV)
        # Square bolt heads seat flush against the face of the upper plank.
        m.box(x - .014, x + .014, -.145, -.132, .741, .769, 'metal', STEEL, 'b')

def lod1(m): [m.box(-.7, .7, y, y + .025, z, z + .2, 'wood', '#d59a6b', 'lr') for z, y in ((.72, -.135), (.42, -.215))]; [beam(m, (x, s * .3, 0), (x, s * .03, 1.0), .04, .06, 'wood', '#a08c6b', False) for x in (-.52, .52) for s in (-1, 1)]
