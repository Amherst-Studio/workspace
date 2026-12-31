"""Split air-conditioner outdoor unit on wall brackets with its line cover; wall at y=0, z=0 the underside of the bracket."""
from _parts import *
NAME = 'ac_bracket'; KIND = 'wall'; SOLID = []; SKIRT = 0
def lod0(m):
    c = '#d5d5cc'; m.box(-.42, .42, -.42, -.12, .06, .68, 'metal_panel', c); n = 14
    m.poly([(-.12 + .24 * math.cos(6.2832 * k / n), -.425, .37 + .24 * math.sin(6.2832 * k / n)) for k in range(n)], 'metal', '#2f3335')
    for k in range(5): z = .19 + k * .09; m.box(-.36, .12, -.432, -.426, z, z + .012, 'metal', '#b9bab2', 'b')
    for x in (-.3, .3): m.box(x - .02, x + .02, -.46, 0, .02, .06, 'metal', STEEL, 'b'); beam(m, (x, -.4, .03), (x, -.01, -.3), .03, .03, 'metal', STEEL, False); m.box(x - .025, x + .025, -.03, 0, -.36, .1, 'metal', STEEL, 'b')
    m.box(.44, .52, -.07, 0, .2, 1.3, 'metal_panel', '#c9cac3', 'b'); rod(m, (.43, -.2, .3), (.5, -.05, .3), .02, BLACK)

    # Removable service panel with hex fasteners on the clear side of the grille.
    panel = [(.163, .12), (.362, .12), (.38, .138), (.38, .602),
             (.362, .62), (.163, .62), (.145, .602), (.145, .138)]
    depth = .013
    plate(m, [(x, -.42, z) for x, z in panel], depth, 'metal_panel', '#bcbeb5', 'd')
    for z in (.16, .58):
        head = [(.2625 + .012 * math.cos(k * math.pi / 3), -.42 - depth,
                 z + .012 * math.sin(k * math.pi / 3)) for k in range(6)]
        plate(m, head, .006, 'metal', STEEL, 'd')

def lod1(m): m.box(-.42, .42, -.42, -.12, .06, .68, 'metal_panel', '#d5d5cc'); m.box(-.34, .1, -.426, -.42, .15, .6, 'metal', '#3a3e40', 'budlr'); m.box(-.32, .32, -.4, 0, .02, .06, 'metal', STEEL, 'b'); m.box(.44, .52, -.07, 0, .2, 1.3, 'metal_panel', '#c9cac3', 'b')
