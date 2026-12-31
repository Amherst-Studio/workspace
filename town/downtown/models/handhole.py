"""Rectangular utility cover set flush in the walk: ribbed composite lid in a concrete collar."""
from _parts import *
NAME = 'handhole'; KIND = 'prop'; SOLID = []; LIE = True; SKIRT = .05
def lod0(m):
    m.box(-.42, .42, -.3, .3, 0, .006, 'concrete', '#8f8b83', 'd'); m.box(-.33, .33, -.21, .21, .006, .011, 'metal', '#6d6e6a', 'd')
    for i in range(6):
        for j in range(3): x, y = -.27 + i * .108, -.13 + j * .13; m.poly([(x - .035, y - .012, .0145), (x + .035, y - .012, .0145), (x + .035, y + .012, .0145), (x - .035, y + .012, .0145)], 'metal', '#7d7e79')
    # A steel frame between the concrete and lid, with two captive fasteners.
    outer = ((-.357, -.237), (.357, -.237), (.357, .237), (-.357, .237))
    inner = ((-.33, -.21), (.33, -.21), (.33, .21), (-.33, .21))
    for i in range(4):
        j = (i + 1) % 4
        m.poly([(*outer[i], .006), (*outer[j], .006), (*outer[j], .009), (*outer[i], .009)], 'metal', '#363a38')
        m.poly([(*outer[i], .009), (*outer[j], .009), (*inner[j], .009), (*inner[i], .009)], 'metal', '#484d49')
    for y in (-.177, .177):
        pole(m, 0, y, .011, .0145, .019, color='#9ea4a1', n=6)

def lod1(m): m.box(-.42, .42, -.3, .3, 0, .006, 'concrete', '#8f8b83', 'd'); m.box(-.33, .33, -.21, .21, .006, .011, 'metal', '#6d6e6a', 'd')
