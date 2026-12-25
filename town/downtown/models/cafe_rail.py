"""Steel barrier of a pavement cafe, 1.8 m, flat feet, a canvas panel in role 'accent' between the bars."""
from _parts import *
NAME = 'cafe_rail'; KIND = 'prop'; SOLID = [(-.92, .92, -.05, .05)]; SKIRT = .03
def lod0(m):
    for x in (-.88, .88): m.box(x - .02, x + .02, -.02, .02, 0, .95, 'metal', BLACK, 'd'); m.box(x - .05, x + .05, -.2, .2, 0, .012, 'metal', BLACK, 'd')
    m.box(-.86, .86, -.015, .015, .9, .94, 'metal', BLACK, 'lr'); m.box(-.86, .86, -.012, .012, .16, .19, 'metal', BLACK, 'lr'); both(m, [(-.82, 0, .21), (.82, 0, .21), (.82, 0, .88), (-.82, 0, .88)], 'paint', 'accent')
    for x in (-.6, 0, .6): m.box(x - .02, x + .02, -.017, .017, .86, .95, 'paint', WHITE, 'd')
def lod1(m): [m.box(x - .02, x + .02, -.02, .02, 0, .95, 'metal', BLACK, 'd') for x in (-.88, .88)]; m.box(-.86, .86, -.015, .015, .9, .94, 'metal', BLACK, 'lr'); both(m, [(-.82, 0, .21), (.82, 0, .21), (.82, 0, .88), (-.82, 0, .88)], 'paint', 'accent')
