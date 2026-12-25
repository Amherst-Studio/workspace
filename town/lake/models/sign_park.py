"""Routed brown wooden park sign on two square posts: LAKE WYOLA / STATE PARK."""
from _parts import *
NAME = 'sign_park'; KIND = 'large'; SKIRT = .3; SOLID = [(-1.2, 1.2, -.09, .09)]
BOARD, POST, CAP, CREAM = '#5a3d29', '#4a3222', '#3f2b1e', '#eadfbd'
def lod0(m, lod=0):
    for x in (-1.07, 1.07): m.box(x - .08, x + .08, -.08, .08, -.3, 1.83, 'wood', POST, 'd')
    m.box(-1.2, 1.2, -.11, .11, 1.83, 1.9, 'wood', CAP)
    m.box(-.99, .99, -.045, .045, .92, 1.74, 'wood', BOARD)
    text(m, 'LAKE WYOLA', 0, -.045, 1.40, .2, CREAM, lod)
    text(m, 'STATE PARK', 0, -.045, 1.06, .2, CREAM, lod)
    if lod: return
    for x0, x1, z0, z1 in ((-.93, .93, .965, .985), (-.93, .93, 1.675, 1.695), (-.93, -.91, .985, 1.675), (.91, .93, .985, 1.675)):
        m.poly([(x0, -.048, z0), (x1, -.048, z0), (x1, -.048, z1), (x0, -.048, z1)], 'paint', CREAM)
    for x in (-1.07, 1.07):
        for z in (1.05, 1.6): m.box(x - .02, x + .02, -.092, -.08, z - .02, z + .02, 'metal', DARK, 'b')
def lod1(m): lod0(m, 1)
