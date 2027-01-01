"""Chain-link panel 2.4 m wide, 1.05 m high."""
from _parts import *
import fence_link as F
NAME = 'fence_link_low'; KIND = 'prop'; SOLID = F.SOLID; SKIRT = .3
def lod0(m):
    F.lod0(m, 1.05, '#8f9493', .15)
    # Vertical tension bars with straps back to the two end posts.
    for side in (-1, 1):
        m.box(side * 1.161, side * 1.175, -.031, -.024, .062, 1.03, 'metal', GALV)
        for z in (.25, .83):
            beam(m, (side * 1.168, -.0275, z), (side * 1.2, -.015, z), .006, .027, 'metal', STEEL, ends=False)

def lod1(m): F.lod1(m, 1.05, '#8f9493')
