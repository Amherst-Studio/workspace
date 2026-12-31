"""Yellow grit bin with a sloped lid; the town leaves them out from October."""
from _parts import *
NAME = 'salt_bin'; KIND = 'prop'; LIE = True
def lod0(m):
    y = '#cf9f22'; m.extrude([(-.32, .04), (.32, .04), (.38, .78), (-.38, .6)], -.6, .6, 'metal_panel', y); plate(m, [(-.66, -.43, .61), (.66, -.43, .61), (.66, .41, .81), (-.66, .41, .81)], .06, 'metal_panel', '#bd8f1c'); [m.box(x - .08, x + .08, -.3, .3, 0, .04, 'metal_panel', '#8f6d18', 'ud') for x in (-.4, .4)]
    a, b = (-.334, .15), (-.37, .48); m.poly([(-.34, a[0] - .006, a[1]), (.34, a[0] - .006, a[1]), (.34, b[0] - .006, b[1]), (-.34, b[0] - .006, b[1])], 'paint', '#1f2021'); text(m, 'SAND', 0, -.378, .22, .16, y)

    # The lid thickness is measured normal to the slope, not vertically.
    slope = .20 / .84
    lid_top = .61 + .06 * math.hypot(1, slope)
    for x in (-.40, .40):
        rib = [(x - .035, -.30), (x + .035, -.30), (x + .024, .24), (x - .024, .24)]
        plate(m, [(u, v, lid_top + (v + .43) * slope) for u, v in rib], .024, 'metal_panel', '#c99b23', 'd')
    # Clockwise from above so the grip projects down from the overhang.
    pull = [(-.11, -.388), (.11, -.388), (.14, -.423), (-.14, -.423)]
    plate(m, [(u, v, .61 + (v + .43) * slope) for u, v in pull], .044, 'metal', DARK, 'd')

def lod1(m): m.extrude([(-.32, .0), (.32, .0), (.38, .78), (-.38, .6)], -.6, .6, 'metal_panel', '#cf9f22'); plate(m, [(-.66, -.43, .61), (.66, -.43, .61), (.66, .41, .81), (-.66, .41, .81)], .06, 'metal_panel', '#bd8f1c')
