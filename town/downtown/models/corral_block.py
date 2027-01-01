"""Dumpster enclosure of painted concrete block with a coping and steel gates standing open, 3.7 x 2.9 m."""
from _parts import *
NAME = 'corral_block'; KIND = 'large'; SKIRT = .3
SOLID = [(-1.95, -1.7, -1.45, 1.45), (1.7, 1.95, -1.45, 1.45), (-1.95, 1.95, 1.22, 1.47)]
def lod0(m, lod=0):
    c, k = '#b3aa99', '#8f897d'
    m.box(-1.9, -1.7, -1.4, 1.22, -.3, 1.8, 'block', c, 'bd'); m.box(1.7, 1.9, -1.4, 1.22, -.3, 1.8, 'block', c, 'bd'); m.box(-1.9, 1.9, 1.22, 1.42, -.3, 1.8, 'block', c, 'd')
    m.box(-1.93, -1.67, -1.43, 1.19, 1.804, 1.87, 'concrete', k, 'b'); m.box(1.67, 1.93, -1.43, 1.19, 1.804, 1.87, 'concrete', k, 'b'); m.box(-1.93, 1.93, 1.19, 1.45, 1.804, 1.87, 'concrete', k)
    if lod: 
        for s in (-1, 1): beam(m, (s * 1.78, -1.5, .95), (s * 2.3, -3.1, .95), .05, 1.5, 'metal', '#4e5a55', False)
        return
    for s in (-1, 1):
        x0, y0, x1, y1 = s * 1.78, -1.5, s * 2.3, -3.1; pole(m, s * 1.78, -1.47, -.1, 1.85, .05, '#59605d', 8)
        for z in (.2, 1.0, 1.68): beam(m, (x0, y0, z), (x1, y1, z), .05, .05, 'metal', '#59605d')
        for t in (.03, .97): beam(m, (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, .2), (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, 1.7), .045, .045, 'metal', '#59605d', False)
        q = [(x0, y0, .24), (x1, y1, .24), (x1, y1, 1.66), (x0, y0, 1.66)]; both(m, q, 'metal_panel', '#4e5a55')
        for i in range(1, 9): t = i / 9; beam(m, (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, .24), (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, 1.66), .03, .012, 'metal_panel', '#465049', False)
    for x in (-1.45, 1.45): pole(m, x, .95, -.1, .95, .07, YELLOW, 10)
    for s in (-1, 1): m.poly([(s * 1.696, -s * -.9 , .5), (s * 1.696, s * .3, .5), (s * 1.696, s * .25, .74), (s * 1.696, -s * -.8, .7)][::1], 'paint', '#8a8171') if 0 else None

    # Tie the gate posts into the end faces of the block walls.
    for x in (-1.78, 1.78):
        for z in (.42, 1.48):
            m.box(x - .08, x + .08, -1.487, -1.4, z - .046, z + .046, 'metal', GALV, 'b')

def lod1(m): lod0(m, 1)
