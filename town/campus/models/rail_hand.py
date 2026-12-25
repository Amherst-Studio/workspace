"""Handrail 2 m for steps and steep walks: two pipes on two posts."""
from _parts import *
NAME = 'rail_hand'; KIND = 'prop'; SKIRT = .4; SOLID = [(-1, 1, -.03, .03)]; LIE = True
def lod0(m, n=6):
    c = '#3a3f41'
    for x in (-.75, .75): pole(m, x, 0, -.4, .92, .021, c, n, cap=False)
    rod(m, (-1, 0, .92), (1, 0, .92), .022, c, n, caps=True); rod(m, (-1, 0, .6), (1, 0, .6), .016, c, n, caps=True)
def lod1(m): [both(m, [(-1, 0, z), (1, 0, z), (1, 0, z + .04), (-1, 0, z + .04)], 'metal', '#3a3f41') for z in (.58, .9)]; [both(m, [(x - .02, .001, -.4), (x + .02, .001, -.4), (x + .02, .001, .9), (x - .02, .001, .9)], 'metal', '#3a3f41') for x in (-.75, .75)]
