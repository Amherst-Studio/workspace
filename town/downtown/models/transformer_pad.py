"""Green pad-mounted transformer on its concrete pad, with warning label."""
from _parts import *
NAME = 'transformer_pad'; KIND = 'prop'; SKIRT = .25
def lod0(m):
    g = '#4c6350'; m.box(-.95, .95, -.95, .85, -.25, .1, 'concrete', CONC, 'd'); m.box(-.8, .8, -.35, .7, .1, 1.35, 'metal', g, 'd'); m.extrude([(-.72, .1), (-.35, .1), (-.35, 1.35), (-.72, 1.2)], -.8, .8, 'metal', g)
    m.box(-.006, .006, -.726, -.72, .14, 1.18, 'metal', '#33443a', 'b'); m.box(.05, .11, -.75, -.72, .6, .78, 'metal', STEEL, 'b')
    for i in range(5): z = .35 + i * .16; m.box(.8, .83, -.2, .6, z, z + .1, 'metal', '#45594a', 'l')
    m.poly([(-.55, -.727, .8), (-.25, -.727, .8), (-.25, -.727, 1.02), (-.55, -.727, 1.02)], 'paint', '#e2922e'); m.poly([(-.55, -.727, .58), (-.25, -.727, .58), (-.25, -.727, .8), (-.55, -.727, .8)], 'paint', '#e8e6de'); text(m, 'WARNING', -.4, -.731, .88, .05, BLACK)
    for z in (.25, 1.01):
        m.box(.67, .775, -.754, -.72, z, z + .085, 'metal', STEEL, 'b')
    m.box(-.775, .775, -.763, -.72, 1.184, 1.198, 'metal', '#384b3d', 'b')
def lod1(m): m.box(-.95, .95, -.95, .85, -.25, .1, 'concrete', CONC, 'd'); m.box(-.8, .8, -.72, .7, .1, 1.33, 'metal', '#4c6350', 'd')
