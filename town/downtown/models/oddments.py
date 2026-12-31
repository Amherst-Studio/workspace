"""What gathers behind a shop: cinder blocks, a broken-down shelf, a paint pail and a length of pipe."""
from _parts import *
NAME = 'oddments'; KIND = 'prop'; LIE = True
def lod0(m):
    c = '#98948b'
    for x, y, z, w in ((-.5, .1, 0, 0), (-.5, .1, .2, 0), (-.28, .12, 0, 0), (-.05, -.18, 0, 1)):
        a, b = (.1, .2) if not w else (.2, .1); m.box(x - a, x + a, y - b, y + b, z, z + .19, 'concrete', c, 'd')
        for s in (-1, 1): p = (x, y + s * .09) if not w else (x + s * .09, y); e = .055; m.poly([(p[0] - e, p[1] - e, z + .194), (p[0] + e, p[1] - e, z + .194), (p[0] + e, p[1] + e, z + .194), (p[0] - e, p[1] + e, z + .194)], 'concrete', '#3f3d3a')
    for i, (dx, col) in enumerate(((0, '#d9d5c8'), (.05, '#8f7d62'), (-.04, '#cfcabd'))): plate(m, [(.1 + dx, .02 + i * .05, 0), (.9 + dx, .02 + i * .05, 0), (.86 + dx, .22 + i * .05, .95 - i * .12), (.14 + dx, .22 + i * .05, .95 - i * .12)], .018, 'wood', col)
    m.lathe([(.12, 0), (.14, .34)], n=11, center=(.45, -.25), slot='metal_panel', color='#d6d4ca'); disc(m, .45, -.25, .3, .13, '#6f7f86', 11, 'paint'); rod(m, (-.7, -.3, .03), (.9, -.38, .03), .028, '#8b5a44', 7, caps=True)
    # Fold the rim inward to meet the surface of the paint.
    m.lathe([(.14, .34), (.132, .352)], n=11, center=(.45, -.25), slot='metal_panel', color='#acb2b0', smooth=False)
    m.lathe([(.132, .352), (.13, .3)], n=11, center=(.45, -.25), slot='metal_panel', color='#7d8583')

def lod1(m): m.box(-.6, -.18, -.1, .3, 0, .3, 'concrete', '#98948b', 'd'); plate(m, [(.1, .04, 0), (.9, .04, 0), (.86, .24, .95), (.14, .24, .95)], .06, 'wood', '#c2bcae'); m.box(.33, .57, -.37, -.13, 0, .34, 'metal_panel', '#d6d4ca', 'd')
