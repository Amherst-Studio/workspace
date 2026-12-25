"""Glass bus shelter, 3.6 x 1.5 m, bench inside, timetable and stickers on the end panel."""
from _parts import *
NAME = 'bus_shelter'; KIND = 'large'; SKIRT = .15; SOLID = [(-1.8, 1.8, .62, .75), (-1.8, -1.7, -.2, .75), (1.7, 1.8, -.2, .75), (-1.2, 1.2, .25, .62)]
def lod0(m, lod=0):
    c = '#3a4043'
    for x in (-1.75, -.58, .58, 1.75): m.box(x - .035, x + .035, .65, .72, -.15, 2.3, 'metal', c, 'du')
    for x in (-1.75, 1.75): m.box(x - .035, x + .035, -.2, -.13, -.15, 2.3, 'metal', c, 'du')
    m.extrude([(-.75, 2.3), (.8, 2.3), (.8, 2.36), (0, 2.5), (-.75, 2.4)], -1.95, 1.95, 'metal', '#4a5155')
    for a, b in ((-1.71, -.62), (-.54, .54), (.62, 1.71)): both(m, [(a, .685, .25), (b, .685, .25), (b, .685, 2.15), (a, .685, 2.15)], 'glass', '#8fa3a5'); m.box(a, b, .67, .7, .2, .25, 'metal', c, 'lr'); m.box(a, b, .67, .7, 2.15, 2.2, 'metal', c, 'lr')
    for x in (-1.75, 1.75): both(m, [(x, -.13, .25), (x, .65, .25), (x, .65, 2.15), (x, -.13, 2.15)], 'glass', '#8fa3a5')
    m.box(-1.2, 1.2, .3, .6, .43, .47, 'wood', '#8a7355'); [m.box(x - .03, x + .03, .35, .62, 0, .43, 'metal', c, 'du') for x in (-1, 1)]
    if lod: return
    m.box(-1.742, -1.735, .1, .5, 1.1, 1.7, 'paint', '#e6e5dc', 'l'); [m.box(-1.735, -1.732, .14, .46, z, z + .02, 'paint', '#4a5560', 'l') for z in (1.2, 1.3, 1.4, 1.5, 1.6)]; text(m, 'BUS', 0, -.752, 2.315, .07, WHITE)
def lod1(m): lod0(m, 1)
