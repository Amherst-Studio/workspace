"""Plastic milk crates: two short stacks and one lying on its side, used as seats by the kitchen crew."""
from _parts import *
NAME = 'milk_crates'; KIND = 'prop'; LIE = True
def crate(m, x, y, z, c, lod=0):
    a = .165; m.box(x - a, x + a, y - a, y + a, z, z + .27, 'metal_panel', c, 'u'); m.poly([(x - a + .015, y - a + .015, z + .26), (x + a - .015, y - a + .015, z + .26), (x + a - .015, y + a - .015, z + .26), (x - a + .015, y + a - .015, z + .26)], 'metal_panel', '#1a1b1c')
    if lod: return
    for z0 in (.05, .15):
        m.poly([(x - .12, y - a - .004, z + z0), (x + .12, y - a - .004, z + z0), (x + .12, y - a - .004, z + z0 + .06), (x - .12, y - a - .004, z + z0 + .06)], 'metal_panel', '#17181a')
        m.poly([(x + a + .004, y - .12, z + z0), (x + a + .004, y + .12, z + z0), (x + a + .004, y + .12, z + z0 + .06), (x + a + .004, y - .12, z + z0 + .06)], 'metal_panel', '#17181a')
S = ((-.36, .02, 0, '#2c4f86'), (-.35, .03, .275, '#7b2d2b'), (-.37, .01, .55, '#2c4f86'), (.02, .06, 0, '#3b3d40'), (.03, .05, .275, '#2f6a46'), (.42, -.1, 0, '#8a3a2a'))
def lod0(m):
    [crate(m, *s) for s in S]

    # The moulded stacking rim is exposed only on the uppermost crates.
    corners = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    for index, lip, bevel in ((2, '#405f91', '#243b60'), (4, '#417953', '#254c35'), (5, '#9a503d', '#683424')):
        x, y, z, _ = S[index]
        outer = [(x + dx * .165, y + dy * .165, z + .27) for dx, dy in corners]
        shoulder = [(x + dx * .157, y + dy * .157, z + .27) for dx, dy in corners]
        inner = [(x + dx * .150, y + dy * .150, z + .26) for dx, dy in corners]
        for i in range(4):
            j = (i + 1) % 4
            m.poly([outer[i], outer[j], shoulder[j], shoulder[i]], 'metal_panel', lip)
            m.poly([shoulder[i], shoulder[j], inner[j], inner[i]], 'metal_panel', bevel)

def lod1(m): m.box(-.53, -.19, -.15, .19, 0, .82, 'metal_panel', '#35507a', 'd'); m.box(-.14, .19, -.11, .22, 0, .54, 'metal_panel', '#33564a', 'd'); m.box(.25, .58, -.26, .06, 0, .27, 'metal_panel', '#8a3a2a', 'd')
