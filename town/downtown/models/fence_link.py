"""Chain-link panel 2.4 m wide, 1.8 m high, posts at both ends (panels share posts). The mesh is thin strips: swap in an alpha texture if the game has one."""
from _parts import *
NAME = 'fence_link'; KIND = 'prop'; SOLID = [(-1.22, 1.22, -.05, .05)]; SKIRT = .3
def lod0(m, h=1.8, c=GALV, step=.17):
    for x in (-1.2, 1.2): pole(m, x, 0, -.3, h + .06, .03, c, 6)
    rod(m, (-1.2, 0, h), (1.2, 0, h), .021, c, 6); rod(m, (-1.2, 0, .06), (1.2, 0, .06), .006, c, 3); weld(m, -1.17, 1.17, .05, h - .02, -.03, .011, step, c)
    # Full-height panels have socket collars at the top rail joints.
    if h == 1.8:
        for side in (-1, 1):
            lip = (side * 1.115, 0, h)
            rod(m, (side * 1.2, 0, h), lip, .029, STEEL, 6)
            m.tube(lip, (side * 1.10, 0, h), .029, .018, n=6, slot='metal', color=STEEL, caps=False)

def lod1(m, h=1.8, c=GALV):
    for x in (-1.2, 1.2): m.box(x - .025, x + .025, -.025, .025, -.3, h + .05, 'metal', c, 'd')
    m.box(-1.17, 1.17, -.02, .02, h - .02, h + .02, 'metal', c, 'lr'); weld(m, -1.17, 1.17, .05, h - .02, -.03, .03, .85, c)
