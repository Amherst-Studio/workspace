"""White beach rules board on a post: no lifeguard, swim at your own risk, no dogs."""
from _parts import *
NAME = 'sign_beach'; KIND = 'large'; SKIRT = .3; SOLID = [(-.6, .6, -.05, .07)]
RED, INK, W = '#a82a22', '#20262b', '#ecebe4'
def lod0(m, lod=0):
    m.box(-.05, .05, -.01, .08, -.3, 1.66, 'wood', WOODOLD, 'd')
    m.box(-.6, .6, -.045, -.01, .97, 1.73, 'paint', W)
    y = -.045
    for s, z, h, c in (('NO LIFEGUARD ON DUTY', 1.54, .072, RED), ('SWIM AT YOUR OWN RISK', 1.32, .064, INK), ('NO DOGS ON BEACH', 1.09, .072, INK)):
        text(m, s, 0, y, z, h, c, lod)
    if lod: return
    for z in (1.26, 1.47): m.poly([(-.5, y - .004, z), (.5, y - .004, z), (.5, y - .004, z + .008), (-.5, y - .004, z + .008)], 'paint', INK)
    for x in (-.565, .565):
        for z in (1.005, 1.695): m.box(x - .012, x + .012, y - .008, y, z - .012, z + .012, 'metal', GALV, 'b')
def lod1(m): lod0(m, 1)
