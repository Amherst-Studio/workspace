"""Bundle of three conduits with a junction box and an old cable loop, 3 m up a back wall (y=0)."""
from _parts import *
NAME = 'conduit_run'; KIND = 'wall'; SOLID = []; SKIRT = .1
def lod0(m):
    for x, r, z in ((-.2, .03, 3.0), (-.11, .02, 3.4), (-.05, .02, 2.2)): rod(m, (x, -.04, -.1), (x, -.04, z), r, '#8e9392', 6, caps=True)
    m.box(-.28, .02, -.14, 0, 1.35, 1.75, 'metal', '#959a98', 'b'); m.box(.2, .5, -.12, 0, 1.2, 1.7, 'metal_panel', '#8a857a', 'b'); rod(m, (.35, -.05, 1.7), (.35, -.05, 3.6), .014, BLACK); [m.box(-.26, .0, -.08, 0, z, z + .03, 'metal', STEEL, 'b') for z in (.7, 2.0)]
    P = [(.6 + .13 * math.cos(k * .7), -.03, 1.9 + .2 * math.sin(k * .7)) for k in range(10)]
    for a, b in zip(P, P[1:]): rod(m, a, b, .008, BLACK, 4)
def lod1(m): m.box(-.24, -.03, -.06, 0, -.1, 3.0, 'metal', '#8e9392', 'bd'); m.box(-.28, .02, -.14, 0, 1.35, 1.75, 'metal', '#959a98', 'b'); m.box(.2, .5, -.12, 0, 1.2, 1.7, 'metal_panel', '#8a857a', 'b')
