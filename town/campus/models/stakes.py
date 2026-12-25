"""Two timber stakes with rubber straps, for a newly planted tree standing between them."""
from _parts import *
NAME = 'stakes'; KIND = 'prop'; SKIRT = .4; SOLID = []
def lod0(m, lod=0):
    for x in (-.45, .45): m.box(x - .03, x + .03, -.03, .03, -.4, 1.5, 'wood', '#9a8058', 'd')
    if not lod: [both(m, [(a, y, 1.3), (b, y2, 1.3), (b, y2, 1.35), (a, y, 1.35)], 'paint', '#25282a') for a, b, y, y2 in ((-.42, 0, 0, .07), (0, .42, .07, 0), (-.42, 0, 0, -.07), (0, .42, -.07, 0))]
def lod1(m): lod0(m, 1)
