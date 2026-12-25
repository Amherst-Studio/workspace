"""ROAD CLOSED barricade: two A-frame legs, three striped boards and a lettered board."""
from _parts import *
NAME = 'sign_closed'; KIND = 'large'; SKIRT = .15; SOLID = [(-1.15, 1.15, -.35, .35)]
W, OR, INK, LEG = '#ebe9e2', '#d8641c', '#17181a', '#8d9194'
def lod0(m, lod=0):
    for x in (-.98, .98):
        for s in (-1, 1): beam(m, (x, s * .4, -.02), (x, s * .03, 1.3), .05, .05, 'metal', LEG)
        if not lod: beam(m, (x, -.27, .42), (x, .27, .42), .04, .04, 'metal', LEG)
        m.box(x - .025, x + .025, -.03, .03, 1.25, 1.72, 'metal', LEG)
    # boards stand on the front legs
    for z in (.3, .63, .96):
        y = -.4 + .37 * (z + .1) / 1.32 - .05
        m.box(-1.15, 1.15, y, y + .03, z, z + .2, 'paint', W)
        for i in range(3 if lod else 6):
            x = -1.15 + i * (.8 if lod else .4) + .06; w = .4 if lod else .19
            P = [(x, z), (x + w, z), (min(x + w + .18, 1.15), z + .2), (min(x + .18, 1.15), z + .2)]
            m.poly([(px, y - .004, pz) for px, pz in P], 'paint', OR)
            m.poly([(px, y + .034, pz) for px, pz in P[::-1]], 'paint', OR)
    m.box(-.99, .99, -.075, -.03, 1.34, 1.74, 'paint', W)
    text(m, 'ROAD CLOSED', 0, -.075, 1.45, .18, INK, lod)
def lod1(m): lod0(m, 1)
