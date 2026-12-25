"""Iron fire escape for a two or three storey back wall: two landings at 3.0 and 5.8 m, stair between, drop ladder; wall at y=0."""
from _parts import *
NAME = 'fire_escape'; KIND = 'large'; SOLID = []; SKIRT = 0
def lod0(m, lod=0):
    c = '#2c2f30'; W = 1.7
    for Z in (3.0, 5.8):
        if lod: m.box(-W, W, -1.1, 0, Z - .04, Z, 'metal', c, 'b')
        else:
            for i in range(14): y = -1.08 + i * .077; m.box(-W, W, y, y + .035, Z - .025, Z, 'metal', c, 'lr')
            for x in (-W, 0, W): m.box(x - .025, x + .025, -1.1, 0, Z - .1, Z - .03, 'metal', c, 'b')
        for x in (-W, W): beam(m, (x, -1.05, Z - .06), (x, -.02, Z - .85), .035, .035, 'metal', c, False)
        for z in (.5, 1.0): m.box(-W, W, -1.1, -1.075, Z + z, Z + z + .025, 'metal', c); [m.box(x - .012, x + .012, -1.08, 0, Z + z, Z + z + .025, 'metal', c, 'fb') for x in (() if lod else (-W, W))]
        for i in range(4 if lod else 15): x = -W + i * 2 * W / (3 if lod else 14); m.box(x - .01, x + .01, -1.098, -1.078, Z, Z + 1.0, 'metal', c, 'du')
    a, b = (-1.2, 3.0), (1.1, 5.8)
    for y in (-.95, -.4): beam(m, (a[0], y, a[1]), (b[0], y, b[1]), .025, .14, 'metal', c, False)
    for i in range(1, 4 if lod else 14): t = i / (4 if lod else 14); x, z = a[0] + 2.3 * t, 3 + 2.8 * t; m.box(x - .1, x + .1, -.94, -.41, z, z + .02, 'metal', c, 'fb')
    if not lod: rod(m, (a[0], -.97, 3.9), (b[0], -.97, 6.7), .015, c, 5)
    for y in (-.95, -.55): m.box(-1.6, -1.57, y - .012, y + .012, 1.9 if 1 else 0, 3.9, 'metal', c, '')
    for i in range(0 if lod else 6): m.box(-1.595, -1.575, -.94, -.56, 2.1 + i * .3, 2.12 + i * .3, 'metal', c, 'fb')
def lod1(m): lod0(m, 1)
