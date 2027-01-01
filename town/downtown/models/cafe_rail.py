"""Steel barrier of a pavement cafe, 1.8 m, flat feet, a canvas panel in role 'accent' between the bars."""
from _parts import *
NAME = 'cafe_rail'; KIND = 'prop'; SOLID = [(-.92, .92, -.05, .05)]; SKIRT = .03
def lod0(m):
    for x in (-.88, .88): m.box(x - .02, x + .02, -.02, .02, 0, .95, 'metal', BLACK, 'd'); m.box(x - .05, x + .05, -.2, .2, 0, .012, 'metal', BLACK, 'd')
    m.box(-.86, .86, -.015, .015, .9, .94, 'metal', BLACK, 'lr'); m.box(-.86, .86, -.012, .012, .16, .19, 'metal', BLACK, 'lr'); both(m, [(-.82, 0, .21), (.82, 0, .21), (.82, 0, .88), (-.82, 0, .88)], 'paint', 'accent')
    for x in (-.6, 0, .6): m.box(x - .02, x + .02, -.017, .017, .86, .95, 'paint', WHITE, 'd')

    # Welded triangular gussets brace each upright on both sides of its foot.
    for x in (-.88, .88):
        for side in (-1, 1):
            heel, toe = side * .02, side * .14
            left = [(x - .012, heel, .012), (x - .012, toe, .012), (x - .012, heel, .115)]
            right = [(x + .012, y, z) for _, y, z in left]
            m.poly(left[::-side], 'metal', DARK)
            m.poly(right[::side], 'metal', DARK)
            m.poly([left[1], right[1], right[2], left[2]][::-side], 'metal', DARK)

def lod1(m): [m.box(x - .02, x + .02, -.02, .02, 0, .95, 'metal', BLACK, 'd') for x in (-.88, .88)]; m.box(-.86, .86, -.015, .015, .9, .94, 'metal', BLACK, 'lr'); both(m, [(-.82, 0, .21), (.82, 0, .21), (.82, 0, .88), (-.82, 0, .88)], 'paint', 'accent')
