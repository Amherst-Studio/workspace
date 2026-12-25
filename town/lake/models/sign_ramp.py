"""Brown PUBLIC BOAT RAMP sign with an arrow, and a white clean-drain-dry board below it."""
from _parts import *
NAME = 'sign_ramp'; KIND = 'large'; SKIRT = .3; SOLID = [(-.65, .65, -.05, .08)]
BR, CREAM, W, INK = '#5a3d29', '#efe6c8', '#ecebe4', '#1f3f66'
def lod0(m, lod=0):
    for x in (-.45, .45): m.box(x - .045, x + .045, 0, .09, -.3, 1.9, 'wood', WOODOLD, 'd')
    m.box(-.66, .66, -.04, 0, 1.22, 1.97, 'paint', BR)
    text(m, 'PUBLIC', 0, -.04, 1.76, .13, CREAM, lod)
    text(m, 'BOAT RAMP', 0, -.04, 1.54, .13, CREAM, lod)
    y = -.044
    m.poly([(x, y, z) for x, z in ((-.28, 1.345), (.1, 1.345), (.1, 1.29), (.3, 1.38), (.1, 1.47), (.1, 1.415), (-.28, 1.415))], 'paint', CREAM)
    m.box(-.54, .54, -.03, 0, .74, 1.12, 'paint', W)
    text(m, 'CLEAN DRAIN DRY', 0, -.03, .96, .074, INK, lod)
    text(m, 'YOUR BOAT', 0, -.03, .82, .074, INK, lod)
def lod1(m): lod0(m, 1)
