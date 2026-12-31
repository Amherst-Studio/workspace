"""Hand truck parked by a delivery door."""
from _parts import *
NAME = 'hand_truck'; KIND = 'prop'; LIE = True
def lod0(m):
    c = '#8e2f26'
    for x in (-.2, .2): rod(m, (x, -.06, .06), (x, .16, 1.25), .016, c, 6)
    for t in (.15, .4, .65, .9): rod(m, (-.2, -.06 + .22 * t, .06 + 1.19 * t), (.2, -.06 + .22 * t, .06 + 1.19 * t), .012, c, 5)
    rod(m, (-.2, .16, 1.25), (.2, .16, 1.25), .016, c, 6); m.box(-.23, .23, -.27, -.06, .02, .035, 'metal', STEEL)
    for x in (-.27, .22): m.tube((x, .08, .125), (x + .05, .08, .125), .125, n=12, slot='metal', color='#1d1e1f')
    rod(m, (-.24, .08, .125), (.24, .08, .125), .01, STEEL)

    # Side cheeks connect the axle to the uprights and the loading plate.
    cheek = [(-.13, .032), (.116, .096), (.116, .154), (-.026, .245)]
    for side in (-1, 1):
        m.extrude(cheek, side * .2 - .008, side * .2 + .008, 'metal', DARK)
        rod(m, (side * .204, .08, .125), (side * .225, .08, .125), .023, GALV, 6)

def lod1(m): [beam(m, (x, -.06, .06), (x, .16, 1.25), .035, .035, 'metal', '#8e2f26', False) for x in (-.2, .2)]; m.box(-.23, .23, -.27, -.06, .02, .035, 'metal', STEEL, 'd'); m.box(-.27, -.22, -.03, .19, 0, .24, 'metal', '#1d1e1f', 'd'); m.box(.22, .27, -.03, .19, 0, .24, 'metal', '#1d1e1f', 'd')
