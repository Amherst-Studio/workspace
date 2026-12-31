"""Caged bulkhead lamp and conduit over a back door; wall at y=0, z=0 at its centre."""
from _parts import *
NAME = 'wall_lamp'; KIND = 'wall'; SOLID = []; SKIRT = 0
def lod0(m):
    m.box(-.09, .09, -.05, 0, -.12, .12, 'metal', '#4a4e50', 'b'); m.lathe([(.075, -.1), (.075, .06), (.04, .1), (0, .11)], n=10, center=(0, -.13), slot='lit_glass', color='#f0e3b8'); m.poly([(.075 * math.cos(-6.2832 * k / 10), -.13 + .075 * math.sin(-6.2832 * k / 10), -.1) for k in range(10)], 'lit_glass', '#f0e3b8')
    for z in (-.06, .03): m.lathe([(.088, z), (.088, z + .012)], n=10, center=(0, -.13), slot='metal', color=DARK)
    m.box(-.1, .1, -.24, 0, .115, .13, 'metal', '#3d4143', 'b'); rod(m, (0, -.02, .13), (0, -.02, 1.1), .012, GALV)
    # Vertical cage bars join the flat of each hoop. Close the gaps between hoops only.
    hoop_front = -.13 - .088 * math.cos(math.pi / 10)
    for x in (-.016, .016):
        left, right = x - .006, x + .006
        m.box(left, right, -.222, hoop_front, -.06, .115, 'metal', STEEL, 'bu')
        for bottom, top in ((-.06 + .012, .03), (.03 + .012, .115)):
            m.poly([(right, hoop_front, bottom), (left, hoop_front, bottom),
                    (left, hoop_front, top), (right, hoop_front, top)], 'metal', STEEL)
    # Neck of the conduit fitting.
    m.tube((0, -.02, .13), (0, -.02, .153), .019, n=5, slot='metal', color=STEEL, caps=False)
    m.tube((0, -.02, .153), (0, -.02, .157), .019, .012, n=5, slot='metal', color=GALV, caps=False)

def lod1(m): m.box(-.08, .08, -.21, 0, -.1, .11, 'lit_glass', '#e2d3a5', 'b'); m.box(-.1, .1, -.24, 0, .115, .13, 'metal', '#3d4143', 'b')
