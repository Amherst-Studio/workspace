"""Upright liquid nitrogen tank on three legs with its vaporiser fins, pipes and valve box, behind a laboratory."""
from _parts import *
NAME = 'tank_gas'; KIND = 'large'; SKIRT = .25; SOLID = [(-1.9, 1.9, -1.3, 1.3)]
def lod0(m, lod=0):
    n = 9 if lod else 20; w = '#dfe1df'; m.box(-1.9, 1.9, -1.3, 1.3, -.25, .12, 'concrete', CONC, 'd'); m.lathe([(0, .62), (.6, .68), (.92, .95), (.95, 1.2), (.95, 4.9), (.8, 5.25), (.4, 5.45), (0, 5.5)], n=n, center=(-.75, 0), slot='metal', color=w)
    for i in range(3): a = i * 2.094 + .5; x, y = -.75 + .75 * math.cos(a), .75 * math.sin(a); m.box(x - .06, x + .06, y - .06, y + .06, .12, 1.1, 'metal', '#9da2a3', 'du')
    for i in range(2 if lod else 6): x = .55 + i * (.9 if lod else .22); m.box(x - .015, x + .015, -.7, .7, .5, 3.4, 'metal', '#c3c8ca'); lod or [m.box(x - .07, x + .07, y - .01, y + .01, .5, 3.4, 'metal', '#b5bbbd', 'ud') for y in (-.45, 0, .45)]
    if lod: return
    for y in (-.6, .6): m.box(.5, 1.7, y - .03, y + .03, .4, .5, 'metal', '#8d9394'); [m.box(x - .03, x + .03, y - .03, y + .03, .12, .4, 'metal', '#8d9394', 'du') for x in (.55, 1.65)]
    for a, b in (((-.75, -.93, 1.0), (-.75, -1.12, 1.0)), ((-.75, -1.12, 1.0), (-.75, -1.12, .5)), ((-.75, -1.12, .5), (.6, -1.12, .5)), ((.6, -1.12, .5), (.6, -.7, .6)), ((1.65, .7, 3.2), (1.65, 1.1, 3.2)), ((1.65, 1.1, 3.2), (1.65, 1.1, .12))): rod(m, a, b, .035, '#b9a36a', 7)
    m.box(-1.05, -.45, -1.1, -.9, 1.25, 1.95, 'metal', '#7b8082'); m.poly([(-1.0, -.954, 2.6), (-.5, -.954, 2.6), (-.5, -.954, 3.1), (-1.0, -.954, 3.1)], 'paint', '#3f7f5a')
def lod1(m): lod0(m, 1)
